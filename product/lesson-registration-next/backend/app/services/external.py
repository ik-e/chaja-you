"""D8 access policy and D7 verification over the R05 observation ports."""
import logging
from threading import Timer
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from time import monotonic
from urllib.parse import urlsplit
from enum import Enum

from app.ports.external import (
    AccessObservation, AttemptEvidence, EffectState, FieldState, ObservationEvidence, ObservationScope,
    ObservationStatus, ObservedField, Tri, WriteCommand,
)
from app.ports.types import ExternalDetail, JsonObject, LinkedDetail, PlatformList, Purpose, Target
from app.schemas.contract import CONTRACT, ContractViolation
from app.services.container import Services
from app.services.errors import ServiceError
from app.services.incident import IncidentClass, notify
from app.services.operations.safety import UnsafePayload, assert_safe_payload, is_safe_business_url
from app.services.reference.service import ReferenceSnapshot

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)  # Keep the bounded login wait's final reason visible in local service logs.


def adapter_failure(exc: Exception) -> None:
    """Any adapter exception is an unknown outcome; only its type is logged (messages may hold secrets)."""
    logger.warning("External adapter call failed (%s)", type(exc).__name__)

FIELDS = ("registration_status", "exposure_status", "review", "student_requests")
_COMPLETED = {ObservationStatus.CONFIRMED, ObservationStatus.NOT_FOUND}


class AccessDecision(Enum):
    AVAILABLE = "available"
    INTERACTION_REQUIRED = "interaction_required"
    DENIED = "denied"
    UNKNOWN = "unknown"
    CANCELLED = "cancelled"
    DEFERRED = "deferred"


def access_decision(facts: AccessObservation) -> AccessDecision:
    if facts.reason_code == "browser_capacity_deferred":
        return AccessDecision.DEFERRED
    if facts.observed_at.utcoffset() is None:
        return AccessDecision.UNKNOWN
    if facts.login_required is Tri.YES:
        if facts.login_reachable is Tri.YES:
            return AccessDecision.INTERACTION_REQUIRED
        if facts.login_reachable is Tri.NO:
            return AccessDecision.DENIED
    if facts.login_required is Tri.NO:
        if facts.account_matches is Tri.NO or facts.permission is Tri.NO:
            return AccessDecision.DENIED
        if facts.account_matches is Tri.YES and facts.permission is Tri.YES:
            return AccessDecision.AVAILABLE
    return AccessDecision.UNKNOWN


def release_login_viewer(services: Services, account_id: int, work_id: int, *, diagnostic_hold: bool = True) -> None:
    viewer = services.external_viewer
    if viewer is None:
        return

    def revoke_viewer() -> None:
        try:
            viewer.revoke(account_id, work_id)
        except Exception as exc:
            adapter_failure(exc)
            notify(services, IncidentClass.VIEWER_RELEASE_UNKNOWN, work_id=work_id)

    hold_seconds = services.viewer_diagnostic_hold_seconds if diagnostic_hold else 0
    if hold_seconds > 0:
        timer = Timer(hold_seconds, revoke_viewer)
        timer.daemon = True
        timer.start()
        logger.info("remote viewer held for observation work_id=%s seconds=%s", work_id, hold_seconds)
    else:
        revoke_viewer()


def verify_effect(command: WriteCommand, attempt: AttemptEvidence | None) -> EffectState:
    """Use only claim-bound evidence. A current observation alone proves no historical effect."""
    if attempt is None or attempt.claim_record_id != command.claim_record_id:
        return EffectState.UNKNOWN
    target_url = getattr(command.target, "url", None)
    if attempt.url is not None and (
        not is_safe_business_url(attempt.url) or (target_url is not None and attempt.url != target_url)
    ):
        return EffectState.UNKNOWN
    if attempt.effect is EffectState.CONFIRMED:
        if not attempt.url or not command.expected_effects or set(attempt.effects) != set(command.expected_effects):
            return EffectState.UNKNOWN
    elif attempt.effects:
        return EffectState.UNKNOWN
    elif attempt.effect is EffectState.FAILED and target_url is not None and attempt.url != target_url:
        return EffectState.UNKNOWN
    return attempt.effect


