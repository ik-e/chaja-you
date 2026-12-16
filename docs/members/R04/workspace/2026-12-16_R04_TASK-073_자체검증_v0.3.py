#!/usr/bin/env python3
"""TASK-073 A2 논리 설계서 v0.3 자체 검증 (R04, 표준 라이브러리만 사용).

설계서 v0.3의 수치·규칙 ID·레슨 경로·흐름도/전이표·예외/루프/시험 연결·항목 상태·합성 Reference·
A1 보존·팀원 문서 인용이 원본(DB V10, 변환 규칙, Reference V06.3 후보 7개와 스키마, 실행 주체 JSON,
팀원 문서 고정 blob)과 일치하는지 대조한다. 어떤 파일도 수정하지 않는다.

실행: python3 docs/members/R04/workspace/2026-12-16_R04_TASK-073_자체검증_v0.3.py
변이 시험: --doc 로 고친 사본을 넣어 FAIL이 나는지 확인한다.
"""
import argparse
import html
import json
import re
import subprocess
import sys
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
GUIDE = ROOT / ("docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/"
                "Lecture/FinalProject/Doc/Step3/단일에이전트_상태전이그래프_설계서_가이드.html")
PLATFORMS = ["kmong", "taling", "soomgo", "prompie", "mule", "hiphopplaya", "hiphople"]
KO = {"크몽": "kmong", "탈잉": "taling", "숨고": "soomgo", "프람피": "prompie", "뮬": "mule",
      "힙합플레이야": "hiphopplaya", "힙합LE": "hiphople"}
# 팀원·팀장 문서는 이후 갱신될 수 있으므로 blob으로 고정해 대조한다
BLOB = {
    "HRESP": "18650f4ded508ea15b78f1a4430247eeb9cb02fd",
    "R03": "607f3a32219cf82882709073c64797112a0f8a56",
    "R05": "ed09267f38d61dd81f05c9dc3545155f13a98b68",
    "R01_IO": "15b7c278fb2b370b15faf7f7b368eb27fb262f5f",
}
MAIN_REF = "38f7731a3388af62f081e94186ed690f37d398d4"
# A1 설계 보존 확인용: main에 올라간 v0.1·v0.2 설계서 blob
A1_KEEP = {
    "2026-12-16_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.1.md": "97f96f1491186d46424a1bf5e2e57da7faf6e611",
    "2026-12-16_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.2.md": "3f419a51bcf91102c557f999d1999e28f1beb8be",
}
STATUSES = {"READY", "NEEDS_INPUT", "NEEDS_CONFIRM", "CONFLICT", "ABSENT", "HOLD", "NOT_CONVERTED"}

ap = argparse.ArgumentParser()
ap.add_argument("--doc", default=str(WS / "2026-12-16_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.3.md"))
args = ap.parse_args()
DOC = Path(args.doc)
EXE = WS / "2026-12-16_R04_TASK-073_변환규칙별_실행주체_v0.2.json"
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
    # "E18~E22", "E01·E02" 등 범위 표기를 펼친다
    found = set()
    for a, b in re.findall(rf"{prefix}(\d+)~{prefix}(\d+)", text):
        found |= {f"{prefix}{n:02d}" for n in range(int(a), int(b) + 1)}
    found |= {f"{prefix}{n}" for n in re.findall(rf"\b{prefix}(\d{{2}})\b", text)}
    return found


def strip_md(cell):
    return re.sub(r"[`*]", "", cell).strip()


# ---------------------------------------------------------------- 최소 JSON Schema 검사기
# 외부 패키지 없이 Reference V06.3 스키마가 실제로 쓰는 키워드만 지원한다 (지원 밖 키워드는 오류로 보고)
SUPPORTED = {"$ref", "$schema", "$defs", "title", "type", "enum", "const", "pattern", "minLength", "maxLength",
             "minimum", "exclusiveMinimum", "properties", "required", "additionalProperties", "items", "minItems",
             "uniqueItems", "contains", "anyOf", "oneOf", "allOf", "not", "if", "then", "else", "dependentRequired"}


def jtype(v):
    if v is None:
        return {"null"}
    if isinstance(v, bool):
        return {"boolean"}
    if isinstance(v, int):
        return {"integer", "number"}
    if isinstance(v, float):
        return {"number"} | ({"integer"} if v.is_integer() else set())
    if isinstance(v, str):
        return {"string"}
    if isinstance(v, list):
        return {"array"}
    return {"object"} if isinstance(v, dict) else set()


