#!/usr/bin/env python3
"""TASK-073 AI 활용 논리 설계서 v0.1 자체 검증 (R04, 표준 라이브러리만 사용).

설계서에 적은 수치·규칙 ID·레슨 경로·전이 수가 확정 원본(DB V10, 변환 규칙, Reference V06.3)과
일치하는지 대조한다. 원본과 설계서는 읽기만 하며 어떤 파일도 수정하지 않는다.
실행: python3 docs/members/R04/workspace/2026-12-16_R04_TASK-073_자체검증_v0.1.py
"""
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
WS = Path(__file__).resolve().parent
V10 = ROOT / "docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v10"
REF = ROOT / "docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/reference-v05-six-platform-review/v06.3-condition-review/reference.v06.3.schema.json"
DOC = WS / "2026-12-16_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.1.md"
EXE = WS / "2026-12-16_R04_TASK-073_변환규칙별_실행주체_v0.1.json"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def load_json(path):
    # 원본 누락·손상은 검증 실패로 보고하고 중단한다 (부분 결과로 통과 판정하지 않기 위함)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        sys.exit(f"[ERROR] 원본을 읽을 수 없음: {path} ({exc})")


rules_doc = load_json(V10 / "conversion-rules.json")
schema = load_json(V10 / "json-values.schema.json")["$defs"]
ref = load_json(REF)["$defs"]
exe = load_json(EXE)
try:
    doc = DOC.read_text(encoding="utf-8")
    ddl = (V10 / "schema.sql").read_text(encoding="utf-8")
    core_review = (V10 / "core-design-review-20261216.md").read_text(encoding="utf-8")
except OSError as exc:
    sys.exit(f"[ERROR] 문서를 읽을 수 없음: {exc}")

rules = rules_doc["rules"]
by_id = {r["field_id"]: r for r in rules}

# 1. 변환 규칙 수치
bound = [r for r in rules if r["reference"]["binding"] is not None]
check("규칙 199개", len(rules) == 199, len(rules))
check("바인딩 51개 / 미바인딩 148개", (len(bound), len(rules) - len(bound)) == (51, 148), (len(bound), len(rules) - len(bound)))
cls = Counter(r["classification"] for r in rules)
check("분류 수치", cls == Counter({"TRANSFORM": 114, "SOURCE": 32, "PLATFORM_INPUT": 24, "EXTERNAL_CONTEXT": 19, "ACTION_CONTROL": 6, "HOLD": 4}), dict(cls))
modes = Counter(r["mode"] for r in rules)
check("mode 수치(COMPOSE 9·EXACT_PRICE 6·SELECT 21·EXTRACT 64)",
      (modes["COMPOSE"], modes["EXACT_PRICE"], modes["SELECT_OR_BIND"], modes["EXTRACT_OR_FORMAT"]) == (9, 6, 21, 64), dict(modes))
check("전 규칙 admission=REVIEW_ONLY_NO_EXTERNAL_WRITE", all(r["admission"] == "REVIEW_ONLY_NO_EXTERNAL_WRITE" for r in rules))

# 2. 실행 주체 분류
erows = exe["rules"]
check("실행 주체 199개·규칙과 1:1", sorted(x["field_id"] for x in erows) == sorted(by_id), len(erows))
check("실행 주체 mode가 원본과 같음", all(by_id[x["field_id"]]["mode"] == x["mode"] for x in erows))
ec = Counter(x["executor"] for x in erows)
check("CODE 96·AI_ASSIST 50·USER 43·HOLD 4·ACTION 6", ec == Counter({"CODE": 96, "AI_ASSIST": 50, "USER": 43, "HOLD": 4, "ACTION": 6}), dict(ec))
eb = Counter(x["executor"] for x in erows if x["bound"])
check("바인딩 23·9·17·1·1", eb == Counter({"CODE": 23, "AI_ASSIST": 9, "USER": 17, "HOLD": 1, "ACTION": 1}), dict(eb))
split = Counter((x["mode"], x["executor"]) for x in erows)
check("SELECT 10 AI / 11 CODE", (split[("SELECT_OR_BIND", "AI_ASSIST")], split[("SELECT_OR_BIND", "CODE")]) == (10, 11))
check("EXTRACT 31 AI / 33 CODE", (split[("EXTRACT_OR_FORMAT", "AI_ASSIST")], split[("EXTRACT_OR_FORMAT", "CODE")]) == (31, 33))
pa = Counter(x["platform"] for x in erows if x["executor"] == "AI_ASSIST")
check("플랫폼별 AI 보조 개수", pa == Counter({"kmong": 21, "prompie": 18, "taling": 5, "soomgo": 2, "mule": 2, "hiphopplaya": 1, "hiphople": 1}), dict(pa))
pp = Counter(x["executor"] for x in erows if x["platform"] == "prompie")
check("프람피 CODE 28·AI 18·USER 6", (pp["CODE"], pp["AI_ASSIST"], pp["USER"]) == (28, 18, 6), dict(pp))
check("AI 보조 비율 25%", round(50 / 199 * 100) == 25)

