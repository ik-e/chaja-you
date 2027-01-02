"""Reference module P1/P2 + getSupport (INTERNAL-CONTRACT-RESOLUTION §1, §8; SEQUENCE-CONTRACT-CLOSURE P01).

- Stable platform_id = earliest retained row id in the exact homepage_url group, *including* null-reference rows;
  it never moves when a reference first appears. Historical row ids resolve to the same anchor.
- Current generation = row with the maximum valid reference.version in the group; none -> unverified.
- SupportFacts per purpose come from a SupportPolicy over the pinned generation. The exact projection from
  Reference to purpose support is still pending in the baseline ("exact procedure projection pending"), so the
  default policy reports `unverified` (evidence absent) — never inferred support. Only `supported` enables execution.
P3/P4 (monitoring, guarded version insert) belong to S01/S02 and are implemented with them.
"""
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from typing import Any

from app.ports.types import PlatformList, PlatformRow, Purpose, Target
from app.ports.uow import UnitOfWorkFactory
from app.services.errors import NotFound, ServiceError
from app.services.operations.digest import canonical_digest
from app.services.transaction import run_read

PURPOSES = ("CREATE", "READ", "UPDATE", "DELETE", "IMPORT")


class ReferenceMissing(ServiceError):
    """Platform has no reference generation; use is blocked (reference_missing -> block_use)."""


@dataclass(frozen=True)
class SupportFacts:
    availability: str            # supported | unsupported | unverified
    reason_code: str | None


@dataclass(frozen=True)
class ReferenceSnapshot:
    platform_id: int             # stable anchor id (public)
    row_id: int                  # generation row id (internal)
    version: int
    digest: str
    reference: dict[str, Any]
    homepage_url: str | None = None  # platform group key (rules blob lookup)
    # Runtime-only projection of verified S01 correspondence; the persisted Reference
    # remains unchanged and its exact digest is still the work approval pin.
    locator_bindings: tuple[tuple[str,str,str], ...] = field(default=(), compare=False)

    def resolve_locator(self,page_url,locator):
        matches=[after for page,before,after in self.locator_bindings if page==page_url and before==locator]
        return matches[0] if len(matches)==1 else locator

    def resolve_binding(self,binding):
        if not isinstance(binding,dict) or binding.get("locator_kind")!="fixed":
            return binding
        return {**binding,"locator":self.resolve_locator(binding.get("page_url"),binding.get("locator"))}



@dataclass(frozen=True)
class PlatformGroup:
    anchor_id: int
    homepage_url: str
    rows: tuple[PlatformRow, ...]
    current: PlatformRow | None

    @property
    def name(self) -> str:
        return (self.current or self.rows[0]).name


# Board content is not a lossless structured lesson import. Keep its read and
# forward-write capabilities separate, including in development QA.
_BOARD_IMPORT_EXCLUDED = frozenset({
    "https://hiphopplaya.com", "https://hiphople.com", "https://www.mule.co.kr",
})


def board_import_excluded(homepage_url: str) -> bool:
    return homepage_url in _BOARD_IMPORT_EXCLUDED


# Product decision: preserve historical reference/records while making every
# new external action for this platform unavailable.
DISCONTINUED_PLATFORM_ORIGINS = frozenset({"https://hiphople.com"})
# Temporarily unavailable until the ordinary authenticated workflow is verified.
SUSPENDED_PLATFORM_ORIGINS = frozenset({"https://www.mule.co.kr"})


class SupportPolicy:
    def facts(self, anchor: int, row: PlatformRow, purpose: Purpose, target: Target | None = None) -> SupportFacts:
        raise NotImplementedError


class DiscontinuedPlatformSupport(SupportPolicy):
    """Final runtime gate: never inherit retired support from old QA flags or revisions."""
    def __init__(self, ordinary):
        self._ordinary = ordinary

    def facts(self, anchor, row, purpose, target=None):
        if row.homepage_url in DISCONTINUED_PLATFORM_ORIGINS:
            return SupportFacts("unsupported", "platform_support_discontinued")
        if row.homepage_url in SUSPENDED_PLATFORM_ORIGINS:
            return SupportFacts("unsupported", "platform_support_suspended")
        return self._ordinary.facts(anchor, row, purpose, target)

    def qa_candidate(self, row):
        if row.homepage_url in DISCONTINUED_PLATFORM_ORIGINS | SUSPENDED_PLATFORM_ORIGINS:
            return False
        check = getattr(self._ordinary, "qa_candidate", None)
        return bool(callable(check) and check(row))

    def bindings_for(self, anchor, row):
        if row.homepage_url in DISCONTINUED_PLATFORM_ORIGINS | SUSPENDED_PLATFORM_ORIGINS:
            return ()
        resolver = getattr(self._ordinary, "bindings_for", None)
        return resolver(anchor, row) if callable(resolver) else ()