def validate(inst, sch, root, path="$"):
    errs = []
    unknown = set(sch) - SUPPORTED
    if unknown:
        return [f"{path}: 지원하지 않는 키워드 {sorted(unknown)}"]
    if "$ref" in sch:
        errs += validate(inst, root["$defs"][sch["$ref"].split("/")[-1]], root, path)
    if "type" in sch:
        want = {sch["type"]} if isinstance(sch["type"], str) else set(sch["type"])
        if not (jtype(inst) & want):
            return errs + [f"{path}: type {sorted(want)}"]
    if "enum" in sch and inst not in sch["enum"]:
        errs.append(f"{path}: enum")
    if "const" in sch and inst != sch["const"]:
        errs.append(f"{path}: const {sch['const']}")
    if isinstance(inst, str):
        if len(inst) < sch.get("minLength", 0) or len(inst) > sch.get("maxLength", 10 ** 9):
            errs.append(f"{path}: length")
        if "pattern" in sch and not re.search(sch["pattern"], inst):
            errs.append(f"{path}: pattern")
    if "integer" in jtype(inst) or "number" in jtype(inst):
        if "minimum" in sch and inst < sch["minimum"]:
            errs.append(f"{path}: minimum")
        if "exclusiveMinimum" in sch and inst <= sch["exclusiveMinimum"]:
            errs.append(f"{path}: exclusiveMinimum")
    if isinstance(inst, dict):
        for k in sch.get("required", []):
            if k not in inst:
                errs.append(f"{path}: required {k}")
        props = sch.get("properties", {})
        for k, v in inst.items():
            if k in props:
                errs += validate(v, props[k], root, f"{path}.{k}")
            elif sch.get("additionalProperties") is False:
                errs.append(f"{path}: 추가 속성 {k}")
        for k, deps in sch.get("dependentRequired", {}).items():
            if k in inst and any(d not in inst for d in deps):
                errs.append(f"{path}: dependentRequired {k}")
    if isinstance(inst, list):
        if len(inst) < sch.get("minItems", 0):
            errs.append(f"{path}: minItems")
        if sch.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in inst}) != len(inst):
            errs.append(f"{path}: uniqueItems")
        if "items" in sch:
            for i, v in enumerate(inst):
                errs += validate(v, sch["items"], root, f"{path}[{i}]")
        if "contains" in sch and not any(not validate(v, sch["contains"], root) for v in inst):
            errs.append(f"{path}: contains")
    if "allOf" in sch:
        for s in sch["allOf"]:
            errs += validate(inst, s, root, path)
    if "anyOf" in sch and all(validate(inst, s, root, path) for s in sch["anyOf"]):
        errs.append(f"{path}: anyOf")
    if "oneOf" in sch and sum(not validate(inst, s, root, path) for s in sch["oneOf"]) != 1:
        errs.append(f"{path}: oneOf")
    if "not" in sch and not validate(inst, sch["not"], root, path):
        errs.append(f"{path}: not")
    if "if" in sch:
        branch = sch.get("then") if not validate(inst, sch["if"], root, path) else sch.get("else")
        if branch:
            errs += validate(inst, branch, root, path)
    return errs


doc = read_text(DOC)
rules = load_json(V10 / "conversion-rules.json")["rules"]
by_id = {r["field_id"]: r for r in rules}
schema = load_json(V10 / "json-values.schema.json")["$defs"]
refroot = load_json(REFDIR / "reference.v06.3.schema.json")
refschema = refroot["$defs"]
exe = load_json(EXE)
exe01 = load_json(EXE01)
cands = {p: load_json(REFDIR / f"{p}.candidate.json") for p in PLATFORMS}
ddl = read_text(V10 / "schema.sql")
ledger = read_text(POLICY / "common-policy-ledger.json")
cbase = read_text(POLICY / "common-design-baseline.json")
baseline = read_text(BASELINE)
guide = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", read_text(GUIDE))))

# ---------------------------------------------------------------- 1. 범위: A2 집중·A1 보존
check("검토 1~5와 build_requests 검토 절 존재",
      all(f"[검토 {n}]" in doc for n in range(1, 6)) and "## 9. `build_requests` 필요성 검토" in doc)
# A2 설계 본문(§2~§12)만 본다. §1(A1 보존 위치)·§13(변이 시험 설명)은 A1 용어를 언급할 수 있다
body = section(doc, "## 2. 모듈 정의", "## 13. 자체 검증 결과")
check("A2 본문(§2~§12)에 EXTRACT 모드 없음", body and not re.search(r"\bEXTRACT\b", body),
      re.findall(r".{0,20}\bEXTRACT\b.{0,20}", body)[:3])
for name, sha in A1_KEEP.items():
    out, err = git("hash-object", str(WS / name))
    check(f"A1 보존: {name[-30:]} 가 main 보존본과 같음", out is not None and out.strip() == sha, err or (out or "").strip())
v01 = read_text(WS / list(A1_KEEP)[0])
v02 = read_text(WS / list(A1_KEEP)[1])
check("A1 보존 위치: v0.1 §6·§9.1·EX-08", "## 6. A1 추출·구조화 에이전트 (F03)" in v01 and "### 9.1 A1 요청·결과" in v01
      and "| EX-08 |" in v01)
check("A1 보존 위치: v0.2 §12.2·①·EX-11·E19·T21", "### 12.2 `EXTRACT` 요청·결과" in v02 and "**① `EXTRACT`**" in v02
      and "| EX-11 |" in v02 and "| E19 |" in v02 and "| T21 | `validate` | `give_up`: `EXTRACT`" in v02)

# ---------------------------------------------------------------- 2. 실행 주체 v0.2 (v0.3에서도 사용)
erows = exe["rules"]
emap = {x["field_id"]: x for x in erows}
e01 = {x["field_id"]: x["executor"] for x in exe01["rules"]}
ec = Counter(x["executor"] for x in erows)
eb = Counter(x["executor"] for x in erows if by_id[x["field_id"]]["reference"]["binding"] is not None)
check("규칙 199개·실행 주체 1:1", len(rules) == 199 and sorted(emap) == sorted(by_id))
check("CODE 110·AI 25·USER 54·HOLD 4·ACTION 6",
      ec == Counter({"CODE": 110, "AI_ASSIST": 25, "USER": 54, "HOLD": 4, "ACTION": 6}), dict(ec))
