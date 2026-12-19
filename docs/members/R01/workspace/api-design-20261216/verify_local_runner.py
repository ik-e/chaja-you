"""Run with python -m pip install jsonschema; python verify_local_runner.py."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
schema = json.loads(Path(__file__).with_name("LOCAL-RUNNER-WIRE-V01.schema.json").read_text())
Draft202012Validator.check_schema(schema)
v = Draft202012Validator(schema, format_checker=FormatChecker())
uid = "550e8400-e29b-41d4-a716-446655440000"
p = {"page_ref":"p1"}
e = dict(p, locator="css=#x")
def cmd(action, **kw): return dict(command_id=uid, action=action, **kw)
def res(outcome, **kw): return dict(command_id=uid, outcome=outcome, **kw)
def obs(data): return dict(observed_at="2026-12-19T00:00:00Z", page_ref="p1", data=data)
cases = [
("open",cmd("open"),True),
("bad uuid",dict(cmd("open"),command_id="bad"),False),
("navigate",cmd("navigate",target=dict(p,url="https://example.com")),True),
("close all",cmd("close"),True),
("close page",cmd("close",target=p),True),
("close empty",cmd("close",target={}),False),
("close blank",cmd("close",target={"page_ref":""}),False),
("click",cmd("interact",target=e,input={"kind":"click"}),True),
("press missing key",cmd("interact",target=e,input={"kind":"press"}),False),
("fill",cmd("input",target=e,input={"kind":"fill","value":""}),True),
("check bad",cmd("input",target=e,input={"kind":"check","value":"true"}),False),
("upload clear",cmd("input",target=e,input={"kind":"upload","value":[]}),True),
("upload bad",cmd("input",target=e,input={"kind":"upload","value":[{}]}),False),
("checked no locator",cmd("observe",target=p,input={"property":"checked"}),False),
("attribute missing",cmd("observe",target=e,input={"property":"attribute"}),False),
("wait count",cmd("wait",target=e,input={"condition":{"property":"count"},"expected":2,"op":"gte"}),True),
("wait bad type",cmd("wait",target=e,input={"condition":{"property":"visible"},"expected":"yes"}),False),
("wait negative",cmd("wait",target=e,input={"condition":{"property":"count"},"expected":-1}),False),
("completed",res("completed"),True),
("failed missing error",res("failed"),False),
("unknown",res("unknown",error={"code":"timeout"}),True),
("completed error",res("completed",error={"code":"x"}),False),
("open response",res("completed",observation={"observed_at":"2026-12-19T00:00:00Z","page_ref":"p1"}),True),
("bad date",res("completed",observation={"observed_at":"bad","page_ref":"p1"}),False),
("empty choice",res("completed",observation=obs({"property":"choices","value":[{}]})),False),
("empty observed value",res("completed",observation=obs({"property":"value","value":[]})),True),
("negative count",res("completed",observation=obs({"property":"count","value":-1})),False),
("transmission missing subject",cmd("observe",target=p,input={"property":"transmission"}),False),
("transmission missing evidence",res("completed",observation=obs({"property":"transmission","value":"sent","subject_command_id":uid,"evidence_refs":[]})),False),
]
for value, expected in [("",True),([],True),([""],True),(["","x"],True),(1,False),([1],False),(None,False)]:
    cases.append(("select "+repr(value),cmd("input",target=e,input={"kind":"select","value":value}),expected))
failures = []
for name, instance, expected in cases:
    actual = v.is_valid(instance)
    if actual != expected: failures.append(name)
    print(("PASS" if actual == expected else "FAIL"),name)
print(f"{len(cases)-len(failures)}/{len(cases)} passed")
raise SystemExit(bool(failures))