class NoEvidenceSupport(SupportPolicy):
    """Default until the Reference -> purpose support projection is defined: evidence absent => unverified."""

    def facts(self, anchor: int, row: PlatformRow, purpose: Purpose, target: Target | None = None) -> SupportFacts:
        return SupportFacts("unverified", "support_evidence_missing")


class StoredPlatformSupport(SupportPolicy):
    """Project the stored platform support flag to each operation purpose.

    `is_supported` is the persisted operator decision for this platform generation group. A false flag
    stays unverified; setting it true explicitly admits the platform for all declared purposes. Separate
    execution gates still control whether external write commands may run.
    """

    def facts(self, anchor: int, row: PlatformRow, purpose: Purpose, target: Target | None = None) -> SupportFacts:
        return SupportFacts("supported", None) if row.is_supported else SupportFacts("unverified", "support_not_enabled")


class ReviewedPurposeSupport(SupportPolicy):
    """The persisted flag admits a platform, not all operations on a new Reference.

    Review each purpose against the exact reviewed Reference generation. A new
    platform or version cannot inherit a verified purpose accidentally.
    """
    def __init__(self, reviewed: dict[tuple[str, int, str], frozenset[Purpose]]):
        self._reviewed = dict(reviewed)

    def facts(self, anchor: int, row: PlatformRow, purpose: Purpose, target: Target | None = None) -> SupportFacts:
        if not row.is_supported:
            return SupportFacts("unverified", "support_not_enabled")
        version = _version(row)
        if version is None or purpose not in self._reviewed.get((row.homepage_url, version, canonical_digest(row.reference)), frozenset()):
            return SupportFacts("unverified", "support_evidence_missing")
        return SupportFacts("supported", None)


