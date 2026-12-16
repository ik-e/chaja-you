#!/usr/bin/env python3
"""TASK-073 AI 활용 논리 설계서 v0.2 자체 검증 (R04, 표준 라이브러리만 사용).

설계서 v0.2에 적은 수치·규칙 ID·레슨 경로·그림의 선·오류/루프/시험 연결·팀원 문서 인용이
원본(DB V10, 변환 규칙, Reference V06.3 후보 7개, 실행 주체 JSON, 팀원 문서 고정 blob)과
일치하는지 대조한다. 어떤 파일도 수정하지 않는다.

실행: python3 docs/members/R04/workspace/2026-12-16_R04_TASK-073_자체검증_v0.2.py
변이 시험: --doc / --exe 로 고친 사본을 넣어 FAIL이 나는지 확인한다.
"""
import argparse
import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from fractions import Fraction
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[4]
WS = Path(__file__).resolve().parent
PLAN = ROOT / "docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212"
V10 = PLAN / "db-review-v10"
REFDIR = PLAN / "reference-v05-six-platform-review/v06.3-condition-review"
POLICY = ROOT / "docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130"
BASELINE = ROOT / "docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/DESIGN-BASELINE-20261216.md"
PLATFORMS = ["kmong", "taling", "soomgo", "prompie", "mule", "hiphopplaya", "hiphople"]
KO = {"크몽": "kmong", "탈잉": "taling", "숨고": "soomgo", "프람피": "prompie", "뮬": "mule",
      "힙합플레이야": "hiphopplaya", "힙합LE": "hiphople"}
# 팀원 문서는 작업 브랜치에 있어 main 경로가 바뀔 수 있으므로 blob으로 고정해 대조한다
BLOB = {
    "R03": "607f3a32219cf82882709073c64797112a0f8a56",
    "R05": "ed09267f38d61dd81f05c9dc3545155f13a98b68",
    "R01_IO": "15b7c278fb2b370b15faf7f7b368eb27fb262f5f",
    "R01_MOD": "ac362aa89d61c2fe0bcb1c837447694927ede509",
    "MEET": "a86333c2f94d5f669945ab4b5eb11433144c316d",
}
MAIN_REF = "7924c281c747da1fb1c8f821d3141cad8ee75298"

ap = argparse.ArgumentParser()
ap.add_argument("--doc", default=str(WS / "2026-12-16_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.2.md"))
ap.add_argument("--exe", default=str(WS / "2026-12-16_R04_TASK-073_변환규칙별_실행주체_v0.2.json"))
args = ap.parse_args()
DOC = Path(args.doc)
EXE = Path(args.exe)
EXE01 = WS / "2026-12-16_R04_TASK-073_변환규칙별_실행주체_v0.1.json"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def load_json(path):
    # 원본 누락·손상은 부분 결과로 통과 판정하지 않도록 즉시 중단한다
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        sys.exit(f"[ERROR] 원본을 읽을 수 없음: {path} ({exc})")


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        sys.exit(f"[ERROR] 문서를 읽을 수 없음: {path} ({exc})")


