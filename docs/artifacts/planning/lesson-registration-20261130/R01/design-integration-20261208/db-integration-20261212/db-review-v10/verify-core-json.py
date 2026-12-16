"""Standard schema verification of exact repository candidates, no runtime or external calls."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator as V
here=Path(__file__).resolve().parent
parent=here.parent
rr=parent/"reference-v05-six-platform-review/v06.3-condition-review"
load=lambda p:json.loads(p.read_text(encoding="utf-8"))
lesson=load(parent/"lesson-content-v09/json-values.schema.json")
ref=load(rr/"reference.v06.3.schema.json")
integrated=load(here/"json-values.schema.json")
rules=load(here/"conversion-rules.json")
checks=[]
def check(name,condition):
    if not condition: raise AssertionError(name)
    checks.append(name)
def root(s,n): return {**s,"$ref":"#/$defs/"+n}
def expect(name,s,val,ok): check(name,V(s).is_valid(val)==ok)
for n,s in [("lesson",lesson),("reference",ref),("integrated",integrated)]:
    V.check_schema(s)
    check("standard metaschema "+n,True)
for n in ["kmong","soomgo","prompie","mule","hiphopplaya","hiphople","taling"]:
    pages=load(rr/(n+".candidate.json"))
    V(ref).validate(pages)
    V(root(integrated,"PlatformReference")).validate(pages)
    check("standalone and integrated "+n,True)
    check("unique page_url "+n,len({p["page_url"] for p in pages})==len(pages))
content={"lesson":{"title":"test","packages":[{"pricing":{"amount":40000,"price_time_unit":"PER_HOUR","minutes_per_class":90,"class_count":None},"curriculum":{"items":[{"title":"A"}],"stages":[{"item_indices":[0,0]}]},"schedule":[{"location":{"mode":"ONLINE","online_meeting_place":"Zoom"},"available_times":[{"day":"MON","start":"10:00","end":"24:00"}]}]}]}}
for schema in [lesson,root(integrated,"Content")]:
    for n,v,ok in [
        ("partial content",{},True),("full example",content,True),("JSON null",None,False),
        ("old material_links",{"material_links":[]},False),
        ("amount without unit",{"lesson":{"packages":[{"pricing":{"amount":1}}]}},False),
        ("unit without amount",{"lesson":{"packages":[{"pricing":{"price_time_unit":"TOTAL"}}]}},False),
        ("negative amount",{"lesson":{"packages":[{"pricing":{"amount":-1,"price_time_unit":"TOTAL"}}]}},False),
        ("online physical venue",{"lesson":{"packages":[{"schedule":[{"location":{"mode":"ONLINE","venue_type":"INSTRUCTOR_SITE"}}]}]}},False),
        ("in person online meeting",{"lesson":{"packages":[{"schedule":[{"location":{"mode":"IN_PERSON","online_meeting_place":"Zoom"}}]}]}},False),
        ("invalid 24:00 start",{"lesson":{"packages":[{"schedule":[{"available_times":[{"day":"MON","start":"24:00","end":"24:00"}]}]}]}},False)
    ]: expect(n,schema,v,ok)
a={"platform_id":1,"url":"https://example.invalid/post/1","record_id":7}
for schema in [root(lesson,"Applied"),root(integrated,"Applied")]:
    expect("applied empty common content",schema,{"content":{},"applied_refs":[a]},True)
    expect("applied empty refs",schema,{"content":{},"applied_refs":[]},False)
    expect("applied duplicate object",schema,{"content":{},"applied_refs":[a,a]},False)
    expect("applied string ID",schema,{"content":{},"applied_refs":[{**a,"platform_id":"kmong"}]},False)
for schema in [root(lesson,"Materials"),root(integrated,"Materials")]:
    expect("materials empty",schema,[],True)
    expect("material pointer",schema,[{"url":"https://storage.example.invalid/a","targets":["/latest/lesson/packages/0"]}],True)
    expect("invalid prefix",schema,[{"url":"https://storage.example.invalid/a","targets":["/other/lesson"]}],False)
    expect("missing targets",schema,[{"url":"https://storage.example.invalid/a"}],False)
for schema in [ref,root(integrated,"PlatformReference")]:
    def sample(act): return [{"page_url":"https://example.invalid/{id}#page","items":[{"locator":{"fixed":"css=#title"},"actions":[act]}]}]
    for n,act,ok in [
        ("unknown input preserved",{"type":"INPUT","value_type":None,"constraints":None},True),
        ("input missing constraints",{"type":"INPUT","value_type":"string"},False),
        ("read attribute missing",{"type":"READ","property":"attribute"},False),
        ("read cannot write",{"type":"READ","property":"text","effect":{"operation":"DELETE","target":"post"}},False),
        ("new tab missing destination",{"type":"CLICK","tab":"new"},False),
        ("new tab valid",{"type":"CLICK","tab":"new","to":"https://example.invalid/next"},True),
        ("press missing key",{"type":"PRESS"},False)
    ]: expect(n,schema,sample(act),ok)
# Deliberate schema-valid semantic counterexamples: API/writer must check them.
for n,v in [
 ("reverse credential date",{"profile":{"credentials":[{"type":"X","description":"x","start_month":"2021-01","end_month":"2020-01"}]}}),
 ("participant range",{"lesson":{"packages":[{"participants":{"min":4,"max":2}}]}}),
 ("item index",{"lesson":{"packages":[{"curriculum":{"items":[{"title":"x"}],"stages":[{"item_indices":[1]}]}}]}}),
 ("slot order",{"lesson":{"packages":[{"schedule":[{"available_times":[{"day":"MON","start":"12:00","end":"10:00"}]}]}]}})
]: expect("shape accepts semantic counterexample: "+n,lesson,v,True)
check("conversion 199/51",len(rules["rules"])==199 and sum(bool(r["reference"]["binding"]) for r in rules["rules"])==51)
print(json.dumps({"status":"PASS_STANDARD_SCHEMA","checks":len(checks),"names":checks},ensure_ascii=False,indent=2))
