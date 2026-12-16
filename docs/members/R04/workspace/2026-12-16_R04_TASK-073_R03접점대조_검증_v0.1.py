"""TASK-073 ↔ TASK-072(R03) 접점 대조 근거 재현 스크립트 v0.1 (R04).

원본은 읽기만 한다. 대조 문서(2026-12-16_R04_TASK-073_R03-TASK-072_접점대조_v0.1.md)의
수치·인용이 현재 저장소 원본과 맞는지 확인하고, 하나라도 어긋나면 종료 코드 1을 돌려준다.
표준 라이브러리만 사용한다.
"""
import glob
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
W = ROOT / "docs/members/R04/workspace"
V10 = ROOT / ("docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/"
              "db-integration-20261212/db-review-v10")
CAND = V10 / "../reference-v05-six-platform-review/v06.3-condition-review"
R03_DOC = ROOT / "docs/members/R03/workspace/TASK-072_reference-monitoring-design-draft-20261216.md"
R04_DOC = W / "2026-12-16_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.1.md"
R04_EXEC = W / "2026-12-16_R04_TASK-073_변환규칙별_실행주체_v0.1.json"
CMP_DOC = W / "2026-12-16_R04_TASK-073_R03-TASK-072_접점대조_v0.1.md"

CATEGORY_IDS = ("KMONG-P07-F02", "KMONG-P07-F03", "KMONG-P07-F04")
CATEGORY_LOCATORS = ("text=1차 카테고리", "text=2차 카테고리", "text=3차 카테고리")
EXPECTED_INPUT = {"hiphople": 8, "hiphopplaya": 13, "kmong": 8, "mule": 5,
                  "prompie": 10, "soomgo": 9, "taling": 1}

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def read_text(path):
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        check(f"파일 읽기 {path.name}", False, str(exc))
        return ""


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        check(f"JSON 읽기 {path.name}", False, str(exc))
        return None


def git_blob_sha(path):
    # git hash-object와 같은 방식: 작업 트리 파일이 기준 blob과 같은지 외부 명령 없이 확인
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def candidate_inputs():
    """후보 파일별 INPUT 동작 목록: (파일명, page_url, locator값, action)."""
    rows = []
    for f in sorted(glob.glob(str(CAND / "*.candidate.json"))):
        data = read_json(Path(f))
        if data is None:
            continue
        pages = data if isinstance(data, list) else data.get("pages", [])
        for page in pages:
            for item in page.get("items") or []:
                loc = item.get("locator") or {}
                value = loc.get("fixed") or loc.get("pattern")
                for action in item.get("actions") or []:
                    # V06.3 후보는 동작 종류를 "type" 키에 둔다
                    if action.get("type") == "INPUT":
                        rows.append((os.path.basename(f), page.get("page_url"), value, action))
    return rows