check("바인딩 있음 CODE 27·AI 5·USER 17·HOLD 1·ACTION 1",
      eb == Counter({"CODE": 27, "AI_ASSIST": 5, "USER": 17, "HOLD": 1, "ACTION": 1}), dict(eb))
GROUP = {"서술 본문": "COMPOSE_TEMPLATE", "기간·횟수 단문": "PERIOD_TEMPLATE", "장소 단문": "PLACE_TEMPLATE",
         "대상자": "AUDIENCE_COPY", "크몽 추가 판매 구성": "KMONG_OPTION_USER", "경력 분류": "CREDENTIAL_CLASSIFY",
         "카테고리 선택": "CATEGORY_SELECT", "목적·수준": "PURPOSE_LEVEL", "FAQ 질문·답변": "FAQ_PAIR",
         "공지·가격 참고 선별": "NOTICE_SELECT", "서비스 요약": "SUMMARY"}
g_rows = [r for r in table_rows(section(doc, "### 4.3", "### 4.4"), r"[^|]+") if r[0] in GROUP]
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
x_rows = {strip_md(c[0]): c for c in table_rows(section(doc, "### 4.5", "## 5."), r"`(?:CODE|AI_ASSIST|USER|HOLD|ACTION)`")}
e01c = Counter(e01.values())
check("§4.5 실행 주체 표", len(x_rows) == 5 and all(
    int(strip_md(c[1])) == e01c[k] and int(strip_md(c[2])) == ec[k] and int(strip_md(c[3])) == eb[k] for k, c in x_rows.items()))
ai01 = Counter(by_id[f]["platform"] for f, e in e01.items() if e == "AI_ASSIST")
ai02 = Counter(x["platform"] for x in erows if x["executor"] == "AI_ASSIST")
pl = {KO[n]: (int(a), int(b)) for n, a, b in re.findall(
    r"(크몽|프람피|탈잉|숨고|뮬|힙합플레이야|힙합LE) (\d+) → (\d+)", section(doc, "### 4.5", "## 5."))}
check("§4.5 플랫폼별 AI v0.1→v0.2", pl == {p: (ai01[p], ai02[p]) for p in PLATFORMS}, pl)


def input_action(rule):
    b = rule["reference"]["binding"]
    if not b:
        return None
    for pg in cands[rule["platform"]]:
        if pg["page_url"] != b["page_url"]:
            continue
        for it in pg.get("items") or []:
            if (it["locator"].get("fixed") or it["locator"].get("pattern")) == b["locator"]:
                acts = [a for a in it.get("actions") or [] if a["type"] == "INPUT"]
                return acts[0] if acts else None
    return None


def cons(fid, kind):
    a = input_action(by_id[fid]) or {}
    return [c["value"] for c in a.get("constraints") or [] if c["kind"] == kind]


def choices(rule):
    v = cons(rule["field_id"], "value_choices")
    return [x.get("label") for x in v[0]["values"]] if v else None


cat_no_list = [f for f, x in emap.items() if x.get("group") == "CATEGORY_SELECT" and choices(by_id[f]) is None]
check("실제 AI 대상 18", ec["AI_ASSIST"] - len(cat_no_list) == 18 and "실제 AI 대상은 18개다" in doc)