# 3. 문서의 field_id 실재 및 인용 문구
doc_ids = set(re.findall(r"\b[A-Z]+-P[\d.]+-F\d+\b", doc))
missing = sorted(i for i in doc_ids if i not in by_id)
check(f"문서 field_id {len(doc_ids)}개 실재", not missing, missing)
claims = [
    ("KMONG-P05-F04 미바인딩", by_id["KMONG-P05-F04"]["reference"]["binding"] is None),
    ("KMONG-P07-F01 바인딩", by_id["KMONG-P07-F01"]["reference"]["binding"] is not None),
    ("KMONG-P08.3.1-F17 HOLD", by_id["KMONG-P08.3.1-F17"]["mode"] == "HOLD"),
    ("PROMPIE-P18-F08 EXACT_PRICE", by_id["PROMPIE-P18-F08"]["mode"] == "EXACT_PRICE"),
    ("PROMPIE-P18-F07 허용 분 목록", "15/30/45/60/90" in by_id["PROMPIE-P18-F07"]["conversion"]),
    ("PROMPIE-P18-F07 기본 60분 금지", "기본 60분" in by_id["PROMPIE-P18-F07"]["conversion"]),
    ("PROMPIE-P19.4-F01 10자", "10자" in by_id["PROMPIE-P19.4-F01"]["conversion"]),
    ("TALING-P06.6-F01 부재≠삭제", "삭제" in by_id["TALING-P06.6-F01"]["conversion"]),
    ("KMONG-P08.2.1-F06 토큰 금지", "토큰" in by_id["KMONG-P08.2.1-F06"]["conversion"]),
    ("PROMPIE-P18-F06 private=1:1", "private=1:1" in by_id["PROMPIE-P18-F06"]["conversion"]),
    ("KMONG-P07-F02 여러 후보 확인", "여러 후보" in by_id["KMONG-P07-F02"]["conversion"]),
]
for name, ok in claims:
    check(f"인용: {name}", ok)


# 4. 레슨 경로·필드명이 V09 스키마에 실재
def resolve(path):
    node = schema["Lesson_Content"]
    for part in path.replace("[]", "").split("."):
        while "$ref" in node:
            node = schema[node["$ref"].split("/")[-1]]
        if node.get("type") == "array":
            node = node["items"]
            while "$ref" in node:
                node = schema[node["$ref"].split("/")[-1]]
        props = node.get("properties", {})
        if part not in props:
            return False
        node = props[part]
    return True


paths = set(re.findall(r"`((?:lesson|profile)\.[a-z_\[\].]+)`", doc))
bad = sorted(p for p in paths if not resolve(p))
check(f"문서 레슨 경로 {len(paths)}개 V09 실재", not bad, bad)
pointers = set(re.findall(r"`(/(?:latest|draft)/[a-z_/0-9]+)`", doc))
target_re = re.compile(schema["Lesson_MaterialTarget"]["pattern"])
bad_ptr = sorted(p for p in pointers if not target_re.match(p) or not resolve(".".join(x for x in p.split("/")[2:] if not x.isdigit())))
check(f"문서 JSON pointer {len(pointers)}개 형식·경로", not bad_ptr, bad_ptr)
field_names = ["start_month", "price_group_scope", "venue_type", "available_times", "public", "class_count",
               "address_visibility", "online_meeting_place", "minutes_per_class", "amount", "price_time_unit",
               "item_indices", "tax_included", "region", "type"]
