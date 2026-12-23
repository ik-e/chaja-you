"""First deterministic W01 copy mappings from the reviewed Reference candidates.

These mappings are candidate inputs, not platform support claims. ConversionEngine validates their exact page,
locator, input type and constraints against the pinned Reference and holds the form while any INPUT action on
that form has no mapping.
"""
from app.services.preparation.engine import RuleSet, load_rule_set

_CANDIDATES = (
    {
        "platform_key": "https://kmong.com",
        "field_id": "KMONG-P07-F01",
        "field_name": "제목",
        "lesson_path": "/lesson/title",
        "page_url": "https://kmong.com/my-gigs/new",
        "locator": "placeholder=제목을 입력해 주세요",
    },
    {
        "platform_key": "https://www.mule.co.kr",
        "field_id": "MULE-P04-F10",
        "field_name": "제목",
        "lesson_path": "/lesson/title",
        "page_url": "https://www.mule.co.kr/bbs/info/lesson?v=w",
        "locator": "css=#input-title",
    },
    {
        "platform_key": "https://www.mule.co.kr",
        "field_id": "MULE-P04-F01",
        "field_name": "레슨 분류",
        "lesson_paths": ["/lesson/keywords", "/lesson/title", "/lesson/description"],
        "page_url": "https://www.mule.co.kr/bbs/info/lesson?v=w",
        "locator": "css=#input-category",
        "executor": "AI",
        "transform": None,
        "ai_task": {"type": "CHOICE_SELECT"},
    },
    {
        "platform_key": "https://hiphopplaya.com",
        "field_id": "HIPHOPPLAYA-P05-F02",
        "field_name": "제목",
        "lesson_path": "/lesson/title",
        "page_url": "https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise",
        "locator": 'css=[name="wr_subject"]',
    },
    {
        "platform_key": "https://soomgo.com",
        "field_id": "SOOMGO-P06.1-F01",
        "field_name": "고수 활동명",
        "lesson_path": "/profile/activity_name",
        "page_url": "https://soomgo.com/profile",
        "locator": 'css=input[name="nickName"]',
    },
    {
        "platform_key": "https://soomgo.com",
        "field_id": "SOOMGO-P06.1-F02",
        "field_name": "한 줄 소개",
        "lesson_path": "/profile/summary",
        "page_url": "https://soomgo.com/profile",
        "locator": 'css=textarea[name="introduce"]',
    },
    {
        "platform_key": "https://prompie.com",
        "field_id": "PROMPIE-P13-F01",
        "field_name": "전문가 소개",
        "lesson_path": "/profile/description",
        "page_url": "https://prompie.com/partners/profile/me/description/",
        "locator": "css=#id_text",
    },
    {
        "platform_key": "https://prompie.com",
        "field_id": "PROMPIE-P15-F01",
        "field_name": "상위 카테고리",
        "lesson_paths": ["/lesson/keywords", "/lesson/title", "/lesson/description"],
        "page_url": "https://prompie.com/partners/profile/me/services/",
        "locator": "css=select.service-select",
        "executor": "AI",
        "transform": None,
        "ai_task": {"type": "CHOICE_SELECT"},
    },
    {
        "platform_key": "https://hiphople.com",
        "field_id": "HIPHOPLE-P05-F01",
        "field_name": "제목",
        "lesson_path": "/lesson/title",
        "page_url": "https://hiphople.com/index.php?mid=market&act=dispBoardWrite",
        "locator": 'css=[name="title"]',
    },
)


def candidate_rule_sets() -> tuple[RuleSet, ...]:
    """Load exact scalar source candidates; unsupported form fields remain explicit Reference holds."""
    grouped: dict[str, list[dict]] = {}
    for candidate in _CANDIDATES:
        grouped.setdefault(candidate["platform_key"], []).append({
                "field_id": candidate["field_id"],
                "field_name": candidate["field_name"],
                "executor": candidate.get("executor", "CODE"),
                "lesson_paths": candidate.get(
                    "lesson_paths", [candidate["lesson_path"]] if "lesson_path" in candidate else []),
                "binding": {
                    "page_url": candidate["page_url"],
                    "locator": candidate["locator"],
                    "locator_kind": "fixed",
                    "review_status": "candidate_requires_reference_validation",
                },
                "required": True,
                "value_type": "string",
                "constraints": [],
                "transform": candidate.get("transform", "copy"),
                "ai_task": candidate.get("ai_task"),
            })
    return tuple(load_rule_set({"format": "r03-conversion-rules/v0", "platform_key": key, "rules": rules})
                 for key, rules in grouped.items())