def main():
    r03 = read_text(R03_DOC)
    r04 = read_text(R04_DOC)
    cmp_doc = read_text(CMP_DOC)
    rules_doc = read_json(V10 / "conversion-rules.json") or {"rules": []}
    rules = {r["field_id"]: r for r in rules_doc["rules"]}
    executor = read_json(R04_EXEC) or {"rules": []}
    exec_rows = {r["field_id"]: r for r in executor["rules"]}

    # 1. 대조 기준 고정값
    check("R03 설계서 blob = ca146225", R03_DOC.is_file()
          and git_blob_sha(R03_DOC).startswith("ca146225"), git_blob_sha(R03_DOC)[:8])
    kmong = CAND / "kmong.candidate.json"
    check("크몽 후보 blob = fa7d199d", kmong.is_file()
          and git_blob_sha(kmong).startswith("fa7d199d"), git_blob_sha(kmong)[:8])

    # 2. 후보 INPUT 집계와 규칙 binding 전수 대조
    inputs = candidate_inputs()
    per = {}
    for fname, _, _, _ in inputs:
        key = fname.split(".")[0]
        per[key] = per.get(key, 0) + 1
    check("플랫폼별 후보 INPUT 수 (합계 54)", per == EXPECTED_INPUT and len(inputs) == 54, str(per))

    bound = {}
    for r in rules.values():
        b = r["reference"].get("binding")
        if b:
            bound.setdefault((os.path.basename(b["file"]), b["page_url"], b["locator"]), []).append(r["field_id"])
    check("규칙 binding 51개, 위치 중복 없음", len(bound) == 51 and all(len(v) == 1 for v in bound.values()),
          f"고유 위치 {len(bound)}")
    input_keys = {(f, u, v) for f, u, v, _ in inputs}
    check("binding 51개 모두 후보 INPUT을 가리킴", set(bound) <= input_keys,
          str(sorted(set(bound) - input_keys))[:200])
    unbound = sorted(k for k in input_keys if k not in bound)
    expected_unbound = sorted(("kmong.candidate.json", "https://kmong.com/my-gigs/new", loc)
                              for loc in CATEGORY_LOCATORS)
    check("규칙 미연결 INPUT = 크몽 카테고리 3개뿐", unbound == expected_unbound, str(unbound)[:300])

    # 3. 크몽 카테고리 3필드: 규칙·후보·R04 실행 주체
    check("규칙 F02~F04 = hold_locator·binding null",
          all(rules[i]["reference"].get("status") == "hold_locator"
              and rules[i]["reference"].get("binding") is None for i in CATEGORY_IDS))
    check("규칙 F02~F04 mode = SELECT_OR_BIND",
          all(rules[i]["mode"] == "SELECT_OR_BIND" for i in CATEGORY_IDS))
    cat = {v: a for f, u, v, a in inputs if f == "kmong.candidate.json" and v in CATEGORY_LOCATORS}

    def kinds(locator):
        return {c.get("kind") for c in (cat.get(locator, {}).get("constraints") or [])}

    check("카테고리 1·2차 value_required, 3차 제약 없음",
          "value_required" in kinds(CATEGORY_LOCATORS[0]) and "value_required" in kinds(CATEGORY_LOCATORS[1])
          and not kinds(CATEGORY_LOCATORS[2]))
    check("카테고리 3개 모두 value_choices(허용 목록) 없음",
          len(cat) == 3 and all("value_choices" not in kinds(loc) for loc in CATEGORY_LOCATORS))
    check("카테고리 3개 value_type = string",
          len(cat) == 3 and all(cat[loc].get("value_type") == "string" for loc in CATEGORY_LOCATORS))
    edit_urls = {u for f, u, _, _ in inputs if f == "kmong.candidate.json" and "/my-gigs/edit/" in u}
    check("크몽 수정 화면 URL에 카테고리 ID 변수 3개",
          bool(edit_urls) and all(all(t in u for t in ("{rootCategoryId}", "{subCategoryId}", "{thirdCategoryId}"))
                                  for u in edit_urls), str(sorted(edit_urls))[:200])
    check("R04 실행 주체 F02~F04 = AI_ASSIST·bound false",
          all(exec_rows.get(i, {}).get("executor") == "AI_ASSIST" and exec_rows[i].get("bound") is False
              for i in CATEGORY_IDS))

    # 4. DB V10·공통 정책 근거
    design = json.dumps(read_json(V10 / "design.json") or {}, ensure_ascii=False)
    check("platforms.version = 테이블 정의 버전", '["version", "INTEGER", "양의 테이블 정의 버전"]' in design)
    ledger_path = next(iter(sorted(ROOT.glob("docs/**/common-policy-ledger.json"))), None)
    cp03 = None

    def walk(o):
        nonlocal cp03
        if isinstance(o, dict):
            if o.get("id") == "CP-03":
                cp03 = o
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(read_json(ledger_path) if ledger_path else {})
    check("CP-03: 합의 전 자동 재시도 0회, 담당 R03·R02·R05",
          cp03 is not None and "합의 전 자동 재시도 0회" in cp03.get("principle", "")
          and cp03.get("owners") == "R03·R02·R05")

    # 5. 대조 문서가 인용한 원문 문구가 실제로 있는지
    for phrase in ("STALE_BASE", "| R03 → R04 | platform_id, page/item/action target, change_type",
                   "ABSENT_CONFIRMED", "출력 폐기 후 1회 재생성", "KMONG-P07-F02~F04",
                   "후보 상태만으로 외부 실행을 허용하지 않음", "Reference 버전 발급·갱신 방식"):
        check(f"R03 원문 인용 '{phrase[:24]}'", phrase in r03)
    for phrase in ("**R03의 수정 후보는 읽지 않는다**", "허용값 안 후보 목록 + `NEEDS_CONFIRM`",
                   "`ABSENT`(선택 필드에 원본 값 없음)", "제안 1·1·2, **합의 전 0**",
                   "`reference` · `reference_digest`"):
        check(f"R04 v0.1 인용 '{phrase[:24]}'", phrase in r04)

    # 6. 대조 문서 자체: 접점 수와 핵심 수치 표기
    check("대조 문서 접점 표 9행", cmp_doc.count("\n| P-0") == 9)
    for phrase in ("54", "51", "fa7d199d", "ca146225", "84a18b27"):
        check(f"대조 문서 수치 표기 {phrase}", phrase in cmp_doc)

    failed = [r for r in results if not r[1]]
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""))
    print(f"합계: {len(results) - len(failed)}/{len(results)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