class DevelopmentQASupport(SupportPolicy):
    """Admit implemented, pinned QA paths without altering production evidence.

    This policy is only composed for an explicitly identified development
    deployment. It does not enable write admission or bypass preparation,
    approval, account ownership, host or external-effect checks.
    """
    def __init__(self, ordinary, references, *, reviewed_soomgo_reference=None):
        self._ordinary = ordinary
        self._reviewed = {}
        self._soomgo_release = None
        if reviewed_soomgo_reference is not None:
            from app.adapters.platform_seed.release_references import REVIEWED_RELEASE_PINS

            pin = (
                reviewed_soomgo_reference.get("version"),
                canonical_digest(reviewed_soomgo_reference),
            )
            if pin != REVIEWED_RELEASE_PINS["https://soomgo.com"]:
                raise ValueError("reviewed development Soomgo reference pin mismatch")
            self._soomgo_release = DevelopmentSoomgoQuoteSupport(
                ordinary, reviewed_soomgo_reference
            )
        self._qa_seeds = {
            (origin, reference["version"], canonical_digest(reference))
            for origin, reference in references.items()
            if isinstance(reference, dict) and type(reference.get("version")) is int
        }
        if self._soomgo_release is not None:
            self._qa_seeds.add(("https://soomgo.com", self._soomgo_release.version, self._soomgo_release.pin))
        purposes = {
            "https://kmong.com": (15, frozenset(Purpose)),
            "https://prompie.com": (3, frozenset(Purpose)),
            "https://hiphopplaya.com": (3, frozenset(Purpose) - {Purpose.IMPORT}),
            # All five have synthetic end-to-end/browser evidence; real-site
            # access and write verification remain development QA tasks.
            "https://hiphople.com": (3, frozenset(Purpose) - {Purpose.IMPORT}),
            "https://soomgo.com": (4, frozenset({Purpose.READ, Purpose.IMPORT, Purpose.UPDATE})),
        }
        for origin, (version, allowed) in purposes.items():
            reference = references.get(origin)
            accepted_versions=(3,4) if origin=="https://prompie.com" else (15,16,17,18) if origin=="https://kmong.com" else (version,)
            if isinstance(reference, dict) and reference.get("version") in accepted_versions:
                self._reviewed[(origin, reference["version"], canonical_digest(reference))] = allowed

    def qa_candidate(self, row):
        """Permit entering a dev test, not executing an unimplemented operation."""
        # Mule's native form can be previewed offline, but no consented
        # automated development path is reviewed. Do not advertise actionable
        # QA controls on the platform page merely because V2 is a known seed.
        if row.homepage_url == "https://www.mule.co.kr":
            return False
        return (_version(row) is not None and
                (row.homepage_url, _version(row), canonical_digest(row.reference)) in self._qa_seeds)

    def facts(self, anchor, row, purpose, target=None):
        if purpose is Purpose.IMPORT and board_import_excluded(row.homepage_url):
            return SupportFacts("unsupported", "board_reverse_conversion_excluded")
        if row.homepage_url == "https://www.mule.co.kr":
            # Do not inherit a stale stored support flag into the dev QA
            # surface. Explicit local READ fixture policy is separate.
            return SupportFacts("unverified", "support_evidence_missing")
        if (row.homepage_url == "https://soomgo.com" and self._soomgo_release is not None
                and (_version(row) or 0) >= 5):
            if (_version(row) != self._soomgo_release.version
                    or canonical_digest(row.reference) != self._soomgo_release.pin):
                return SupportFacts("unsupported", "support_evidence_missing")
            return self._soomgo_release.facts(anchor, row, purpose, target)
        if row.homepage_url == "https://soomgo.com" and purpose in {Purpose.CREATE, Purpose.DELETE}:
            # A separately composed, explicitly enabled local V5 quote policy
            # owns this target-aware decision. Never allow a stored flag or a
            # different V5 digest to bypass the established V4 profile block.
            if (isinstance(self._ordinary, LocalSoomgoQuoteValidationSupport)
                    and _version(row)==self._ordinary.version and canonical_digest(row.reference)==self._ordinary.pin):
                return self._ordinary.facts(anchor,row,purpose,target)
            return SupportFacts("unsupported", "profile_has_no_listing_create_delete")
        version = _version(row)
        if version is not None and purpose in self._reviewed.get(
            (row.homepage_url, version, canonical_digest(row.reference)), frozenset()
        ):
            return SupportFacts("supported", "development_qa_only")
        return self._ordinary.facts(anchor, row, purpose, target)


def development_qa_enabled(env, origins):
    """Require an explicit dev deployment identity and the exact trusted HTTPS origin."""
    from urllib.parse import urlsplit
    if (env.get("CHAJAYOU_DEPLOYMENT_ENV") != "development"
            or env.get("CHAJAYOU_DEV_QA_ENABLED", "false").lower() != "true"):
        return False
    origin = env.get("CHAJAYOU_DEV_QA_ORIGIN", "")
    try:
        parsed = urlsplit(origin)
        return (bool(origin) and tuple(origins) == (origin,)
                and parsed.scheme == "https" and bool(parsed.hostname)
                and parsed.username is None and parsed.password is None
                and parsed.path == "" and not parsed.query and not parsed.fragment)
    except ValueError:
        return False


class LocalPlayaValidationSupport(SupportPolicy):
    """Only the explicitly enabled loopback workbench can exercise an unproven V3.
    Persistent platform flags and production policy remain unchanged.
    """
    def __init__(self, ordinary, reference):
        self.ordinary=ordinary
        self.pin=canonical_digest(reference)

    def facts(self, anchor, row, purpose, target=None):
        if purpose is Purpose.IMPORT and board_import_excluded(row.homepage_url):
            return SupportFacts("unsupported", "board_reverse_conversion_excluded")
        if row.homepage_url=="https://hiphopplaya.com" and _version(row)==3 and canonical_digest(row.reference)==self.pin:
            return SupportFacts("supported", "local_validation_only")
        return self.ordinary.facts(anchor,row,purpose,target)


def local_playa_validation_enabled(env, origins):
    from urllib.parse import urlsplit
    if (env.get("CHAJAYOU_TEST_PLAYA_WORKBENCH_ENABLED","false").lower()!="true"
            or env.get("CHAJAYOU_TEST_PREVIEW_ENABLED","false").lower()!="true"
            or not origins):
        return False
    return all(urlsplit(o).scheme=="http" and urlsplit(o).hostname in {"127.0.0.1","localhost","::1"} for o in origins)

