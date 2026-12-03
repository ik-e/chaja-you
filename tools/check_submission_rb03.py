#!/usr/bin/env python3
"""Submission-only semantic projection and JSON example checks against exact pins."""
import json, re, subprocess
from pathlib import Path
from urllib.parse import unquote
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]
SUB="docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/"
DETAIL="docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/"
RB="d81081486b7f14b277c367d5b1fdac882022b247"
PROPOSAL="61c99e845dde2aaa299dbdbe5577b478bc75c3e0"
def require(ok, message):
    if not ok: raise ValueError(message)
def pinned(ref,path):
    return subprocess.check_output(["git","show",f"{ref}:{path}"],cwd=ROOT,text=True)
def ref_exists(ref,path):
    p=subprocess.run(["git","cat-file","-e",f"{ref}:{path}"],cwd=ROOT,capture_output=True)
    require(p.returncode==0,f"missing pinned link {ref}:{path}")
def read(path):
    return (ROOT/path).read_text(encoding="utf-8")
def row(line):
    return [x.strip().replace(r"\|","|") for x in re.split(r"(?<!\\)\|",line)[1:-1]]
def matching_rows(markdown,key):
    return [row(line) for line in markdown.splitlines() if line.startswith("| ") and re.match(key,row(line)[0])]
def code_blocks(md,lang):
    return re.findall(r"(?m)^"+chr(96)*3+lang+r"\s*\n([\s\S]*?)\n"+chr(96)*3+r"\s*$",md)

sources=[json.loads(read(SUB+"SUBMISSION-REVIEW-SOURCE-RB03-"+group+".json")) for group in ("STEP1","STEP2","STEP3-MIDTERM")]
docs={d["id"]:d for s in sources for d in s["documents"]}
require(len(docs)==7,"document set")
for d in docs.values():
    require((ROOT/d["path"]).is_file(),f"missing document {d['id']}")
links=set()
for d in docs.values():
    links.update(re.findall(r"https://github\.com/ik-e/chaja-you/blob/([0-9a-f]{40})/([^\s)#]+)",d["markdown"]))
for ref,path in sorted(links): ref_exists(ref,unquote(path))
proposal=json.loads(pinned(PROPOSAL,"docs/artifacts/planning/lesson-registration-20261123/proposal-v1.2.json"))
features={f["id"]:f for f in proposal["core_features"]}
trace=json.loads(pinned(RB,DETAIL+"trace-v03.json"))
story_ids={z["id"] for z in trace["api_stories"]}
pmd=docs["DLV-01"]["markdown"]
fr=matching_rows(pmd,r"^F\d{2}$")
sr=matching_rows(pmd,r"^US\d{2}$")
require(len(fr)==29 and {z[0] for z in fr}==set(features),"F ID coverage")
require(len(sr)==48 and {z[0] for z in sr}==story_ids,"US ID coverage")
partition=sources[0]["verification"]["priority_partition"]
ids=[i for ids in partition.values() for i in ids]
require(len(ids)==len(set(ids))==29 and set(ids)==set(features),"priority must partition F IDs")
for name,ids in partition.items():
    if ids:
        require("| "+name+" | "+", ".join(ids)+" |" in pmd,f"priority projection {name}")
api=json.loads(pinned(RB,DETAIL+"contract-v03.json"))
exchange=json.loads(pinned(RB,DETAIL+"exchange-v03.json"))
amd=docs["DLV-03"]["markdown"]
ar=[z for z in matching_rows(amd,r"^(?:A|W)\d{2}$") if len(z)==8]
require(len(ar)==40 and len({z[0] for z in ar})==40,"API route coverage")
by={z[0]:z for z in ar}
for route in api["routes"]:
    z=by[route["id"]];request=route["request"];response=route["response"]
    expected=[route["id"],route["method"]+" "+route["path"],route["purpose"],
        " / ".join(request[k] for k in ("path","query","body") if request.get(k)) or "없음",
        response.get("success_schema") or route["output"],
        ", ".join(map(str,response.get("success_status",[]))) or "계약 참조",
        response.get("error_schema") or "계약 참조",route["transaction"]]
    require(z==expected,f"route projection drift {route['id']}")
