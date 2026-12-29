#!/usr/bin/env python3
"""TASK-073 A2 논리 설계서 v0.8 자체 검증 (R04, 표준 라이브러리만 사용).

v0.7 검증 항목을 유지하면서 12/18 검증 보고 3건(R03 8개 기준 독립 검토, R05 R03·R04 교차 검증, R04 교차 검증)의
지적 보완과 모듈 간 계약 최종 정합(R03 계약 정리 7134ebe5, R05 b94e0479, DB V11 확정본 6837c4ed)을 G17로 다시 검증한다.
어떤 파일도 수정하지 않는다. DB V11과 R01·R03·R05 문서·검증 보고는 고정 blob으로 읽으므로 `git fetch origin`이 필요하다.

실행: python3 docs/members/R04/workspace/2026-12-18_R04_TASK-073_자체검증_v0.8.py
변이 시험(38종): python3 docs/members/R04/workspace/2026-12-18_R04_TASK-073_자체검증_v0.8.py --mutate-test
"""
import argparse
import html
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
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

# 참조 원본 고정 blob
BLOB = {
    "HRESP": "18650f4ded508ea15b78f1a4430247eeb9cb02fd",
    "R03": "5287ba591611cad05eff225502c90afa06d58089",
    "R03_V08": "bbb3765fa71a6fe6f357b03d4143161b8cb13dff",
    "R03_CONTRACT": "7f0731bda803160f9a7e0ad7aeb01fa62482d45d",
    "R03_CROSS": "26b8ea3e3a512408a9993bc13447677a3d5eecd8",
    "R03_PROMPIE_FAQ": "0dcc8de5a77c24ff52c32dcf124d466a1ae93c73",
    "R05": "9b83fbb5a3301afff68062c1e782abae72155130",
    "R01_IO": "f3a260371c24d8c5c6734ef8193f57edca04d313",
    "R01_API": "d728f4d03c53ec8e8049c070078204d76dbd22d1",
    "V11_SQL": "644b6676b8fd8c0959771df5975d4643fd6c8c83",
    "V11_JSON": "81ea3ce84c17716aa073da624bf9a4eeec804ffc",
    "V11_RULES": "84bb82155f44b2765b85d027923fc02088aca771",
    "V11_REG": "efc19ae48a18b76c18ae9cfe90db7f6f84db60fb",
    "KMONG_REF": "590cd7d762ea9c5757017ea1e7a046de9775b725",
    "REG_SIG": "679f78698c6205c1891f60be873fc3d2b84066b5",
    # v0.8 추가: 12/18 최신 계약·확정본·검증 보고
    "R03_CONTRACT_V2": "5ccbf238920b7e6669981d9a7a45349b092dea84",
    "R05_V2": "3e1d0051d47dccf6290860479e492f6b2d11723f",
    "V11_RULES_FINAL": "551493a2db0a9363323303c61eaa6dcabb51d60c",
    "R03_REVIEW8": "d6ce4610e3661b5680c24c2cf716c128d3cbe35a",
    "R05_IV": "684fc06efbea8e3a71f98d4b22cd1334efb33bbe",
    "R04_IV": "95aa9324ed600d1cccda620eb93d3bd315aded80",
    "R03_CLOSEOUT": "9c876e4742f213d009a94d3a4ae6fb40857b716f",
    "R05_V3": "63d165536a831984a1eaaabecac56243e7bd9ae3",
}
MAIN_REF = "45d5416561879fd677b221b85beb51b3f979b7ed"
PRIOR_KEEP = {
    "2026-12-16_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.1.md": "97f96f1491186d46424a1bf5e2e57da7faf6e611",
    "2026-12-16_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.2.md": "3f419a51bcf91102c557f999d1999e28f1beb8be",
    "2026-12-16_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.3.md": "47b2979a7830e0efb40172149e78ebe92b7a1392",
    "2026-12-17_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.4.md": "9041cf430c20bb85ae960589c83965a2dbe740a2",
    "2026-12-17_R04_TASK-073_변환규칙별_실행주체_v0.3.json": "39fe90966c537a4f5faff4280bc6d17af4caf6ad",
    "2026-12-17_R04_TASK-073_자체검증_v0.4.py": "0e608e0413e9b48fd2b52b786bf19964d03b0403",
    "2026-12-17_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.5.md": "55ca8814520ed7630bb3648aa43386a183ad9652",
    "2026-12-17_R04_TASK-073_자체검증_v0.5.py": "e05d21b4f3b224d6eca4de21ca67e32a45bd1004",
    "2026-12-18_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.6.md": "a23666f6b3134c3d976c1adb17221c21aef0ac7a",
    "2026-12-18_R04_TASK-073_자체검증_v0.6.py": "612beb050d2e03d3c53c5081e392280aa0c688f1",
    "2026-12-18_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.7.md": "df7b6d0cd6c104464f97c11ebc8cdeba5e18ad62",
    "2026-12-18_R04_TASK-073_자체검증_v0.7.py": "4a8f3e4bdf64c30b80d5da67c098d14bb05feca4",
}
STATUSES = {"READY", "NEEDS_INPUT", "NEEDS_CONFIRM", "CONFLICT", "ABSENT", "HOLD", "NOT_CONVERTED"}
AI_TASK_TYPES = {"INDEX_CLASSIFY", "CHOICE_SELECT", "SPAN_QUOTE"}
DB_SCRIPT = WS / "2026-12-17_R04_TASK-073_DB_V11_동작확인_v0.1.py"

ap = argparse.ArgumentParser()
ap.add_argument("--doc", default=str(WS / "2026-12-18_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.8.md"))
ap.add_argument("--mutate-test", action="store_true", help="38종 변이 사본을 생성해 모두 FAIL로 검출되는지 시험")
args = ap.parse_args()


def load_json(path):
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


def blob_text(key):
    out, err = git("cat-file", "-p", BLOB[key])
    if out is None:
        sys.exit(f"[ERROR] {key} blob을 읽을 수 없음(git fetch origin 필요): {err}")
    return out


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
    found = set()
    for a, b in re.findall(rf"{prefix}(\d+)~{prefix}(\d+)", text):
        found |= {f"{prefix}{n:02d}" for n in range(int(a), int(b) + 1)}
    found |= {f"{prefix}{n}" for n in re.findall(rf"\b{prefix}(\d{{2}})\b", text)}
    return found


def strip_md(cell):
    return re.sub(r"[`*]", "", cell).strip()


SUPPORTED = {"$ref", "$schema", "$defs", "title", "type", "enum", "const", "pattern", "minLength", "maxLength",
             "minimum", "exclusiveMinimum", "properties", "required", "additionalProperties", "items", "minItems",
             "uniqueItems", "maximum", "description", "minProperties", "contains", "anyOf", "oneOf", "allOf", "not", "if", "then", "else", "dependentRequired"}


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
        if "maximum" in sch and inst > sch["maximum"]:
            errs.append(f"{path}: maximum")
        if "exclusiveMinimum" in sch and inst <= sch["exclusiveMinimum"]:
            errs.append(f"{path}: exclusiveMinimum")
    if isinstance(inst, dict):
        if len(inst) < sch.get("minProperties", 0):
            errs.append(f"{path}: minProperties")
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


def domain_bucket(r, lps):
    m = r["mode"]
    if m == "MATERIAL_ASSIGNMENT":
        return "D7"
    if not lps:
        return "D8"
    if all(p.startswith("profile.") for p in lps):
        return "D1"
    if any("pricing" in p for p in lps) and m in ("EXACT_PRICE", "FORMAT_PRICE_TEXT"):
        return "D4"
    if any("pricing" in p for p in lps) and len(lps) <= 3 and not any("curriculum" in p for p in lps):
        return "D4"
    if any("schedule" in p for p in lps) and not any("curriculum" in p for p in lps):
        return "D5"
    if any("participants" in p or "preparations" in p for p in lps) and not any("curriculum" in p for p in lps) and m != "COMPOSE":
        return "D6"
    if any("curriculum" in p for p in lps) and m != "COMPOSE":
        return "D3"
    if m == "COMPOSE":
        return "D2b"
    return "D2a"


