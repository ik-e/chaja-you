"""D8 access policy and D7 verification over the R05 observation ports."""
import logging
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


def access_decision(facts: AccessObservation) -> AccessDecision:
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

    @property
    def error(self) -> JsonObject | None:
        if self.status in _COMPLETED:
            return None
        code, message = _ERRORS[self.status]
        return {"code": code, "message": message}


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
        return ReadObservation(evidence.status)
    if evidence.observed_at is None or evidence.observed_at.utcoffset() is None:
        return ReadObservation(ObservationStatus.UNKNOWN)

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
    return ReadObservation(status, tuple(items))


def await_login(services: Services, account_id: int, work_id: int, target: Target,
                purpose: Purpose, target_url: str | None, deadline: datetime) -> AccessDecision:
    viewer = services.external_viewer
    if viewer is None or not is_safe_business_url(target_url):
        return AccessDecision.INTERACTION_REQUIRED
    lease = services.live_work.current(account_id, work_id, services.clock())
    if lease is None or lease.cancelled.is_set():
        return AccessDecision.INTERACTION_REQUIRED

    try:
        grant = viewer.open(account_id, work_id, target.platform_id, target_url, deadline)
        viewer_url = urlsplit(grant.viewer_url)
        if (viewer_url.scheme != "https" or not viewer_url.hostname or viewer_url.username is not None
                or any(char.isspace() for char in grant.viewer_url)
                or grant.platform_id != target.platform_id or grant.target_url != target_url
                or grant.expires_at.utcoffset() is None or not services.clock() < grant.expires_at <= deadline
                or not services.live_work.publish(work_id, grant)):
            return AccessDecision.INTERACTION_REQUIRED
        expires = monotonic() + (grant.expires_at - services.clock()).total_seconds()
        while not lease.cancelled.is_set() and monotonic() < expires and services.clock() < grant.expires_at:
            observed = services.external_access.observe_access(account_id, target, purpose, work_id)
            decision = access_decision(observed)
            if decision is not AccessDecision.INTERACTION_REQUIRED:
                if lease.cancelled.is_set() or monotonic() >= expires or services.clock() >= grant.expires_at:
                    return AccessDecision.INTERACTION_REQUIRED
                return decision
            lease.cancelled.wait(max(0, min(1.0, expires - monotonic())))
    except ServiceError:
        raise
    except Exception as exc:
        adapter_failure(exc)
        return AccessDecision.INTERACTION_REQUIRED
    finally:
        services.live_work.publish(work_id, None)
        try:
            viewer.revoke(account_id, work_id)
        except Exception as exc:
            adapter_failure(exc)
            notify(services, IncidentClass.VIEWER_RELEASE_UNKNOWN, work_id=work_id)
    return AccessDecision.INTERACTION_REQUIRED


def observe_read(services: Services, account_id: int, work_id: int, target: PlatformList | LinkedDetail,
                 snapshot: ReferenceSnapshot, links: Mapping[str, str | None], deadline: datetime,
                 *, existing_profile_only: bool = False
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
    try:
        decision = access_decision(access_reader(account_id, target, Purpose.READ, work_id))
        if decision is AccessDecision.INTERACTION_REQUIRED:
            if existing_profile_only:
                return ReadObservation(ObservationStatus.AUTH_REQUIRED)
            target_url = target.url if isinstance(target, LinkedDetail) else snapshot.homepage_url
            decision = await_login(services, account_id, work_id, target, Purpose.READ, target_url, deadline)
        if decision is not AccessDecision.AVAILABLE:
            return ReadObservation({
                AccessDecision.INTERACTION_REQUIRED: ObservationStatus.AUTH_REQUIRED,
                AccessDecision.DENIED: ObservationStatus.BLOCKED,
                AccessDecision.UNKNOWN: ObservationStatus.UNKNOWN,
            }[decision])
        scope = ObservationScope.LIST if isinstance(target, PlatformList) else ObservationScope.DETAIL
        if services.clock() < deadline:
            evidence = observation_reader(account_id, target, scope, snapshot.reference, work_id)
            if services.clock() < deadline:
                return verify_read(target, scope, evidence, links)
    except ServiceError:
        raise
    except Exception as exc:
        adapter_failure(exc)
    return ReadObservation(ObservationStatus.UNKNOWN)


def observe_import_detail(services: Services, account_id: int, work_id: int, target: ExternalDetail,
                          snapshot: ReferenceSnapshot, deadline: datetime) -> tuple[ObservedField, ...]:
    """Give the importer only exact, presently supported content fields with source evidence."""
    if services.clock() >= deadline:
        return ()
    try:
        access = access_decision(services.external_access.observe_access(account_id, target, Purpose.IMPORT, work_id))
        if access is AccessDecision.INTERACTION_REQUIRED:
            access = await_login(services, account_id, work_id, target, Purpose.IMPORT, target.url, deadline)
        if access is not AccessDecision.AVAILABLE or services.clock() >= deadline:
            return ()
        observed = services.external_commands.observe(account_id, target, ObservationScope.DETAIL, snapshot.reference,
                                                      work_id)
    except ServiceError:
        raise
    except Exception as exc:
        adapter_failure(exc)
        return ()
    if (services.clock() >= deadline or observed.target != target or observed.scope is not ObservationScope.DETAIL
            or observed.status is not ObservationStatus.CONFIRMED
            or observed.observed_at is None or observed.observed_at.utcoffset() is None):
        return ()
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