def aggregate_read(states: Iterable[ObservationStatus]) -> ObservationStatus:
    distinct = set(states)
    if distinct <= _COMPLETED:
        return ObservationStatus.CONFIRMED
    if len(distinct) == 1:
        return next(iter(distinct))
    return ObservationStatus.PARTIAL


_ERRORS = {
    ObservationStatus.UNKNOWN: ("OBSERVATION_UNKNOWN", "외부 조회 결과를 확인할 수 없습니다."),
    ObservationStatus.PARTIAL: ("OBSERVATION_PARTIAL", "요청 범위의 일부를 확인하지 못했습니다."),
    ObservationStatus.BLOCKED: ("OBSERVATION_BLOCKED", "현재 조건에서는 외부 대상을 조회할 수 없습니다."),
    ObservationStatus.AUTH_REQUIRED: ("EXTERNAL_AUTH_REQUIRED", "외부 플랫폼 로그인이 필요합니다."),
}


def empty_observation(state: FieldState = FieldState.UNKNOWN) -> JsonObject:
    return {key: {"state": state.value} for key in FIELDS}


def element_is_safe(schema: str, value: JsonObject) -> bool:
    try:
        CONTRACT.validate_component(schema, value)
        assert_safe_payload(value)
    except (ContractViolation, UnsafePayload):
        return False
    return True


@dataclass(frozen=True)
class ReadObservation:
    status: ObservationStatus
    items: tuple[JsonObject, ...] = ()
    reason_code: str | None = None
    kmong_update_observation: JsonObject | None = None
    kmong_update_diagnostic: JsonObject | None = None
    prompie_services: tuple[JsonObject, ...] | None = None
    observed_at: datetime | None = None

    @property
    def error(self) -> JsonObject | None:
        if self.status in _COMPLETED:
            return None
        code, message = _ERRORS[self.status]
        if self.reason_code == "login_cancelled":
            code, message = "EXTERNAL_AUTH_REQUIRED", "사용자가 로그인을 취소했습니다. 다시 조회하려면 로그인해 주세요."
        elif self.reason_code == "browser_capacity_deferred":
            message = "브라우저 처리 대기 시간이 초과되어 아직 외부 작업을 시작하지 않았습니다. 잠시 후 다시 시도해 주세요."
        elif self.reason_code == "profile_busy":
            message = "다른 외부 플랫폼 조회 또는 로그인·대행 작업에서 브라우저를 사용하고 있습니다. 진행 중인 업무를 마친 뒤 다시 조회해 주세요."
        elif self.reason_code == "read_support_unverified":
            message = "이 플랫폼의 등록물 조회 경로가 아직 검증되지 않았습니다. 로그인 요청은 시작하지 않았습니다."
        elif self.reason_code == "read_support_unsupported":
            message = "이 플랫폼은 현재 등록물 조회를 지원하지 않습니다. 로그인 요청은 시작하지 않았습니다."
        elif self.reason_code == "platform_unreachable":
            message = "외부 플랫폼에 접근하지 못했습니다. 로그인 상태를 확인할 수 없어 재로그인을 요청하지 않았습니다."
        elif self.reason_code == "login_state_unclear":
            message = "외부 플랫폼에서 로그인 여부를 확인할 수 없습니다. 상태 확인 후 다시 조회해 주세요."
        elif self.reason_code == "viewer_session_unavailable":
            message = "조회에 필요한 브라우저 세션을 열지 못했습니다. 다시 조회해 주세요."
        elif self.reason_code == "http_429":
            message = "외부 플랫폼이 요청을 제한했습니다. 추가 요청 없이 상태를 확인해 주세요."
        elif self.reason_code == "http_403":
            message = "외부 플랫폼이 접근을 거부했습니다. 로그인 오류로 처리하지 않았습니다."
        elif self.reason_code in {"absence_unconfirmed","detail_redirect_unconfirmed","ownership_unconfirmed"}:
            message = "등록물의 삭제 여부를 확인하지 못했습니다. 레슨과 기존 연결을 유지합니다."
        result = {"code": code, "message": message}
        if self.reason_code is not None:
            # Keep the existing public ReadError enum; internal classifications
            # above are more precise but do not add an API contract variant.
            result["reason_code"] = "structure_changed" if self.reason_code in {"absence_unconfirmed","detail_redirect_unconfirmed","ownership_unconfirmed"} else ("profile_busy" if self.reason_code == "browser_capacity_deferred" else self.reason_code)
        return result


