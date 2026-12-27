from datetime import timedelta
import pytest
from app.ports.external import AccessObservation,Tri,ViewerGrant
from tests.r03.test_external_read import setup,accept,Browser
from tests.r03.support import NOW

@pytest.mark.parametrize('reason,expected,msg',[('profile_busy','OBSERVATION_BLOCKED','브라우저를 사용하고 있습니다'),('platform_unreachable','OBSERVATION_UNKNOWN','외부 플랫폼에 접근하지 못했습니다'),('login_state_unclear','OBSERVATION_UNKNOWN','로그인 여부를 확인할 수 없습니다')])
def test_w02_disambiguates_reason_without_external_read(reason,expected,msg,monkeypatch):
 monkeypatch.setattr("app.adapters.mock.in_memory._now",lambda:NOW)
 h,client,csrf,account,b=setup()
 probes=[]
 def probe(owner,target,purpose,work):
  probes.append(work)
  return AccessObservation(Tri.UNKNOWN,Tri.UNKNOWN,Tri.UNKNOWN,Tri.UNKNOWN,NOW,reason)
 b.observe_access=probe
 res=accept(client,csrf); assert res.status_code==202
 d=client.get(res.headers['location']).json()['data']
 assert d['status']=='ended' and d['results'][0]['error']['code']==expected
 assert msg in d['results'][0]['error']['message']
 assert not b.reads
 assert len(set(probes))==1
 assert len(probes)==(3 if reason=='profile_busy' else 1)

@pytest.mark.parametrize('platform_id',[1,2,3,5,6])
def test_common_w02_viewer_for_each_supported_platform_after_browser_released(platform_id,monkeypatch):
 monkeypatch.setattr("app.adapters.mock.in_memory._now",lambda:NOW)
 h,client,csrf,account,b=setup()
 for i in range(2,7): h.db.platforms.seed('P'+str(i),'https://platform'+str(i)+'.invalid',{'version':1})
 first=True;grants=[];views=[];revoked=[];original=b.observe_access
 b.login_required=True
 class Viewer:
  def open(self,owner,work,pid,target_url,expires_at):
   assert owner==account and pid==platform_id
   grants.append(work)
   return ViewerGrant('https://viewer.invalid/session',pid,target_url,NOW+timedelta(seconds=10))
  def revoke(self,owner,work=None):revoked.append(work)
 h.app.state.services.external_viewer=Viewer()
 def probe(owner,target,purpose,work):
  nonlocal first
  if first:
   first=False
   return AccessObservation(Tri.UNKNOWN,Tri.UNKNOWN,Tri.UNKNOWN,Tri.UNKNOWN,NOW,'profile_busy')
  if grants:
   status=client.get('/works/'+str(work)).json()['data']; views.append(status)
   b.login_required=False
  return original(owner,target,purpose,work)
 b.observe_access=probe
 res=accept(client,csrf,[{'platform_id':platform_id}])
 assert res.status_code==202
 work=res.json()['data']['work_id']
 assert grants==[work] and views[0]['status']=='interaction_required' and views[0]['interaction']['platform_id']==platform_id
 assert revoked==[work]
 d=client.get(res.headers['location']).json()['data']
 assert d['status']=='ended' and d['results'][0]['items']==[] and 'error' not in d['results'][0]
 assert len(b.reads)==1


def test_cancel_only_current_owned_login_and_skip_all_remaining_read_goals(monkeypatch):
 monkeypatch.setattr("app.adapters.mock.in_memory._now",lambda:NOW)
 h,client,csrf,account,b=setup()
 h.db.platforms.seed('P2','https://p2.invalid',{'version':1})
 b.login_required=True
 granted=[]; revoked=[]; original=b.observe_access
 class Viewer:
  def open(self,owner,work,pid,target_url,expires_at):
   granted.append(work)
   return ViewerGrant('https://viewer.invalid/session',pid,target_url,NOW+timedelta(seconds=10))
  def revoke(self,owner,work=None):revoked.append(work)
 h.app.state.services.external_viewer=Viewer()
 def probe(owner,target,purpose,work):
  if granted:
   lease=h.app.state.services.live_work
   assert not lease.cancel_login(account+1,work,NOW)
   assert not lease.cancel_login(account,work+1,NOW)
   status=client.get('/works/'+str(work)).json()['data']
   assert status['status']=='interaction_required'
   endpoint='/works/'+str(work)+'/cancel-login'
   assert client.post(endpoint).status_code==403
   # use exact same browser csrf headers as W02
   from tests.r03.support import mutate
   response=mutate(client,"POST",endpoint,csrf)
   assert response.status_code==200,response.text
   assert response.json()['data']=={'cancel_requested':True}
  return original(owner,target,purpose,work)
 b.observe_access=probe
 result=accept(client,csrf,[{'platform_id':1},{'platform_id':2}])
 assert result.status_code==202
 data=client.get(result.headers['location']).json()['data']
 assert data['status']=='ended'
 assert len(data['results'])==2
 assert all(x['error']['code']=='EXTERNAL_AUTH_REQUIRED' and '취소' in x['error']['message'] for x in data['results'])
 assert len(granted)==len(revoked)==1 and not b.reads