all_props = {k for d in schema.values() if isinstance(d, dict) for k in d.get("properties", {})}
check("문서 필드명 V09 실재", all(f in all_props for f in field_names), [f for f in field_names if f not in all_props])
check("amount↔price_time_unit 동시 필수", schema["Lesson_Pricing"]["allOf"][0]["then"]["required"] == ["price_time_unit"])

# 5. Reference V06.3 이름
acts = {o["properties"]["type"]["const"] for o in ref["action"]["oneOf"]}
check("동작 INPUT/READ/CLICK/HOVER/PRESS", acts == {"INPUT", "READ", "CLICK", "HOVER", "PRESS"}, sorted(acts))
kinds = {o["properties"]["kind"]["const"] for o in ref["constraint"]["oneOf"]}
need = {"value_required", "string_length", "number_limits", "array_count", "value_choices", "string_format"}
check("제약 6종 실재", need <= kinds, sorted(kinds))
check("INPUT value_type 실재", "value_type" in ref["action"]["oneOf"][0]["properties"])
check("string_length exclude_html_tags 실재", "exclude_html_tags" in json.dumps(ref["constraint"]))

# 6. DDL·DB 설명
for col in ("draft jsonb", "latest jsonb", "applied jsonb", "materials jsonb", "retired_at", "updated_at"):
    check(f"DDL {col}", col in ddl)
check("DDL 활성 레슨 최소 한 본 CHECK", "retired_at IS NOT NULL OR draft IS NOT NULL OR latest IS NOT NULL OR applied IS NOT NULL" in ddl)
check("version은 행 수정 횟수 아님", "행 수정 횟수 아님" in core_review)

# 7. 가격 예시 계산
check("200000÷4 = 50000 정수", Fraction(200000, 4) == 50000)
check("100000÷3 비정수", Fraction(100000, 3).denominator != 1)
check("PER_HOUR 200000÷(4×50/60) = 60000", Fraction(200000) / (4 * Fraction(50, 60)) == 60000)


# 8. 전이표 행 수 = 그림 선 수, TC가 참조한 전이 실재
def edges_after(heading):
    block = doc.split(heading, 1)[1].split("```mermaid", 1)[1].split("```", 1)[0]
    return sum(1 for line in block.splitlines() if "-->" in line)


a1_rows = set(re.findall(r"\| (A1-T\d{2}) \|", doc))
a2_rows = set(re.findall(r"\| (A2-T\d{2}) \|", doc))
check("A1 선 14 = 전이 14", edges_after("### 6.2") == len(a1_rows) == 14, (edges_after("### 6.2"), len(a1_rows)))
check("A2 선 17 = 전이 17", edges_after("### 7.2") == len(a2_rows) == 17, (edges_after("### 7.2"), len(a2_rows)))
tc_table = doc.split("### 14.1", 1)[1].split("### 14.2", 1)[0]
tc_refs = set()
for row in re.findall(r"^\| (?:EX|CV)-\d{2} .*$", tc_table, flags=re.M):
    cells = row.split("|")
    prefix = re.search(r"A[12]-T\d{2}", cells[5]).group(0)[:2]
    tc_refs |= {f"{prefix}-T{n}" for n in re.findall(r"T(\d{2})", cells[5])}
check(f"TC 전이 참조 {len(tc_refs)}개 실재", tc_refs <= (a1_rows | a2_rows), sorted(tc_refs - (a1_rows | a2_rows)))
tcs = re.findall(r"^\| ((?:EX|CV)-\d{2}) ", tc_table, flags=re.M)
check("TC 24건 (EX 8·CV 16)", (len(tcs), sum(t.startswith("EX") for t in tcs)) == (24, 8), len(tcs))

passed = sum(ok for _, ok, _ in results)
for name, ok, detail in results:
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok else f"  -> {detail}"))
print(f"\n합계: {passed}/{len(results)} PASS")
sys.exit(0 if passed == len(results) else 1)