def _field_body(evidence: ObservationEvidence) -> JsonObject:
    body = empty_observation()
    seen = set()
    for field in evidence.fields:
        if field.field_id not in body:
            continue
        if field.field_id in seen:
            body[field.field_id] = {"state": FieldState.UNKNOWN.value}
            continue
        seen.add(field.field_id)
        if evidence.observed_at is None or evidence.observed_at.utcoffset() is None:
            continue
        value = {"state": field.state.value, "observed_at": evidence.observed_at.isoformat()}
        if field.state is FieldState.PRESENT:
            value["value"] = field.value
        candidate = {**empty_observation(), field.field_id: value}
        if element_is_safe("ObservationBody", candidate):
            body[field.field_id] = value
    return body


def _soomgo_target_kind(url):
    import re
    from app.adapters.browser.soomgo_quote import quote_bookmark_id
    from app.adapters.browser.soomgo_services import PUBLIC_PROFILE_PATTERN
    if quote_bookmark_id(url) is not None:return "soomgo_quote"
    if isinstance(url,str) and re.fullmatch(PUBLIC_PROFILE_PATTERN,url):return "soomgo_public_profile"
    return None


def _list_item(raw: JsonObject, links: Mapping[str, str | None]) -> JsonObject | None:
    url = raw.get("url")
    if not is_safe_business_url(url):
        return None
    raw_body = raw.get("observation")
    if not isinstance(raw_body, dict):
        return None
    body = empty_observation()
    for key in FIELDS:
        field = raw_body.get(key)
        if not isinstance(field, dict):
            continue
        # Ignore provider-only metadata, including any asserted change or link.
        value = {name: field[name] for name in ("state", "value", "observed_at") if name in field}
        if element_is_safe("ObservationBody", {**empty_observation(), key: value}):
            body[key] = value
    item = {"url": url, "title": raw.get("title"), "lesson_id": links.get(url), "observation": body}
    kind=_soomgo_target_kind(url)
    if kind is not None: item["target_kind"]=kind
    if url in links and links[url] is None:
        item.pop("lesson_id")
        item["error"] = ReadObservation(ObservationStatus.UNKNOWN).error
    if raw.get("error") or raw_body.get("error"):
        item["error"] = ReadObservation(ObservationStatus.PARTIAL).error
    return item if element_is_safe("ReadItem", item) else None


