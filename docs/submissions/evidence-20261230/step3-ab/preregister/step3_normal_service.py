"""Normal service companion TC01: source-derived existing FastAPI/W03/W04 fixture, mock browser, no AI."""
import inspect,json,pathlib,argparse,re,time
from tests.r03 import test_applied_write as src
source=inspect.getsource(src.test_w03_projects_only_confirmed_approved_title_and_links_its_goal_end)
source=source[source.index('def test_w03_projects_only_confirmed'):].replace('test_w03_projects_only_confirmed_approved_title_and_links_its_goal_end','normal',1)
source=re.sub(r'    harness.db.commit_script = \[.*?\n    \]\n','',source,flags=re.S)
source=source.replace('    sent = []','    sent = []\n    harness.app.state.services.ai_runtime = guard')
source=source.replace('    assert len(sent) == 1','    assert len(sent) == 1\n    assert guard.calls == 0')
class Guard:
    def __init__(self):self.calls=0
    def invoke(self,*a,**kw):self.calls+=1;raise AssertionError('AI must not be invoked in normal flow')
ns=dict(vars(src));r=[]
for op in ['CREATE','UPDATE']:
    guard=Guard();ns['guard']=guard;exec(source,ns);t=time.monotonic()
    try:ns['normal'](op);r.append({'operation':op,'pass':True,'ai_calls':guard.calls,'external_effect':'confirmed_fixture_only','elapsed_seconds':time.monotonic()-t})
    except Exception as e:r.append({'operation':op,'pass':False,'error_type':type(e).__name__,'ai_calls':guard.calls})
a=argparse.ArgumentParser();a.add_argument('--out',required=True);args=a.parse_args()
pathlib.Path(args.out).write_text(json.dumps(r,indent=2),encoding='utf8');print(r)
if not all(x['pass'] for x in r):raise SystemExit(1)
