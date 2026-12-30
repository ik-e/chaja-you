import argparse,inspect,time,tempfile,pathlib,json,traceback
import pytest
from tests.r05 import test_recovery_worker_session as src
source=inspect.getsource(src.test_w03_api_second_claim_model_worker_and_independent_readback)
source=source[source.index("def test_w03_api_second_claim"):].replace("test_w03_api_second_claim_model_worker_and_independent_readback","observed_fixture",1)
def change(before,after):
    global source
    assert before in source,before
    source=source.replace(before,after)
# Move the Save control, not the Title field. Approved title remains exact W01 fixture value.
change('<label>Title<input id="changed"></label><button type="button">Save</button>','<label>Title<input id="changed"></label><button id="changed-save" type="button">Save</button>')
change('assert page.locator("#old").count() == 0','assert page.locator("#old-save").count() == 0\n                        event("t1_structure_detection")')
change('{} if native_mode else {"save": "edit"},','{"save": "edit"},')
change('{"title": FieldScope("edit", frozenset({"v1"}))},','{} if native_mode else {"title": FieldScope("edit", frozenset({"v1"}))},')
change('"edit", "form", "button", "Save", "button", "button"','"edit", "form", "button", "Save", "button", "#old-save"')
change('assert semantic == "title" and element.label == "Title"','assert semantic == "save" and element.label == "Save"')
change('page.locator("button").click()','event("t3_native_save_start")\n                            page.locator("#changed-save").click()\n                            event("t3_native_save_completed")')
change('raise TimeoutError("reply lost after native save")','event("reply_lost_after_native_save")\n                        raise TimeoutError("reply lost after native save")')
change('if state["server_rows"] == [{"url": RESULT_URL, "title": TITLE}]:','event("t4_worker_independent_readback")\n                            if state["server_rows"] == [{"url": RESULT_URL, "title": TITLE}]:')
change('assert result["external_effect"] == expected, result','event("api_result", work_id=response.json()["data"]["work_id"], effect=result["external_effect"], applied_update=result.get("applied_update"))\n                assert result["external_effect"] == expected, result')
change('assert state["writes"] == writes and len(commands) == (','event("fixture_counters", synthetic_writes=state["writes"], attempts=len(commands), claim_ids=[c.claim_record_id for c in commands], model_calls=len(model_calls))\n                assert state["writes"] == writes and len(commands) == (')
change('if e["label"] == "Title"','if e["label"] == "Save"')
change('"semantic_ref": "title",','"semantic_ref": "save",')
# explicit instrumentation of independence and fixed 3 max calls for dry too
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True);p.add_argument("--live",action="store_true");p.add_argument("--confirm-live",action="store_true");a=p.parse_args()
    if a.live and not a.confirm_live:p.error("confirmation required")
    if a.live:
        from step4_aws_bridge import HealingProvider
    else:HealingProvider=None
    out=pathlib.Path(a.out);out.with_name("healing-instrumented-source.py").write_text(source,encoding="utf8")
    ns=dict(vars(src));results=[]
    for n in range(1,4):
      for mode in ("native_confirmed","native_lost_reply"):
        events=[];start=time.monotonic()
        def event(name,**kw):events.append(dict(event=name,elapsed_seconds=round(time.monotonic()-start,6),**kw))
        ns["event"]=event;exec(source,ns);provider=HealingProvider() if a.live else None
        error=None
        try:
            with tempfile.TemporaryDirectory(prefix="chaja-step4-healing-") as tmp,pytest.MonkeyPatch.context() as mp:
                ns["observed_fixture"](pathlib.Path(tmp),mp,mode,provider_override=provider)
        except BaseException as e:error=type(e).__name__+": "+str(e)[:350]
        row={"case_id":f"AH-{n}-{mode}","pass":error is None,"error":error,"events":events,"elapsed_seconds":time.monotonic()-start,"provider_records":provider.records if provider else [],"mock_provider":not a.live,"production_db_writes":0,"actual_external_platform_writes":0}
        results.append(row);out.write_text(json.dumps(results,indent=2,default=str),encoding="utf8");print(row["case_id"],row["pass"],flush=True)
        if provider and provider.stopped:raise SystemExit(2)
    if not all(r["pass"] for r in results):raise SystemExit(1)
if __name__=="__main__":main()