def verify_read(target: Target, scope: ObservationScope, evidence: ObservationEvidence,
                links: Mapping[str, str | None]) -> ReadObservation:
    """Project only exact, typed, credential-free current observations."""
    if target != evidence.target or scope is not evidence.scope:
        return ReadObservation(ObservationStatus.UNKNOWN)
    if evidence.status in (ObservationStatus.BLOCKED, ObservationStatus.AUTH_REQUIRED, ObservationStatus.UNKNOWN):
        return ReadObservation(evidence.status, reason_code=evidence.reason_code)
    if evidence.observed_at is None or evidence.observed_at.utcoffset() is None:
        return ReadObservation(ObservationStatus.UNKNOWN, reason_code=evidence.reason_code)

    if isinstance(target, PlatformList):
        if evidence.status is ObservationStatus.NOT_FOUND:
            return ReadObservation(ObservationStatus.UNKNOWN)
        items = []
        seen = set()
        for raw in evidence.items:
            item = _list_item(raw, links) if isinstance(raw, dict) else None
            if item is not None and item["url"] not in seen:
                items.append(item)
                seen.add(item["url"])
    elif isinstance(target, (LinkedDetail, ExternalDetail)) and is_safe_business_url(target.url):
        if evidence.status is ObservationStatus.NOT_FOUND and (evidence.items or evidence.fields):
            return ReadObservation(ObservationStatus.UNKNOWN)
        if evidence.items and (len(evidence.items) != 1 or not isinstance(evidence.items[0], dict)
                               or evidence.items[0].get("url") != target.url):
            return ReadObservation(ObservationStatus.UNKNOWN)
        body = (empty_observation(FieldState.NOT_APPLICABLE) if evidence.status is ObservationStatus.NOT_FOUND
                else _field_body(evidence))
        if evidence.status is ObservationStatus.NOT_FOUND:
            for value in body.values():
                value["observed_at"] = evidence.observed_at.isoformat()
        item = {"url": target.url, "title": evidence.items[0].get("title") if evidence.items else None,
                "lesson_id": str(target.lesson_id) if isinstance(target, LinkedDetail) else links.get(target.url),
                "observation": body}
        kind=_soomgo_target_kind(target.url)
        if kind is not None: item["target_kind"]=kind
        platform_fields = _platform_detail_fields(evidence)
        if platform_fields:
            item["platform_fields"] = platform_fields
        if not element_is_safe("ReadItem", item):
            return ReadObservation(ObservationStatus.UNKNOWN)
        items = [item]
    else:
        return ReadObservation(ObservationStatus.UNKNOWN)

    incomplete = (isinstance(target, PlatformList) and len(items) != len(evidence.items)) or any(
        "error" in item or any(field["state"] == "unknown" for field in item["observation"].values())
        for item in items
    )
    status = evidence.status
    if incomplete and status is ObservationStatus.CONFIRMED:
        status = ObservationStatus.PARTIAL
    witness = diagnostic = None
    if status is ObservationStatus.CONFIRMED and isinstance(target, LinkedDetail):
        from app.services.kmong_reconcile import verified_witness_diagnostic
        witness, diagnostic = verified_witness_diagnostic(target, evidence)
        if witness is not None:
            try:
                assert_safe_payload(witness)
            except UnsafePayload:
                witness = None
                diagnostic = {"reason_code": "unsafe_witness_payload"}
    groups = None
    if isinstance(target, PlatformList) and status is ObservationStatus.CONFIRMED:
        candidates = [f for f in evidence.fields if f.field_id == "prompie_service_groups"]
        if candidates:
            from app.adapters.browser.prompie_service_catalog import verify_service_groups
            try:
                if len(candidates) != 1 or candidates[0].state is not FieldState.PRESENT:
                    raise ValueError("unverified service groups")
                groups = verify_service_groups(candidates[0].value, {i["url"] for i in items})
                if not all(element_is_safe("PrompieServiceGroup", g) for g in groups):
                    raise ValueError("invalid service group schema")
            except (ValueError, TypeError):
                return ReadObservation(ObservationStatus.PARTIAL, tuple(items))
    return ReadObservation(status, tuple(items), reason_code=evidence.reason_code, kmong_update_observation=witness,
                           kmong_update_diagnostic=diagnostic, prompie_services=groups, observed_at=evidence.observed_at)