def run_checks(doc_path):
    results = []
    groups = defaultdict(list)
    cur_group = ["기타"]

    def set_group(g):
        cur_group[0] = g

    def check(name, ok, detail=""):
        results.append((cur_group[0], name, bool(ok), detail))
        groups[cur_group[0]].append(bool(ok))

    doc = read_text(doc_path)
    rules = load_json(V10 / "conversion-rules.json")["rules"]
    by_id = {r["field_id"]: r for r in rules}
    v11root = json.loads(blob_text("V11_JSON"))
    schema = v11root["$defs"]
    v10schema = load_json(V10 / "json-values.schema.json")["$defs"]
    refroot = load_json(REFDIR / "reference.v06.3.schema.json")
    refschema = refroot["$defs"]
    exe04 = load_json(WS / "2026-12-17_R04_TASK-073_변환규칙별_실행주체_v0.4.json")
    exe03 = load_json(WS / "2026-12-17_R04_TASK-073_변환규칙별_실행주체_v0.3.json")
    exe02 = load_json(WS / "2026-12-16_R04_TASK-073_변환규칙별_실행주체_v0.2.json")
    exe01 = load_json(WS / "2026-12-16_R04_TASK-073_변환규칙별_실행주체_v0.1.json")
    cands = {p: load_json(REFDIR / f"{p}.candidate.json") for p in PLATFORMS}
    ddl = blob_text("V11_SQL")
    ledger = read_text(POLICY / "common-policy-ledger.json")
    cbase = read_text(POLICY / "common-design-baseline.json")
    baseline = read_text(BASELINE)
    guide = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", read_text(GUIDE))))

    # 1. 범위: A2 집중·A1 및 이전 판 보존
    set_group("G01_범위_보존")
    check("검토 1~5와 build_requests 검토 절 존재",
          all(f"[검토 {n}]" in doc for n in range(1, 6)) and "## 9. `build_requests` 필요성 검토" in doc)
    body = section(doc, "## 2. 모듈 정의", "## 13. 자체 검증 결과")
    check("A2 본문(§2~§12)에 EXTRACT 모드 없음", body and not re.search(r"\bEXTRACT\b", body),
          re.findall(r".{0,20}\bEXTRACT\b.{0,20}", body)[:3])
    for name, sha in PRIOR_KEEP.items():
        out, err = git("hash-object", str(WS / name))
        check(f"이전 판 보존: {name[-34:]} blob 일치", out is not None and out.strip() == sha, err or (out or "").strip())
    v01 = read_text(WS / "2026-12-16_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.1.md")
    v02 = read_text(WS / "2026-12-16_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.2.md")
    check("A1 보존 위치: v0.1 §6·§9.1·EX-08", "## 6. A1 추출·구조화 에이전트 (F03)" in v01 and "### 9.1 A1 요청·결과" in v01
          and "| EX-08 |" in v01)
    check("A1 보존 위치: v0.2 §12.2·①·EX-11·E19·T21", "### 12.2 `EXTRACT` 요청·결과" in v02 and "**① `EXTRACT`**" in v02
          and "| EX-11 |" in v02 and "| E19 |" in v02 and "| T21 | `validate` | `give_up`: `EXTRACT`" in v02)

    # 2. DB 스키마 매핑 도메인(D1~D8) 및 mode 12종 교차표
    set_group("G02_매핑_모드교차표")
    erows = exe04["rules"]
    emap = {x["field_id"]: x for x in erows}
    e02 = {x["field_id"]: x["executor"] for x in exe02["rules"]}
    e01 = {x["field_id"]: x["executor"] for x in exe01["rules"]}
    dom_actual = Counter(domain_bucket(r, emap[r["field_id"]]["lesson_paths_v11"]) for r in rules)
    sec41 = section(doc, "### 4.1", "### 4.2")
    d_rows = [r for r in table_rows(sec41, r"\*\*D\d[ab]?\s[^*]+\*\*")]
    check("§4.1 매핑 도메인 9행(D1, D2a, D2b, D3~D8)", len(d_rows) == 9, len(d_rows))
    dom_doc_sum = 0
    for r in d_rows:
        did = re.findall(r"D\d[ab]?", r[0])[0]
        cnt = int(strip_md(r[3]))
        dom_doc_sum += cnt
        if cnt != dom_actual[did]:
            check(f"도메인 {did} 건수 일치", False, (cnt, dom_actual[did]))
    check("§4.1 도메인 건수 합계 = 199 및 각 도메인 원본 일치",
          dom_doc_sum == 199 and all(int(strip_md(r[3])) == dom_actual[re.findall(r"D\d[ab]?", r[0])[0]] for r in d_rows))
    m_rows = {strip_md(r[0]): r for r in table_rows(sec41, r"`[A-Z_]+`")}
    all_modes = sorted({r["mode"] for r in rules})
    check("§4.1 변환 mode 12종 전수 존재", sorted(m_rows) == all_modes, sorted(set(m_rows) ^ set(all_modes)))
    for m in all_modes:
        rs = [r for r in rules if r["mode"] == m]
        mc = Counter(emap[r["field_id"]]["executor"] for r in rs)
        row = m_rows.get(m, [""] * 7)
        got = [int(strip_md(row[i])) for i in range(1, 7)] if len(row) >= 7 else []
        want = [len(rs), mc["CODE"], mc["AI_ASSIST"], mc["USER"], mc["HOLD"], mc["ACTION"]]
        check(f"mode {m}: 합계·주체 분포 일치", got == want, (got, want))

    # 3. 실행 주체 v0.4 JSON·AI 보조 재검토
    set_group("G03_실행주체_재검토")
    ec = Counter(x["executor"] for x in erows)
    eb = Counter(x["executor"] for x in erows if by_id[x["field_id"]]["reference"]["binding"] is not None)
    check("규칙 199개·실행 주체 v0.4 1:1", len(rules) == 199 and sorted(emap) == sorted(by_id))
    check("CODE 115·AI 20·USER 54·HOLD 4·ACTION 6",
          ec == Counter({"CODE": 115, "AI_ASSIST": 20, "USER": 54, "HOLD": 4, "ACTION": 6}), dict(ec))
    check("바인딩 있음 CODE 28·AI 4·USER 17·HOLD 1·ACTION 1",
          eb == Counter({"CODE": 28, "AI_ASSIST": 4, "USER": 17, "HOLD": 1, "ACTION": 1}), dict(eb))
    check("KMONG-P08.5-F02가 CODE로 전환됨(COMPOSE 9개 전원 CODE)",
          emap["KMONG-P08.5-F02"]["executor"] == "CODE"
          and all(emap[r["field_id"]]["executor"] == "CODE" for r in rules if r["mode"] == "COMPOSE"))
    GROUP = {"서술 본문": "COMPOSE_TEMPLATE", "기간·횟수 단문": "PERIOD_TEMPLATE", "장소 단문": "PLACE_TEMPLATE",
             "대상자": "AUDIENCE_COPY", "서비스 요약": "SUMMARY", "크몽 추가 판매 구성": "KMONG_OPTION_USER",
             "경력 분류": "CREDENTIAL_CLASSIFY", "카테고리 선택": "CATEGORY_SELECT", "목적·수준": "PURPOSE_LEVEL",
             "자유 FAQ 쌍": "FAQ_COPY", "공지·가격 참고": "NOTICE_COPY", "고정 질문 답변": "FIXED_QUESTION"}
    g_rows = [r for r in table_rows(section(doc, "### 4.3", "### 4.4"), r"[^|]+") if strip_md(r[0]) in GROUP]
    check("§4.3 묶음 12행", len(g_rows) == 12, len(g_rows))
    for cells in g_rows:
        gname = strip_md(cells[0])
        key = GROUP[gname]
        want = {f for f, x in emap.items() if x.get("group") == key}
        got = set(expand_ids(cells[8]))
        exec_cell = strip_md(cells[5])
        want_exec = "CODE" if exec_cell.startswith("CODE") else "USER" if exec_cell.startswith("USER") else "AI_ASSIST"
        check(f"§4.3 {gname}: 수·규칙·v0.5 실행 주체",
              int(strip_md(cells[1])) == len(want) and got == want and all(emap[f]["executor"] == want_exec for f in want),
              (cells[1], len(want), sorted(got ^ want)))
    x_rows = {strip_md(c[0]): c for c in table_rows(section(doc, "### 4.5", "## 5."), r"`(?:CODE|AI_ASSIST|USER|HOLD|ACTION)`")}
    e01c = Counter(e01.values())
    e02c = Counter(e02.values())
    e03c = Counter(x["executor"] for x in exe03["rules"])
    check("§4.5 실행 주체 표(v0.1·v0.2·v0.4·v0.5·바인딩)", len(x_rows) == 5 and all(
        int(strip_md(c[1])) == e01c[k] and int(strip_md(c[2])) == e02c[k] and int(strip_md(c[3])) == e03c[k]
        and int(strip_md(c[4])) == ec[k] and int(strip_md(c[5])) == eb[k]
        for k, c in x_rows.items()))
    ai01 = Counter(by_id[f]["platform"] for f, e in e01.items() if e == "AI_ASSIST")
    ai02 = Counter(by_id[f]["platform"] for f, e in e02.items() if e == "AI_ASSIST")
    ai03 = Counter(x["platform"] for x in exe03["rules"] if x["executor"] == "AI_ASSIST")
    ai04 = Counter(x["platform"] for x in erows if x["executor"] == "AI_ASSIST")
    pl = {KO[n]: tuple(map(int, v)) for n, *v in re.findall(
        r"(크몽|프람피|탈잉|숨고|뮬|힙합플레이야|힙합LE) `(\d+) → (\d+) → (\d+) → (\d+)`", section(doc, "### 4.5", "## 5."))}
    check("§4.5 플랫폼별 AI v0.1→v0.2→v0.4→v0.5", pl == {p: (ai01[p], ai02[p], ai03[p], ai04[p]) for p in PLATFORMS}, pl)
    ai_types = Counter(x.get("ai_task_type") for x in erows if x["executor"] == "AI_ASSIST")
    check("AI 작업 3유형 전수 배정(6·10·4=20)",
          set(ai_types) == AI_TASK_TYPES
          and ai_types == Counter({"INDEX_CLASSIFY": 6, "CHOICE_SELECT": 10, "SPAN_QUOTE": 4}),
          dict(ai_types))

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

    cat_no_list = [f for f, x in emap.items() if x["executor"] == "AI_ASSIST" and x.get("group") == "CATEGORY_SELECT" and choices(by_id[f]) is None]
    fixed_faq_no_ref = [f for f, x in emap.items() if f == "PROMPIE-P20-F01" and by_id[f]["reference"]["binding"] is None]
    reach = Counter(x["platform"] for f, x in emap.items()
                    if x["executor"] == "AI_ASSIST" and f not in cat_no_list and f not in fixed_faq_no_ref)
    check("현재 Reference 기준 실제 AI 도달 최대 12개(20 - 7 - 1)·플랫폼별 8·2·1·1",
          sum(reach.values()) == 12 and reach == Counter({"prompie": 8, "kmong": 2, "soomgo": 1, "mule": 1})
          and "최대 12개" in doc and "프람피 8 · 크몽 2 · 숨고 1 · 뮬 1" in doc, dict(reach))
    sec534 = section(doc, "#### (4)", "#### (5)")
    mapped_ai = set(expand_ids(sec534)) | set(re.findall(r"\b[A-Z]+-P[\d.]*\d-F\d+\b", sec534))
    want_ai = {x["field_id"] for x in erows if x["executor"] == "AI_ASSIST"}
    check("§5.3 (4) 표가 AI 보조 20개 규칙을 정확히 전수 포함", mapped_ai == want_ai, sorted(mapped_ai ^ want_ai))

    # 4. field_id·규칙·실제 제약·크몽 통합본·프람피 따라가기 인용
    set_group("G04_필드_제약_따라가기")
    doc_ids = set(re.findall(r"\b[A-Z]+-P[\d.]*\d-F\d+\b", doc)) | set(expand_ids(doc))
    missing = sorted(i for i in doc_ids if i not in by_id)
    check(f"문서 field_id {len(doc_ids)}개 실재", not missing, missing)
    kmong_ref_txt = git("cat-file", "-p", BLOB["KMONG_REF"])[0] or ""
    claims = [
        ("KMONG-P05-F04 미바인딩", by_id["KMONG-P05-F04"]["reference"]["binding"] is None),
        ("KMONG-P08.3.1-F17 HOLD", by_id["KMONG-P08.3.1-F17"]["mode"] == "HOLD"),
        ("KMONG-P08.3-F01 USER·미바인딩", emap["KMONG-P08.3-F01"]["executor"] == "USER"
         and by_id["KMONG-P08.3-F01"]["reference"]["binding"] is None),
        ("KMONG-P08.4-F01 CODE·수정 화면 바인딩", emap["KMONG-P08.4-F01"]["executor"] == "CODE"
         and "/edit/" in by_id["KMONG-P08.4-F01"]["reference"]["binding"]["page_url"]),
        ("KMONG-P08.4-F01 < ` 금지", cons("KMONG-P08.4-F01", "string_forbidden") == [{"match": "contains", "values": ["<", "`"]}]),
        ("KMONG-P08.5-F02 CODE 전환·lesson.summary 포함", emap["KMONG-P08.5-F02"]["executor"] == "CODE"
         and "lesson.summary" in by_id["KMONG-P08.5-F02"]["lesson_paths"]),
        ("크몽 통합본 SUMMARY_ACQUIRE 0~4개·1~50자", "SUMMARY_ACQUIRE.items[].value" in kmong_ref_txt and "각각 0~4개; 행 입력 시 1~50자" in kmong_ref_txt),
        ("크몽 통합본 K-C07 FAQ 질문·답변 필수", "K-C07 KMONG-P08.4 | FAQ 행 추가 시 질문·답변 필수" in kmong_ref_txt),
        ("크몽 통합본 K-C08 요약 선택 모듈 1~50자", "K-C08 KMONG-P08.5 | 요약 선택 모듈은 비어 있을 수 있고 추가 행은 1~50자" in kmong_ref_txt),
        ("KMONG-P08.5-F04 min 20", cons("KMONG-P08.5-F04", "string_length") == [{"min": 20, "max": 500}]),
        ("MULE-P04-F05 0504 prefix 금지", cons("MULE-P04-F05", "string_forbidden") == [{"match": "prefix", "values": ["0504"]}]),
        ("MULE-P04-F01 보컬레슨 포함 9개", (choices(by_id["MULE-P04-F01"]) or []).count("보컬레슨") == 1
         and len(choices(by_id["MULE-P04-F01"])) == 9),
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
        ("PROMPIE-P18-F06 private", "private" in json.dumps(cons("PROMPIE-P18-F06", "value_choices"))),
        ("PROMPIE-P18-F07 허용 분·기본 60분 금지", "15/30/45/60/90" in by_id["PROMPIE-P18-F07"]["conversion"]
         and "기본 60분" in by_id["PROMPIE-P18-F07"]["conversion"]),
        ("PROMPIE-P19.4-F01 10자", "10자" in by_id["PROMPIE-P19.4-F01"]["conversion"]),
        ("PROMPIE-P20-F01 고정 질문(faq_id)·미바인딩", "고정 질문(faq_id)" in by_id["PROMPIE-P20-F01"]["conversion"]
         and by_id["PROMPIE-P20-F01"]["reference"]["binding"] is None),
        ("TALING-P06.6-F01 선택 필드", "선택 필드" in by_id["TALING-P06.6-F01"]["conversion"]),
        ("KMONG-P08.2.1-F06 토큰 금지", "토큰" in by_id["KMONG-P08.2.1-F06"]["conversion"]),
        ("PROMPIE-P14-F01 학력", by_id["PROMPIE-P14-F01"]["field"] == "학력"),
        ("PROMPIE-P18-F02 바인딩 있음", by_id["PROMPIE-P18-F02"]["reference"]["binding"] is not None),
        ("KMONG-P07-F02 미바인딩", by_id["KMONG-P07-F02"]["reference"]["binding"] is None),
        ("따라가기: PROMPIE-P18-F02·F03 Reference 필수", all(cons(f, "value_required") == [True] for f in ("PROMPIE-P18-F02", "PROMPIE-P18-F03"))),
        ("KMONG-P08.4-F03 필수·max 255·수정 화면 바인딩", cons("KMONG-P08.4-F03", "string_length") == [{"max": 255}]
         and cons("KMONG-P08.4-F03", "value_required") == [True]
         and "/edit/" in by_id["KMONG-P08.4-F03"]["reference"]["binding"]["page_url"]),
        ("KMONG-P08.4-F04 USER·일반 FAQ와 의미 다름", emap["KMONG-P08.4-F04"]["executor"] == "USER"
         and "일반 FAQ와 의미 다름" in by_id["KMONG-P08.4-F04"]["conversion"]),
        ("MULE-P04-F08 파일 입력", (input_action(by_id["MULE-P04-F08"]) or {}).get("value_type") == "file"),
        ("SOOMGO-P06.2-F01 HOLD", by_id["SOOMGO-P06.2-F01"]["mode"] == "HOLD"),
        ("따라가기: PROMPIE-P17-F02·P19-F02 필수 여부 모름",
         all(by_id[f]["reference"]["binding"] is None and "선택 필드" not in by_id[f]["conversion"]
             for f in ("PROMPIE-P17-F02", "PROMPIE-P19-F02"))),
        ("규칙 admission 전부 REVIEW_ONLY_NO_EXTERNAL_WRITE", {r.get("admission") for r in rules} == {"REVIEW_ONLY_NO_EXTERNAL_WRITE"}),
    ]
    for name, ok in claims:
        check(f"인용: {name}", ok)
    bp = Counter(x["executor"] for x in erows if x["platform"] == "prompie")
    pr_left = [f for f, x in emap.items() if x["platform"] == "prompie" and x["executor"] == "AI_ASSIST"
               and x["group"] != "CREDENTIAL_CLASSIFY"
               and not (x["group"] == "CATEGORY_SELECT" and choices(by_id[f]) is None)
               and f != "PROMPIE-P20-F01"]
    check("따라가기: 규칙 52·CODE 36·USER 6·AI 10·잔여 AI 규칙 5개·병합 작업 3건",
          sum(r["platform"] == "prompie" for r in rules) == 52 and (bp["CODE"], bp["USER"], bp["AI_ASSIST"]) == (36, 6, 10)
          and len(pr_left) == 5 and "CODE 36 · USER 6 · AI 10" in doc and "AI 대상 규칙 5개 남음" in doc
          and "실제 추론 작업 3건" in doc, sorted(pr_left))

    # 5. V11 경로
    set_group("G05_V11경로")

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

    paths = set(re.findall(r"`((?:lesson|profile)\.[a-z_]+(?:\[\])?(?:\.[a-z_]+(?:\[\])?)*)`", doc))
    check(f"레슨 경로 {len(paths)}개 V11 실재", paths and all(resolve(p) for p in paths), [p for p in paths if not resolve(p)])
    pointers = set(re.findall(r'["`](/(?:latest|draft)/(?:profile|lesson)(?:/[a-z_0-9]+)+)["`]', doc))
    target_re = re.compile(schema["Lesson_MaterialTarget"]["pattern"])
    check(f"JSON pointer {len(pointers)}개 V11 실재",
          pointers and all(target_re.match(p) and resolve(".".join(x for x in p.split("/")[2:] if not x.isdigit())) for p in pointers),
          [p for p in pointers if not (target_re.match(p) and resolve(".".join(x for x in p.split("/")[2:] if not x.isdigit())))])
    fields = ["class_count", "minutes_per_class", "amount", "price_time_unit", "online_meeting_place", "region", "summary", "type",
              "faq", "question", "answer", "notice", "note", "record_id"]

    def prop_names(node):
        if isinstance(node, dict):
            own = set(node["properties"]) if isinstance(node.get("properties"), dict) else set()
            return own.union(*(prop_names(v) for v in node.values()))
        return set().union(*(prop_names(v) for v in node)) if isinstance(node, list) else set()

    all_props = prop_names(schema)
    check("필드명 V11 실재", all(f in all_props for f in fields))

    # 6. Reference: 제약 11종·합성 Reference
    set_group("G06_제약11종_합성Reference")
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
    bad_syn = json.loads(json.dumps(synthetic)) if synthetic else None
    if bad_syn:
        bad_syn[0]["items"][1]["actions"][0]["constraints"][0]["value"] = {"maximum": 5}
    check("검사기 자체 확인: 잘못된 합성(키 오타)은 실패", bool(bad_syn) and bool(validate(bad_syn, refroot, refroot)))

    # 7. Reference 대입 RV·플랫폼 표
    set_group("G07_Reference대입")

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
                f"{pk['create']} · {pk['edit']} · {pk['shared']}", f"{ai01[p]} → {ai02[p]} → {ai03[p]} → {ai04[p]}"]
        check(f"플랫폼 {c[0]}", c[1:7] == want, (c[1:7], want))
    check("R-01~R-03 수치", (len(rules) - len(bound), rv["RV-09"] - rv["RV-10"], rv["RV-09"] - rv["RV-11"]) == (148, 5, 23)
          and "148/199" in doc and "51 중 5개" in doc and "51 중 23개" in doc)

    # 8. 흐름도·전이표·단계
    set_group("G08_흐름도_전이")
    graph_sec = section(doc, "### 8.2", "### 8.3")
    graph = graph_sec.split("```mermaid", 1)[1].split("```", 1)[0] if "```mermaid" in graph_sec else ""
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
    check("흐름도·단계표에 build_requests 없음",
          "build_requests" not in graph and "build_requests" not in section(doc, "### 8.1", "- 단계 10 → 8"))
    check("변경 표기: 단계 10 → 8, 전이 26 → 19", "단계 10 → 8, 전이 26 → 19" in doc)

    # 9. 예외·루프·시험 65건 상호 연결
    set_group("G09_예외_루프_시험")
    e_rows = {c[0]: c for c in table_rows(section(doc, "### 7.2", "### 7.3"), r"E\d{2}")}
    check("예외 E01~E35", sorted(e_rows) == [f"E{n:02d}" for n in range(1, 36)], sorted(e_rows))
    cats = [c for c in table_rows(section(doc, "### 7.1", "### 7.2"), r"[^|]+") if re.search(r"E\d{2}", c[-1])]
    cat_sets = [(c[0], expand_codes(c[-1], "E")) for c in cats]
    union = set().union(*(s for _, s in cat_sets)) if cat_sets else set()
    check("분류 6개가 E01~E35를 겹치지 않게 나눔", len(cat_sets) == 6 and union == set(e_rows)
          and sum(len(s) for _, s in cat_sets) == 35)
    bad_cat = [(e, cname) for cname, s in cat_sets for e in s if e in e_rows and e_rows[e][1] not in cname]
    check("예외표 분류 = 분류표", not bad_cat, bad_cat)
    check("오류 흐름 그림이 E01~E35를 덮음", expand_codes(section(doc, "### 7.3", "### 7.4"), "E") == set(e_rows))
    l_rows = {c[0]: c for c in table_rows(section(doc, "### 8.6", "## 9."), r"L\d")}
    check("루프 L1~L5", sorted(l_rows) == [f"L{n}" for n in range(1, 6)])
    check("루프 그림에 L1~L5", all(f"L{n}" in section(doc, "### 8.6", "| ID | 루프") for n in range(1, 6)))
    check("합의 전 루프 상한 0 (L1~L3)", all(strip_md(l_rows[f"L{n}"][5]) == "0" for n in (1, 2, 3)))
    tc = {strip_md(c[0]): c for c in table_rows(section(doc, "### 11.2", "### 11.3"), r"\*{0,2}(?:CV|SV)-\d{2}\*{0,2}")}
    check("시험 CV-01~CV-59·SV-01~SV-07 (66건)",
          sorted(t for t in tc if t.startswith("CV")) == [f"CV-{n:02d}" for n in range(1, 60)]
          and sorted(t for t in tc if t.startswith("SV")) == [f"SV-{n:02d}" for n in range(1, 8)])
    v11_tc = {"CV-44": "KMONG-P08.4-F02", "CV-45": "TALING-P06.6-F01", "CV-46": "KMONG-P08.4-F04", "CV-47": "PRICE_BASIS_MISSING",
              "CV-48": "CONV_TARGET_REQUIRED", "CV-49": "homepage_url", "CV-50": "APPLIED_NOT_FOUND", "CV-51": "reference_version",
              "CV-52": "MATERIAL_SOURCE_UNKNOWN", "CV-53": "KMONG-P08.4-F03", "CV-54": "SOURCE_NOT_MAPPED",
              "CV-55": "CONV_REFERENCE_NOT_CURRENT", "CV-56": "latest_digest",
              "CV-57": "REFERENCE_INCIDENT_OPEN", "CV-58": "LENGTH_TOO_SHORT", "CV-59": "REQUIRED_ITEM_UNMAPPED"}
    check("V11·v0.7·v0.8 사례 CV-44~CV-59의 핵심 대상 존재", all(k in " ".join(tc.get(t, [""])) for t, k in v11_tc.items()),
          [t for t, k in v11_tc.items() if k not in " ".join(tc.get(t, [""]))])
    check("합성 사례 구분 = '합성'", all(tc[t][1] == "합성" for t in tc if t.startswith("SV")))
    check("본문 수치: 66건(59+7)·예외 35·루프 5",
          "시험 사례 66건: 실제 데이터 59건 + 스키마 기반 합성 7건" in doc and "예외 **35건**" in doc and "루프 5건" in doc
          and "65건" not in section(doc, "## 핵심 요약", "## 1.") and "예외 **34건**" not in doc)
    tc_t = set().union(*(set(re.findall(r"T\d{2}", c[4])) for c in tc.values()))
    check("시험 전이 참조 실재", tc_t <= set(tmap), sorted(tc_t - set(tmap)))
    check("전이 19개 모두 시험에 연결", set(tmap) <= tc_t, sorted(set(tmap) - tc_t))
    tc_e = set().union(*(expand_codes(c[5], "E") for c in tc.values()))
    check("예외 35건 모두 시험에 연결", set(e_rows) <= tc_e, sorted(set(e_rows) - tc_e))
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

    # 10. 항목 상태·준비 상태·미확정 정보·AI 예시 패킷·§10 재검토 4대 절
    set_group("G10_상태_패킷_다각도재검토")
    item_sec = section(doc, "### 8.4", "| # | 현재")
    item_graph = item_sec.split("```mermaid", 1)[1].split("```", 1)[0] if "```mermaid" in item_sec else ""
    graph_status = {lab for _, lab in re.findall(r"\b([A-Z]{1,5})\[([A-Z_]+)\]", item_graph)}
    check("항목 상태 그림의 상태 = 7종", graph_status == STATUSES, sorted(graph_status ^ STATUSES))
    i_rows = table_rows(section(doc, "### 8.4", "### 8.5"), r"I\d{2}")
    i_status = {re.findall(r"`([A-Z_]+)`", c[3])[0] for c in i_rows}
    check("항목 상태표 I01~I11이 7종을 모두 다룸", [c[0] for c in i_rows] == [f"I{n:02d}" for n in range(1, 12)] and i_status == STATUSES,
          sorted(i_status ^ STATUSES))
    check("§5.5 상태 목록 = 7종", set(re.findall(r"`([A-Z_]+)`", section(doc, "| 상태 | `READY`", "| 만든 주체 |") + "`READY`")) == STATUSES)
    r_rows = table_rows(section(doc, "### 8.5", "- 실행 종료 상태"), r"\d")
    check("준비 상태 규칙 3단계", [strip_md(c[2]) for c in r_rows] == ["PREVIEW_ONLY", "NOT_READY", "READY_FOR_APPROVAL"])
    imp = table_rows(section(doc, "| 업무 영향 | 의미 |", "- **필수 여부"), r"항목|업무|실행|전체")
    check("업무 영향 4단계", [c[0] for c in imp] == ["항목", "업무", "실행", "전체"])
    check("미확정 정보 필드 (사유·충족 조건·충족 주체·업무 영향)",
          all(f"| {f} |" in section(doc, "**미확정 정보**", "| 업무 영향 | 의미 |") for f in ("사유", "충족 조건", "충족 주체", "업무 영향")))
    check("검증 기준 V-01~V-12", [c[0] for c in table_rows(section(doc, "### 6.1", "### 6.2"), r"V-\d{2}")] == [f"V-{n:02d}" for n in range(1, 13)])
    pkt_sec = section(doc, "#### (3)", "#### (4)")
    pkt_json = pkt_sec.split("```json", 1)[1].split("```", 1)[0] if "```json" in pkt_sec else ""
    try:
        pkt = json.loads(pkt_json)
        req_p = pkt["request_packet_from_S4_to_S5"]
        res_p = pkt["response_packet_from_S5_to_S6"]
        t_by_id = {t["task_id"]: t for t in req_p["tasks"]}
        srcs = req_p["untrusted_sources"]
        pkt_ok = sorted(t_by_id) == sorted(r["task_id"] for r in res_p["results"])
        for r in res_p["results"]:
            t = t_by_id[r["task_id"]]
            if t["ai_task_type"] == "CHOICE_SELECT":
                all_src_txt = " ".join(x if isinstance(x, str) else " ".join(x) for x in srcs.values())
                pkt_ok = pkt_ok and (r["selected_label"] in t["allowed_labels"]) and (r["evidence_quote"] in all_src_txt)
            elif t["ai_task_type"] == "SPAN_QUOTE":
                sp = r["source_pointer"]
                pkt_ok = pkt_ok and (sp in t["source_pointers"]) and (r["quote_span"] in srcs[sp])
                if t.get("max_chars_hint"):
                    pkt_ok = pkt_ok and (len(r["quote_span"]) <= t["max_chars_hint"])
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        pkt_ok = False
    check("§5.3 (3) AI 요청·응답 예시 패킷 JSON 파싱 및 exact substring·허용 목록·20자 통과", pkt_ok)
    sec10 = section(doc, "## 10.", "## 11.")
    check("§10 다각도 재검토 4대 절(비용·안전성·보안·법률) 및 체크리스트 존재",
          all(h in sec10 for h in ("### 10.1 비용", "### 10.2 안전성", "### 10.3 보안", "### 10.4 법률", "### 10.5")))
    check("§10 법률 근거(개인정보 보호법·표시·광고·정보통신망법·저작권법) 명시",
          all(law in sec10 for law in ("개인정보 보호법", "표시·광고의 공정화에 관한 법률", "정보통신망법", "저작권법")))

    # 11. 계산·템플릿
    set_group("G11_계산_템플릿")
    check("200000÷4 = 50000, 100000÷3 비정수", Fraction(200000, 4) == 50000 and Fraction(100000, 3).denominator != 1)
    for tpl in ("홍대입구역 근처 · 온라인(줌)", "총 4회"):
        check(f"템플릿 '{tpl}' {len(tpl)}자 ≤ 20", len(tpl) <= 20 and tpl in doc)
    check("§5.4 '4자' 표기 = 실제 길이", len("총 4회") == 4 and '"총 4회"` (4자)' in doc)
    period = [f for f, x in emap.items() if x.get("group") == "PERIOD_TEMPLATE"]
    check("기간·횟수 템플릿: 원본 경로에 class_count만, minutes_per_class 없음",
          period and all("lesson.packages[].pricing.class_count" in by_id[f]["lesson_paths"]
                         and not any("minutes_per_class" in lp for lp in by_id[f]["lesson_paths"]) for f in period)
          and "회당 50분" not in doc and "회당 M분" not in doc)
    place = [f for f, x in emap.items() if x.get("group") == "PLACE_TEMPLATE"]
    check("장소 템플릿: region·online_meeting_place가 원본 경로 location 아래",
          place and all("lesson.packages[].schedule[].location" in by_id[f]["lesson_paths"] for f in place)
          and {"region", "online_meeting_place", "mode"} <= set(schema["Lesson_Location"]["properties"]))

    # 12. 기준·팀원·팀장·규제 신호 인용
    set_group("G12_원본인용")
    check("DDL 최신본·반영본·자료", all(c in ddl for c in ("latest jsonb", "applied jsonb", "materials jsonb")))
    check("CP-03 0회·담당 R03·R02·R05", "합의 전 자동 재시도 0회 유지" in ledger and '"owners": "R03·R02·R05"' in ledger)
    check("CP-10 근거 없는 사실 생성/자동 채움 금지", "근거 없는 사실 생성/자동 채움 금지" in ledger)
    check("C03 우선순위", "업무 지정값" in cbase and "플랫폼별 적용값" in cbase)
    check("기준선: 불명 값 생성 금지·사용자 입력/승인 대기 시 작업 종료",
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
        "R03": ["V06.3 페이지 배열만 대상으로 계산한다", "generation은 활성 전환/복구마다 단조 증가",
                "`faq_id=4`와 ‘어떤 성격의 소유자이신가요?’ 한 쌍을 확인했다",
                "기본 STALE + 새 기준 재검증", "자동 재실행을 금지", "ABSENT는 빈 값/삭제 아님",
                "Q-R03-1 · 업무 범위", "ACTIVE_CONFIRMED, ROLLBACK_CONFIRMED"],
        "R03_V08": ["v0.7 통합 설계서를 대체한다", "최대 버전 변경 통지", "is_supported", "열린 incident"],
        "R03_CONTRACT": ["최대 버전 행 `is_supported`", "actions[].effect.operation", "change_kind", "restored_from_version"],
        "R03_CROSS": ["R04 v0.6", "UPDATE", "RESTORE", "is_supported"],
        "R03_PROMPIE_FAQ": ["고정 문항은 **16개**, **5개 그룹**", "최소 15자, 최대 1,000자", "#faqBtn{n}", "답변만 삭제"],
        "R05": ["ABSENT 필드는 전체 폼 저장 과정에서도 기존 값을 보존한다", "기존의 선택적 설명 AI는 코드 템플릿과 비교한 뒤 기본 흐름에서 제외했다", "applied_refs"],
        "R01_IO": ["Q10 자유형식 구조화와 플랫폼 입력 변환은 입력/출력 의미 다름", "목적에 맞는 명시적 저장본 및 자료 참조",
                   "지원 및 적용 규격, 식별 가능한 규격 기준",
                   "플랫폼 입력 후보, 제약 검증, 영향", "불완전하면 승인/실행 금지", "변환/검증→예정값/영향 반환"],
        "R01_API": ["최신 세대로 묵시적 치환 금지", "target_required"],
        "V11_RULES": ["플랫폼 그룹은 정확히 일치하는 homepage_url로 식별한다", "등록물 비교는 해당 행의 homepage_url과 정확한 등록물 URL로 수행한다",
                      "이 선택 규칙은 검토 후보", "등록물 식별자로 자료 연결을 재계산", "확인된 등록물만 갱신하고"],
        "REG_SIG": ["SIG-01", "SIG-02", "SIG-05", "신원/정당한 위임 확인과 사고 책임에 대한 공통 기준 필요성"],
        "R03_CONTRACT_V2": ["R04 정상 변환 시작 전", "`sha256:<hex>`", "O3 수신 후 binding 추가 여부 회신", "없이 저장(R01 12/18)",
                            "`platform_id`(버전 행), `reference_version`, `reference_digest`, 실패 page·`field_id`·binding, 오류 코드(E05·E13·E14 등), 근거",
                            "`requiredness`(REQUIRED/CONDITIONAL)"],
        "R05_V2": ["별도 공개 API 필드나 R05에서 독립 재계산하는 계약은 확정하지 않는다", "거짓일 때 승인 효과가 유지되는 조건부 단계만 건너뛴다",
                   "프로필 FAQ 답변을 레슨 글의 `applied`에 자동으로 기록하지 않는다",
                   "R04가 제안한 pins 묶음은 lesson_id, latest_digest, lesson_updated_at, platform_id, reference_digest, rules_blob이다",
                   "사용자 지정이 없고 그룹의 반영본이 유일하면 R04에서 URL을 확정할 수 있다"],
        "V11_RULES_FINAL": ["하나의 레슨은 동일 플랫폼에 최대 하나의 등록물 반영본을 가진다", "저장된 최대 reference.version을 활성본으로 사용"],
        "R03_REVIEW8": ["### F01 — MV-34의 `final` 결과값 경로별 불일치 가능", "### F02 — incident 조회·통지·INSERT 권한·operations 매핑의 물리 계약 미확정",
                        "### F03 — 보안 가드레일의 실제 강제 검증 공백", "| H02 | MA-REQ/CLS 실제 모델 정확도"],
        "R04_IV": ["오류 코드 전수, 선택 필드 누락 시 기본값", "| CHK-07 |", "| CHK-05 |"],
        "R03_CLOSEOUT": ["**일치**(목적·책임). 보완 신호·실패 필드 왕복 **미확정**", "**일치**(R04 E34, R05 §9.7, R01 후보)", "INCIDENT_REMAINS_OPEN"],
        "R05_V3": ["같은 플랫폼 그룹에 0건 또는 2건 이상이면 정확 URL이 주어져도 비교·실행 승인 전에 E31로 멈춘다",
                   "명시 URL로 중복 관문을 건너뛰는 변이도 검출했다",
                   "R04가 제안한 pins 묶음은 lesson_id, latest_digest, lesson_updated_at, platform_id, reference_digest, rules_blob이다"],
    }
    for k, qs in quotes.items():
        for q in qs:
            check(f"인용 {k}: {q[:36]}", blobs[k] is not None and q in blobs[k])
    task_main = git("show", f"{MAIN_REF}:docs/artifacts/tasks/TASK-073.json")[0] or ""
    check("TASK-073(main): A2 우선·A1 보존·HRESP-20261216-02 연결",
          "A2 우선" in task_main and "A1 추출·구조화 기존 설계 보존" in task_main
          and "HRESP-20261216-02_r04-scope-clarification.md" in task_main)

    # 13. 고정·상대 링크
    set_group("G13_링크")
    # v0.8: 같은 파일을 이전 판(v0.7 근거)과 12/18 최신 판으로 함께 가리키므로 허용 blob을 집합으로 둔다
    want_blob = {"TASK-072_reference-monitoring-integrated-design-v0.7": {BLOB["R03"]},
                 "TASK-072_reference-monitoring-integrated-design-v0.8": {BLOB["R03_V08"]},
                 "TASK-072_R03-module-contract-summary": {BLOB["R03_CONTRACT"], BLOB["R03_CONTRACT_V2"]},
                 "TASK-072_R04-R05-contract-crosscheck": {BLOB["R03_CROSS"]},
                 "TASK-072_prompie-faq-fixed-questions-observation": {BLOB["R03_PROMPIE_FAQ"]},
                 "TASK-072_independent-review-eight-criteria": {BLOB["R03_REVIEW8"]},
                 "IV-TASK-074-R03-R04": {BLOB["R05_IV"]},
                 "TASK-072_final-closeout": {BLOB["R03_CLOSEOUT"]},
                 "TASK-074": {BLOB["R05"], BLOB["R05_V2"], BLOB["R05_V3"]}, "REQUEST-WORK-IO": {BLOB["R01_IO"]},
                 "R01-KMONG-PLATFORM-REFERENCE": {BLOB["KMONG_REF"]}, "openapi-v08": {BLOB["R01_API"]},
                 "db-review-v11/schema.sql": {BLOB["V11_SQL"]}, "db-review-v11/json-values": {BLOB["V11_JSON"]},
                 "integrity-rules-20261217": {BLOB["V11_RULES"], BLOB["V11_RULES_FINAL"]},
                 "conversion-regression-20261217": {BLOB["V11_REG"]}}
    for commit, path in re.findall(r"https://github\.com/ik-e/chaja-you/blob/([0-9a-f]{40})/([^)\s#]+)", doc):
        path = unquote(path)
        out, err = git("rev-parse", f"{commit}:{path}")
        expect = next((v for k, v in want_blob.items() if k in path), None)
        check(f"고정 링크 {commit[:8]}:{Path(path).name[:40]}", out is not None and (expect is None or out.strip() in expect), err)
    for link in sorted(set(re.findall(r"\]\(((?!https?://|#)[^)]+)\)", doc))):
        target = (WS / unquote(link.split("#", 1)[0])).resolve()
        try:
            rel = target.relative_to(ROOT).as_posix()
        except ValueError:
            check(f"상대 링크 {link}", False, "저장소 밖")
            continue
        ok_local = target.exists()
        ok = ok_local or git("cat-file", "-e", f"{MAIN_REF}:{rel}")[0] is not None
        check(f"상대 링크 {Path(rel).name[:50]}", ok, rel)

    # 14. DB V11 반영
    set_group("G14_DB_V11반영")
    newp = {d: sorted(set(schema[d].get("properties", {})) - set(v10schema[d].get("properties", {}))) for d in schema if d in v10schema}
    check("V10→V11 레슨 추가 필드는 faq·notice·note뿐", {d: v for d, v in newp.items() if v and d.startswith("Lesson_")} == {"Lesson_Lesson": ["faq", "notice"], "Lesson_Pricing": ["note"]},
          {d: v for d, v in newp.items() if v})
    c_rows = table_rows(section(doc, "### 2.5", "## 3."), r"C-\d{2}")
    check("§2.5 V11 변경 C-01~C-08", [c[0] for c in c_rows] == [f"C-{n:02d}" for n in range(1, 9)])
    moved = {x["field_id"]: x["lesson_paths_v11"] for x in erows if x["lesson_paths_v11"] != by_id[x["field_id"]]["lesson_paths"]}
    want_moved = {"KMONG-P08.4-F02": ["lesson.faq[].question"], "KMONG-P08.4-F03": ["lesson.faq[].answer"], "TALING-P06.6-F01": ["lesson.notice"],
                  "PROMPIE-P19-F02": ["lesson.packages[].pricing.note"], "PROMPIE-P20-F01": ["lesson.faq[].question", "lesson.faq[].answer"]}
    check("V11 경로 제안은 5개 규칙뿐", moved == want_moved, moved)
    check("규칙 원본 경로·V11 제안 경로가 모두 V11에 실재", all(resolve(p) for x in erows for p in x["lesson_paths"] + x["lesson_paths_v11"]),
          [p for x in erows for p in x["lesson_paths"] + x["lesson_paths_v11"] if not resolve(p)][:5])
    e03 = {x["field_id"]: x["executor"] for x in exe03["rules"]}
    check("v0.4→v0.5 주체 변경은 AI→CODE 4개뿐", {f: (e03[f], x["executor"]) for f, x in emap.items() if e03[f] != x["executor"]}
          == {f: ("AI_ASSIST", "CODE") for f in ("KMONG-P08.4-F02", "KMONG-P08.4-F03", "TALING-P06.6-F01", "PROMPIE-P19-F02")})
    check("규칙 원본에 faq·notice·note 경로 0개(Q-V11-02)", not [r["field_id"] for r in rules for p in r["lesson_paths"] if re.search(r"faq|notice|\.note", p)])
    reg = json.loads(blob_text("V11_REG"))["checks"]["candidates"]
    check("R01 새 필드 후보 5개에 PROMPIE-P19-F02 없음(Q-V11-01)", len(reg) == 5 and "PROMPIE-P19-F02" not in {c["id"] for c in reg})
    faq_p = {x["platform"] for x in erows if any("lesson.faq" in p for p in x["lesson_paths_v11"])}
    not_p = {x["platform"] for x in erows if "lesson.notice" in x["lesson_paths_v11"]}
    check("FAQ 필드 크몽·프람피, 공지 필드 탈잉(Q-V11-03)", faq_p == {"kmong", "prompie"} and not_p == {"taling"}, (faq_p, not_p))
    body_p = {r["platform"] for r in rules if emap[r["field_id"]].get("group") == "COMPOSE_TEMPLATE"}
    check("서술 본문 규칙은 숨고 제외 6개 플랫폼", body_p == set(PLATFORMS) - {"soomgo"} and "6개 플랫폼에는 그대로 전달" in doc, body_p)
    own = sum((r.get("material_source") or {}).get("kind") == "OWNED_FILE" for r in rules)
    check("올린 파일 전용 자료 규칙 11개(Q-V11-07)", own == 11 and "자료 규칙 11개" in doc and "13개 중 11개" in doc, own)
    content = {"lesson": {"faq": [{"question": "악기가 없어도 되나요?", "answer": "연습실 악기를 씁니다."}], "notice": "당일 취소는 1회 차감됩니다.",
                          "packages": [{"pricing": {"note": "연습실 대관료 별도"}}]}}

    def v11ok(name, inst):
        return not validate(inst, v11root["$defs"][name], v11root)
    check("§5.4 V11 예시(FAQ·공지·가격 참고)가 V11 스키마 통과", v11ok("Lesson_Content", content)
          and all(t in doc for t in ("연습실 악기를 씁니다.", "당일 취소는 1회 차감됩니다.", "연습실 대관료 별도")))
    check("답변 없는 FAQ·단위 없는 금액은 JSON Schema 거부", not v11ok("Lesson_Content", {"lesson": {"faq": [{"question": "q"}]}})
          and not v11ok("Lesson_Pricing", {"amount": 50000}) and v11ok("Lesson_Pricing", {"note": "별도 문의"}))
    item = {"platform_id": 1, "url": "https://example.com/l/1", "record_id": 1, "content": {"lesson": {"title": "t"}}}
    check("반영본: 등록물 배열 통과, 빈 배열·V10 객체 거부", v11ok("Lesson_Applied", [item, dict(item, url="https://example.com/l/2")])
          and not v11ok("Lesson_Applied", []) and not v11ok("Lesson_Applied", {"content": {}, "applied_refs": []}))
    check("Reference: 후보 7개가 {version, pages}로 통과, 배열만은 거부",
          all(v11ok("PlatformReference", {"version": 1, "pages": cands[p]}) and not v11ok("PlatformReference", cands[p]) for p in PLATFORMS))
    check("외부 URL(http·#) 자료 통과", v11ok("Lesson_Materials", [{"url": "http://example.com/v#t=10", "targets": ["/latest/lesson", "/applied/0/content/lesson"]}]))
    pins_rows = [strip_md(c[0]) for c in table_rows(section(doc, "### 5.8", "## 6."), r"`[a-z_]+`[^|]*")]
    check("§5.8 pins 8행(추가 항목 포함)", len(pins_rows) == 8 and {"reference_version (추가)", "lesson_updated_at"} <= set(pins_rows)
          and any(p.startswith("target_url·applied_digest") for p in pins_rows)
          and "platform_id, reference_version, reference_digest, rules_blob}" in section(doc, "### 2.3", "### 2.4")
          and "platform_id, reference_version, reference_digest, rules_blob}" in section(doc, "### 12.3", "## 13."), pins_rows)
    q_rows = table_rows(section(doc, "### 12.1", "### 12.2"), r"\*\*Q-V11-\d{2}\*\*")
    check("§12.1 공유 사항 11건 = 요약·변경 이력 수치", [strip_md(c[0]) for c in q_rows] == [f"Q-V11-{n:02d}" for n in range(1, 12)]
          and "보완점 11건" in doc, len(q_rows))
    check("공유 사항마다 대상·내용·근거·제안 있음", all(len(c) == 5 and all(c) for c in q_rows))
    api = json.loads(blob_text("R01_API"))["components"]["schemas"]
    sec122 = section(doc, "### 12.2", "## 13.")
    st_rows = [strip_md(c[0]) for c in table_rows(sec122, r"`[a-z_]+`") if strip_md(c[0]) in api["Preparation"]["properties"]["status"]["enum"]]
    check("§12.2 준비 상태 9종 = API 후보 0.8.0", sorted(st_rows) == sorted(api["Preparation"]["properties"]["status"]["enum"]) and len(st_rows) == 9, st_rows)
    goal, prov = api["PreparationGoal"]["properties"], api["Preparation"]["properties"]["provenance"]["properties"]
    check("§12.2 요청·provenance 이름 = API 후보 0.8.0", set(goal) == {"purpose", "target", "lesson_id", "supplement"}
          and set(api["Target"]["properties"]) == {"platform_id", "url", "external_id"}
          and set(prov) == {"platform_id", "reference_version", "lesson_id", "latest_basis"}
          and all(f"`{k}`" in doc for k in ("purpose", "target.platform_id", "target.url", "supplement", "latest_basis", "external_id")), list(prov))
    db_txt = read_text(DB_SCRIPT)
    db_ids = {int(n) for n in re.findall(r"check\((\d+), ", db_txt)}
    cited = {int(n) for n in re.findall(r"\bDB-(\d{2})\b", doc)}
    check("DB 동작 확인 번호 실재(스크립트 16건)", db_ids == set(range(1, 17)) and cited and cited <= db_ids, sorted(cited - db_ids))
    check("DB 확인 스크립트가 같은 V11 schema.sql 사용", BLOB["V11_SQL"] in db_txt)
    d_ids = [strip_md(c[0]) for c in table_rows(section(doc, "## 14.", "## 15."), r"\*{0,2}D-\d{2}\*{0,2}")]
    check("결정 요청 D-01~D-17(D-10 결번)", d_ids == [f"D-{n:02d}" for n in range(1, 18) if n != 10], d_ids)
    stale_pat = r"PAIR_QUOTE|최대 16개|AI_ASSIST` 24|`CODE` 111|87\.9%"
    body5 = re.sub(r"- \*\*전체 대비 AI 보조 비율.*", "", section(doc, "## 1. 범위 결정", "## 13."))
    left = [l[:80] for l in body5.splitlines() if re.search(stale_pat, l) and "뺐다" not in l]
    check("본문에 v0.4 수치·작업 유형이 남지 않음", not left, left[:3])
    bad_tbl, ncol = [], None
    in_code = False
    for no, line in enumerate(doc.splitlines(), 1):
        if line.startswith("```"):
            in_code = not in_code
        if in_code or not line.startswith("|"):
            ncol = None
            continue
        n = len(re.findall(r"(?<!\\)\|", line))
        if ncol is None:
            ncol = n
        elif n != ncol:
            bad_tbl.append((no, n, ncol))
    check("모든 표의 칸 수가 일정함", not bad_tbl, bad_tbl[:5])

    # 16. v0.7: 12/18 R01 2차 회신(API 독립 계약·D-16 수정 가능 사항) + R03 v0.8 정합(프람피 16문항·is_supported·effect.operation·UPDATE/RESTORE·A8 incident)
    set_group("G16_v07_팀회신_R03v08정합")
    info = section(doc, "## 문서 정보", "## 변경 이력")
    hist = section(doc, "## 변경 이력", "## 핵심 요약")
    check("문서 정보 v0.8·기준일 12-18·이전 판에 v0.7·마무리본 상태·DB V11 확정본 기준",
          "| 버전 | v0.8 |" in info and "| 최종 수정일 | 2026-12-18 |" in info and "논리설계서_v0.7.md)" in info
          and "A2 논리 설계 마무리본" in info and "`6837c4ed`" in info and "최종" not in info.split("| 버전 |")[1].split("\n")[0])
    check("변경 이력 v0.7.1·v0.8 행(v0.8 변경 ①~⑤)", "| v0.7.1 |" in hist and "| **v0.8** | **2026-12-18** |" in hist
          and all(m in hist.split("| **v0.8**", 1)[1] for m in "①②③④⑤"))
    check("변경 이력 v0.7 행에 6개 변경(①~⑥)", "| **v0.7** | **2026-12-18** |" in hist and all(m in hist.split("| **v0.7**", 1)[1] for m in "①②③④⑤⑥"))
    s123 = section(doc, "### 12.3 통합 설계 제출 정리", "## 13.")
    heads = re.findall(r"^\*\*([①②③④⑤]) ([^*]+)\*\*$", s123, flags=re.M)
    check("§12.3 항목 5개(모듈 책임·입출력 계약·요청/제공·오류 전달·미확정)", [h[0] for h in heads] == list("①②③④⑤")
          and [h[1] for h in heads] == ["모듈 책임", "외부 입출력 계약 (API 후보 비종속 · 누락 없는 전달 구조)", "요청·제공 기능", "오류 시 전달 정보", "미확정·추가 검증 및 수정 가능 사항"], heads)
    indep_fields = ("`run_status`", "`readiness`", "`resolved_target_url`", "`items[]`", "`unresolved[]`", "`pins`", "`reference_signals[]`", "`use_failure_feedback[]`", "`error`")
    s123_out = section(s123, "*출력 (결과·미확정 정보·후속 처리 정보 전체)*", "**③ 요청·제공 기능**")
    check("§12.3 API 독립 출력 계약 필수 필드 9종 완비", all(f in s123_out for f in indep_fields), [f for f in indep_fields if f not in s123_out])
    err_ids = set(re.findall(r"\bE\d{2}\b", s123))
    e_table = {c[0] for c in table_rows(section(doc, "### 7.2", "### 7.3"), r"E\d{2}")}
    check("§12.3이 인용한 예외 ID가 §7.2에 실재", err_ids and err_ids <= e_table, sorted(err_ids - e_table))
    conv = set(re.findall(r"`(CONV_[A-Z_]+)`", s123))
    sec72 = section(doc, "### 7.2", "### 7.3")
    check("§12.3이 인용한 CONV_ 코드가 §7.2에 실재", conv and all(c in sec72 for c in conv), sorted(c for c in conv if c not in sec72))
    d16 = [r for r in table_rows(section(doc, "## 14.", "## 15."), r"\*\*D-16\*\*")]
    sec55 = section(doc, "### 5.5", "### 5.6")
    mod_rows = table_rows(sec55, r"본문 형식·구분자|글자 수 초과 처리|복수 FAQ 표기·상한|숨고 적용 여부|금지어·정책 충돌")
    check("D-16 잠정 채택·미확정 사유 및 수정 가능 사항 5건 기록(§5.5·§14 일치)", len(d16) == 1
          and "공지 본문 상단·FAQ 본문 하단" in d16[0][3] and "AI 없음" in d16[0][3]
          and "공지를 본문 **상단**, FAQ를 본문 **하단**" in sec55 and "SOURCE_NOT_MAPPED" in sec55
          and "확인하기 어려운 작업" in sec55 and len(mod_rows) == 5, (len(mod_rows), d16))
    sec57 = section(doc, "### 5.7", "### 5.8")
    check("§5.7 수정 대상: 그룹 반영본 1건 자동 확정·URL 표시, 0건·2건 이상 E31, target_url 있으면 일치 필수",
          "**1건:** URL이 없으면 자동 확정" in sec57 and "0건 또는 2건 이상:**" in sec57
          and "`target_url` 유무와 무관하게 건수를 먼저 검사" in sec57
          and "반드시 일치해야 하며" in sec57 and "1건이어도 자동" not in doc, "")
    e31 = next((r for r in table_rows(sec72, r"E31")), [""] * 8)
    t05 = next((r for r in table_rows(section(doc, "### 8.3", "## 9."), r"T05")), [""] * 5)
    cv48 = next((r for r in table_rows(section(doc, "## 11.", "## 12."), r"\*\*CV-48\*\*")), [""] * 7)
    check("E31·T05·CV-48이 같은 기준(0건 또는 2건 이상, 1건이면 자동 확정)",
          "0건 또는 2건 이상" in e31[4] and "0건 또는 2건 이상" in t05[2] and "유무와 무관하게" in e31[4] and "유무와 무관하게" in t05[2]
          and "URL A 지정 모두 차단" in cv48[2] and "후보 2건" in cv48[3], (e31[4:5], t05[2:3], cv48[2:4]))
    e05 = next((r for r in table_rows(sec72, r"E05")), [""] * 8)
    cv55 = next((r for r in table_rows(section(doc, "## 11.", "## 12."), r"\*\*CV-55\*\*")), [""] * 7)
    sec58 = section(doc, "### 5.8", "---\n\n## 6.")
    check("낡은 Reference 버전은 STALE · CONV_REFERENCE_NOT_CURRENT (E05·CV-55·§5.8), FAILED로 쓰지 않음",
          "`STALE` · `CONV_REFERENCE_NOT_CURRENT`" in e05[6] and "`STALE` · `CONV_REFERENCE_NOT_CURRENT`" in cv55[3]
          and "`STALE` · `CONV_REFERENCE_NOT_CURRENT`" in sec58 and "`FAILED` · `CONV_REFERENCE_NOT_CURRENT`" not in doc, (e05[6:7], cv55[3:4]))
    gen_lines = [l for l in doc.replace(section(doc, "## 13.", "## 14."), "").splitlines() if re.search(r"generation|revision_id", l)]
    ok_gen = [l for l in gen_lines if l.startswith("| v0.6") or any(k in l for k in ("쓰지 않", "없이", "없음", "폐기"))]
    check("generation·revision_id는 변경 이력과 '쓰지 않는다/폐기' 설명에만 남음", len(gen_lines) == len(ok_gen) and len(gen_lines) >= 5,
          [l[:60] for l in gen_lines if l not in ok_gen])
    check("reference_digest는 pages만 RFC 8785 후 SHA-256 (§5.8 표·§12·변경 이력)",
          "RFC 8785(JSON 정규화) 후 SHA-256" in sec58 and doc.count("RFC 8785") >= 5 and "RFC 8785 정규화 후 SHA-256" in section(doc, "## 12.", "### 12.1"))
    def _utf16_sorted(o):
        if isinstance(o, dict):
            return {k: _utf16_sorted(o[k]) for k in sorted(o, key=lambda s: s.encode("utf-16-be"))}
        if isinstance(o, list):
            return [_utf16_sorted(v) for v in o]
        return o
    def _risky(o):
        if isinstance(o, dict):
            return any(any(ord(ch) > 0xFFFF for ch in k) or _risky(v) for k, v in o.items())
        if isinstance(o, list):
            return any(_risky(v) for v in o)
        return isinstance(o, float) or (isinstance(o, int) and not isinstance(o, bool) and abs(o) > 2 ** 53)
    same = {}
    for p, cj in cands.items():
        pages = cj["pages"] if isinstance(cj, dict) and "pages" in cj else cj
        legacy = json.dumps(pages, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        rfc = json.dumps(_utf16_sorted(pages), separators=(",", ":"), ensure_ascii=False)
        same[p] = legacy == rfc and not _risky(pages)
    check("후보 7개: 기존 정규화와 RFC 8785 결과 동일(소수·큰 정수·보충 평면 키 없음)", len(same) == 7 and all(same.values()), same)
    s122 = section(doc, "### 12.2", "### 12.3")
    check("§12.2 기존 API 후보 참고 전환(구속 기준 아님)·단일 상태 제약 종료·provenance 해소",
          "구속 기준 아님" in s122 and "종료(12/18 R01 2차 회신)" in s122 and "해소(12/18 R01 회신) — `provenance`" in s122, "")
    q08 = next((r for r in table_rows(section(doc, "### 12.1", "### 12.2"), r"\*\*Q-V11-08\*\*")), [""] * 5)
    q11 = next((r for r in table_rows(section(doc, "### 12.1", "### 12.2"), r"\*\*Q-V11-11\*\*")), [""] * 5)
    d04 = next((r for r in table_rows(section(doc, "## 14.", "## 15."), r"\*\*D-04\*\*")), [""] * 4)
    d07 = next((r for r in table_rows(section(doc, "## 14.", "## 15."), r"D-07")), [""] * 4)
    check("D-04·D-07·Q-V11-08·Q-V11-11 해소 표시",
          q08[4].startswith("**해소(12/18") and q11[4].startswith("**해소(12/18")
          and d04[3].startswith("**해소(12/18") and d07[3].startswith("**해소·반영(12/18"), (q08[4][:20], q11[4][:20], d07[3][:20]))
    # 프람피 고정 질문 16문항 원문 대조 (R03 관측 문서 2절과 1:1 일치)
    r03_faq_txt = blobs["R03_PROMPIE_FAQ"] or ""
    r03_faq_rows = [(int(c[0]), c[1], c[2]) for c in table_rows(section(r03_faq_txt, "## 2. 문항 목록", "## 3."), r"\d+")]
    sec535 = section(doc, "#### (5)", "### 5.4")
    doc_faq_rows = [(int(c[0]), c[1], c[2]) for c in table_rows(sec535, r"\d+")]
    check("§5.3 (5) 프람피 고정 질문 16문항(faq_id 1~16·그룹·문구) R03 관측 원문과 1:1 일치",
          len(r03_faq_rows) == 16 and doc_faq_rows == r03_faq_rows and "15~1,000자" in sec535 and "#faqBtn{n}" in sec535 and "답변만 삭제" in sec535,
          (len(doc_faq_rows), set(doc_faq_rows) ^ set(r03_faq_rows)))
    # R03 v0.8 정합 (is_supported, actions[].effect.operation, UPDATE/RESTORE 통지, A8 열린 incident)
    body_active = section(doc, "## 2. 모듈 정의", "## 13. 자체 검증 결과")
    bad_legacy = [tok for tok in ("admission != OPEN", "admission: OPEN", "ReferenceRead", "ACTIVE_CONFIRMED", "ROLLBACK_CONFIRMED")
                  if any(tok in l and "폐기" not in l for l in body_active.splitlines())]
    check("R03 v0.8 정합: 구버전 admission/ReferenceRead/ACTIVE_CONFIRMED 표기 제거", not bad_legacy, bad_legacy)
    sec85 = section(doc, "### 8.5", "### 8.6")
    sec12 = section(doc, "## 12.", "### 12.1")
    check("R03 v0.8 정합: is_supported·actions[].effect.operation·UPDATE/RESTORE 통지·열린 incident(A8/E34) 반영",
          "`is_supported`가 `false`" in sec85 and "열린 incident" in sec85 and "E34" in sec85
          and "actions[].effect.operation" in section(doc, "### 5.6", "### 5.7")
          and "actions[].effect.operation" in sec72
          and all(f in sec12 for f in ("`platform_key`", "`reference_row_id`", "`reference_version`", "`previous_version`", "`reference_digest`", "`change_kind`", "`restored_from_version`", "`UPDATE`", "`RESTORE`")), "")

    # 17. v0.8 검증 지적 보완·모듈 간 계약 정합 재검증
    set_group("G17_v08_검증보완_계약정합")
    r05iv = json.loads(blobs["R05_IV"] or "{}")
    r05f = {f["id"]: f for f in r05iv.get("findings", [])}
    pg = next((s for s in r05iv.get("checks", {}).get("source_suites", []) if s["id"] == "PG-R04"), {})
    check("검증 보고 원문: R05 F-R04-01(명시 URL 그룹 중복)·PG-R04 NOT_RUN 실재",
          "그룹 중복 차단이 그 분기에 명시돼 있지 않다" in r05f.get("F-R04-01", {}).get("finding", "") and pg.get("status") == "NOT_RUN")
    s124 = section(doc, "### 12.4", "### 12.5")
    if_rows = table_rows(s124, r"IF-\d{2}")
    verdicts = Counter(re.sub(r"\s*\(.*\)$", "", strip_md(c[5])) for c in if_rows)
    tally = re.search(r"일치 (\d+)\(.*?보완 (\d+)\(.*?정정 (\d+)\(.*?확인 요청 (\d+)\(", s124)
    check("§12.4 접점 IF-01~IF-18, 칸 6개, 판정 합계 줄 = 표(일치·보완·정정·확인 요청)",
          [c[0] for c in if_rows] == [f"IF-{n:02d}" for n in range(1, 19)] and all(len(c) == 6 and all(c) for c in if_rows)
          and tally and verdicts == Counter({"일치": int(tally.group(1)), "보완": int(tally.group(2)), "정정": int(tally.group(3)), "확인 요청": int(tally.group(4))})
          and "접점 18개" in doc and f"일치 {verdicts['일치']}개, 보완 {verdicts['보완']}개, 정정 {verdicts['정정']}개, 상대 확인 요청 {verdicts['확인 요청']}개" in doc,
          (dict(verdicts), tally.groups() if tally else None))
    # STALE 종료 경로
    s81 = {c[0]: c for c in table_rows(section(doc, "### 8.1", "### 8.2"), r"S\d")}
    t_rows = {c[0]: c for c in table_rows(section(doc, "### 8.3", "## 9."), r"T\d{2}")}
    c71 = next((c for c in table_rows(section(doc, "### 7.1", "### 7.2"), r"기준 정보")), [""] * 4)
    check("STALE 종료 경로: S8 출력·T06·T19·§7.1·§7.3이 모두 STALE을 포함",
          "STALE" in " ".join(s81.get("S8", [])) and "최대가 아님" in t_rows.get("T06", [""] * 5)[2]
          and "STALE" in t_rows.get("T19", [""] * 5)[3] and "STALE" in c71[2]
          and "FAILED 또는 STALE" in section(doc, "### 7.3", "### 7.4"), (s81.get("S8"), t_rows.get("T19")))
    # I9 필드 = R03 정의
    s123 = section(doc, "### 12.3 통합 설계 제출 정리", "## 13.")
    fb = next((c for c in table_rows(s123, r"`use_failure_feedback\[\]`")), [""] * 3)
    check("I9 필드 = R03 계약 정의(버전 행·reference_version·reference_digest·failed_page·field_id·binding), 이전 이름 없음",
          all(k in fb[1] for k in ("`platform_id`(버전 행)", "`reference_version`", "`reference_digest`", "`failed_page`", "`field_id`", "`binding`", "`E05`", "`E13`"))
          and not re.search(r"applied_reference|failed_item|`platform_key`, `applied", doc.replace(s124, "")), fb[1][:120])
    # I3 미제공
    prov = [c for c in table_rows(s123, r"A2가 제공|제공하지 않음")]
    check("I3 보조 dry-run: 제공 주장 없음, 미제공 행·변경 가능 사항(M-03) 있음",
          not any("I3" in c[1] for c in prov if c[0] == "A2가 제공") and any(c[0] == "제공하지 않음" and "`I3`" in c[1] for c in prov)
          and "| M-03 |" in section(doc, "### 12.6", "## 13."))
    # E05 감지 조건
    hist_sec = section(doc, "## 변경 이력", "## 핵심 요약")
    e05_lines = [l[:60] for l in doc.replace(hist_sec, "").replace(section(doc, "## 13.", "## 14."), "").replace(s124, "").splitlines()
                 if re.search(r"`digest` 불일치|digest` 대조만", l)]
    check("E05 감지 조건에 'digest 불일치' 없음(변경 이력·§12.4·§13 설명 제외)", not e05_lines, e05_lines)
    # digest 표기
    check("digest 표기 sha256:<hex> (§5.8·§12.3 ② pins·§12 정합 요약)",
          "`sha256:`" in section(doc, "### 5.8", "## 6.") and "`sha256:<hex>`" in section(s123, "| `pins` |", "| `reference_signals[]` |")
          and "`sha256:<hex>`" in section(doc, "## 12.", "### 12.1"))
    # A8 조회·상태값 누락
    e_tbl = {c[0]: c for c in table_rows(section(doc, "### 7.2", "### 7.3"), r"E\d{2}")}
    a8 = next((c for c in table_rows(s123, r"조회 요청 \(incident, `A8`\)")), [""] * 4)
    cv57 = next((c for c in table_rows(section(doc, "### 11.2", "### 11.3"), r"\*\*CV-57\*\*")), [""] * 7)
    check("A8 조회 요청(입력·S2 시점)·상태값 누락 시 보류(E34·CV-57 ③)",
          all(k in a8[1] for k in ("`platform_key`", "`operation`", "`binding`")) and "S2" in a8[3] and "상태값 누락" in a8[3]
          and "상태값 누락" in e_tbl.get("E34", [""] * 5)[4] and "③" in cv57[2] and "INCIDENT_STATUS_UNKNOWN" in cv57[3], a8[:1])
    # E35 실데이터: 규칙이 가리키지 않는 필수 INPUT
    req_inputs, e35 = 0, {}
    for p in PLATFORMS:
        locs = {(r["reference"]["binding"]["page_url"], r["reference"]["binding"]["locator"]) for r in rules
                if r["platform"] == p and r["reference"]["binding"]}
        bpages = {pu for pu, _ in locs}
        for op in ("CREATE", "UPDATE"):
            opages = {pg["page_url"] for pg in cands[p] for it in pg.get("items") or [] for a in it.get("actions") or []
                      if (a.get("effect") or {}).get("operation") == op}
            miss = []
            for pg in cands[p]:
                for it in pg.get("items") or []:
                    loc = it["locator"].get("fixed") or it["locator"].get("pattern")
                    for a in it.get("actions") or []:
                        req = a["type"] == "INPUT" and any(c["kind"] == "value_required" and c.get("value") for c in a.get("constraints") or [])
                        if req and op == "CREATE":
                            req_inputs += 1
                        if req and pg["page_url"] in (bpages | opages) and (pg["page_url"], loc) not in locs:
                            miss.append(pg["page_url"])
            e35[(p, op)] = miss
    nz = {k: len(v) for k, v in e35.items() if v}
    check("E35 실데이터: 필수 INPUT 14개 중 규칙 없는 2개 = 크몽 /my-gigs/new(CREATE·UPDATE 각 2), 다른 플랫폼 0",
          req_inputs == 14 and nz == {("kmong", "CREATE"): 2, ("kmong", "UPDATE"): 2}
          and all(u.endswith("/my-gigs/new") for u in e35[("kmong", "CREATE")])
          and "필수 INPUT 14개 중 2개" in doc and "다른 6개 플랫폼은 0건" in doc, (req_inputs, nz))
    e35row = e_tbl.get("E35", [""] * 8)
    check("E35 행: 변환 불가·S3·REQUIRED_ITEM_UNMAPPED·PREVIEW_ONLY·CV-59, §7.1 분류·§8.5·R-12 연결",
          e35row[1] == "변환 불가" and "REQUIRED_ITEM_UNMAPPED" in e35row[6] and "PREVIEW_ONLY" in e35row[6] and e35row[7] == "CV-59"
          and "E35" in section(doc, "### 8.5", "### 8.6") and "| R-12 |" in doc and "E33~E35" in c71[0] + section(doc, "### 7.1", "### 7.2"))
    # R05 F-R04-01 사례를 §5.7 판정 순서(그룹 건수 → URL 일치)로 재현
    sec57 = section(doc, "### 5.7", "### 5.8")

    def decide(op, target_url, group_urls):
        if op == "CREATE":
            return "E01" if target_url else "OK"
        if len(group_urls) != 1:
            return "E31"
        if target_url and target_url != group_urls[0]:
            return "E32"
        return "OK"
    order_ok = 0 <= sec57.find("0건 또는 2건 이상") < sec57.find("반드시 일치해야")
    check("R05 F-R04-01 재현: 그룹 URL A·B + A 지정 → E31, 1건 불일치 → E32, CREATE+URL → E01 (문서 문구와 같은 순서)",
          order_ok and decide("UPDATE", "A", ["A", "B"]) == "E31" and decide("UPDATE", "X", ["A"]) == "E32"
          and decide("CREATE", "A", []) == "E01" and decide("UPDATE", None, ["A"]) == "OK"
          and "`CREATE`에 `target_url` 지정" in e_tbl.get("E01", [""] * 5)[4]
          and "1건이며 `target_url`이 그 URL과 일치하지 않음" in e_tbl.get("E32", [""] * 5)[4], order_ok)
    # 사유 코드 전수
    s4 = section(s123, "**사유 코드 전수", "**⑤ 미확정")
    code_rows = table_rows(s4, r"실행|항목|실행 근거")
    table_codes = set().union(*(set(re.findall(r"`([A-Z][A-Z_]+)`", c[1])) for c in code_rows)) if code_rows else set()
    NON_REASON = STATUSES | {"PREVIEW_ONLY", "NOT_READY", "READY_FOR_APPROVAL", "COMPLETED", "NEEDS_USER", "STALE", "FAILED",
                             "CHANGED", "SAME", "UNKNOWN", "NOT_APPLICABLE", "CODE", "AI", "USER", "OPEN", "PASS", "FAIL"}
    used = set()
    for blk in (section(doc, "### 6.1", "### 6.2"), section(doc, "### 7.2", "### 7.3"), section(doc, "### 8.5", "### 8.6"),
                section(s123, "**④ 오류 시 전달 정보**", "**사유 코드 전수")):
        for row in blk.splitlines():
            if row.startswith("| "):
                used |= {t for t in re.findall(r"`([A-Z][A-Z_]+)`", row) if "_" in t or t in {"AMBIGUOUS", "UNBOUND"}}
    used -= NON_REASON | {"CHOICE_SELECT", "SPAN_QUOTE", "INDEX_CLASSIFY", "EXACT_PRICE", "AI_ASSIST", "FULL_ADDRESS", "PIN", "HOLD_RULE_X"}
    outside = doc.replace(s4, "")
    check("사유 코드 전수 표 ⊇ §6.1·§7.2·§8.5·§12.3 ④에서 쓰는 사유 코드, 표의 코드는 모두 본문 근거 위치에 실재",
          len(code_rows) >= 38 and used <= table_codes and all(f"`{c}`" in outside for c in table_codes),
          (sorted(used - table_codes), sorted(c for c in table_codes if f"`{c}`" not in outside)))
    # 실행 결과별 출력 필드 유무
    out_rows = table_rows(s123, r"`(?:COMPLETED|NEEDS_USER|STALE|FAILED)`.*")
    check("실행 결과별 출력 필드 유무 4행(정상·T05 조기 종료·STALE·FAILED), 생략 규칙 명시",
          len(out_rows) == 4 and "`T05`" in out_rows[1][0] and out_rows[2][0].startswith("`STALE`") and out_rows[3][0].startswith("`FAILED`")
          and "\"없음\"이면 응답에 넣지 않고" in s123 and "생략하면 빈 묶음 `{}`" in s123, [c[0][:30] for c in out_rows])
    # R05 9.8·9.6 정합
    check("R05 9.8: when_runtime_checks 원소·참/거짓/판단 불가, applied_digest 참조 인계(재계산 없음)",
          all(k in s123 for k in ("`{check_id, field_id, page_url, locator, when", "참이면", "거짓이면", "판단할 수 없으면", "다시 계산하지 않고"))
          and "독립 재계산" in s123)
    check("R05 9.6: 계정 프로필 항목은 반영본 비교 NOT_APPLICABLE (§5.7)", "`NOT_APPLICABLE`" in sec57 and "PROMPIE-P20-F01" in sec57 and "R05 9.6" in sec57)
    s12tbl = section(doc, "## 12.", "**R03 v0.8과 정합")
    check("§12 연결 표: O3 회신 행·R05 간접 경로 행·R05 인계에 when_runtime_checks[]",
          "R03 필수 신규 항목 통지(`O3`) → R04" in s12tbl and "R05 실행 결과 → A2 (간접)" in s12tbl and "`when_runtime_checks[]`" in s12tbl)
    check("충족 주체에 R04 포함(§5.5·§12.3 owner)", "R04(규칙 위치 매핑 보완 제안)" in section(doc, "### 5.5", "### 5.6") and "owner(USER/R03/R04/R01/R05)" in s123)
    check("DB V11 확정본 반영: Q-V11-04 확정 표시·§12.3 ⑤", "확정됐다" in next((c[4] for c in table_rows(section(doc, "### 12.1", "### 12.2"), r"\*\*Q-V11-04\*\*")), "")
          and "DB V11 확정본(`6837c4ed`) 무결성 규칙에 반영됨" in s123)
    # §12.5·§12.6·§13.1 표
    pv = table_rows(section(doc, "### 12.5", "### 12.6"), r"PV-\d{2}")
    check("§12.5 구현 이후 검증 PV-01~PV-13: 칸 7개(대상·이유·방법·완료 증거·담당·근거) 모두 채움",
          [c[0] for c in pv] == [f"PV-{n:02d}" for n in range(1, 14)] and all(len(c) == 7 and all(c) for c in pv), len(pv))
    pv_txt = section(doc, "### 12.5", "### 12.6")
    check("§12.5가 검증 보고의 실행 공백(H02·F01·F02·F03·CHK-05·CHK-07·PG-R04)을 모두 연결",
          all(k in pv_txt for k in ("`H02`", "`F01`", "`F02`", "`F03`", "`CHK-05`", "`CHK-07`", "`PG-R04`")))
    mm = table_rows(section(doc, "### 12.6", "## 13."), r"M-\d{2}")
    check("§12.6 변경 가능 사항 M-01~M-14: 칸 6개(현재 기준·바뀔 내용·사유·결정·영향 위치) 모두 채움",
          [c[0] for c in mm] == [f"M-{n:02d}" for n in range(1, 15)] and all(len(c) == 6 and all(c) for c in mm), len(mm))
    refs = set(re.findall(r"`((?:IF|PV|M)-\d{2})`", doc))
    defined = {c[0] for c in if_rows} | {c[0] for c in pv} | {c[0] for c in mm}
    check("본문의 IF-·PV-·M- 참조가 모두 정의된 행을 가리킴", refs and refs <= defined, sorted(refs - defined))
    vf = table_rows(section(doc, "### 13.1", "## 14."), r"(?:VF|IC)-\d{2}")
    check("§13.1 검증 지적 VF-01~VF-07·IC-01~IC-13: 출처·내용·보완 위치·재검증 방법·결과 모두 기록",
          [c[0] for c in vf] == [f"VF-{n:02d}" for n in range(1, 8)] + [f"IC-{n:02d}" for n in range(1, 14)]
          and all(len(c) == 6 and all(c) and re.match(r"PASS|기록|확인 요청", c[5]) for c in vf)
          and "지적 7건" in doc and "13건" in section(doc, "## 핵심 요약", "## 1."), len(vf))

    # 15. 결과표: 이 검사까지 포함한 실제 건수와 §13 표가 같은지 본다
    set_group("G15_결과표")
    sec13 = section(doc, "## 13.", "## 14.")
    doc_tot = re.search(r"(\d+)/(\d+) PASS", sec13)
    doc_grp = {strip_md(c[0]).split()[0]: int(c[2]) for c in table_rows(sec13, r"`G\d{2}`")}
    real = {g[:3]: len(v) for g, v in groups.items()}
    real["G15"] = 1
    check("§13 합계·묶음별 건수 = 실제 검사 수", doc_tot and int(doc_tot.group(2)) == len(results) + 1 and doc_grp == real, (doc_grp, real))
    return results, groups


def run_mutations(doc_path):
    orig = read_text(doc_path)
    mutations = [
        ("수치 변경 (RV-12 23 → 24)", lambda s: s.replace("| RV-12 | 바인딩 + 형식 + 제약 모두 확인 | 23 |",
                                                            "| RV-12 | 바인딩 + 형식 + 제약 모두 확인 | 24 |", 1)),
        ("흐름도 선 삭제 (T13)", lambda s: s.replace('  S5 -.->|"T13 E24 한도"| S6\n', "", 1)),
        ("예외의 전이 변경 (E24 → T11)", lambda s: s.replace("| E24 | AI 처리 실패 | AI 호출 실패 | S5 (T12·T13) |",
                                                             "| E24 | AI 처리 실패 | AI 호출 실패 | S5 (T11) |", 1)),
        ("본문에 EXTRACT 모드 혼입", lambda s: s.replace("## 2. 모듈 정의\n", "## 2. 모듈 정의\nEXTRACT 모드를 함께 실행한다.\n", 1)),
        ("합성 Reference 키 오타 (max → maximum)", lambda s: s.replace('{"max": 5}', '{"maximum": 5}', 1)),
        ("예외·시험 연결 오류 (E07 → CV-35)", lambda s: s.replace("사용자, 업무 | CV-34, CV-53 |", "사용자, 업무 | CV-35 |", 1)),
        ("흐름도에 build_requests 노드 추가", lambda s: s.replace("  S6 -->\"T16 판정 완료\"| S7", "  S6 --> build_requests", 1) if '  S6 -->"T16' in s else s.replace('  S6 -->|"T16 판정 완료"| S7', '  S6 -->|"T16 판정 완료"| build_requests[build_requests]', 1)),
        ("항목 상태 HOLD 누락", lambda s: s.replace('  E -->|"HOLD"| HOLD[HOLD]', '  E -->|"HOLD"| NC[NOT_CONVERTED]', 1)),
        ("기준선 직접 인용 변형", lambda s: s.replace('DESIGN-BASELINE "사용자 입력/승인 대기 시 작업 종료"',
                                                      'DESIGN-BASELINE "사용자 입력 대기 시 세션 유지"', 1)),
        ("미사용 제약에 실제 사례 허위 표기", lambda s: s.replace("| `array_count` | 배열 원소 수가 `min`~`max` | `COUNT_EXCEEDED` | — | 없음 → SV-02 |",
                                                                  "| `array_count` | 배열 원소 수가 `min`~`max` | `COUNT_EXCEEDED` | — | `KMONG-P08.4-F01` |", 1)),
        ("기간 템플릿에 회당 분 재혼입", lambda s: s.replace("고정 템플릿 `\"총 4회\"` (4자)", "고정 템플릿 `\"총 4회 · 회당 50분\"` (4자)", 1)),
        ("FAQ 복사 규칙을 AI로 되돌림", lambda s: s.replace("| **CODE 복사 (V11 전환)** | C1·C3 |", "| **AI 유지** | C1·C3 |", 1)),
        ("AI 예시 응답 패킷에 원문 밖 환각 문구 삽입", lambda s: s.replace('"quote_span": "호흡과 고음 발성을 교정합니다."',
                                                                           '"quote_span": "원문에 없는 버클리 출신 보컬 코칭"', 1)),
        ("pins에서 reference_version 누락", lambda s: s.replace("platform_id, reference_version, reference_digest, rules_blob}", "platform_id, reference_digest, rules_blob}", 1)),
        ("공유 사항 1건 삭제", lambda s: re.sub(r"\| \*\*Q-V11-04\*\*.*\n", "", s, count=1)),
        ("없는 DB 확인 번호 인용", lambda s: s.replace("DB-13", "DB-31", 1)),
        ("수정 대상 미확정 예외의 전이 변경 (E31 → T06)", lambda s: s.replace("| E31 | 기준 정보 | 수정 대상 미확정 | S2 (T05) |", "| E31 | 기준 정보 | 수정 대상 미확정 | S2 (T06) |", 1)),
        ("V11에 없는 레슨 경로 사용", lambda s: s.replace("`lesson.notice` → `TALING-P06.6-F01`", "`lesson.notices` → `TALING-P06.6-F01`", 1)),
        ("낡은 Reference 버전을 다시 FAILED로 표기 (CV-55)", lambda s: s.replace("`STALE` · `CONV_REFERENCE_NOT_CURRENT`. 버전 2로 몰래", "`FAILED` · `CONV_REFERENCE_NOT_CURRENT`. 버전 2로 몰래", 1)),
        ("D-16 FAQ 위치를 상단으로 변경", lambda s: s.replace("공지 본문 상단·FAQ 본문 하단 원문 추가(코드 처리, AI 없음", "공지 본문 상단·FAQ 본문 상단 원문 추가(코드 처리, AI 없음", 1)),
        ("명시 URL이 그룹 중복 관문을 건너뜀", lambda s: s.replace("`target_url` 유무와 무관하게 건수를 먼저 검사", "`target_url`이 없을 때에만 건수를 먼저 검사", 1)),
        ("수정 대상 1건 자동 확정 철회 문구 복원", lambda s: s.replace("**1건:** URL이 없으면 자동 확정", "**1건:** URL이 없어도 후보 목록만 표시", 1)),
        ("§12.3 오류 전달 항목 삭제", lambda s: s.replace("**④ 오류 시 전달 정보**", "", 1)),
        ("generation 표현 재도입", lambda s: s.replace("| `lesson_id` | 레슨 식별자 | 다른 요청 |", "| `lesson_id` | 레슨 식별자(`generation` 포함) | 다른 요청 |", 1)),
        ("구버전 admission: OPEN 표기 재도입", lambda s: s.replace("`is_supported: true`", "`admission: OPEN`", 1)),
        ("프람피 고정 질문 16문항 중 1건 문구 변형", lambda s: s.replace("| 4 | 전문가 성향 | 어떤 성격의 소유자이신가요? |", "| 4 | 전문가 성향 | 어떤 스타일의 강사이신가요? |", 1)),
        ("D-16 수정 가능 사항 1건 삭제", lambda s: re.sub(r"\| 숨고 적용 여부 \|.*\n", "", s, count=1)),
        ("§12.3 API 독립 계약에서 use_failure_feedback 누락", lambda s: s.replace("| `use_failure_feedback[]` |", "| `feedback_placeholder` |", 1)),
        ("§8.5 준비 상태에서 열린 incident(E34) 조건 제거", lambda s: s.replace(", 또는 해당 범위 열린 incident(`OPEN`·조회 불가, `E34`)", "", 1)),
        # v0.8 변이
        ("STALE 종료 경로 되돌림 (T19)", lambda s: s.replace("| END (`FAILED`, `E05` 낡은 버전이면 `STALE`) |", "| END (`FAILED`) |", 1)),
        ("I9 이전 필드 이름 재도입", lambda s: s.replace("`I9`: `platform_id`(버전 행), `reference_version`", "`I9`: `platform_key`, `applied_reference`", 1)),
        ("I3 보조 dry-run 제공 주장 재도입", lambda s: s.replace("사용 시점 실패 피드백(`I9`, `E05` 형식 해석 불가·`E13`) |", "사용 시점 실패 피드백(`I9`)·보조 dry-run(`I3`) |", 1)),
        ("E05에 digest 불일치 조건 재도입", lambda s: s.replace("| 저장된 버전 행 없음·`reference` 형식 해석 불가(→ `FAILED`)", "| 저장된 버전 행 없음·`digest` 불일치(→ `FAILED`)", 1)),
        ("E35 행 삭제", lambda s: re.sub(r"\| E35 \|.*\n", "", s, count=1)),
        ("CV-57 ③ 상태값 누락 사례 삭제", lambda s: s.replace(" / ③ 응답의 상태값이 비었거나 정의되지 않은 값(v0.8, R03 검증 `F01` 대비)", "", 1)),
        ("사유 코드 전수 표에서 1개 삭제", lambda s: re.sub(r"\| 실행 근거 \| `REQUIREDNESS_UNKNOWN` \|.*\n", "", s, count=1)),
        ("IF 판정 1건 변경 (IF-02 일치 → 보완)", lambda s: s.replace("1등록물 정책 확정은 쓰기 모듈 검사로 지킴(`Q-V11-04` 반영 표시) | 일치 |", "1등록물 정책 확정은 쓰기 모듈 검사로 지킴(`Q-V11-04` 반영 표시) | 보완 |", 1)),
        ("구현 이후 검증 PV-05 삭제", lambda s: re.sub(r"\| PV-05 \|.*\n", "", s, count=1)),
    ]
    detected = 0
    with tempfile.TemporaryDirectory() as td:
        for idx, (mname, fn) in enumerate(mutations, 1):
            mutated = fn(orig)
            if mutated == orig:
                print(f"FAIL  변이 #{idx} 적용 실패: {mname}")
                continue
            mp = Path(td) / f"mut_{idx}.md"
            mp.write_text(mutated, encoding="utf-8")
            res, _ = run_checks(mp)
            fails = [n for _, n, ok, _ in res if not ok]
            if fails:
                detected += 1
                print(f"DETECTED ({len(fails):2d}건 FAIL)  변이 #{idx:02d}: {mname} -> {fails[0]}")
            else:
                print(f"MISSED   변이 #{idx:02d}: {mname}")
    print(f"\n변이 검출 합계: {detected}/{len(mutations)} DETECTED")
    return detected == len(mutations)


results, groups = run_checks(Path(args.doc))
passed = sum(ok for _, _, ok, _ in results)
for grp, name, ok, detail in results:
    print(f"{'PASS' if ok else 'FAIL'}  [{grp}] {name}" + ("" if ok else f"  -> {detail}"))
print("\n=== 묶음별 집계 ===")
for g, lst in groups.items():
    print(f"  {g}: {sum(lst)}/{len(lst)}")
print(f"\n합계: {passed}/{len(results)} PASS")

if passed != len(results):
    sys.exit(1)
if args.mutate_test:
    if not run_mutations(Path(args.doc)):
        sys.exit(1)
sys.exit(0)