class LocalLEValidationSupport(SupportPolicy):
    """Pinned LE sandbox admission; never changes production support flags."""
    def __init__(self, ordinary, reference):
        self.ordinary = ordinary
        self.pin = canonical_digest(reference)

    def facts(self, anchor, row, purpose, target=None):
        if purpose is Purpose.IMPORT and board_import_excluded(row.homepage_url):
            return SupportFacts("unsupported", "board_reverse_conversion_excluded")
        if (row.homepage_url == "https://hiphople.com" and _version(row) == 3
                and canonical_digest(row.reference) == self.pin
                and purpose is Purpose.READ):
            return SupportFacts("supported", "local_validation_only")
        return self.ordinary.facts(anchor, row, purpose, target)


def local_platform_validation_enabled(env, origins, flag):
    from urllib.parse import urlsplit
    return (env.get(flag, "false").lower() == "true"
            and env.get("CHAJAYOU_TEST_PREVIEW_ENABLED", "false").lower() == "true"
            and bool(origins)
            and all(urlsplit(o).scheme == "http" and urlsplit(o).hostname in
                    {"127.0.0.1", "localhost", "::1"} for o in origins))


def local_le_validation_enabled(env, origins):
    return local_platform_validation_enabled(env, origins, "CHAJAYOU_TEST_LE_WORKBENCH_ENABLED")


def local_mule_validation_enabled(env, origins):
    # Keep the exceptional POST route out of deployed cells even if a flag
    # is accidentally supplied. Require exact plain-HTTP loopback origins.
    from urllib.parse import urlsplit
    if (env.get("CHAJAYOU_DEPLOYMENT_ENV", "").lower() not in {"", "local", "test"}
            or env.get("BROWSER_UPSTREAM_PROXY","").strip()
            or env.get("CHAJAYOU_TEST_MULE_READ_WORKBENCH_ENABLED", "false").lower() != "true"
            or env.get("CHAJAYOU_TEST_PREVIEW_ENABLED", "false").lower() != "true"
            or not origins):
        return False
    try:
        return all((p:=urlsplit(o)).scheme == "http" and p.hostname in {"127.0.0.1","localhost","::1"}
                   and p.username is None and p.password is None and p.path == ""
                   and not p.query and not p.fragment and (p.port is None or 0 < p.port <= 65535)
                   for o in origins)
    except ValueError:
        return False


class LocalMuleValidationSupport(SupportPolicy):
    """Explicit local-only READ of exact V2 reference; no IMPORT or writes."""
    def __init__(self, ordinary, reference):
        self.ordinary=ordinary
        self.pin=canonical_digest(reference)

    def facts(self, anchor, row, purpose, target=None):
        if row.homepage_url!="https://www.mule.co.kr":
            return self.ordinary.facts(anchor,row,purpose,target)
        if purpose is Purpose.IMPORT:
            return SupportFacts("unsupported","board_reverse_conversion_excluded")
        if purpose is not Purpose.READ:
            return SupportFacts("unsupported","mule_local_read_only")
        if _version(row)==2 and canonical_digest(row.reference)==self.pin:
            return SupportFacts("supported","local_validation_only")
        return SupportFacts("unverified","support_evidence_missing")


def local_mule_owner_qa_account(env, origins):
    """A single explicitly selected local QA account; no production or background read."""
    import re
    from urllib.parse import urlsplit
    account = env.get("CHAJAYOU_TEST_MULE_OWNER_QA_ACCOUNT_ID", "")
    if (env.get("CHAJAYOU_DEPLOYMENT_ENV", "").lower() != "local"
            or env.get("CHAJAYOU_TEST_PREVIEW_ENABLED", "false").lower() != "true"
            or not env.get("BROWSER_UPSTREAM_PROXY", "").strip()
            or not re.fullmatch(r"[1-9][0-9]{0,15}", account) or not origins):
        return None
    try:
        if not all((p:=urlsplit(o)).scheme == "http" and p.hostname in {"127.0.0.1","localhost","::1"}
                   and not p.username and not p.password and not p.path
                   and not p.query and not p.fragment and (p.port is None or 0 < p.port <= 65535)
                   for o in origins):
            return None
    except ValueError:
        return None
    return int(account)