def _platform_detail_fields(evidence: ObservationEvidence) -> list[JsonObject]:
    """Project only exact observed form fields; board values are comparison evidence only."""
    from app.services.lesson.playa_observation import is_playa_detail_target, observed_board_values

    allowed = {"kmong_form", "prompie_form", "soomgo_form", "soomgo_quote_form", "playa_form"}
    playa_forms = [f for f in evidence.fields if f.field_id == "playa_form"]
    rows: list[JsonObject] = []
    for observed in evidence.fields:
        if observed.field_id not in allowed or observed.state is not FieldState.PRESENT or not isinstance(observed.value, dict):
            continue
        fields = observed.value
        if observed.field_id == "soomgo_quote_form":
            from app.adapters.browser.soomgo_quote import quote_bookmark_id, project_quote_form
            if (quote_bookmark_id(getattr(evidence.target,"url",None)) is None or not observed.evidence_ref
                    or project_quote_form(fields) is None
                    or len([f for f in evidence.fields if f.field_id=="soomgo_quote_form"])!=1):
                continue
        if observed.field_id == "playa_form":
            # Do not publish guessed or partially represented board fields. The
            # source is comparison evidence, not a structured lesson import.
            fields = observed_board_values(fields) if (len(playa_forms) == 1 and observed.evidence_ref and is_playa_detail_target(evidence.target)) else None
            if fields is None:
                continue
        for field_id, value in fields.items():
            allowed_prefixes = ("HIPHOPPLAYA-",) if observed.field_id == "playa_form" else ("KMONG-", "PROMPIE-", "SOOMGO-")
            if not isinstance(field_id, str) or not field_id.startswith(allowed_prefixes):
                continue
            # Kmong detail has per-field state wrappers. Expose only actually
            # observed values, not an outer PRESENT label around an unknown field.
            if observed.field_id == "kmong_form":
                if not isinstance(value, dict) or value.get("state") != "present" or "value" not in value:
                    continue
                value = value["value"]
            row: JsonObject = {"field_id": field_id, "state": FieldState.PRESENT.value,
                               "value": value, "observed_at": evidence.observed_at.isoformat()}
            if observed.evidence_ref is not None:
                row["evidence_ref"] = observed.evidence_ref
            try:
                assert_safe_payload(row)
            except UnsafePayload:
                continue
            if element_is_safe("PlatformDetailField", row):
                rows.append(row)
    return rows