def git(*cmd):
    try:
        out = subprocess.run(["git", "-C", str(ROOT), *cmd], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, str(exc)
    return (out.stdout if out.returncode == 0 else None), out.stderr.strip()


def section(text, start, end):
    if start not in text:
        return ""
    body = text.split(start, 1)[1]
    return body.split(end, 1)[0] if end in body else body


def table_rows(block, first_cell_re):
    rows = []
    for line in block.splitlines():
        if not line.startswith("| "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if re.fullmatch(first_cell_re, cells[0]):
            rows.append(cells)
    return rows


def expand_ids(text):
    # "KMONG-P08.3.1-F05·F06·F09~F16" 같은 축약 표기를 개별 field_id로 펼친다
    out = []
    for m in re.finditer(r"([A-Z]+-P[\d.]*\d-)F(\d+)((?:[·~]F\d+)*)", text):
        base, width = m.group(1), len(m.group(2))
        nums = [int(m.group(2))]
        for op, n in re.findall(r"([·~])F(\d+)", m.group(3)):
            n = int(n)
            nums.extend(range(nums[-1] + 1, n + 1) if op == "~" else [n])
        out += [f"{base}F{n:0{width}d}" for n in nums]
    return out


def expand_codes(text, prefix):
    # "E13~E19", "E01·E02" 등 오류·루프 ID 범위 표기를 펼친다
    found = set()
    for a, b in re.findall(rf"{prefix}(\d+)~{prefix}(\d+)", text):
        found |= {f"{prefix}{n:02d}" for n in range(int(a), int(b) + 1)}
    found |= {f"{prefix}{n}" for n in re.findall(rf"\b{prefix}(\d{{2}})\b", text)}
    return found


def strip_md(cell):
    return re.sub(r"[`*]", "", cell).strip()


doc = read_text(DOC)
rules = load_json(V10 / "conversion-rules.json")["rules"]
by_id = {r["field_id"]: r for r in rules}
schema = load_json(V10 / "json-values.schema.json")["$defs"]
refschema = load_json(REFDIR / "reference.v06.3.schema.json")["$defs"]
exe = load_json(EXE)
exe01 = load_json(EXE01)
cands = {p: load_json(REFDIR / f"{p}.candidate.json") for p in PLATFORMS}
ddl = read_text(V10 / "schema.sql")
core_review = read_text(V10 / "core-design-review-20261216.md")
ledger = read_text(POLICY / "common-policy-ledger.json")
cbase = read_text(POLICY / "common-design-baseline.json")
baseline = read_text(BASELINE)

# ---------------------------------------------------------------- 1. 실행 주체 v0.2
erows = exe["rules"]
emap = {x["field_id"]: x for x in erows}
e01 = {x["field_id"]: x["executor"] for x in exe01["rules"]}
check("규칙 199개", len(rules) == 199, len(rules))
check("실행 주체 v0.2 199개·규칙과 1:1", sorted(emap) == sorted(by_id) and len(erows) == 199, len(erows))
check("실행 주체 mode·platform이 원본과 같음",
      all(by_id[f]["mode"] == x["mode"] and by_id[f]["platform"] == x["platform"] for f, x in emap.items()))
check("v01_executor가 v0.1 JSON과 같음", all(e01[f] == x["v01_executor"] for f, x in emap.items()))
ec = Counter(x["executor"] for x in erows)
check("CODE 110·AI 25·USER 54·HOLD 4·ACTION 6",
      ec == Counter({"CODE": 110, "AI_ASSIST": 25, "USER": 54, "HOLD": 4, "ACTION": 6}), dict(ec))
eb = Counter(x["executor"] for x in erows if by_id[x["field_id"]]["reference"]["binding"] is not None)
check("바인딩 있음 CODE 27·AI 5·USER 17·HOLD 1·ACTION 1",
      eb == Counter({"CODE": 27, "AI_ASSIST": 5, "USER": 17, "HOLD": 1, "ACTION": 1}), dict(eb))
moves = Counter((x["v01_executor"], x["executor"]) for x in erows if x["v01_executor"] != x["executor"])
check("바뀐 규칙: AI→CODE 14·AI→USER 11뿐", moves == Counter({("AI_ASSIST", "CODE"): 14, ("AI_ASSIST", "USER"): 11}), dict(moves))
check("AI 유지 25", sum(1 for x in erows if x["v01_executor"] == x["executor"] == "AI_ASSIST") == 25)
check("옮긴 규칙에 group·reason_v02",
      all(x.get("group") and x.get("reason_v02") for x in erows if x["v01_executor"] != x["executor"]))
check("AI 규칙에 code_first·ai_condition·group",
      all(x.get("code_first") and x.get("ai_condition") and x.get("group") for x in erows if x["executor"] == "AI_ASSIST"))
recount = {
    "total": len(erows), "by_executor": dict(ec), "bound_by_executor": dict(eb),
    "by_group": dict(Counter(x["group"] for x in erows if x.get("group"))),
}
check("JSON counts 머리말 = 행 재계산",
      exe["counts"]["total"] == 199 and Counter(exe["counts"]["by_executor"]) == ec
      and Counter(exe["counts"]["bound_by_executor"]) == eb
      and exe["counts"]["by_group"] == recount["by_group"], exe["counts"].get("by_group"))
bp = {p: Counter(x["executor"] for x in erows if x["platform"] == p) for p in PLATFORMS}
check("JSON 플랫폼별 수 = 행 재계산", all(Counter(exe["counts"]["by_platform"][p]) == bp[p] for p in PLATFORMS))
ai01 = Counter(by_id[f]["platform"] for f, e in e01.items() if e == "AI_ASSIST")
ai02 = Counter(x["platform"] for x in erows if x["executor"] == "AI_ASSIST")

# ---------------------------------------------------------------- 2. §4.3 묶음 표 ↔ JSON
GROUP = {"서술 본문": "COMPOSE_TEMPLATE", "기간·횟수 단문": "PERIOD_TEMPLATE", "장소 단문": "PLACE_TEMPLATE",
         "대상자": "AUDIENCE_COPY", "크몽 추가 판매 구성": "KMONG_OPTION_USER", "경력 분류": "CREDENTIAL_CLASSIFY",
         "카테고리 선택": "CATEGORY_SELECT", "목적·수준": "PURPOSE_LEVEL", "FAQ 질문·답변": "FAQ_PAIR",
         "공지·가격 참고 선별": "NOTICE_SELECT", "서비스 요약": "SUMMARY"}
g_rows = table_rows(section(doc, "### 4.3", "### 4.4"), r"[^|]+")
g_rows = [r for r in g_rows if r[0] in GROUP]
check("§4.3 묶음 11행", len(g_rows) == 11, len(g_rows))
for cells in g_rows:
    key = GROUP[cells[0]]
    want = {f for f, x in emap.items() if x.get("group") == key}
    got = set(expand_ids(cells[6]))
    exec_cell = strip_md(cells[3])
    want_exec = "CODE" if exec_cell.startswith("CODE") else "USER" if exec_cell.startswith("USER") else "AI_ASSIST"
    check(f"§4.3 {cells[0]}: 수·규칙·실행 주체",
          int(cells[1]) == len(want) and got == want and all(emap[f]["executor"] == want_exec for f in want),
          (cells[1], len(want), sorted(got ^ want)))
check("§4.3 합계 50", sum(int(c[1]) for c in g_rows) == 50)

# ---------------------------------------------------------------- 3. §4.5 실행 주체 표·AI 대상 수
x_rows = {strip_md(c[0]): c for c in table_rows(section(doc, "### 4.5", "### 4.6"), r"`(?:CODE|AI_ASSIST|USER|HOLD|ACTION)`")}
e01c = Counter(e01.values())
ok = len(x_rows) == 5 and all(
    int(strip_md(c[1])) == e01c[k] and int(strip_md(c[2])) == ec[k] and int(strip_md(c[3])) == eb[k]
    for k, c in x_rows.items())
check("§4.5 실행 주체 표 v0.1·v0.2·바인딩 수", ok, {k: c[1:4] for k, c in x_rows.items()})
pl = dict((KO[n], (int(a), int(b))) for n, a, b in re.findall(
    r"(크몽|프람피|탈잉|숨고|뮬|힙합플레이야|힙합LE) (\d+) → (\d+)", section(doc, "### 4.5", "### 4.6")))
check("§4.5 플랫폼별 AI v0.1→v0.2", pl == {p: (ai01[p], ai02[p]) for p in PLATFORMS}, pl)
check("AI 비율 25%→약 13%", round(50 / 199 * 100) == 25 and round(25 / 199 * 100) == 13
      and "25% → 약 13% (25/199)" in doc)


def input_action(rule):
    b = rule["reference"]["binding"]
    if not b:
        return None
    for pg in cands[rule["platform"]]:
        if pg["page_url"] != b["page_url"]:
            continue
        for it in pg.get("items") or []:
            loc = it["locator"].get("fixed") or it["locator"].get("pattern")
            if loc == b["locator"]:
                acts = [a for a in it.get("actions") or [] if a["type"] == "INPUT"]
                return acts[0] if acts else None
    return None


def choices(rule):
    a = input_action(rule)
    for c in (a or {}).get("constraints") or []:
        if c["kind"] == "value_choices":
            return [v["label"] for v in c["value"]["values"]]
    return None


cat_no_list = [f for f, x in emap.items() if x.get("group") == "CATEGORY_SELECT" and choices(by_id[f]) is None]
eff_ai = ec["AI_ASSIST"] - len(cat_no_list)
check("실제 AI 대상 18 (카테고리 허용 목록 없음 7 제외)", (eff_ai, len(cat_no_list)) == (18, 7)
      and "실제 대상 **18개**" in doc, (eff_ai, cat_no_list))

# ---------------------------------------------------------------- 4. field_id 실재·규칙/Reference 인용
doc_ids = set(re.findall(r"\b[A-Z]+-P[\d.]*\d-F\d+\b", doc)) | set(expand_ids(doc))
missing = sorted(i for i in doc_ids if i not in by_id)
check(f"문서 field_id {len(doc_ids)}개 실재", not missing, missing)


def cons(fid, kind):
    a = input_action(by_id[fid]) or {}
    return [c["value"] for c in a.get("constraints") or [] if c["kind"] == kind]


claims = [
    ("KMONG-P05-F04 미바인딩", by_id["KMONG-P05-F04"]["reference"]["binding"] is None),
    ("KMONG-P08.3.1-F17 HOLD", by_id["KMONG-P08.3.1-F17"]["mode"] == "HOLD"),
    ("KMONG-P07-F02~F04 미바인딩", all(by_id[f"KMONG-P07-F0{n}"]["reference"]["binding"] is None for n in (2, 3, 4))),
    ("PROMPIE-P18-F08 EXACT_PRICE", by_id["PROMPIE-P18-F08"]["mode"] == "EXACT_PRICE"),
    ("PROMPIE-P18-F07 허용 분·기본 60분 금지", "15/30/45/60/90" in by_id["PROMPIE-P18-F07"]["conversion"]
     and "기본 60분" in by_id["PROMPIE-P18-F07"]["conversion"] and by_id["PROMPIE-P18-F07"]["reference"]["binding"] is None),
    ("PROMPIE-P19.4-F01 10자·미바인딩", "10자" in by_id["PROMPIE-P19.4-F01"]["conversion"]
     and by_id["PROMPIE-P19.4-F01"]["reference"]["binding"] is None),
    ("TALING-P06.6-F01 부재≠삭제", "삭제" in by_id["TALING-P06.6-F01"]["conversion"]),
    ("KMONG-P08.2.1-F06 토큰 금지", "토큰" in by_id["KMONG-P08.2.1-F06"]["conversion"]),
    ("PROMPIE-P14-F01 학력", by_id["PROMPIE-P14-F01"]["field"] == "학력"),
    ("PROMPIE-P17-F02 목적·P17-F03 수준", (by_id["PROMPIE-P17-F02"]["field"], by_id["PROMPIE-P17-F03"]["field"]) == ("목적", "수준")),
    ("PROMPIE-P15.1-F01 미바인딩", by_id["PROMPIE-P15.1-F01"]["reference"]["binding"] is None),
    ("PROMPIE-P15-F01 허용 6개·음악 포함", (choices(by_id["PROMPIE-P15-F01"]) or []).count("음악") == 1
     and len(choices(by_id["PROMPIE-P15-F01"])) == 6),
    ("MULE-P04-F01 허용 목록 있음", choices(by_id["MULE-P04-F01"]) is not None),
    ("PROMPIE-P18-F06 private 값", "private" in json.dumps(cons("PROMPIE-P18-F06", "value_choices"))),
    ("HIPHOPLE-P05-F01 1~250자", cons("HIPHOPLE-P05-F01", "string_length") == [{"min": 1, "max": 250}]),
    ("PROMPIE-P18-F10 10000자", cons("PROMPIE-P18-F10", "string_length") == [{"max": 10000}]),
    ("PROMPIE-P18-F01~F05 Reference 20자", all(cons(f"PROMPIE-P18-F0{n}", "string_length") == [{"max": 20}] for n in range(1, 6))),
    ("PROMPIE-P18-F02 바인딩 있음 (CV-20)", by_id["PROMPIE-P18-F02"]["reference"]["binding"] is not None),
    ("프람피 규칙 52개", sum(r["platform"] == "prompie" for r in rules) == 52 and "규칙 52개" in doc),
    ("프람피 CODE 35·USER 6·AI 11", (bp["prompie"]["CODE"], bp["prompie"]["USER"], bp["prompie"]["AI_ASSIST"]) == (35, 6, 11)
     and "CODE 35 · USER 6 · AI 11" in doc),
]
km = {(pg["page_url"], (it["locator"].get("fixed") or "")) for pg in cands["kmong"] for it in pg.get("items") or []}
claims.append(("크몽 후보 text=1·2·3차 카테고리 (/my-gigs/new)",
               all(("https://kmong.com/my-gigs/new", f"text={n}차 카테고리") in km for n in (1, 2, 3))))
for name, ok in claims:
    check(f"인용: {name}", ok)

# 프람피 따라가기: AI 11 → 사전 3 → 목록 없음 1 → 7
pr_ai = [f for f, x in emap.items() if x["platform"] == "prompie" and x["executor"] == "AI_ASSIST"]
pr_left = [f for f in pr_ai if emap[f]["group"] != "CREDENTIAL_CLASSIFY"
           and not (emap[f]["group"] == "CATEGORY_SELECT" and choices(by_id[f]) is None)]
check("따라가기: 프람피 AI 대상 7개 남음", len(pr_left) == 7 and "AI 대상 7개 남음" in doc, sorted(pr_left))


# ---------------------------------------------------------------- 5. V09 경로·필드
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
check(f"문서 레슨 경로 {len(paths)}개 V09 실재", paths and not bad, bad)
pointers = set(re.findall(r"`(/(?:latest|draft)/[a-z_/0-9]+)`", doc))
target_re = re.compile(schema["Lesson_MaterialTarget"]["pattern"])
bad_ptr = sorted(p for p in pointers if not target_re.match(p) or not resolve(".".join(x for x in p.split("/")[2:] if not x.isdigit())))
check(f"문서 JSON pointer {len(pointers)}개 형식·경로", not bad_ptr, bad_ptr)
fields = ["start_month", "price_group_scope", "venue_type", "available_times", "public", "class_count", "summary",
          "address_visibility", "online_meeting_place", "minutes_per_class", "amount", "price_time_unit",
          "tax_included", "region", "type", "keywords", "participants"]
all_props = {k for d in schema.values() if isinstance(d, dict) for k in d.get("properties", {})}
check("문서 필드명 V09 실재", all(f in all_props for f in fields), [f for f in fields if f not in all_props])
sdump = json.dumps(schema, ensure_ascii=False)
check("V09 열거값 실재 (ONLINE·IN_PERSON·HIDDEN·TOTAL·PER_CLASS)",
      all(f'"{v}"' in sdump for v in ("ONLINE", "IN_PERSON", "HIDDEN", "TOTAL", "PER_CLASS", "PER_HOUR")))
check("amount↔price_time_unit 동시 필수", schema["Lesson_Pricing"]["allOf"][0]["then"]["required"] == ["price_time_unit"])

# ---------------------------------------------------------------- 6. Reference V06.3 이름
acts = {o["properties"]["type"]["const"] for o in refschema["action"]["oneOf"]}
check("동작 INPUT/READ/CLICK/HOVER/PRESS", acts == {"INPUT", "READ", "CLICK", "HOVER", "PRESS"}, sorted(acts))
kinds = {o["properties"]["kind"]["const"] for o in refschema["constraint"]["oneOf"]}
KINDS11 = {"value_required", "string_length", "number_limits", "array_count", "value_choices", "string_format",
           "string_allowed", "string_forbidden", "file_formats", "file_size", "file_dimensions"}
check("제약 정확히 11종", kinds == KINDS11, sorted(kinds ^ KINDS11))
check("§2에 제약 11종 이름 모두 기재", all(f"`{k}`" in section(doc, "## 2.", "## 3.") for k in KINDS11))
check("Reference operation CREATE/UPDATE/DELETE", all(v in json.dumps(refschema) for v in ('"CREATE"', '"UPDATE"', '"DELETE"')))


# ---------------------------------------------------------------- 7. Reference 대입 수치 RV
def count_key(obj, key):
    if isinstance(obj, dict):
        return (key in obj) + sum(count_key(v, key) for v in obj.values())
    if isinstance(obj, list):
        return sum(count_key(v, key) for v in obj)
    return 0


def page_kind(url):
    if "/edit/" in url:
        return "edit"
    if any(t in url for t in ("/new", "/add/", "write", "Write", "?v=w", "create")):
        return "create"
    return "shared"


allacts = [a for p in PLATFORMS for pg in cands[p] for it in pg.get("items") or [] for a in it.get("actions") or []]
bound = [r for r in rules if r["reference"]["binding"] is not None]
ia = {r["field_id"]: input_action(r) for r in bound}


def full(r):
    a = ia[r["field_id"]]
    return a is not None and a.get("value_type") is not None and a.get("constraints") is not None


kinds_b = Counter(page_kind(r["reference"]["binding"]["page_url"]) for r in bound)
rv = {
    "RV-01": sum(len(cands[p]) for p in PLATFORMS),
    "RV-02": sum(len(pg.get("items") or []) for p in PLATFORMS for pg in cands[p]),
    "RV-03": len(allacts),
    "RV-04": sum(a["type"] == "INPUT" for a in allacts),
    "RV-05": sum(a["type"] == "READ" for a in allacts),
    "RV-06": sum("effect" in a and a["effect"] is not None for a in allacts),
    "RV-07": sum(count_key(cands[p], "when") for p in PLATFORMS),
    "RV-08": len(rules),
    "RV-09": len(bound),
    "RV-10": sum(1 for r in bound if (ia[r["field_id"]] or {}).get("value_type") is not None),
    "RV-11": sum(1 for r in bound if ia[r["field_id"]] is not None and ia[r["field_id"]].get("constraints") is not None),
    "RV-12": sum(full(r) for r in bound),
    "RV-13": sum(choices(r) is not None for r in bound),
    "RV-14": kinds_b["create"],
    "RV-15": kinds_b["edit"],
    "RV-16": kinds_b["shared"],
    "RV-17": sum("NOT_EXECUTABLE" not in (r["reference"]["binding"].get("review_status") or "") for r in bound),
}
check("바인딩이 모두 후보 INPUT에 연결", all(ia[r["field_id"]] is not None for r in bound))
rv_doc = {c[0]: int(c[2]) for c in table_rows(section(doc, "### 6.1", "### 6.2"), r"RV-\d{2}")}
check("RV 17행", sorted(rv_doc) == sorted(rv), sorted(set(rv) ^ set(rv_doc)))
for k in sorted(rv):
    check(f"{k} = {rv[k]}", rv_doc.get(k) == rv[k], (rv_doc.get(k), rv[k]))

# §6.4 플랫폼별 표
p_rows = table_rows(section(doc, "### 6.4", "### 6.5"), r"[^|*]+")
p_rows = [c for c in p_rows if c[0] in KO]
check("§6.4 플랫폼 7행", len(p_rows) == 7, len(p_rows))
for c in p_rows:
    p = KO[c[0]]
    pr = [r for r in rules if r["platform"] == p]
    pb = [r for r in pr if r["reference"]["binding"] is not None]
    pk = Counter(page_kind(r["reference"]["binding"]["page_url"]) for r in pb)
    want = [str(len(pr)), str(len(pb)), str(sum(full(r) for r in pb)), str(sum(choices(r) is not None for r in pb)),
            f"{pk['create']} · {pk['edit']} · {pk['shared']}", f"{ai01[p]} → {ai02[p]}"]
    check(f"§6.4 {c[0]}", c[1:7] == want, (c[1:7], want))
tot = [c for c in table_rows(section(doc, "### 6.4", "### 6.5"), r"\*\*합계\*\*")]
check("§6.4 합계 행", tot and [strip_md(x) for x in tot[0][1:7]] == ["199", "51", "23", "7", "35 · 4 · 12", "50 → 25"],
      tot[0][1:7] if tot else None)
check("R-01 미바인딩 148·R-02 형식 null 5·R-03 제약 null 23",
      (len(rules) - len(bound), rv["RV-09"] - rv["RV-10"], rv["RV-09"] - rv["RV-11"]) == (148, 5, 23)
      and "148/199" in doc and "51 중 5개" in doc and "51 중 23개" in doc)
reqs = {p: sum(1 for pg in cands[p] for it in pg.get("items") or []
               if it.get("requires") or any(a.get("requires") for a in it.get("actions") or [])) for p in PLATFORMS}
check("requires 항목 힙합플레이야 6·크몽 1·그 외 0",
      reqs == {"kmong": 1, "taling": 0, "soomgo": 0, "prompie": 0, "mule": 0, "hiphopplaya": 6, "hiphople": 0}, reqs)
reads = [(p, a) for p in PLATFORMS for pg in cands[p] for it in pg.get("items") or [] for a in it.get("actions") or [] if a["type"] == "READ"]
check("READ 4개 = 크몽 3·프람피 1", Counter(p for p, _ in reads) == Counter({"kmong": 3, "prompie": 1}))

# ---------------------------------------------------------------- 8. DDL·정책·기준 문구
for col in ("draft jsonb", "latest jsonb", "applied jsonb", "materials jsonb", "retired_at", "updated_at"):
    check(f"DDL {col}", col in ddl)
check("DDL 활성 레슨 최소 한 본 CHECK",
      "retired_at IS NOT NULL OR draft IS NOT NULL OR latest IS NOT NULL OR applied IS NOT NULL" in ddl)
check("version은 행 수정 횟수 아님", "행 수정 횟수 아님" in core_review)
check("CP-03 합의 전 0회·담당 R03·R02·R05", "합의 전 자동 재시도 0회 유지" in ledger and '"owners": "R03·R02·R05"' in ledger)
check("CP-10 근거 없는 사실 생성/자동 채움 금지·편집본 직접 사용 금지",
      "근거 없는 사실 생성/자동 채움 금지" in ledger and "편집본 직접 사용 금지" in ledger)
check("C03 적용 우선순위·미입력 구별", "업무 지정값" in cbase and "플랫폼별 적용값" in cbase and "명시 제거" in cbase)
check("기준선: 불명 값 생성 금지·승인 전 확인", "불명 값 생성 금지" in baseline and "승인 전 확인" in baseline)

# ---------------------------------------------------------------- 9. 계산·템플릿
check("200000÷4 = 50000 정수", Fraction(200000, 4) == 50000)
check("100000÷3 비정수", Fraction(100000, 3).denominator != 1)
for tpl in ("홍대입구역 근처 · 온라인(줌)", "총 4회 · 회당 50분"):
    check(f"템플릿 '{tpl}' {len(tpl)}자 ≤ 20 (PROMPIE-P18 Reference)", len(tpl) <= 20 and tpl in doc)
check("50분은 PROMPIE-P18-F07 허용 분에 없음", "50" not in re.findall(r"\d+", by_id["PROMPIE-P18-F07"]["conversion"].split("15/30", 1)[1].split()[0]))

# ---------------------------------------------------------------- 10. 그래프·전이·오류·루프·시험
graph = section(doc, "### 5.2", "### 5.3").split("```mermaid", 1)[1].split("```", 1)[0]
names = {}
for nid, label in re.findall(r"\b([A-Z]{1,2})\[([^\]]+)\]", graph):
    names[nid] = label.split()[0]
for nid, label in re.findall(r"\b([A-Z]{1,2})\(\(([^)]+)\)\)", graph):
    names[nid] = label
edges = {}
dup = []
for src, lab, dst in re.findall(r"\b([A-Z]{1,2})\b(?:\[[^\]]*\]|\(\([^)]*\)\))?\s*-\.?->\|\"?(T\d{2})[^|]*\|\s*([A-Z]{1,2})\b", graph):
    if lab in edges:
        dup.append(lab)
    edges[lab] = (names.get(src, src), names.get(dst, dst))
edge_lines = [l for l in graph.splitlines() if "->" in l]
t_rows = table_rows(section(doc, "### 5.3", "- **완전성 점검"), r"T\d{2}")
tmap = {}
for c in t_rows:
    to = strip_md(c[3]).split()[0]
    tmap[c[0]] = (strip_md(c[1]), to, c[4])
check("그림 선 26 = 라벨 26 = 전이표 26행", len(edge_lines) == len(edges) == len(tmap) == 26 and not dup,
      (len(edge_lines), len(edges), len(tmap), dup))
bad_t = {t: (edges.get(t), tmap[t][:2]) for t in tmap if edges.get(t) != tmap[t][:2]}
check("전이마다 출발·도착 노드가 그림과 같음", not bad_t, bad_t)
check("T01~T26 연속", sorted(tmap) == [f"T{n:02d}" for n in range(1, 27)])
n_rows = table_rows(section(doc, "### 5.1", "### 5.2"), r"N\d{2}")
node_names = {strip_md(c[1]) for c in n_rows}
graph_nodes = set(names.values()) - {"START", "END"}
check("노드 10개 = 그림 노드", len(n_rows) == 10 and node_names == graph_nodes, sorted(node_names ^ graph_nodes))
check("LLM 노드는 llm_generate 1개", [strip_md(c[1]) for c in n_rows if "LLM" in c[3]] == ["llm_generate"])

e_rows = table_rows(section(doc, "### 5.5", "### 5.6"), r"E\d{2}")
emap_doc = {c[0]: c for c in e_rows}
check("오류·예외 E01~E24 24행", sorted(emap_doc) == [f"E{n:02d}" for n in range(1, 25)], sorted(emap_doc))
check("본문 '오류·예외 **24건**'·'루프 **5건**'", "오류·예외 **24건**" in doc and "루프 **5건**" in doc)
l_rows = table_rows(section(doc, "### 5.7", "**공통 안전장치"), r"L\d")
lmap = {c[0]: c for c in l_rows}
check("루프 L1~L5 5행", sorted(lmap) == [f"L{n}" for n in range(1, 6)], sorted(lmap))

tc_rows = table_rows(section(doc, "### 15.1", "### 15.2"), r"(?:EX|CV)-\d{2}")
tcmap = {c[0]: c for c in tc_rows}
ex_n = sum(t.startswith("EX") for t in tcmap)
check("시험 사례 EX 11·CV 31 연속",
      sorted(t for t in tcmap if t.startswith("EX")) == [f"EX-{n:02d}" for n in range(1, 12)]
      and sorted(t for t in tcmap if t.startswith("CV")) == [f"CV-{n:02d}" for n in range(1, 32)], (ex_n, len(tcmap)))
tc_t = set().union(*(set(re.findall(r"T\d{2}", c[4])) for c in tc_rows))
check("시험이 참조한 전이 실재", tc_t <= set(tmap), sorted(tc_t - set(tmap)))
check("전이 26개 모두 시험에 연결", set(tmap) <= tc_t, sorted(set(tmap) - tc_t))
tc_e = set().union(*(expand_codes(c[5], "E") for c in tc_rows))
check("오류 24건 모두 시험에 연결", set(emap_doc) <= tc_e, sorted(set(emap_doc) - tc_e))
tc_l = set().union(*(set(re.findall(r"\bL\d\b", c[5])) for c in tc_rows))
check("루프 5건 모두 시험에 연결", set(lmap) <= tc_l, sorted(set(lmap) - tc_l))

bad_e = []
for eid, c in emap_doc.items():
    for t in re.findall(r"T\d{2}", c[2]):
        if t not in tmap or eid not in expand_codes(tmap[t][2], "E"):
            bad_e.append((eid, t))
    for tc in re.findall(r"(?:EX|CV)-\d{2}", c[6]):
        if tc not in tcmap or eid not in expand_codes(tcmap[tc][5], "E"):
            bad_e.append((eid, tc))
check("오류표의 전이·시험이 서로 가리킴", not bad_e, bad_e)
bad_t2 = [(t, e) for t, v in tmap.items() for e in expand_codes(v[2], "E") if e not in emap_doc]
check("전이표의 오류 ID 실재", not bad_t2, bad_t2)
bad_l = []
for lid, c in lmap.items():
    for t in re.findall(r"T\d{2}", c[2]):
        if t not in tmap:
            bad_l.append((lid, t))
    for tc in re.findall(r"(?:EX|CV)-\d{2}", c[8]):
        if tc not in tcmap or lid not in re.findall(r"\bL\d\b", tcmap[tc][5]):
            bad_l.append((lid, tc))
check("루프표의 전이·시험이 서로 가리킴", not bad_l, bad_l)
check("루프 상한 합의 전 0 (L1~L3)", all(strip_md(lmap[f"L{n}"][5]) == "0" for n in (1, 2, 3)))
loopg = section(doc, "### 5.6", "### 5.7")
check("루프 그림에 L1~L5", all(f"L{n}" in loopg for n in range(1, 6)))
errg = section(doc, "### 5.4", "### 5.5")
check("오류 흐름 그림이 E01~E24를 모두 덮음", expand_codes(errg, "E") == set(emap_doc), sorted(set(emap_doc) - expand_codes(errg, "E")))
check("v0.1 대비 노드 15→10·전이 31→26 표기", "노드 15 → 10, 전이 31 → 26" in doc)

# ---------------------------------------------------------------- 11. 팀원 문서 인용 (고정 blob)
blobs = {}
for k, sha in BLOB.items():
    out, err = git("cat-file", "-p", sha)
    blobs[k] = out
    check(f"{k} blob {sha[:8]} 읽기", out is not None, err)
quotes = {
    "R03": ["기존 `{lesson_id, latest_digest, lesson_updated_at, platform_id, reference_digest, rules_blob}` 유지",
            "KMONG-P07-F02~F04 hold_locator/binding=null 유지", "기본 STALE + 새 기준 재검증",
            "R04 D-02, R05 Q05를 반영하여 합의 전 자동 재시도·재생성·재추론·쓰기 재발행은 0회",
            "근거 없는 의미 반복 0회", "R03은 보완 우선순위만 조정, 관측 없이 규격 변경 확정 금지",
            "ABSENT는 빈 값/삭제 아님", "자동 재실행 금지", "DISPLAY_ONLY_VERIFIED",
            "platform_id, operation_scope, reference_ref/payload, revision_id, reference_digest, generation, validation_status, adoption_status, admission_status",
            "CANDIDATE_VALIDATED, SAVED_INACTIVE, ACTIVATION_CHECKING, ACTIVE_CONFIRMED, ROLLBACK_CONFIRMED, ADMISSION_BLOCKED, UNKNOWN",
            "field_id, platform_id, operation, ref revision/digest, rules_blob, issue_code, evidence/ref, frequency",
            "READY_FOR_APPROVAL도 승인이 아님"],
    "R05": ["R04 · TASK-073 · Q04", "ABSENT 필드는 전체 폼 저장 과정에서도 기존 값을 보존한다",
            "기존의 선택적 설명 AI는 코드 템플릿과 비교한 뒤 기본 흐름에서 제외했다", "| V18 |"],
    "R01_IO": ["Q10", "Q12", "G03"],
    "R01_MOD": ["P2", "D2", "D3", "L6"],
    "MEET": ["에이전트를 몇 개 둘지는 미정"],
}
for k, qs in quotes.items():
    for q in qs:
        check(f"인용 {k}: {q[:40]}", blobs[k] is not None and q in blobs[k])

# GitHub 고정 링크: 커밋에 파일이 있고 blob이 고정값과 같음
want_blob = {"R03": BLOB["R03"], "R05": BLOB["R05"], "REQUEST-WORK-IO": BLOB["R01_IO"]}
for commit, path in re.findall(r"https://github\.com/ik-e/chaja-you/blob/([0-9a-f]{40})/([^)\s#]+)", doc):
    path = unquote(path)
    out, err = git("rev-parse", f"{commit}:{path}")
    sha = (out or "").strip()
    expect = next((v for k, v in want_blob.items() if k in path), None)
    check(f"고정 링크 {commit[:8]}:{Path(path).name}", out is not None and (expect is None or sha == expect), err or sha)

# 상대 링크: 작업 트리 또는 기준 main에 실재
for link in sorted(set(re.findall(r"\]\(((?!https?://|#)[^)]+)\)", doc))):
    target = (DOC.parent / unquote(link.split("#", 1)[0])).resolve()
    try:
        rel = target.relative_to(ROOT).as_posix()
    except ValueError:
        check(f"상대 링크 {link}", False, "저장소 밖")
        continue
    ok_local = target.exists()
    ok_main = ok_local or git("cat-file", "-e", f"{MAIN_REF}:{rel}")[0] is not None
    check(f"상대 링크 {Path(rel).name}" + ("" if ok_local else " (main에만 있음)"), ok_main, rel)

passed = sum(ok for _, ok, _ in results)
for name, ok, detail in results:
    print(f"{'PASS' if ok else 'FAIL'}  {unicodedata.normalize('NFC', name)}" + ("" if ok else f"  -> {detail}"))
print(f"\n합계: {passed}/{len(results)} PASS")
sys.exit(0 if passed == len(results) else 1)
