"""Exact observed native choices for the known Gwanak/Dongjak district.

Source: 2027-01-02 native owner trial #1045032 (see ALL-FIELDS-3-PLATFORM-LIVE-QA-20270102.md).
Other region/detail pairs are not inferred.
"""
KMONG_OBSERVED_REGION = "관악/동작"
KMONG_OBSERVED_DETAILS = frozenset({"서울대", "사당", "흑석", "신림", "동작", "노량진"})


# 2027-01-02 QA draft region menu opened; selecting a different region
# clears the detail. Observed its options without saving, then reloaded.
KMONG_REGION_DETAILS = {
    KMONG_OBSERVED_REGION: KMONG_OBSERVED_DETAILS,
    "강남/서초": frozenset({"강남", "신사", "서초", "방배", "삼성", "압구정", "논현", "반포"}),
}