# ---------------------------------------------------------------- 3. field_id·규칙·실제 제약 인용
doc_ids = set(re.findall(r"\b[A-Z]+-P[\d.]*\d-F\d+\b", doc)) | set(expand_ids(doc))
missing = sorted(i for i in doc_ids if i not in by_id)
check(f"문서 field_id {len(doc_ids)}개 실재", not missing, missing)
claims = [
    ("KMONG-P05-F04 미바인딩", by_id["KMONG-P05-F04"]["reference"]["binding"] is None),
    ("KMONG-P08.3.1-F17 HOLD", by_id["KMONG-P08.3.1-F17"]["mode"] == "HOLD"),
    ("KMONG-P08.3-F01 USER·미바인딩", emap["KMONG-P08.3-F01"]["executor"] == "USER"
     and by_id["KMONG-P08.3-F01"]["reference"]["binding"] is None),
    ("KMONG-P08.4-F01 CODE·수정 화면 바인딩", emap["KMONG-P08.4-F01"]["executor"] == "CODE"
     and "/edit/" in by_id["KMONG-P08.4-F01"]["reference"]["binding"]["page_url"]),
    ("KMONG-P08.4-F01 < ` 금지", cons("KMONG-P08.4-F01", "string_forbidden") == [{"match": "contains", "values": ["<", "`"]}]),
    ("KMONG-P08.5-F04 min 20", cons("KMONG-P08.5-F04", "string_length") == [{"min": 20, "max": 500}]),
    ("MULE-P04-F05 0504 prefix 금지", cons("MULE-P04-F05", "string_forbidden") == [{"match": "prefix", "values": ["0504"]}]),
    ("HIPHOPPLAYA-P05.1-F08 max 30 days", cons("HIPHOPPLAYA-P05.1-F08", "number_limits") == [{"max": 30, "unit": "days"}]),
    ("HIPHOPLE-P05-F03 10MB·20MB", cons("HIPHOPLE-P05-F03", "file_size") == [{"each_max": 10, "total_max": 20, "unit": "MB"}]),
    ("HIPHOPLE-P05-F01 1~250자", cons("HIPHOPLE-P05-F01", "string_length") == [{"min": 1, "max": 250}]),
    ("PROMPIE-P18-F01~F05 max 20", all(cons(f"PROMPIE-P18-F0{n}", "string_length") == [{"max": 20}] for n in range(1, 6))),
    ("PROMPIE-P18-F04 value_required", cons("PROMPIE-P18-F04", "value_required") == [True]),
    ("PROMPIE-P18-F05 CODE 템플릿", emap["PROMPIE-P18-F05"]["executor"] == "CODE" and emap["PROMPIE-P18-F05"].get("group") == "PERIOD_TEMPLATE"),
    ("PROMPIE-P18-F08 EXACT_PRICE·미바인딩", by_id["PROMPIE-P18-F08"]["mode"] == "EXACT_PRICE"
     and by_id["PROMPIE-P18-F08"]["reference"]["binding"] is None),
    ("PROMPIE-P18-F10 max 10000", cons("PROMPIE-P18-F10", "string_length") == [{"max": 10000}]),
    ("PROMPIE-P15-F01 허용 6개·음악", (choices(by_id["PROMPIE-P15-F01"]) or []).count("음악") == 1
     and len(choices(by_id["PROMPIE-P15-F01"])) == 6),
    ("MULE-P04-F01 허용 목록", choices(by_id["MULE-P04-F01"]) is not None),
    ("PROMPIE-P18-F06 private", "private" in json.dumps(cons("PROMPIE-P18-F06", "value_choices"))),
    ("PROMPIE-P18-F07 허용 분·기본 60분 금지", "15/30/45/60/90" in by_id["PROMPIE-P18-F07"]["conversion"]
     and "기본 60분" in by_id["PROMPIE-P18-F07"]["conversion"]),
    ("PROMPIE-P19.4-F01 10자", "10자" in by_id["PROMPIE-P19.4-F01"]["conversion"]),
    ("TALING-P06.6-F01 선택 필드", "선택 필드" in by_id["TALING-P06.6-F01"]["conversion"]),
    ("KMONG-P08.2.1-F06 토큰 금지", "토큰" in by_id["KMONG-P08.2.1-F06"]["conversion"]),
    ("PROMPIE-P14-F01 학력", by_id["PROMPIE-P14-F01"]["field"] == "학력"),
    ("PROMPIE-P18-F02 바인딩 있음", by_id["PROMPIE-P18-F02"]["reference"]["binding"] is not None),
    ("KMONG-P07-F02 미바인딩", by_id["KMONG-P07-F02"]["reference"]["binding"] is None),
    ("따라가기: PROMPIE-P18-F02·F03 Reference 필수", all(cons(f, "value_required") == [True] for f in ("PROMPIE-P18-F02", "PROMPIE-P18-F03"))),
    ("따라가기: PROMPIE-P17-F02·F03·P19-F02·P20-F01 필수 여부 모름 (미바인딩·규칙 문구에 선택 없음)",
     all(by_id[f]["reference"]["binding"] is None and "선택 필드" not in by_id[f]["conversion"]
         for f in ("PROMPIE-P17-F02", "PROMPIE-P17-F03", "PROMPIE-P19-F02", "PROMPIE-P20-F01"))),
    ("규칙 admission 전부 REVIEW_ONLY_NO_EXTERNAL_WRITE", {r.get("admission") for r in rules} == {"REVIEW_ONLY_NO_EXTERNAL_WRITE"}),
]
for name, ok in claims:
    check(f"인용: {name}", ok)
bp = Counter(x["executor"] for x in erows if x["platform"] == "prompie")
pr_left = [f for f, x in emap.items() if x["platform"] == "prompie" and x["executor"] == "AI_ASSIST"
           and x["group"] != "CREDENTIAL_CLASSIFY" and not (x["group"] == "CATEGORY_SELECT" and choices(by_id[f]) is None)]
check("따라가기: 규칙 52·CODE 35·USER 6·AI 11·AI 대상 7",
      sum(r["platform"] == "prompie" for r in rules) == 52 and (bp["CODE"], bp["USER"], bp["AI_ASSIST"]) == (35, 6, 11)
      and len(pr_left) == 7 and "CODE 35 · USER 6 · AI 11" in doc and "AI 대상 7개 남음" in doc, sorted(pr_left))


# ---------------------------------------------------------------- 4. V09 경로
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
check(f"레슨 경로 {len(paths)}개 V09 실재", paths and all(resolve(p) for p in paths), [p for p in paths if not resolve(p)])
pointers = set(re.findall(r"`(/(?:latest|draft)/[a-z_/0-9]+)`", doc))
target_re = re.compile(schema["Lesson_MaterialTarget"]["pattern"])
check(f"JSON pointer {len(pointers)}개", all(target_re.match(p) and resolve(".".join(x for x in p.split("/")[2:] if not x.isdigit())) for p in pointers))
fields = ["class_count", "minutes_per_class", "amount", "price_time_unit", "online_meeting_place", "region", "summary", "type"]
all_props = {k for d in schema.values() if isinstance(d, dict) for k in d.get("properties", {})}
check("필드명 V09 실재", all(f in all_props for f in fields))