class LocalMuleOwnerQASupport(SupportPolicy):
    """Local owner-initiated inventory validation only. Worker binds the exact account."""
    def __init__(self, ordinary):
        self.ordinary = ordinary

    def facts(self, anchor, row, purpose, target=None):
        if row.homepage_url != "https://www.mule.co.kr":
            return self.ordinary.facts(anchor, row, purpose, target)
        if purpose is Purpose.IMPORT:
            return SupportFacts("unsupported", "board_reverse_conversion_excluded")
        if purpose is not Purpose.READ:
            return SupportFacts("unverified", "support_evidence_missing")
        from app.adapters.browser.mule_form import pinned_owner_qa_observation
        if pinned_owner_qa_observation(row.reference) and (target is None or isinstance(target, PlatformList)):
            return SupportFacts("supported", "local_owner_qa_only")
        return SupportFacts("unverified", "support_evidence_missing")


class LocalPrompieValidationSupport(SupportPolicy):
    """Pinned local curriculum validation; write requires explicit separate opt-in."""
    def __init__(self, ordinary, reference, *, allow_write=False, candidate_reference=None):
        self.ordinary = ordinary
        self.pins = {canonical_digest(reference)} | ({canonical_digest(candidate_reference)} if candidate_reference else set())
        self.purposes = {Purpose.READ, Purpose.IMPORT} | ({Purpose.CREATE, Purpose.UPDATE, Purpose.DELETE} if allow_write else set())

    def facts(self, anchor, row, purpose, target=None):
        if (row.homepage_url == "https://prompie.com" and _version(row) in (3,4)
                and canonical_digest(row.reference) in self.pins and purpose in self.purposes):
            return SupportFacts("supported", "local_validation_only")
        return self.ordinary.facts(anchor, row, purpose, target)


def local_soomgo_education_validation_enabled(env, origins):
    return (env.get("CHAJAYOU_DEPLOYMENT_ENV", "").lower() == "local"
            and local_platform_validation_enabled(env, origins, "CHAJAYOU_TEST_SOOMGO_QUOTE_WORKBENCH_ENABLED")
            and env.get("CHAJAYOU_TEST_SOOMGO_EDUCATION_WORKBENCH_ENABLED", "false").lower() == "true")


class LocalSoomgoValidationSupport(SupportPolicy):
    """One own public profile is the linked lesson target, never one URL per category."""
    def __init__(self,ordinary,reference,*,allow_write=False):
        self.ordinary=ordinary
        self.pin=canonical_digest(reference)
        self.purposes = {Purpose.READ, Purpose.IMPORT} | ({Purpose.UPDATE} if allow_write else set())
    def facts(self,anchor,row,purpose,target=None):
        if row.homepage_url=="https://soomgo.com":
            if purpose in (Purpose.CREATE,Purpose.DELETE):
                return SupportFacts("unsupported","profile_has_no_listing_create_delete")
            if (_version(row)==4 and canonical_digest(row.reference)==self.pin and
                    purpose in self.purposes):
                return SupportFacts("supported","local_validation_only")
            return SupportFacts("unverified","support_evidence_missing")
        return self.ordinary.facts(anchor,row,purpose,target)


