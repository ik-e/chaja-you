"""Observed music service membership contract, separate from curricula.

The service code is never derived from a translated label. The user chooses a
supported subject; the actual authenticated service menu supplies its code.
This module has no platform write effects.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class OfferedService:
    label: str
    code: str


# Exact supported lesson subjects; no broad matching on marketing descriptions.
_SUBJECT_LABELS = {
    "랩": "랩 레슨",
    "보컬": "보컬 레슨",
    "피아노": "피아노·키보드 레슨",
    "건반": "피아노·키보드 레슨",
    "기타": "기타 레슨",
    "통기타": "기타 레슨",
    "일렉기타": "일렉 기타 레슨",
    "베이스": "베이스 기타 레슨",
    "드럼": "드럼 레슨",
    "바이올린": "바이올린 레슨",
    "디제잉": "디제잉 레슨",
    "작곡": "작곡·편곡 레슨",
    "편곡": "작곡·편곡 레슨",
    "작편곡": "작곡·편곡 레슨",
    "미디": "미디·컴퓨터작곡 레슨",
    "화성학": "시창청음·화성 레슨",
}
# All exact selectable music labels observed in the authenticated native form.
_OBSERVED_LABELS = ('디제잉 레슨', '성악 레슨', '클라리넷 레슨', '색소폰 레슨', '비올라 레슨', '바순 레슨', '하프 레슨', '드럼 레슨', '바이올린 레슨', '콘트라베이스·더블베이스 레슨', '우쿨렐레 레슨', '기타 레슨', '피아노·키보드 레슨', '트롬본 레슨', '오보에 레슨', '플룻 레슨', '호른 레슨', '트럼펫 레슨', '일렉 기타 레슨', '첼로 레슨', '판소리 레슨', '거문고 레슨', '가야금 레슨', '해금 레슨', '대금 레슨', '장구 레슨', '태평소 레슨', '단소 레슨', '피리 레슨', '작곡·편곡 레슨', '미디·컴퓨터작곡 레슨', '보컬 레슨', '랩 레슨', '리코더 레슨', '시창청음·화성 레슨', '베이스 기타 레슨')
for _native in _OBSERVED_LABELS:
    _SUBJECT_LABELS.setdefault(_native, _native)
    _SUBJECT_LABELS.setdefault(_native.removesuffix(' 레슨'), _native)



def music_service_label(subject: str | None) -> str | None:
    """Unmapped/ambiguous general subjects require an explicit selection."""
    return _SUBJECT_LABELS.get(subject.strip()) if isinstance(subject, str) else None


def resolve_offered_service(label, offers):
    """Resolve from authenticated visible (label, code), never invent a code."""
    import re

    if not isinstance(label, str) or not label:
        raise ValueError("missing explicit service selection")
    seen_labels, seen_codes = set(), set()
    matches = []
    for offer in offers:
        if (not isinstance(offer, OfferedService) or not offer.label
                or not isinstance(offer.code, str)
                or not re.fullmatch(r"[A-Za-z0-9가-힣_-]{1,80}", offer.code)
                or offer.label in seen_labels or offer.code in seen_codes):
            raise ValueError("invalid or ambiguous authenticated service menu")
        seen_labels.add(offer.label)
        seen_codes.add(offer.code)
        if offer.label == label:
            matches.append(offer)
    if len(matches) != 1:
        raise ValueError("selected service is not offered")
    return matches[0]


def membership_delta(before, label, *, add):
    """Propose exactly one membership change, never an entire replacement.

    The returned set is a preview only; actual execution requires its own
    approval, a fresh set comparison and independent read-back.
    """
    if not isinstance(label, str) or not label.strip():
        raise ValueError("missing service label")
    if not isinstance(add, bool) or not isinstance(before, (set, frozenset)):
        raise ValueError("invalid service membership")
    if any(not isinstance(x, str) or not x.strip() for x in before):
        raise ValueError("invalid service membership")
    if add and label in before:
        raise ValueError("service already offered")
    if not add and label not in before:
        raise ValueError("service not offered")
    return frozenset(before | {label} if add else before - {label})


def verify_service_groups(groups, child_urls):
    """Reject inconsistent/foreign hierarchy; child targets remain distinct."""
    import re
    from urllib.parse import quote
    from app.adapters.browser.prompie_lesson import ID_RE, LIST
    if not isinstance(groups, list) or not 1 <= len(groups) <= 20:
        raise ValueError("invalid service groups")
    seen_codes, seen_labels, seen_children = set(), set(), set()
    for g in groups:
        if not isinstance(g, dict) or set(g)-{"description"} != {"code", "label", "url", "curriculum_urls"}:
            raise ValueError("invalid service group")
        code, label, url, children = (g[k] for k in ("code", "label", "url", "curriculum_urls"))
        if (not isinstance(code,str) or not re.fullmatch(r"[A-Za-z0-9가-힣_-]{1,80}",code)
                or not isinstance(label,str) or not label.strip() or len(label)>120
                or url != LIST.format(service_code=quote(code,safe=""))
                or code in seen_codes or label in seen_labels or not isinstance(children,list)
                or any(not isinstance(u,str) or not ID_RE.fullmatch(u) for u in children)
                or len(children)!=len(set(children)) or seen_children.intersection(children)):
            raise ValueError("ambiguous service group or curriculum")
        if "description" in g and (not isinstance(g["description"],str) or len(g["description"])>10000):
            raise ValueError("invalid service description")
        seen_codes.add(code); seen_labels.add(label); seen_children.update(children)
    if seen_children != child_urls:
        raise ValueError("service groups do not cover exactly the observed curricula")
    return tuple(groups)


def validated_service_identity(value):
    import re
    if (not isinstance(value,dict) or set(value)!={"code","label"}
            or not isinstance(value["code"],str) or not re.fullmatch(r"[A-Za-z0-9가-힣_-]{1,80}",value["code"])
            or not isinstance(value["label"],str) or not 1<=len(value["label"])<=120
            or value["label"].strip()!=value["label"]):
        raise ValueError("invalid service identity")
    return dict(value)


def reverse_service_subject(label):
    """Return a canonical supported input subject, preserve exact raw service separately."""
    return next((subject for subject, native in _SUBJECT_LABELS.items() if native==label), None)


def select_curriculum_service(content, groups):
    """A curriculum is created only in the service chosen by the lesson subject."""
    lesson = content.get("lesson", {})
    label = music_service_label(lesson.get("subject"))
    if label is None:
        raise ValueError("PROMPIE_SERVICE_MAPPING_REQUIRED")
    offers = [OfferedService(g["label"], g["code"]) for g in groups]
    try:
        selected = resolve_offered_service(label, offers)
    except ValueError:
        raise ValueError("PROMPIE_SERVICE_REGISTRATION_REQUIRED") from None
    return {"code": selected.code, "label": selected.label}