def await_login(services: Services, account_id: int, work_id: int, target: Target,
                purpose: Purpose, target_url: str | None, deadline: datetime,
                *, retain_for_observation: bool = False, retain_for_write: bool = False,
                goal_index: int | None = None) -> AccessDecision:
    viewer = services.external_viewer
    if viewer is None or not is_safe_business_url(target_url):
        return AccessDecision.INTERACTION_REQUIRED
    lease = services.live_work.current(account_id, work_id, services.clock())
    if lease is None or lease.cancelled.is_set():
        return AccessDecision.INTERACTION_REQUIRED

    hold_viewer = False
    keep_viewer_for_observation = False
    released_for_write = False
    write_purpose = purpose in (Purpose.CREATE, Purpose.UPDATE, Purpose.DELETE)
    try:
        grant = viewer.open(account_id, work_id, target.platform_id, target_url, deadline)
        viewer_url = urlsplit(grant.viewer_url)
        secure_viewer = viewer_url.scheme == "https"
        local_http_viewer = (
            services.allow_local_http_viewer
            and viewer_url.scheme == "http"
            and viewer_url.hostname in {"localhost", "127.0.0.1", "::1"}
        )
        if (not (secure_viewer or local_http_viewer) or not viewer_url.hostname or viewer_url.username is not None
                or any(char.isspace() for char in grant.viewer_url)
                or grant.platform_id != target.platform_id or grant.target_url != target_url
                or grant.expires_at.utcoffset() is None or not services.clock() < grant.expires_at <= deadline
                or not services.live_work.publish(work_id, grant, goal_index)):
            return AccessDecision.INTERACTION_REQUIRED
        # The common writer uses this exact authenticated viewer when requested;
        # legacy callers that do not retain it must release the profile lock first.
        hold_viewer = services.viewer_diagnostic_hold_seconds > 0 and not write_purpose
        expires = monotonic() + (grant.expires_at - services.clock()).total_seconds()
        while (not lease.cancelled.is_set()
               and (goal_index is None or not services.live_work.goal_cancelled(account_id, work_id, goal_index, services.clock()))
               and monotonic() < expires and services.clock() < grant.expires_at):
            observed = services.external_access.observe_access(account_id, target, purpose, work_id)
            decision = access_decision(observed)
            if decision is not AccessDecision.INTERACTION_REQUIRED:
                if lease.cancelled.is_set() or (goal_index is not None and services.live_work.goal_cancelled(account_id, work_id, goal_index, services.clock())) or monotonic() >= expires or services.clock() >= grant.expires_at:
                    return AccessDecision.INTERACTION_REQUIRED
                if goal_index is not None and not services.live_work.complete_goal_login(work_id, goal_index):
                    return AccessDecision.CANCELLED
                keep_viewer_for_observation = (
                    decision is AccessDecision.AVAILABLE and ((retain_for_observation and not write_purpose) or (retain_for_write and write_purpose))
                )
                if write_purpose and decision is AccessDecision.AVAILABLE and not keep_viewer_for_observation:
                    # Revoke synchronously. If release cannot be confirmed,
                    # the exception path returns INTERACTION_REQUIRED, not AVAILABLE.
                    viewer.revoke(account_id, work_id)
                    released_for_write = True
                return decision
            if goal_index is not None:
                if lease.cancelled.wait(max(0, min(0.1, expires - monotonic()))):
                    break
            else:
                lease.cancelled.wait(max(0, min(1.0, expires - monotonic())))
    except ServiceError:
        raise
    except Exception as exc:
        adapter_failure(exc)
        return AccessDecision.INTERACTION_REQUIRED
    finally:
        services.live_work.publish(work_id, None, goal_index)
        if not keep_viewer_for_observation and not released_for_write:
            release_login_viewer(services, account_id, work_id, diagnostic_hold=hold_viewer and not lease.cancelled.is_set())
    logger.info("external platform login wait ended work_id=%s reason=%s", work_id,
                "cancelled" if (lease.cancelled.is_set() or (goal_index is not None and services.live_work.goal_cancelled(account_id, work_id, goal_index, services.clock()))) else "deadline")
    if goal_index is not None and services.live_work.goal_cancelled(account_id, work_id, goal_index, services.clock()):
        return AccessDecision.CANCELLED
    return AccessDecision.INTERACTION_REQUIRED