# ---------------------------------------------------------------- 5. Reference: 제약 11종·실제 사용·합성 Reference
kinds = {o["properties"]["kind"]["const"] for o in refschema["constraint"]["oneOf"]}
KINDS11 = {"value_required", "string_length", "number_limits", "array_count", "value_choices", "string_format",
           "string_allowed", "string_forbidden", "file_formats", "file_size", "file_dimensions"}
check("제약 정확히 11종", kinds == KINDS11)
k_rows = {strip_md(c[0]): c for c in table_rows(section(doc, "### 6.2", "### 6.3"), r"`[a-z_]+`")}
check("§6.2 제약 11행 = 스키마 11종", set(k_rows) == KINDS11, sorted(set(k_rows) ^ KINDS11))
used = Counter(c["kind"] for p in PLATFORMS for pg in cands[p] for it in pg.get("items") or []
               for a in it.get("actions") or [] for c in a.get("constraints") or [])
unused = KINDS11 - set(used)
check("실제 데이터에 없는 제약 5종", unused == {"array_count", "string_format", "string_allowed", "file_formats", "file_dimensions"},
      sorted(unused))
check("§6.2 '없음 → SV' 표기 = 실제 미사용 종류",
      {k for k, c in k_rows.items() if c[4].startswith("없음")} == unused)
cand_errs = {p: validate(cands[p], refroot, refroot) for p in PLATFORMS}
check("검사기 자체 확인: 후보 7개가 V06.3 스키마 통과", not any(cand_errs.values()), {p: e[:2] for p, e in cand_errs.items() if e})
syn_block = section(doc, "### 11.3", "## 12.").split("```json", 1)
try:
    synthetic = json.loads(syn_block[1].split("```", 1)[0]) if len(syn_block) == 2 else None
except json.JSONDecodeError as exc:
    synthetic = None
    check("합성 Reference JSON 파싱", False, str(exc))
check("합성 Reference가 V06.3 스키마 통과", synthetic is not None and not validate(synthetic, refroot, refroot),
      validate(synthetic, refroot, refroot)[:3] if synthetic is not None else "없음")
syn_kinds = {c["kind"] for pg in synthetic or [] for it in pg["items"] for a in it["actions"] for c in a.get("constraints") or []}
syn_when = sum("when" in c for pg in synthetic or [] for it in pg["items"] for a in it["actions"] for c in a.get("constraints") or [])
check("합성 Reference가 미사용 5종과 when을 덮음", unused <= syn_kinds and syn_when >= 1, (sorted(unused - syn_kinds), syn_when))
bad_syn = dict(synthetic[0]) if synthetic else {}
if bad_syn:
    bad_syn = json.loads(json.dumps(synthetic))
    bad_syn[0]["items"][1]["actions"][0]["constraints"][0]["value"] = {"maximum": 5}
check("검사기 자체 확인: 잘못된 합성(키 오타)은 실패", bool(bad_syn) and bool(validate(bad_syn, refroot, refroot)))


# ---------------------------------------------------------------- 6. Reference 대입 RV·플랫폼 표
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
    "RV-06": sum(a.get("effect") is not None for a in allacts),
    "RV-07": sum(count_key(cands[p], "when") for p in PLATFORMS),
    "RV-08": len(rules),
    "RV-09": len(bound),
    "RV-10": sum((ia[r["field_id"]] or {}).get("value_type") is not None for r in bound),
    "RV-11": sum(ia[r["field_id"]] is not None and ia[r["field_id"]].get("constraints") is not None for r in bound),
    "RV-12": sum(full(r) for r in bound),
    "RV-13": sum(choices(r) is not None for r in bound),
    "RV-14": kinds_b["create"], "RV-15": kinds_b["edit"], "RV-16": kinds_b["shared"],
    "RV-17": sum("NOT_EXECUTABLE" not in (r["reference"]["binding"].get("review_status") or "") for r in bound),
}
rv_doc = {c[0]: int(c[2]) for c in table_rows(section(doc, "### 5.6", "## 6."), r"RV-\d{2}")}
check("RV 17행", sorted(rv_doc) == sorted(rv))
for k in sorted(rv):
    check(f"{k} = {rv[k]}", rv_doc.get(k) == rv[k], (rv_doc.get(k), rv[k]))
p_rows = [c for c in table_rows(section(doc, "### 5.6", "## 6."), r"[^|*]+") if c[0] in KO]
check("플랫폼 7행", len(p_rows) == 7)
for c in p_rows:
    p = KO[c[0]]
    pr = [r for r in rules if r["platform"] == p]
    pb = [r for r in pr if r["reference"]["binding"] is not None]
    pk = Counter(page_kind(r["reference"]["binding"]["page_url"]) for r in pb)
    want = [str(len(pr)), str(len(pb)), str(sum(full(r) for r in pb)), str(sum(choices(r) is not None for r in pb)),
            f"{pk['create']} · {pk['edit']} · {pk['shared']}", f"{ai01[p]} → {ai02[p]}"]
    check(f"플랫폼 {c[0]}", c[1:7] == want, (c[1:7], want))
check("R-01~R-03 수치", (len(rules) - len(bound), rv["RV-09"] - rv["RV-10"], rv["RV-09"] - rv["RV-11"]) == (148, 5, 23)
      and "148/199" in doc and "51 중 5개" in doc and "51 중 23개" in doc)

