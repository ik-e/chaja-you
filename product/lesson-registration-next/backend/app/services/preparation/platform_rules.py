"""First deterministic W01 title mappings from the reviewed Reference candidates.

These mappings are candidate inputs, not platform support claims. ConversionEngine validates their exact page,
locator, input type and constraints against the pinned Reference and holds the form while any INPUT action on
that form has no mapping.
"""
from app.services.preparation.engine import RuleSet, load_rule_set


_CANDIDATES = (
    {
        "platform_key": "https://kmong.com",
        "field_id": "KMONG-P07-F01",
        "page_url": "https://kmong.com/my-gigs/new",
        "locator": "placeholder=제목을 입력해 주세요",
    },
    {
        "platform_key": "https://www.mule.co.kr",
        "field_id": "MULE-P04-F10",
        "page_url": "https://www.mule.co.kr/bbs/info/lesson?v=w",
        "locator": "css=#input-title",
    },
    {
        "platform_key": "https://hiphopplaya.com",
        "field_id": "HIPHOPPLAYA-P05-F02",
        "page_url": "https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise",
        "locator": 'css=[name="wr_subject"]',
    },
)


def candidate_rule_sets() -> tuple[RuleSet, ...]:
    """Load the three exact scalar title candidates; unsupported fields remain explicit Reference holds."""
    result = []
    for candidate in _CANDIDATES:
        raw = {
            "format": "r03-conversion-rules/v0",
            "platform_key": candidate["platform_key"],
            "rules": [{
                "field_id": candidate["field_id"],
                "field_name": "제목",
                "executor": "CODE",
                "lesson_paths": ["/lesson/title"],
                "binding": {
                    "page_url": candidate["page_url"],
                    "locator": candidate["locator"],
                    "locator_kind": "fixed",
                    "review_status": "candidate_requires_reference_validation",
                },
                "required": True,
                "value_type": "string",
                "constraints": [],
                "transform": "copy",
            }],
        }
        result.append(load_rule_set(raw))
    return tuple(result)