def observe_read(services: Services, account_id: int, work_id: int, target: PlatformList | LinkedDetail,
                 snapshot: ReferenceSnapshot, links: Mapping[str, str | None], deadline: datetime,
                 *, existing_profile_only: bool = False, allow_login: bool = True
                 ) -> ReadObservation:
    """D8 → D1 → D7. D1 receives only a verified access decision for this pinned scope."""
    probe, commands = services.external_access, services.external_commands
    if probe is None or commands is None or snapshot.platform_id != target.platform_id:
        return ReadObservation(ObservationStatus.BLOCKED)
    if services.clock() >= deadline:
        return ReadObservation(ObservationStatus.UNKNOWN)
    access_reader = (getattr(probe, "observe_access_existing", None) if existing_profile_only
                     else probe.observe_access)
    observation_reader = (getattr(commands, "observe_existing", None) if existing_profile_only
                          else commands.observe)
    if not callable(access_reader) or not callable(observation_reader):
        return ReadObservation(ObservationStatus.BLOCKED)
    used_interactive_viewer = False
    lease = services.live_work.current(account_id, work_id, services.clock())
    if lease is not None and lease.cancelled.is_set():
        return ReadObservation(ObservationStatus.AUTH_REQUIRED, reason_code="login_cancelled")
    try:
        facts = access_reader(account_id, target, Purpose.READ, work_id)
        # One account browser may still be releasing the previous work. Retry
        # only access admission, before any external read. Do not relaunch W02.
        if facts.reason_code == "profile_busy" and not existing_profile_only:
            lease = services.live_work.current(account_id, work_id, services.clock())
            for _ in range(2):
                if lease is None or lease.cancelled.wait(0.5) or services.clock() >= deadline:
                    break
                facts = access_reader(account_id, target, Purpose.READ, work_id)
                if facts.reason_code != "profile_busy":
                    break
        if facts.reason_code in {"profile_busy", "browser_capacity_deferred"}:
            return ReadObservation(ObservationStatus.BLOCKED, reason_code=facts.reason_code)
        decision = access_decision(facts)
        if decision is AccessDecision.INTERACTION_REQUIRED:
            if existing_profile_only:
                return ReadObservation(ObservationStatus.AUTH_REQUIRED)
            if not allow_login:
                return ReadObservation(ObservationStatus.AUTH_REQUIRED, reason_code=facts.reason_code)
            target_url = target.url if isinstance(target, LinkedDetail) else snapshot.homepage_url
            decision = await_login(
                services, account_id, work_id, target, Purpose.READ, target_url, deadline,
                retain_for_observation=True,
            )
            used_interactive_viewer = decision is AccessDecision.AVAILABLE
        if lease is not None and lease.cancelled.is_set():
            return ReadObservation(ObservationStatus.AUTH_REQUIRED, reason_code="login_cancelled")
        if decision is not AccessDecision.AVAILABLE:
            return ReadObservation({
                AccessDecision.INTERACTION_REQUIRED: ObservationStatus.AUTH_REQUIRED,
                AccessDecision.DENIED: ObservationStatus.BLOCKED,
                AccessDecision.DEFERRED: ObservationStatus.BLOCKED,
                AccessDecision.UNKNOWN: ObservationStatus.UNKNOWN,
            }[decision], reason_code=facts.reason_code)
        scope = ObservationScope.LIST if isinstance(target, PlatformList) else ObservationScope.DETAIL
        if services.clock() < deadline:
            viewer_reader = getattr(commands, "observe_in_viewer", None)
            if used_interactive_viewer and callable(viewer_reader):
                evidence = viewer_reader(account_id, target, scope, snapshot.reference, work_id)
            else:
                evidence = observation_reader(account_id, target, scope, snapshot.reference, work_id)
            if services.clock() < deadline:
                return verify_read(target, scope, evidence, links)
    except ServiceError:
        raise
    except Exception as exc:
        adapter_failure(exc)
    finally:
        if used_interactive_viewer:
            release_login_viewer(services, account_id, work_id, diagnostic_hold=True)
    return ReadObservation(ObservationStatus.UNKNOWN)