# ---------------------------------------------------------------- 7. 흐름도·전이표·단계
graph = section(doc, "### 8.2", "### 8.3").split("```mermaid", 1)[1].split("```", 1)[0]
names = {nid: label.split()[0] for nid, label in re.findall(r"\b([A-Z][A-Z0-9]?)\[([^\]]+)\]", graph)}
names.update({nid: label for nid, label in re.findall(r"\b([A-Z][A-Z0-9]?)\(\(([^)]+)\)\)", graph)})
edges, dup = {}, []
for src, lab, dst in re.findall(r"\b([A-Z][A-Z0-9]?)\b(?:\[[^\]]*\]|\(\([^)]*\)\))?\s*-\.?->\|\"?(T\d{2})[^|]*\|\s*([A-Z][A-Z0-9]?)\b", graph):
    dup += [lab] if lab in edges else []
    edges[lab] = (names.get(src, src), names.get(dst, dst))
edge_lines = [l for l in graph.splitlines() if "->" in l]
tmap = {c[0]: (strip_md(c[1]).split()[0], strip_md(c[3]).split()[0], c[4])
        for c in table_rows(section(doc, "### 8.3", "- **완전성 점검"), r"T\d{2}")}
check("그림 선 19 = 라벨 19 = 전이표 19행", len(edge_lines) == len(edges) == len(tmap) == 19 and not dup,
      (len(edge_lines), len(edges), len(tmap), dup))
bad_t = {t: (edges.get(t), tmap[t][:2]) for t in tmap if edges.get(t) != tmap[t][:2]}
check("전이마다 출발·도착이 그림과 같음", not bad_t, bad_t)
check("T01~T19 연속", sorted(tmap) == [f"T{n:02d}" for n in range(1, 20)])
s_rows = table_rows(section(doc, "### 8.1", "### 8.2"), r"S\d")
check("단계 S1~S8 = 그림 단계", [c[0] for c in s_rows] == [f"S{n}" for n in range(1, 9)]
      and set(names.values()) - {"START", "END"} == {c[0] for c in s_rows})
check("LLM 단계는 S5 하나", [c[0] for c in s_rows if "LLM" in c[2]] == ["S5"])
check("흐름도·단계표에 build_requests 없음", "build_requests" not in graph and "build_requests" not in section(doc, "### 8.1", "- v0.2 대비"))
check("변경 표기: 단계 10 → 8, 전이 26 → 19", "단계 10 → 8, 전이 26 → 19" in doc)

# ---------------------------------------------------------------- 8. 예외·분류·루프·시험 연결
e_rows = {c[0]: c for c in table_rows(section(doc, "### 7.2", "### 7.3"), r"E\d{2}")}
check("예외 E01~E30", sorted(e_rows) == [f"E{n:02d}" for n in range(1, 31)], sorted(e_rows))
cats = table_rows(section(doc, "### 7.1", "### 7.2"), r"[^|]+")
cats = [c for c in cats if re.search(r"E\d{2}", c[-1])]
cat_sets = [(c[0], expand_codes(c[-1], "E")) for c in cats]
union = set().union(*(s for _, s in cat_sets)) if cat_sets else set()
check("분류 6개가 E01~E30을 겹치지 않게 나눔", len(cat_sets) == 6 and union == set(e_rows)
      and sum(len(s) for _, s in cat_sets) == 30)
bad_cat = [(e, cname) for cname, s in cat_sets for e in s if e in e_rows and e_rows[e][1] not in cname]
check("예외표 분류 = 분류표", not bad_cat, bad_cat)
check("오류 흐름 그림이 E01~E30을 덮음", expand_codes(section(doc, "### 7.3", "### 7.4"), "E") == set(e_rows))
l_rows = {c[0]: c for c in table_rows(section(doc, "### 8.6", "- **공통 안전장치"), r"L\d")}
check("루프 L1~L5", sorted(l_rows) == [f"L{n}" for n in range(1, 6)])
check("루프 그림에 L1~L5", all(f"L{n}" in section(doc, "### 8.6", "| ID | 루프") for n in range(1, 6)))
check("합의 전 루프 상한 0 (L1~L3)", all(strip_md(l_rows[f"L{n}"][5]) == "0" for n in (1, 2, 3)))
tc = {c[0]: c for c in table_rows(section(doc, "### 11.2", "### 11.3"), r"(?:CV|SV)-\d{2}")}
check("시험 CV-01~CV-41·SV-01~SV-07",
      sorted(t for t in tc if t.startswith("CV")) == [f"CV-{n:02d}" for n in range(1, 42)]
      and sorted(t for t in tc if t.startswith("SV")) == [f"SV-{n:02d}" for n in range(1, 8)])
check("합성 사례 구분 = '합성'", all(tc[t][1] == "합성" for t in tc if t.startswith("SV")))
check("본문 수치: 48건(41+7)·예외 30·루프 5",
      "시험 사례 48건: 실제 데이터 41건 + 스키마 기반 합성 7건" in doc and "예외 30건과 루프 5건" in doc)
