import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { SUPPORTED } from '../support/sample-lessons.mjs';

appSuite('최초 외부 로그인 완료 후 인증 정보 보관 선택', (t,{page,start,seen,until,text,count,called}) => {
  const press=(label,inside='#root')=>page.run((label,inside)=>{
    const n=[...document.querySelectorAll(inside+' button,'+inside+' a')].find(x=>x.checkVisibility()&&x.textContent.trim()===label);
    if(!n||n.disabled)throw Error(label);n.click();
  },label,inside);
  const main=re=>until(String(re),async()=>re.test(await text('.app-main')));
  async function setup({decided=false,saved=false}={}){
    for(const p of t.server.state.platforms)p.operations={...SUPPORTED};
    await start('#/settings',{lessons:[],saved,retentionDecided:decided});await seen('.switch');
  }
  async function login(id=1, success=true){
    t.server.state.works.hold='login';
    await page.run(id=>location.hash='#/platforms/'+id,id);
    await main(/로그인이 필요합니다/);await press('로그인 하기');
    await seen('.modal--login iframe');
    const before=called('A05');assert.equal(await count('dialog:not(.modal--login)'),0);
    if(!success){ await press('로그인 취소','dialog');await until('로그인 창 닫기',async()=>await count('.modal--login')===0);return; }
    t.server.state.works.hold=null;
    await press('지금 상태 확인','dialog');await main(/방금 조회한 결과/);
    assert.equal(called('A05'),before,'명시 선택 전 쓰기 없음');
  }
  async function prompt(){await until('보관 선택',async()=>/다음 업무에도 로그인 상태를 유지할까요/.test(await text('dialog')));}
  async function closed(){await until('보관 창 닫기',async()=>await count('dialog')===0);}
  for(const [label,choice] of [['보관하지 않기',false],['동의하고 보관',true]])test(label+' 선택이 계정에 저장되며 다른 플랫폼에서 재질문하지 않음',async()=>{
    await setup();await login();await prompt();await press(label,'dialog');await closed();
    assert.equal(called('A05'),1);assert.equal(t.server.state.settings.background_access,choice);
    assert.equal(t.server.state.settings.background_access_decided===true,!choice);
    await login(2);await closed();assert.equal(called('A05'),1);
    await page.run(()=>location.hash='#/settings');await seen('.switch');
    assert.equal(await page.run(()=>document.querySelector('.switch').getAttribute('aria-checked')),String(choice));
    assert.deepEqual(t.server.contractErrors,[]);assert.deepEqual(page.errors,[]);
  });
  test('기존 보관 동의/거절 계정은 묻지 않고, 정상 기존 인증 조회만으로는 묻지 않는다',async()=>{
    await setup({decided:true});await login();await closed();assert.equal(called('A05'),0);
    await setup({saved:true});await login();await closed();assert.equal(called('A05'),0);
    await setup();await page.run(()=>location.hash='#/platforms/1');await main(/방금 조회한 결과/);
    await closed();assert.equal(called('A05'),0);assert.deepEqual(t.server.contractErrors,[]);assert.deepEqual(page.errors,[]);
  });
  test('설정 응답이 유실돼도 A02로 확인하고 자동 재전송하지 않는다',async()=>{
    await setup();await login();await prompt();t.server.fail('A05','after','drop');
    await press('보관하지 않기','dialog');await closed();
    assert.equal(called('A05'),1);assert.equal(t.server.state.settings.background_access_decided,true);
    await login(2);await closed();assert.equal(called('A05'),1);
    assert.deepEqual(t.server.contractErrors,[]);page.errors.length=0;
  });
  test('로그인 취소는 인증 보관 선택을 만들지 않는다',async()=>{
    await setup();await login(1,false);await closed();assert.equal(called('A05'),0);assert.deepEqual(t.server.contractErrors,[]);assert.deepEqual(page.errors,[]);
  });
});