examples=code_blocks(amd,"json")
example_types=["StructureRequest","A15Request","DraftSave","DraftSaveResult","ExpiredReceipt"]
require(len(examples)==len(example_types),"explicit example inventory changed; review schema mapping")
for typ,example in zip(example_types,examples):
    schema={"$schema":"https://json-schema.org/draft/2020-12/schema","$defs":exchange["$defs"],"$ref":"#/$defs/"+typ}
    Draft202012Validator(schema).validate(json.loads(example))
dictionary=json.loads(pinned(RB,DETAIL+"dictionary-v03.json"))
dmd=docs["DLV-04"]["markdown"];ddl=pinned(RB,DETAIL+"native-schema-v03.sql")
require(len(dictionary["tables"])==9,"table count")
for t in dictionary["tables"]:
    start=dmd.index("### "+t["name"]+" —")
    section=dmd[start:]
    section=re.split(r"\n#{2,3} ",section[4:],maxsplit=1)[0]
    rows=[row(line) for line in section.splitlines() if line.startswith("| ") and len(row(line))==8 and row(line)[0] not in ("필드","---")]
    require(len(rows)==len(t["fields"]),f"column count {t['name']}")
    require([(x[0],x[1],x[2]) for x in rows]==[(f["name"],f["type"],f["requiredness"]) for f in t["fields"]],f"column name/type/required drift {t['name']}")
fk_count=len(re.findall(r"FOREIGN KEY \([^)]+\) REFERENCES \w+\([^)]+\)",ddl))
index_names=re.findall(r"(?m)^CREATE (?:UNIQUE )?INDEX (\w+) ON ",ddl)
require(fk_count==12 and "총 12개의 선언된 FK" in dmd,"FK projection count")
require(len(index_names)==11 and all("| "+n+" |" in dmd for n in index_names),"index coverage")
gmd=docs["DLV-05"]["markdown"]
types=["StructureRequest","StructureResponse","StructuredCandidate","SourceOrigin","StructureIssue","LatestBasis","GoalIntent","ProfileIdentity","InputFields","PreparationOrigins","FieldRequirement","PreparationIssue","ReviewView","ReviewBasis"]
require(all(t in exchange["$defs"] and t in gmd for t in types),"graph type references")
require("보정 활성·허용·상한 이내" in gmd and "보정 미사용·근거 부족" in gmd,"graph correction guards")
require("신규 실제 모델 A/B는 NOT_RUN" in docs["DLV-06"]["markdown"],"reflection evidence classification")
# The adopted clarification is not a second contract. Check every non-PT review document links it.
GUIDANCE="35bc2e767041bc782825bf1a01f76bed850552dd"
guidance_path="docs/human/responses/HRESP-20261203-04_io-clarification-and-verification.md"
for id in ("DLV-01","DLV-02","DLV-03","DLV-04","DLV-05","DLV-06"):
    md=docs[id]["markdown"]
    require(f"/blob/{GUIDANCE}/{guidance_path}" in md,f"missing approved CD guidance: {id}")
    require(all(cd in md for cd in ("CD-02","CD-05","CD-07")),f"missing CD checks: {id}")
print(json.dumps({"scope":"submission projection content checks only; no HTTP/DB/model/external execution","documents":len(docs),"pinned_links":len(links),"features":len(fr),"stories":len(sr),"priority_partition":{k:len(v) for k,v in partition.items()},"routes":len(ar),"json_examples_validated":example_types,"tables":len(dictionary["tables"]),"columns":sum(len(t["fields"]) for t in dictionary["tables"]),"foreign_keys":fk_count,"indexes":len(index_names),"graph_types":len(types)},ensure_ascii=False,indent=2))