tc_t = set().union(*(set(re.findall(r"T\d{2}", c[4])) for c in tc.values()))
check("시험 전이 참조 실재", tc_t <= set(tmap), sorted(tc_t - set(tmap)))
check("전이 19개 모두 시험에 연결", set(tmap) <= tc_t, sorted(set(tmap) - tc_t))
tc_e = set().union(*(expand_codes(c[5], "E") for c in tc.values()))
check("예외 30건 모두 시험에 연결", set(e_rows) <= tc_e, sorted(set(e_rows) - tc_e))
check("루프 5건 모두 시험에 연결", set(l_rows) <= set().union(*(set(re.findall(r"\bL\d\b", c[5])) for c in tc.values())))
bad = []
for eid, c in e_rows.items():
    for t in re.findall(r"T\d{2}", c[3]):
        if t not in tmap or eid not in expand_codes(tmap[t][2], "E"):
            bad.append((eid, t))
    for t in re.findall(r"(?:CV|SV)-\d{2}", c[7]):
        if t not in tc or eid not in expand_codes(tc[t][5], "E"):
            bad.append((eid, t))
check("예외표의 전이·시험이 서로 가리킴", not bad, bad)
check("전이표의 예외 ID 실재", all(e in e_rows for v in tmap.values() for e in expand_codes(v[2], "E")))
bad_l = [(lid, x) for lid, c in l_rows.items() for x in re.findall(r"T\d{2}", c[2]) if x not in tmap]
bad_l += [(lid, x) for lid, c in l_rows.items() for x in re.findall(r"(?:CV|SV)-\d{2}", c[8])
          if x not in tc or lid not in re.findall(r"\bL\d\b", tc[x][5])]
check("루프표의 전이·시험이 서로 가리킴", not bad_l, bad_l)

# ---------------------------------------------------------------- 9. 항목 상태·준비 상태·미확정 정보
item_graph = section(doc, "### 8.4", "| # | 현재").split("```mermaid", 1)[1].split("```", 1)[0]
graph_status = {lab for _, lab in re.findall(r"\b([A-Z]{1,5})\[([A-Z_]+)\]", item_graph)}
check("항목 상태 그림의 상태 = 7종", graph_status == STATUSES, sorted(graph_status ^ STATUSES))
i_rows = table_rows(section(doc, "### 8.4", "### 8.5"), r"I\d{2}")
i_status = {re.findall(r"`([A-Z_]+)`", c[3])[0] for c in i_rows}
check("항목 상태표 I01~I11이 7종을 모두 다룸", [c[0] for c in i_rows] == [f"I{n:02d}" for n in range(1, 12)] and i_status == STATUSES,
      sorted(i_status ^ STATUSES))
check("§5.4 상태 목록 = 7종", set(re.findall(r"`([A-Z_]+)`", section(doc, "| 상태 | `READY`", "| 만든 주체 |") + "`READY`")) == STATUSES)
r_rows = table_rows(section(doc, "### 8.5", "- 실행 결과 상태"), r"\d")
check("준비 상태 규칙 3단계", [strip_md(c[2]) for c in r_rows] == ["PREVIEW_ONLY", "NOT_READY", "READY_FOR_APPROVAL"])
imp = table_rows(section(doc, "| 업무 영향 | 의미 |", "- **필수 여부"), r"항목|업무|실행|전체")
check("업무 영향 4단계", [c[0] for c in imp] == ["항목", "업무", "실행", "전체"])
check("미확정 정보 필드 (사유·충족 조건·충족 주체·업무 영향)",
      all(f"| {f} |" in section(doc, "**미확정 정보**", "| 업무 영향 | 의미 |") for f in ("사유", "충족 조건", "충족 주체", "업무 영향")))
check("검증 기준 V-01~V-12", [c[0] for c in table_rows(section(doc, "### 6.1", "### 6.2"), r"V-\d{2}")] == [f"V-{n:02d}" for n in range(1, 13)])

# ---------------------------------------------------------------- 10. 계산·템플릿
check("200000÷4 = 50000, 100000÷3 비정수", Fraction(200000, 4) == 50000 and Fraction(100000, 3).denominator != 1)
for tpl in ("홍대입구역 근처 · 온라인(줌)", "총 4회"):
    check(f"템플릿 '{tpl}' {len(tpl)}자 ≤ 20", len(tpl) <= 20 and tpl in doc)
check("§5.3 '4자' 표기 = 실제 길이", len("총 4회") == 4 and "\"총 4회\" (4자)" in doc)
# 코드 템플릿도 규칙 원본 경로 안의 값만 써야 한다: 기간·횟수 규칙에는 minutes_per_class가 없다
period = [f for f, x in emap.items() if x.get("group") == "PERIOD_TEMPLATE"]
check("기간·횟수 템플릿: 원본 경로에 class_count만, minutes_per_class 없음",
      period and all("lesson.packages[].pricing.class_count" in by_id[f]["lesson_paths"]
                     and not any("minutes_per_class" in lp for lp in by_id[f]["lesson_paths"]) for f in period)
      and "회당 50분" not in doc and "회당 M분" not in doc)
place = [f for f, x in emap.items() if x.get("group") == "PLACE_TEMPLATE"]
check("장소 템플릿: region·online_meeting_place가 원본 경로 location 아래",
      place and all("lesson.packages[].schedule[].location" in by_id[f]["lesson_paths"] for f in place)
      and {"region", "online_meeting_place", "mode"} <= set(schema["Lesson_Location"]["properties"]))