class LocalSoomgoQuoteValidationSupport(SupportPolicy):
    """Pinned V5 local/fixture only, separated by actual target type.

    Production/deployment policies do not inherit quote support. Public profile
    UPDATE retains its existing narrow authority; CREATE defaults to quote only.
    """
    def __init__(self, ordinary, reference, *, allow_quote_write=False, allow_profile_write=False):
        from app.adapters.browser.soomgo_quote import quote_reference_supported
        if not quote_reference_supported(reference):raise ValueError("quote reference unavailable")
        self.ordinary=ordinary;self.pin=canonical_digest(reference);self.version=reference["version"]
        self.allow_quote_write=allow_quote_write;self.allow_profile_write=allow_profile_write
    def facts(self,anchor,row,purpose,target=None):
        if row.homepage_url!="https://soomgo.com":return self.ordinary.facts(anchor,row,purpose,target)
        if _version(row)!=self.version or canonical_digest(row.reference)!=self.pin:
            return self.ordinary.facts(anchor,row,purpose,target)
        import re
        from app.adapters.browser.soomgo_quote import quote_bookmark_id
        from app.adapters.browser.soomgo_services import PUBLIC_PROFILE_PATTERN
        from app.ports.types import CreateTarget,PlatformList
        url=getattr(target,"url",None)
        is_quote=quote_bookmark_id(url) is not None or isinstance(target,CreateTarget)
        is_profile=isinstance(url,str) and re.fullmatch(PUBLIC_PROFILE_PATTERN,url) is not None
        if target is not None and not isinstance(target,PlatformList) and not (is_quote or is_profile):
            return SupportFacts("unsupported","target_kind_not_supported")
        if purpose in (Purpose.READ,Purpose.IMPORT):return SupportFacts("supported","local_quote_validation_only")
        if is_profile and purpose in (Purpose.CREATE,Purpose.DELETE):return SupportFacts("unsupported","profile_has_no_listing_create_delete")
        allowed=self.allow_profile_write if is_profile else self.allow_quote_write
        if target is None and purpose is Purpose.UPDATE:allowed=self.allow_quote_write or self.allow_profile_write
        return SupportFacts("supported","local_quote_validation_only") if allowed else SupportFacts("unverified","quote_write_not_enabled")


class DevelopmentSoomgoQuoteSupport(LocalSoomgoQuoteValidationSupport):
    """Exact V6 target-aware dev policy, composed only behind the DevCell01 gate."""
    def __init__(self, ordinary, reference):
        super().__init__(ordinary, reference, allow_quote_write=True, allow_profile_write=True)

    def facts(self, anchor, row, purpose, target=None):
        from app.ports.types import CreateTarget, ExternalDetail, LinkedDetail, PlatformList

        # P01 is capability-level (target=None); all effectful calls require a
        # concrete target of the correct kind, independently checked by Worker.
        allowed = {
            Purpose.CREATE: (CreateTarget,),
            Purpose.UPDATE: (LinkedDetail,),
            Purpose.DELETE: (LinkedDetail,),
            Purpose.READ: (LinkedDetail, ExternalDetail, PlatformList),
            Purpose.IMPORT: (LinkedDetail, ExternalDetail),
        }
        if target is not None and not isinstance(target, allowed[purpose]):
            return SupportFacts("unsupported", "target_kind_not_supported")
        facts = super().facts(anchor, row, purpose, target)
        return (SupportFacts("supported", "development_qa_only")
                if facts.availability == "supported" else facts)



class LocalKmongMediaCandidateSupport(SupportPolicy):
    """Exact private test reference; never authorize other targets or operations."""
    def __init__(self, ordinary):
        self._ordinary=ordinary

    def qa_candidate(self,row):
        from app.adapters.platform_seed.kmong_media_candidate import is_candidate,is_restore,base_seed
        if row.homepage_url=="https://kmong.com" and is_candidate(row.reference):return True
        if row.homepage_url=="https://kmong.com" and is_restore(row.reference):
            row=replace(row,reference=base_seed().reference)
        check=getattr(self._ordinary,"qa_candidate",None)
        return bool(check(row)) if callable(check) else False

    def facts(self,anchor,row,purpose,target=None):
        from app.adapters.platform_seed.kmong_media_candidate import is_candidate,is_restore,base_seed,QA_URL,QA_LESSON
        from app.ports.types import LinkedDetail, PlatformList
        if row.homepage_url=="https://kmong.com" and is_restore(row.reference):
            return self._ordinary.facts(anchor,replace(row,reference=base_seed().reference),purpose,target)
        if row.homepage_url!="https://kmong.com" or not is_candidate(row.reference):
            return self._ordinary.facts(anchor,row,purpose,target)
        if purpose is Purpose.READ and (target is None or isinstance(target,PlatformList) or
                isinstance(target,LinkedDetail) and target.url==QA_URL and str(target.lesson_id)==QA_LESSON):
            return SupportFacts("supported","local_media_candidate_only")
        if purpose is Purpose.UPDATE and (target is None or
                isinstance(target,LinkedDetail) and target.url==QA_URL and str(target.lesson_id)==QA_LESSON):
            return SupportFacts("supported","local_media_candidate_only")
        return SupportFacts("unsupported","local_media_candidate_only")

    def bindings_for(self,anchor,row):
        resolver=getattr(self._ordinary,"bindings_for",None)
        return resolver(anchor,row) if callable(resolver) else ()