def observe_import_detail(services: Services, account_id: int, work_id: int, target: ExternalDetail,
                          snapshot: ReferenceSnapshot, deadline: datetime) -> tuple[ObservedField, ...]:
    """Give the importer only exact, presently supported content fields with source evidence."""
    if services.clock() >= deadline:
        return ()
    used_interactive_viewer = False
    try:
        access = access_decision(services.external_access.observe_access(account_id, target, Purpose.IMPORT, work_id))
        if access is AccessDecision.INTERACTION_REQUIRED:
            access = await_login(
                services, account_id, work_id, target, Purpose.IMPORT, target.url, deadline,
                retain_for_observation=True,
            )
            used_interactive_viewer = access is AccessDecision.AVAILABLE
        if access is not AccessDecision.AVAILABLE or services.clock() >= deadline:
            return ()
        viewer_reader = getattr(services.external_commands, "observe_in_viewer", None)
        if used_interactive_viewer and callable(viewer_reader):
            observed = viewer_reader(account_id, target, ObservationScope.DETAIL,
                                     snapshot.reference, work_id)
        else:
            observed = services.external_commands.observe(
                account_id, target, ObservationScope.DETAIL, snapshot.reference, work_id
            )
    except ServiceError:
        raise
    except Exception as exc:
        adapter_failure(exc)
        return ()
    finally:
        if used_interactive_viewer:
            release_login_viewer(services, account_id, work_id, diagnostic_hold=True)
    if (services.clock() >= deadline or observed.target != target or observed.scope is not ObservationScope.DETAIL
            or observed.status is not ObservationStatus.CONFIRMED
            or observed.observed_at is None or observed.observed_at.utcoffset() is None):
        return ()
    if snapshot.homepage_url in ("https://prompie.com","https://soomgo.com"):
        from app.adapters.browser.soomgo_quote import quote_bookmark_id
        field_id = ("prompie_form" if snapshot.homepage_url=="https://prompie.com" else
                    "soomgo_quote_form" if quote_bookmark_id(target.url) is not None else "soomgo_form")
        forms = [f for f in observed.fields if f.field_id == field_id]
        if len(forms)!=1 or forms[0].state is not FieldState.PRESENT or not forms[0].evidence_ref or not isinstance(forms[0].value,dict):
            return ()
        try: assert_safe_payload(forms[0].value)
        except UnsafePayload: return ()
        return tuple(forms)
    if snapshot.homepage_url == "https://hiphople.com":
        forms = [f for f in observed.fields if f.field_id == "le_form"]
        if (len(forms) != 1 or forms[0].state is not FieldState.PRESENT
                or not forms[0].evidence_ref or not isinstance(forms[0].value, dict)):
            return ()
        try:
            assert_safe_payload(forms[0].value)
        except UnsafePayload:
            return ()
        return tuple(forms)
    board_forms=[field for field in observed.fields if field.field_id=="playa_form"]
    if snapshot.homepage_url=="https://hiphopplaya.com":
        if (len(board_forms)!=1 or board_forms[0].state is not FieldState.PRESENT
                or not board_forms[0].evidence_ref or not isinstance(board_forms[0].value,dict)):
            return ()
        try:assert_safe_payload(board_forms[0].value)
        except UnsafePayload:return ()
        return tuple(board_forms)
    forms = [field for field in observed.fields if field.field_id == "kmong_form"]
    if forms:
        if (len(forms) != 1 or snapshot.homepage_url != "https://kmong.com" or forms[0].state is not FieldState.PRESENT
                or not isinstance(forms[0].evidence_ref,str) or not forms[0].evidence_ref or not isinstance(forms[0].value,dict)):
            return ()
        # The owner-list detail observation already contains independently
        # evidenced registration status. Only that separate observation may
        # authorize treating a blank form as an unpublished draft.
        form = dict(forms[0].value)
        form.pop("KMONG-OWNER-REGISTRATION-STATUS", None)
        statuses = [f for f in observed.fields if f.field_id == "registration_status"]
        if (len(statuses) == 1 and statuses[0].state is FieldState.PRESENT
                and statuses[0].value == "승인 전" and isinstance(statuses[0].evidence_ref,str)
                and statuses[0].evidence_ref.strip()):
            form["KMONG-OWNER-REGISTRATION-STATUS"] = {"state":"present","value":"승인 전"}
        try:
            assert_safe_payload({"fields": form})
        except UnsafePayload:
            return ()
        return (ObservedField("kmong_form", FieldState.PRESENT, form, forms[0].evidence_ref),)
    titles = [field for field in observed.fields if field.field_id == "title"]
    descriptions = [field for field in observed.fields if field.field_id == "description"]
    if len(titles) != 1 or len(descriptions) > 1:
        return ()
    fields = [titles[0]]
    if descriptions:
        description = descriptions[0]
        if description.state is FieldState.PRESENT:
            fields.append(description)
        elif description.state not in (FieldState.ABSENT, FieldState.UNSUPPORTED):
            return ()
    for field in fields:
        content = {"lesson": {field.field_id: field.value}}
        if (field.state is not FieldState.PRESENT or not isinstance(field.evidence_ref, str)
                or not field.evidence_ref.strip() or not isinstance(field.value, str) or not field.value.strip()
                or not element_is_safe("Content", content)):
            return ()
    return tuple(fields)