# ---------------------------------------------------------------- 11. 기준·팀원·팀장 문서 인용
check("DDL 최신본·반영본·자료", all(c in ddl for c in ("latest jsonb", "applied jsonb", "materials jsonb")))
check("CP-03 0회·담당 R03·R02·R05", "합의 전 자동 재시도 0회 유지" in ledger and '"owners": "R03·R02·R05"' in ledger)
check("CP-10 근거 없는 사실 생성/자동 채움 금지", "근거 없는 사실 생성/자동 채움 금지" in ledger)
check("C03 우선순위", "업무 지정값" in cbase and "플랫폼별 적용값" in cbase)
check("기준선: 불명 값 생성 금지·사용자 입력·승인 대기 시 작업 종료",
      "불명 값 생성 금지" in baseline and "사용자 입력/승인 대기 시 작업 종료" in baseline and "사용자 입력/승인 대기 시 작업 종료" in doc)
bq = re.findall(r'DESIGN-BASELINE "([^"]+)"', doc)
check(f"기준선 직접 인용 {len(bq)}건 원문 일치", bq and all(q in baseline for q in bq), [q for q in bq if q not in baseline])
check("강사 가이드: 단일 에이전트 범위 재점검", "하는 일이 둘 이상으로 갈리면 단일 에이전트 범위를 다시 점검" in guide
      and "하는 일이 둘 이상으로 갈리면 단일 에이전트 범위를 다시 점검" in doc)
blobs = {k: git("cat-file", "-p", sha)[0] for k, sha in BLOB.items()}
quotes = {
    "HRESP": ["미확정 정보와 사유, 충족 조건, 업무 영향은 반환 대상", "질문/선택지/UI 표현 및 API 계약은 확정하지 않는다",
              "기존 설계를 보존하고 사용자 흐름 및 UI/API 설계 이후 필요성과 범위를 결정한다. 기획 기능 삭제가 아니다.",
              "build_requests 삭제 여부 및 논리 노드 구성은 R04가 근거를 들어 판단한다",
              "Reference 데이터 미완성은 명시하고 스키마 기반 사례로 논리 검증한다"],
    "R03": ["기존 `{lesson_id, latest_digest, lesson_updated_at, platform_id, reference_digest, rules_blob}` 유지",
            "기본 STALE + 새 기준 재검증", "근거 없는 의미 반복 0회", "자동 재실행 금지", "ABSENT는 빈 값/삭제 아님",
            "R04 D-02, R05 Q05를 반영하여 합의 전 자동 재시도·재생성·재추론·쓰기 재발행은 0회",
            "KMONG-P07-F02~F04 hold_locator/binding=null 유지", "ACTIVE_CONFIRMED, ROLLBACK_CONFIRMED"],
    "R05": ["ABSENT 필드는 전체 폼 저장 과정에서도 기존 값을 보존한다", "기존의 선택적 설명 AI는 코드 템플릿과 비교한 뒤 기본 흐름에서 제외했다"],
    "R01_IO": ["Q10 자유형식 구조화와 플랫폼 입력 변환은 입력/출력 의미 다름", "정확 최신본 및 자료 참조", "지원 및 적용 규격",
               "플랫폼 입력 후보, 제약 검증, 영향", "불완전하면 승인/실행 금지", "변환/검증→예정값/영향 반환"],
}
for k, qs in quotes.items():
    for q in qs:
        check(f"인용 {k}: {q[:36]}", blobs[k] is not None and q in blobs[k])
task_main = git("show", f"{MAIN_REF}:docs/artifacts/tasks/TASK-073.json")[0] or ""
check("TASK-073(main): A2 우선·A1 보존·build_requests 판단", "A2 우선" in task_main and "A1 추출·구조화 기존 설계 보존" in task_main
      and "build_requests 필요성은 R04가 논리적 근거로 판단" in task_main)

# 고정 링크·상대 링크
want_blob = {"TASK-072": BLOB["R03"], "TASK-074": BLOB["R05"], "REQUEST-WORK-IO": BLOB["R01_IO"]}
for commit, path in re.findall(r"https://github\.com/ik-e/chaja-you/blob/([0-9a-f]{40})/([^)\s#]+)", doc):
    path = unquote(path)
    out, err = git("rev-parse", f"{commit}:{path}")
    expect = next((v for k, v in want_blob.items() if k in path), None)
    check(f"고정 링크 {commit[:8]}:{Path(path).name[:40]}", out is not None and (expect is None or out.strip() == expect), err)
for link in sorted(set(re.findall(r"\]\(((?!https?://|#)[^)]+)\)", doc))):
    # 변이 사본은 임시 폴더에 있으므로 상대 링크는 원래 작업 폴더 기준으로 해석한다
    target = (WS / unquote(link.split("#", 1)[0])).resolve()
    try:
        rel = target.relative_to(ROOT).as_posix()
    except ValueError:
        check(f"상대 링크 {link}", False, "저장소 밖")
        continue
    ok_local = target.exists()
    ok = ok_local or git("cat-file", "-e", f"{MAIN_REF}:{rel}")[0] is not None
    check(f"상대 링크 {Path(rel).name[:50]}" + ("" if ok_local else " (main에만 있음)"), ok, rel)

passed = sum(ok for _, ok, _ in results)
for name, ok, detail in results:
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok else f"  -> {detail}"))
print(f"\n합계: {passed}/{len(results)} PASS")
sys.exit(0 if passed == len(results) else 1)