def _version(row: PlatformRow) -> int | None:
    version = (row.reference or {}).get("version")
    return version if isinstance(version, int) and not isinstance(version, bool) and version >= 1 else None


def group_platforms(rows: Iterable[PlatformRow]) -> list[PlatformGroup]:
    by_url: dict[str, list[PlatformRow]] = defaultdict(list)
    for row in rows:
        by_url[row.homepage_url].append(row)
    groups = []
    for url, members in by_url.items():
        members.sort(key=lambda r: r.id)
        versioned = [r for r in members if _version(r) is not None]
        current = max(versioned, key=lambda r: (_version(r), r.id)) if versioned else None
        groups.append(PlatformGroup(members[0].id, url, tuple(members), current))
    return sorted(groups, key=lambda g: g.anchor_id)


class ReferenceService:
    def __init__(self, uow_factory: UnitOfWorkFactory, support: SupportPolicy | None = None):
        self._factory = uow_factory
        self._support = support or NoEvidenceSupport()

    def groups(self) -> list[PlatformGroup]:
        return run_read(self._factory, lambda uow: group_platforms(uow.platforms.list_all()))

    def _group(self, anchor_id: int) -> PlatformGroup:
        for group in self.groups():
            if group.anchor_id == anchor_id:
                return group
        raise NotFound()

    def anchor_of(self, row_id: int) -> int:
        for group in self.groups():
            if any(r.id == row_id for r in group.rows):
                return group.anchor_id
        raise NotFound()

    def _facts(self, group: PlatformGroup, purpose: Purpose, target: Target | None = None) -> SupportFacts:
        if purpose is Purpose.IMPORT and board_import_excluded(group.homepage_url):
            return SupportFacts("unsupported", "board_reverse_conversion_excluded")
        if group.current is None:
            return SupportFacts("unverified", "reference_missing")
        return self._support.facts(group.anchor_id, group.current, purpose, target)

    # ---------- P1 ----------
    def list_platforms(self) -> list[dict[str, Any]]:
        from app.adapters.browser.prompie_service_catalog import _OBSERVED_LABELS
        def service_labels(g):
            if (g.homepage_url=="https://prompie.com" and g.current is not None
                    and _version(g.current)==4 and self._facts(g,Purpose.UPDATE).availability=="supported"):
                return {"prompie_service_labels":list(_OBSERVED_LABELS)}
            return {}
        qa_candidate = getattr(self._support, "qa_candidate", None)
        return [{"platform_id": g.anchor_id, "name": g.name,
                 "operations": {p: self._facts(g, Purpose(p)).availability for p in PURPOSES},
                 **service_labels(g),
                 **({"qa_enabled": True} if g.current is not None and callable(qa_candidate)
                     and qa_candidate(g.current) else {})}
                for g in self.groups()]

    # ---------- P2 + getSupport ----------
    @staticmethod
    def _snapshot_group(group: PlatformGroup) -> ReferenceSnapshot:
        if group.current is None:
            raise ReferenceMissing()
        row = group.current
        return ReferenceSnapshot(platform_id=group.anchor_id, row_id=row.id, version=_version(row),
                                 digest=canonical_digest(row.reference), reference=row.reference,
                                 homepage_url=group.homepage_url)

    def _resolved_snapshot(self, group):
        snap = self._snapshot_group(group)
        resolver = getattr(self._support,"bindings_for",None)
        return replace(snap,locator_bindings=resolver(group.anchor_id,group.current)) if callable(resolver) else snap

    def current_snapshot(self, platform_id: int) -> ReferenceSnapshot:
        """Resolve form conversion context without choosing a work purpose."""
        return self._resolved_snapshot(self._group(platform_id))

    def snapshot(self, platform_id: int, purpose: Purpose, target: Target | None = None
                 ) -> tuple[ReferenceSnapshot, SupportFacts]:
        group = self._group(platform_id)
        return self.snapshot_from_group(group, purpose, target)

    def snapshot_from_group(self, group: PlatformGroup, purpose: Purpose,
                            target: Target | None = None) -> tuple[ReferenceSnapshot, SupportFacts]:
        """Resolve an already-read request-local group without rereading all references."""
        return self._resolved_snapshot(group), self._facts(group, purpose, target)
