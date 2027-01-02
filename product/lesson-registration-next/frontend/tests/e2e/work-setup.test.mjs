import assert from 'node:assert/strict';
import test from 'node:test';
import { FULL, SUPPORTED, applied, lesson, materialAt, short, urlAt, uuid } from '../support/sample-lessons.mjs';
import { kmongErrors, kmongMissing } from '../support/w01-3696-shape.mjs';
import { workLessons, workSuite } from '../support/work-suite.mjs';

const at = (n, platform_id) => ({ lesson_id: uuid(n), platform_id });
workSuite('I4 대행 업무: 등록할 플랫폼 고르기와 승인', (t, { page, count, text, until, seen, at: here, called, lowContrast, focused, type, press, shows, main, foot, works, row, sent, heading, go, open, pick, tick, prepare, approve, primary, stored, steps, step, clean, CHECK, start }) => {
  test('등록·수정은 연결 상태에 따라 한 화면에서 분류, 선택 전 준비 불가',async()=>{
    await open();assert.deepEqual(await page.run(()=>[...document.querySelectorAll('.targets th')].map(x=>x.textContent)),['크몽','탈잉','숨고']);assert.equal(await count('.ui-choice'),0);assert.deepEqual(await primary(),[['준비 검사',true]]);assert.equal(await steps(),'done now locked locked');
    await press('가능한 곳 모두 선택');assert.deepEqual(await primary(),[['3곳 준비 검사',false]]);await press('모두 해제');assert.deepEqual(await primary(),[['준비 검사',true]]);assert.equal(called('W01')+called('W03'),0);
    await open(1,{operation:'UPDATE'});assert.deepEqual(await page.run(()=>[...document.querySelectorAll('.targets th')].map(x=>x.textContent)),['크몽','탈잉','숨고']);assert.equal(await count('.ui-choice'),0);assert.deepEqual(await primary(),[['준비 검사',true]]);clean();
  });
  test('개발 QA도 서버가 미지원·미검증으로 표시한 업무는 선택하지 않는다', async () => {
    for (const p of t.server.state.platforms) p.qa_enabled = true;
    try {
      await open(2, {ready: {...SUPPORTED, CREATE:'unverified'}});
      assert.match(await text('.targets'), /지원 여부 확인 전/);
      assert.equal(called('W01') + called('W03'), 0);
      assert.deepEqual(await primary(), [['준비 검사', true]]);
      clean();
    } finally { for (const p of t.server.state.platforms) delete p.qa_enabled; }
  });
  test('플랫폼 선택은 지원과 로그인 확인 상태만 표시하며 사전 가격 조건과 외부 링크를 숨긴다', async () => {
    await open(1,{operation:'UPDATE'});await pick('크몽');
    const table=await text('.targets');
    assert.match(table,/지원[\s\S]*로그인 확인 전/);
    assert.doesNotMatch(table,/등록 예정|수정 예정|가격 조건 보기|작업 기간|등록물 열기/);
    assert.equal(await count('.targets a'),0);assert.equal(called('W02')+called('W01')+called('W03'),0);
    await press('1곳 준비 검사','.app-foot');await heading(/수정 내용 확인/);
    assert.equal(called('W02'),1);assert.equal(called('W01'),1);assert.equal(called('W03'),0);clean();
  });
  test('W04 조회 중간 결과로 각 플랫폼의 대기·회전·완료를 실시간 갱신한다',async()=>{
    await open(1,{size:[360,740]});await page.calm(false);await pick('크몽');await pick('탈잉');await pick('숨고');
    const progress=(states)=>states.map((state,i)=>({goal_index:i,platform_id:i+1,lesson_id:i===0?uuid(1):null,state,...(state==='ended'?{read_status:'confirmed'}:{})}));
    const rows=()=>page.run(()=>[...document.querySelectorAll('.targets tr')].map(r=>{const e=r.querySelector('.prep-indicator [data-check-state]');return [e?.dataset.checkState,getComputedStyle(e.querySelector('.prep-indicator__symbol')).animationName]}));
    works().readHold='running';works().readProgress=progress(['running','pending','pending']);
    await press('3곳 준비 검사','.app-foot');await until('첫 조회 회전',async()=>JSON.stringify(await rows())===JSON.stringify([['running','prep-spin'],['waiting','none'],['waiting','none']]));
    works().readProgress=progress(['ended','running','pending']);await press('지금 상태 확인','.app-main');
    await until('두 번째 조회 회전',async()=>JSON.stringify(await rows())===JSON.stringify([['observed','none'],['running','prep-spin'],['waiting','none']]));
    assert.equal(called('W01')+called('W03'),0);assert.equal(await page.run(()=>document.documentElement.scrollWidth<=innerWidth),true);
    works().readHold=null;delete works().readProgress;await press('지금 상태 확인','.app-main');await heading(/등록 내용 확인/);assert.equal(called('W02'),1);assert.equal(called('W01'),1);assert.equal(called('W03'),0);clean();
  });
  test('준비 검사 단계는 선택한 플랫폼에만 나타나며 실제 로그인 대기와 검사 결과를 구분한다', async () => {
    await open(1,{size:[360,740]});await pick('탈잉');await pick('숨고');
    const rows=()=>page.run(()=>[...document.querySelectorAll('.targets tr')].map(r=>[r.querySelector('th').textContent,[...r.querySelectorAll('.prep-indicator:not([hidden]) [data-check-state]')].map(x=>[x.dataset.checkState,x.textContent]) ]));
    assert.deepEqual((await rows()).map(x=>x[1].length),[0,0,0]);
    works().readHold='login';works().loginAt=2;await press('2곳 준비 검사','.app-foot');await main(/탈잉 로그인이 필요합니다/);
    assert.deepEqual((await rows()).map(x=>x[1].map(y=>y[0])),[[],['login','waiting'],['reading','waiting']]);
    assert.equal(await page.run(()=>document.documentElement.scrollWidth<=innerWidth),true);assert.deepEqual(await lowContrast(),[]);
    assert.equal(called('W01')+called('W03'),0);
    works().loginAt=3;await press('지금 상태 확인','.app-main');await main(/숨고 로그인이 필요합니다/);
    assert.deepEqual((await rows()).map(x=>x[1].map(y=>y[0])),[[],['reading','waiting'],['login','waiting']]);
    works().readHold=null;t.server.fail('W01','after','drop');await press('지금 상태 확인','.app-main');await main(/준비 결과를 받지 못했습니다/);
    assert.deepEqual((await rows()).map(x=>x[1].map(y=>y[0])),[[],['done','unconfirmed'],['done','unconfirmed']]);
    assert.equal(called('W03'),0);page.errors.length=0;clean();
  });
  test('플랫폼 목록에서 새 등록을 시작하지 않는다',async()=>{
    for(const p of t.server.state.platforms)p.operations={...SUPPORTED};await start('#/settings',{lessons:workLessons()});await seen('.switch');await go('#/platforms/2');await main(/방금 조회한 결과/);assert.doesNotMatch(await text('.app-main'),/레슨 등록/);assert.equal(await page.run(()=>document.querySelector('.app-foot button').textContent),'다시 조회');assert.equal(called('W01'),0);clean();
  });
  test('모든 플랫폼 지원이 확인 전이면 선택·준비·쓰기를 차단한다', async () => {
    await open(2,{ready:{...SUPPORTED,CREATE:'unverified'}});
    assert.match(await text('.targets'),/지원 여부 확인 전/);assert.doesNotMatch(await text('.targets'),/직접 등록용 작성안|로그인됨|등록 예정/);
    await press('가능한 곳 모두 선택').catch(()=>{});assert.deepEqual(await primary(),[['준비 검사',true]]);
    assert.equal(await count('.targets a'),0);assert.equal(called('W02')+called('W01')+called('W03'),0);
    assert.deepEqual(await lowContrast(),[]);clean();
  });
  test('② 기본 행은 간결하고 상세는 행별로 펼치며, 확인하기 전에는 승인할 수 없다. 동의하지 않아도 승인된다 (S27)', async () => {
    await open(); works().hold = 'running'; await prepare('탈잉', '숨고'); assert.ok((await here()).endsWith('#/work/review')); assert.deepEqual(sent('W01'), [{ operation: 'CREATE', targets: [at(1, 2), at(1, 3)] }]); assert.equal(await count('.review-card'), 2);
    assert.equal(await page.run(()=>[...document.querySelectorAll('.review-card__details')].filter(e=>!e.hidden).length),0);
    assert.equal(await page.run(()=>document.querySelectorAll('.review-card__row').length),2);
    await press('반영 내용 보기','.review-card:first-child');
    assert.equal(await page.run(()=>[...document.querySelectorAll('.review-card__details')].filter(e=>!e.hidden).length),1);
    await press('반영 내용 보기','.review-card:nth-child(2)');
    for (const pattern of [/탈잉에 새 등록물을 만듭니다/, /레슨 제목\s*힙합 기초 1:1 레슨/, /공지\s*당일 취소는 어렵습니다/, /승인하면 중간에 멈출 수 없습니다/, /심사 통과나 즉시 공개를 뜻하지 않습니다/]) assert.match(await text('.app-main'), pattern); assert.doesNotMatch(await foot(), /중간에 멈출 수 없습니다/); assert.equal(await page.run(() => document.querySelectorAll('.review-card details').length), 0);
    assert.deepEqual(await primary(), [['탈잉·숨고 2곳에 등록 승인', true]]); assert.equal(await count('.consent'),0); assert.deepEqual(await lowContrast(), []);
    await tick(CHECK); assert.equal((await primary())[0][1], false); await page.run(() => document.querySelectorAll('.review-card input')[1].click()); assert.deepEqual(await primary(), [['탈잉 1곳에 등록 승인', true]], '대상을 바꾸면 다시 확인한다'); await approve('탈잉 1곳에 등록 승인'); await heading(/필요 시 로그인/);
    const receipt=t.server.calls.find(c=>c.id==='W03').response;assert.ok((await here()).endsWith('#/works/'+receipt.work_id)); assert.equal(called('W01'),1);assert.deepEqual(sent('W03'), [{ preparation_id: t.server.calls.find(c=>c.id==='W01').response.preparation_id, targets: [at(1, 2)] }]); assert.equal(called('A05'), 0); clean();
  });
  test('이미 보관에 동의했으면 동의를 다시 묻지 않는다', async () => { await open(1, { saved: true }); await prepare('탈잉'); assert.equal(await count('.consent'), 0); clean(); });
  test('승인 단계는 인증 정보 보관 설정을 변경하지 않는다', async () => {
    await open(); works().hold = 'running'; await prepare('탈잉');
    assert.equal(await count('.consent'),0); await approve('탈잉 1곳에 등록 승인');
    await heading(/필요 시 로그인/); assert.equal(called('A05'),0); assert.equal(called('W03'),1); clean();
  });
  test('승인 전에는 ①로 돌아가도 바꾼 것이 없으면 같은 준비를 쓰고, 바꾸면 버린다 (S38)', async () => {
    await open(); await prepare('탈잉'); assert.equal(await steps(), 'done done now locked'); await press('‹ 이전 단계'); await heading(/플랫폼 선택|등록할 플랫폼/); assert.equal(await steps(), 'done now open locked'); await press('준비 결과 보기','.app-foot'); await heading(/(?:등록 내용|수정 내용|삭제할 등록물) 확인/); assert.equal(called('W01'), 1);
    await press('‹ 이전 단계'); await heading(/플랫폼 선택|등록할 플랫폼/); await press('준비 결과 보기', '.app-foot'); await heading(/(?:등록 내용|수정 내용|삭제할 등록물) 확인/); assert.equal(called('W01'), 1); await page.run(() => history.back()); await heading(/플랫폼 선택|등록할 플랫폼/);
    await pick('숨고'); assert.equal(await steps(), 'done now locked locked'); await press('2곳 준비 검사', '.app-foot'); await heading(/(?:등록 내용|수정 내용|삭제할 등록물) 확인/); assert.equal(called('W01'), 2);
    await press('‹ 이전 단계'); await heading(/플랫폼 선택|등록할 플랫폼/); await step('레슨 작성'); await seen('.ed-section'); assert.equal((await steps()).split(' ')[0], 'now'); await type('[data-field="lesson.title"] input', '고친 제목'); await press('플랫폼 선택', '.app-foot'); await heading(/플랫폼 선택|등록할 플랫폼/); await seen('.targets'); assert.deepEqual(await primary(), [['2곳 준비 검사', false]]); assert.equal(await steps(), 'done now locked locked'); clean();
  });
  test('이전 단계 왕복 시 동일한 검사 결과와 승인 대상 선택을 유지하고 확정 동의만 해제한다',async()=>{
    await open();await prepare('탈잉','숨고');
    await page.run(()=>[...document.querySelectorAll('.review-card input')].find(x=>x.getAttribute('aria-label').includes('숨고')).click());
    await tick(CHECK);assert.equal((await primary())[0][1],false);
    const before=[called('W02'),called('W01')];
    await press('‹ 이전 단계');await heading(/플랫폼 선택/);await seen('.targets');
    const rows=()=>page.run(()=>[...document.querySelectorAll('.targets tr')].map(r=>[r.querySelector('th').textContent,r.querySelector('input').checked,r.lastElementChild.querySelector('.ui-badge').textContent,[...r.querySelectorAll('.prep-indicator:not([hidden]) [data-check-state]')].map(x=>x.dataset.checkState)]));
    assert.deepEqual(await rows(),[['크몽',false,'로그인 확인 전',[]],['탈잉',true,'로그인 확인됨',['done','done']],['숨고',true,'로그인 확인됨',['done','done']]]);
    await press('준비 결과 보기','.app-foot');await heading(/등록 내용 확인/);
    assert.deepEqual(await page.run(()=>[...document.querySelectorAll('.review-card input')].map(x=>x.checked)),[true,false]);
    assert.deepEqual(await primary(),[['탈잉 1곳에 등록 승인',true]]);assert.deepEqual([called('W02'),called('W01')],before);assert.equal(called('W03'),0);
    await press('‹ 이전 단계');await heading(/플랫폼 선택/);await pick('숨고');assert.deepEqual(await primary(),[['1곳 준비 검사',false]]);
    assert.deepEqual((await rows())[1].slice(1),[true,'로그인 확인됨',['done','done']]);await press('1곳 준비 검사','.app-foot');await heading(/등록 내용 확인/);
    assert.equal(called('W01'),before[1]+1);assert.equal(called('W03'),0);clean();
  });
  test('보완하기: 모자란 칸을 바로 열고, 저장하면 선택을 유지한 채 다시 준비한다', async () => {
    await open(2); works().prep.missing[2] = [{ field_id: 'n', label: '공지', required: true, lesson_path: '/latest/lesson/notice' }]; await prepare('탈잉', '숨고'); assert.match(await text('.review-card'),/탈잉[\s\S]*보완 필요/);assert.match(await text('.review-card[data-review-state=fix]'),/공지/);assert.equal(await count('.review-card[data-review-state=fix] .review-card__action button'),1);assert.equal(await count('.correction-panel'),0); assert.deepEqual(await page.run(() => [...document.querySelectorAll('.review-card input')].map((x) => [x.checked, x.disabled])), [[true, false], [false, true]]); assert.deepEqual(await primary(), [['숨고 1곳에 등록 승인', true]]); assert.match(await page.run(() => document.querySelector('.mini-step.is-now').title), /2곳 중 1곳 승인 가능/);
    await press('보완하기','.review-card[data-review-state=fix]'); await seen('.ed-section'); await until('칸 열기', () => page.run(() => document.activeElement.closest('[data-field]')?.dataset.field === 'lesson.notice')); assert.match(await foot(), /저장 및 다시 검사/);assert.equal(await page.run(()=>location.hash),'#/work/review');assert.equal(await count('.correction-mark'),1);assert.equal(await page.run(()=>document.querySelector('[data-field="lesson.title"]').checkVisibility()),false);assert.equal(await page.run(()=>document.querySelector('[data-field="lesson.notice"]').checkVisibility()),true);await press('전체 입력 보기');assert.equal(await page.run(()=>document.querySelector('[data-field="lesson.title"]').checkVisibility()),true);await press('보완할 입력만 보기');assert.equal(await page.run(()=>document.querySelector('[data-field="lesson.title"]').checkVisibility()),false);await page.run(()=>document.querySelector('[data-field="lesson.notice"] input').focus());assert.match(await text('.panel--right .guide-box--now'),/표시된 입력 보완하기/);assert.equal(await count('.panel--right details.guide-box'),1);assert.doesNotMatch(await text('.app-main'),/붉게 표시된 입력을 확인하세요/); await page.send('Input.insertText', { text: '당일 취소 불가' }); works().prep.missing = {}; await press('저장 및 다시 검사', '.app-foot'); await heading(/(?:등록 내용|수정 내용|삭제할 등록물) 확인/); assert.equal(called('W01'), 2); assert.deepEqual(sent('W01')[1].targets, [at(2, 2), at(2, 3)]); assert.equal(row(2).latest.lesson.notice, '당일 취소 불가'); assert.deepEqual(await primary(), [['탈잉·숨고 2곳에 등록 승인', true]]); clean();
  });

  test('Soomgo missing quote package shows correction button and product section',async()=>{
    await open(2);
    works().prep.missing[3]=[{field_id:'SOOMGO-QUOTE-AMOUNT',label:'견적 금액',required:true,lesson_path:'/latest/lesson/packages'}];
    await prepare('숨고');
    assert.match(await text('.review-card[data-review-state=fix]'),/상품 구성/);assert.doesNotMatch(await text('.review-card[data-review-state=fix]'),/견적 상품 1개 필요/);
    await press('보완하기','.review-card[data-review-state=fix]');await seen('.ed-section');
    assert.equal(await page.run(()=>document.querySelector('[data-field="packages"]').classList.contains('correction-mark')),true);
    assert.equal(await page.run(()=>document.querySelector('[data-field="packages.0.amount"]').checkVisibility()),true);
    assert.equal(await page.run(()=>document.querySelector('[data-field="lesson.title"]').checkVisibility()),false);
    assert.equal(called('W03'),0);clean();
  });

  test('long correction list is collapsible and shows field names only',async()=>{
    await open(2);
    works().prep.missing[3]=['title','description','notice','summary','keywords'].map(field=>({field_id:field,label:field,required:true,lesson_path:'/latest/lesson/'+field}));
    await prepare('숨고');
    const selector='.review-card__correction-list';
    await seen(selector);
    assert.equal(await page.run(s=>document.querySelector(s).open,selector),false);
    assert.equal(await page.run(s=>document.querySelector(s+' ul').checkVisibility(),selector),false);
    assert.match(await text(selector+' summary'),/보완할 입력 5개/);
    await press('보완할 입력 5개',selector);
    assert.equal(await page.run(s=>document.querySelector(s).open,selector),true);
    const list=await page.run(s=>[...document.querySelectorAll(s+' li')].map(n=>n.textContent),selector);
    assert.equal(list.length,5);assert.ok(list.includes('레슨 제목'));
    assert.ok(list.every(x=>!x.includes('입력이 필요합니다')&&!x.includes('입력 필요')));
    await press('보완할 입력 5개',selector);
    assert.equal(await page.run(s=>document.querySelector(s).open,selector),false);
    await press('보완하기','.review-card[data-review-state=fix]');await seen('.ed-section');
    assert.ok(await count('.correction-mark')>=5);assert.equal(called('W03'),0);clean();
  });

  test('live correction removes each platform warning immediately and reappears on invalid input',async()=>{
    const latest=structuredClone(FULL);latest.lesson.title='가'.repeat(31);
    await open(2,{lessons:[lesson(2,{latest})]});
    for(const id of [1,3])works().prep.errors[id]=[{field_id:'title',code:'LENGTH_EXCEEDED',message:'최대 글자 수를 초과했습니다.',lesson_path:'/latest/lesson/title'}];
    await prepare('크몽','숨고');await press('보완하기','.review-card[data-review-state=fix]');await seen('[data-field="lesson.title"].correction-mark');
    const selector='[data-field="lesson.title"]';
    const edit=async(value)=>page.run(v=>{const input=document.querySelector('[data-field="lesson.title"] input');input.value=v;input.dispatchEvent(new Event('input',{bubbles:true}));},value);
    const notes=()=>page.run(s=>document.querySelector(s+' > .live-correction-note')?.textContent??'',selector);
    assert.match(await notes(),/크몽/);assert.match(await notes(),/숨고/);
    await edit('가'.repeat(25));assert.doesNotMatch(await notes(),/크몽/);assert.match(await notes(),/숨고/);
    await edit('가'.repeat(15));assert.equal(await notes(),'');assert.equal(await page.run(s=>document.querySelector(s).classList.contains('correction-mark'),selector),false);
    await edit('가'.repeat(31));assert.match(await notes(),/크몽/);assert.match(await notes(),/숨고/);
    assert.equal(called('W01'),1);assert.equal(called('W03'),0);clean();
  });



  test('actual W01 #3696 shape shows all Kmong and Soomgo editable prerequisites in the normal editor',async()=>{
    const latest={lesson:{title:'짧음',description:'수업 안내'}};
    await open(2,{lessons:[lesson(2,{latest})]});
    works().prep.errors[1]=kmongErrors.map(([field_id,code,lesson_path])=>({field_id,code,...(lesson_path?{lesson_path}:{}),message:'조건 확인'}));
    works().prep.missing[1]=kmongMissing.map(([field_id,label,lesson_path])=>({field_id,label,...(lesson_path?{lesson_path}:{}),required:true}));
    works().prep.missing[3]=[{field_id:'SOOMGO-QUOTE-AMOUNT',label:'견적 금액',lesson_path:'/latest/lesson/packages',required:true}];
    await prepare('크몽','숨고');
    await press('보완하기','.review-card[data-review-state=fix]');await seen('.ed-section');
    const expected=['lesson.title','lesson.subject','lesson.keywords','lesson.description','packages','packages.0.amount','packages.0.unit','packages.0.tax','packages.0.workDays','packages.0.revisionCount','packages.0.minutes','packages.0.count','packages.0.classroomIncluded','packages.0.min','packages.0.audience','packages.0.rounds','packages.0.places.0.mode','packages.0.title','packages.0.description'];
    const fields=await page.run(()=>[...document.querySelectorAll('.correction-mark[data-field]')].filter(n=>n.checkVisibility()).map(n=>n.dataset.field));
    for(const field of expected)assert.ok(fields.includes(field),field+' not visible: '+fields.join(', '));
    assert.equal(await page.run(()=>document.querySelector('[data-material-purpose="cover_image"]').classList.contains('correction-mark')),true);
    await press('대면','[data-field="packages.0.places.0.mode"]');
    assert.equal(await page.run(()=>document.querySelector('[data-field="packages.0.places.0.negotiable"]').classList.contains('precheck-mark')),true);
    assert.equal(await page.run(()=>document.querySelector('[data-field="packages.0.places.0.region"]').classList.contains('precheck-mark')),true);
    assert.equal(called('W01'),1);assert.equal(called('W03'),0);clean();
  });
  test('Kmong VAT is an explicit correction for a composite price error',async()=>{
    const latest=structuredClone(FULL);latest.lesson.packages[0].pricing={...latest.lesson.packages[0].pricing,amount:10000,price_time_unit:'TOTAL',tax_included:false};
    latest.lesson.packages=latest.lesson.packages.slice(0,1);
    await open(2,{lessons:[lesson(2,{latest})]});
    works().prep.errors[1]=[{field_id:'KMONG-P08.3.1-F04',code:'MAPPING_UNCONFIRMED',message:'저장된 레슨에서 이 값을 확정하지 못했습니다.',lesson_path:'/latest/lesson/packages[]/pricing'}];
    await prepare('크몽');assert.match(await text('.review-card__corrections'),/세금/);await press('보완하기','.review-card[data-review-state=fix]');await seen('.ed-section');
    const tax='[data-field="packages.0.tax"]',amount='[data-field="packages.0.amount"]';
    assert.equal(await page.run(s=>document.querySelector(s).classList.contains('correction-mark'),tax),true);
    assert.equal(await page.run(s=>document.querySelector(s).checkVisibility(),amount),true);
    assert.equal(await page.run(s=>document.querySelector(s).classList.contains('correction-mark'),amount),false);
    await press('포함',tax);assert.equal(await page.run(s=>document.querySelector(s).classList.contains('correction-mark'),tax),false);
    await press('별도',tax);assert.equal(await page.run(s=>document.querySelector(s).classList.contains('correction-mark'),tax),true);
    assert.equal(called('W03'),0);clean();
  });
  test('grouped correction shows existing related values and marks only the exact price field',async()=>{
    const latest=structuredClone(FULL);latest.lesson.packages[0].pricing.amount=10000;
    await open(2,{lessons:[lesson(2,{latest})]});
    works().prep.errors[3]=[{field_id:'SOOMGO-QUOTE-AMOUNT',code:'NUMBER_OUT_OF_RANGE',message:'허용된 숫자 범위에 맞춰 입력해 주세요.',lesson_path:'/latest/lesson/packages/0/pricing/amount'}];
    await prepare('숨고');await press('보완하기','.review-card[data-review-state=fix]');await seen('.ed-section');
    const state=await page.run(()=>{const amount=document.querySelector('[data-field="packages.0.amount"]');const unit=document.querySelector('[data-field="packages.0.unit"]');return {amount:amount.querySelector('input').value,unitVisible:unit.checkVisibility(),unit:unit.querySelector('[aria-pressed="true"]')?.textContent,amountMarked:amount.classList.contains('correction-mark'),unitMarked:unit.classList.contains('correction-mark'),other:document.querySelector('[data-field="lesson.title"]').checkVisibility()};});
    assert.equal(state.amount,'10,000');assert.equal(state.unitVisible,true);assert.ok(state.unit);assert.equal(state.amountMarked,true);assert.equal(state.unitMarked,false);assert.equal(state.other,false);
    assert.equal(called('W03'),0);clean();
  });

  test('nested curriculum correction retains its stage title and image context without showing other rounds',async()=>{
    const latest=structuredClone(FULL),pack=latest.lesson.packages[0];
    pack.pricing.class_count=2;
    pack.curriculum={classes:[{title:'첫 수업',stages:[{title:'호흡 연습',description:'기존 단계 설명'}]},{title:'둘째 수업',stages:[{title:'응용 연습',description:'다른 회차의 기존 값'}]}]};
    await open(2,{lessons:[lesson(2,{latest})]});
    works().prep.errors[3]=[{field_id:'stage-description',code:'LENGTH_TOO_SHORT',message:'설명 길이 확인',lesson_path:'/latest/lesson/packages/0/curriculum/classes/0/stages/0/description'}];
    await prepare('숨고');await press('보완하기','.review-card[data-review-state=fix]');await seen('.ed-section');
    const state=await page.run(()=>{const find=k=>document.querySelector('[data-field="packages.0.rounds.'+k+'"]');const title=find('0.stages.0.title'),desc=find('0.stages.0.description');return {title:title.querySelector('input').value,desc:desc.querySelector('input').value,visible:title.checkVisibility(),titleMark:title.classList.contains('correction-mark'),descMark:desc.classList.contains('correction-mark'),image:desc.closest('.ed-curriculum-stage').querySelector('[data-material-purpose]').checkVisibility(),other:find('1.stages.0.title').checkVisibility()};});
    assert.deepEqual(state,{title:'호흡 연습',desc:'기존 단계 설명',visible:true,titleMark:false,descMark:true,image:true,other:false});
    await page.run(()=>{const n=document.querySelector('[data-field="packages.0.rounds.0.stages.0.description"] input');n.value='수정한 단계 설명';n.dispatchEvent(new Event('input',{bubbles:true}));});
    works().prep.errors={};await press('저장 및 다시 검사','.app-foot');await heading(/등록 내용 확인/);
    const actual=row(2).latest.lesson.packages[0].curriculum;
    const expected=structuredClone(pack.curriculum);expected.classes[0].stages[0].description='수정한 단계 설명';
    assert.deepEqual(actual,expected);assert.equal(called('W03'),0);clean();
  });
  test('focused correction preserves another location, curriculum material and draft',async()=>{
    const latest=structuredClone(FULL), pack=latest.lesson.packages[0];
    pack.schedule[1].location={mode:'IN_PERSON',region:'서울 강남구'};
    const draft=structuredClone(latest);draft.lesson.title='별도 임시저장본';
    const material={url:materialAt(901),purpose:'curriculum_image',targets:['/latest/lesson/packages/0/curriculum/items/0','/draft/lesson/packages/0/curriculum/items/0']};
    await open(2,{lessons:[lesson(2,{latest,draft,materials:[material]})]});
    works().prep.materialsSupported={3:true};
    works().prep.missing[3]=[{field_id:'location.region',label:'지역',required:true,lesson_path:'/latest/lesson/packages/0/schedule/1/location/region'},{field_id:'stage.title',label:'커리큘럼 단계 이름',required:true,lesson_path:'/latest/lesson/packages/0/curriculum/stages/1/title'}];
    await prepare('숨고');await press('보완하기','.review-card[data-review-state=fix]');await seen('.ed-section');
    const marked=()=>page.run(()=>[...document.querySelectorAll('.correction-mark')].map(e=>e.dataset.field));
    assert.deepEqual((await marked()).sort(),['packages.0.places.1.region','packages.0.stages.1.title']);
    const view=field=>page.run(f=>document.querySelector(`[data-field="${f}"]`)?.checkVisibility(),field);
    assert.equal(await view('packages.0.places.0.region'),false);assert.equal(await view('packages.0.places.1.region'),true);
    assert.equal(await view('packages.0.stages.0.title'),false);assert.equal(await view('packages.0.stages.1.title'),true);
    for(const [field,value] of [['packages.0.places.1.region','서울 서초구'],['packages.0.stages.1.title','응용 단계']]){
      await page.run((f,v)=>{const input=document.querySelector(`[data-field="${f}"] input`);input.value=v;input.dispatchEvent(new Event('input',{bubbles:true}));},field,value);
    }
    works().prep.missing={};await press('저장 및 다시 검사','.app-foot');await heading(/등록 내용 확인/);
    assert.equal(called('L05'),1);assert.equal(called('W03'),0);
    assert.deepEqual(row(2).latest.lesson.packages[0].schedule[0],latest.lesson.packages[0].schedule[0]);
    assert.equal(row(2).latest.lesson.packages[0].schedule[1].location.region,'서울 서초구');
    assert.deepEqual(row(2).latest.lesson.packages[0].curriculum.stages[0],latest.lesson.packages[0].curriculum.stages[0]);
    assert.equal(row(2).latest.lesson.packages[0].curriculum.stages[1].title,'응용 단계');
    assert.deepEqual(row(2).draft,draft);assert.deepEqual(row(2).materials.map(m=>({...m,targets:[...m.targets].sort()})),[{...material,targets:[...material.targets].sort()}]);clean();
  });
  test('보완 저장 실패는 입력을 유지하며 재검사와 외부 승인을 보내지 않는다',async()=>{
    await open(2);works().prep.missing[2]=[{field_id:'n',label:'공지',required:true,lesson_path:'/latest/lesson/notice'}];await prepare('탈잉','숨고');
    await press('보완하기','.review-card[data-review-state=fix]');await seen('.correction-mark');await page.send('Input.insertText',{text:'보완한 공지'});
    t.server.fail('L05','before','UNAVAILABLE');await press('저장 및 다시 검사','.app-foot');await main(/저장하지 못했습니다/);
    assert.equal(await page.run(()=>location.hash),'#/work/review');assert.equal(await page.run(()=>document.querySelector('[data-field="lesson.notice"] input').value),'보완한 공지');
    assert.equal(called('W01'),1);assert.equal(called('W03'),0);works().prep.missing={};await press('저장 및 다시 검사','.app-foot');await heading(/등록 내용 확인/);
    assert.equal(row(2).latest.lesson.notice,'보완한 공지');assert.equal(called('W01'),2);assert.equal(called('W03'),0);assert.equal(page.errors.length,1);assert.match(page.errors.shift(),/503 .*\/latest/);clean();
  });
  test('보완 저장 성공 뒤 재검사 실패해도 레슨은 저장되며 재검사만 다시 한다',async()=>{
    await open(2);works().prep.missing[2]=[{field_id:'n',label:'공지',required:true,lesson_path:'/latest/lesson/notice'}];await prepare('탈잉','숨고');
    await press('보완하기','.review-card[data-review-state=fix]');await seen('.correction-mark');await page.send('Input.insertText',{text:'저장 후 재검사'});
    works().prep.missing={};t.server.fail('W01','before','UNAVAILABLE');await press('저장 및 다시 검사','.app-foot');await main(/준비 검사를 하지 못했습니다/);
    assert.equal(row(2).latest.lesson.notice,'저장 후 재검사');assert.equal(called('L05'),1);assert.equal(called('W03'),0);
    await press('2곳 준비 검사','.app-foot');await heading(/등록 내용 확인/);assert.equal(called('L05'),1);assert.equal(called('W01'),3);assert.equal(called('W03'),0);assert.equal(page.errors.length,1);assert.match(page.errors.shift(),/503 /);clean();
  });
  test('업무 확정의 보완만 가능한 상태와 보완 화면은 해당 행동만 가이드한다',async()=>{
    await open(2);works().prep.missing[1]=[{field_id:'KMONG-P08.2-F06',label:'서비스 제공 절차',required:true,lesson_path:'/latest/lesson/packages/0/curriculum'}];await prepare('크몽');
    assert.equal(await text('.panel--right .guide-box--now li'),'보완할 레슨 선택하기\n필요한 항목 보완하기\n저장 후 다시 검사하기');
    assert.equal(await count('.panel--right details.guide-box'),1);
    await press('보완하기','.review-card[data-review-state=fix]');await seen('.ed-section');
    assert.equal(await text('.panel--right .guide-box--now li'),'표시된 입력 보완하기\n저장 및 다시 검사하기\n새 준비 결과 확인하기');
    assert.equal(await page.run(()=>document.querySelector('[data-field="lesson.platformSource.kmong.service_process"]').classList.contains('correction-mark')),true);
    assert.equal(await count('.correction-mark'),1);assert.equal(called('W03'),0);clean();
  });
  test('보완 취소는 레슨을 쓰지 않고 원래 승인 화면으로 복귀한다',async()=>{
    await open(2);works().prep.missing[2]=[{field_id:'n',label:'공지',required:true,lesson_path:'/latest/lesson/notice'}];await prepare('탈잉','숨고');
    await press('보완하기','.review-card[data-review-state=fix]');await seen('.correction-mark');await press('취소','.app-foot');await heading(/등록 내용 확인/);
    assert.equal(called('L05'),0);assert.equal(called('W01'),1);assert.equal(called('W03'),0);clean();
  });
  test('보완한 레슨의 새 준비에서는 기존 명시적 제외를 복원하고 새로 가능한 대상은 선택한다',async()=>{
    await open(2);works().prep.missing[2]=[{field_id:'n',label:'공지',required:true,lesson_path:'/latest/lesson/notice'}];await prepare('탈잉','숨고');
    await page.run(()=>[...document.querySelectorAll('.review-card input')].find(x=>x.getAttribute('aria-label').includes('숨고')).click());
    await press('보완하기','.review-card[data-review-state=fix]');await seen('.ed-section');await until('칸 열기',()=>page.run(()=>document.activeElement.closest('[data-field]')?.dataset.field==='lesson.notice'));
    await page.send('Input.insertText',{text:'당일 취소 불가'});works().prep.missing={};await press('저장 및 다시 검사','.app-foot');await heading(/등록 내용 확인/);
    assert.equal(called('W01'),2);assert.equal(called('W03'),0);assert.deepEqual(await primary(),[['탈잉 1곳에 등록 승인',true]]);clean();
  });
  test('보완 전 선택한 자료 제외는 동일한 사진·자료인 경우 새 W01에도 남는다',async()=>{
    await open(2,{lessons:[lesson(2,{latest:FULL,materials:[{url:materialAt(901),targets:['/latest/lesson']}]})]});works().prep.materialsSupported={3:true};works().prep.missing[3]=[{field_id:'n',label:'공지',required:true,lesson_path:'/latest/lesson/notice'}];
    await prepare('탈잉','숨고');await page.run(()=>[...document.querySelectorAll('input[aria-label]')].find(x=>x.getAttribute('aria-label').includes('이번 등록에서만 자료 제외')).click());
    await press('보완하기','.review-card[data-review-state=fix]');await seen('.ed-section');await until('칸 열기',()=>page.run(()=>document.activeElement.closest('[data-field]')?.dataset.field==='lesson.notice'));
    await page.send('Input.insertText',{text:'당일 취소 불가'});works().prep.missing={};await press('저장 및 다시 검사','.app-foot');await heading(/등록 내용 확인/);
    assert.equal(called('W01'),2);assert.equal(sent('W01')[1].targets.find(x=>x.platform_id===2).omit_materials,true);assert.equal(sent('W01')[1].targets.find(x=>x.platform_id===3).omit_materials,undefined);assert.equal(called('W03'),0);clean();
  });
  test('PC 검사 표시를 일반 본문 크기로 넓히고 좁은 화면은 유지한다',async()=>{
    await open(2,{size:[1440,900]});await prepare('탈잉','숨고');await press('‹ 이전 단계');await heading(/플랫폼 선택/);await seen('.prep-indicator:not([hidden])');
    const layout=()=>page.run(()=>{const el=document.querySelector('.prep-indicator:not([hidden])');return {font:parseFloat(getComputedStyle(el).fontSize),display:getComputedStyle(el.querySelector('.prep-indicator__line')).display,overflow:document.documentElement.scrollWidth>innerWidth};});
    const wide=await layout();assert.ok(wide.font>=14);assert.equal(wide.display,'grid');assert.equal(wide.overflow,false);clean();
    await open(2,{size:[360,740]});await prepare('탈잉','숨고');await press('‹ 이전 단계');await heading(/플랫폼 선택/);await seen('.prep-indicator:not([hidden])');const narrow=await layout();assert.equal(narrow.display,'flex');assert.equal(narrow.overflow,false);clean();
  });
  test('보완 화면은 공통 입력을 한 번 강조하고 플랫폼 조건을 입력 아래 표시한다',async()=>{
    for(const size of [[1440,900],[360,740]]){
      await open(2,{size});const missing=(label,lesson_path)=>({field_id:label,label,required:true,lesson_path});
      works().prep.missing[1]=[missing('1차 카테고리','/latest/lesson/subject'),missing('2차 카테고리','/latest/lesson/subject'),missing('3차 카테고리','/latest/lesson/subject'),missing('레슨 제목','/latest/lesson/title')];
      works().prep.missing[2]=[missing('레슨 제목','/latest/lesson/title')];works().prep.errors[3]=[{code:'MAPPING_UNCONFIRMED',field_id:'price',message:'금액: 저장된 레슨에서 이 값을 확정하지 못했습니다.',lesson_path:'/latest/lesson/packages/0/pricing/amount'}];
      await prepare('크몽','탈잉','숨고');await seen('.review-card__corrections');assert.match(await text('.review-card__corrections'),/레슨 제목/);assert.equal(await count('.correction-panel'),0);assert.equal(await count('.review-card .ui-alert--error'),0);
      await press('보완하기','.review-card[data-review-state=fix]');await seen('.ed-section');assert.equal(await count('.correction-mark'),3);assert.equal(await page.run(()=>document.querySelector('[data-field="lesson.notice"]').checkVisibility()),false);assert.equal(await page.run(()=>document.documentElement.scrollWidth<=innerWidth),true);
      assert.equal(await page.run(()=>{const row=document.querySelector('[data-field="lesson.title"] .correction-field-note');return row.textContent.includes('크몽')&&row.textContent.includes('탈잉');}),true);
      assert.doesNotMatch(await text('.app-main'),/필수 입력|변환 확인|저장된 레슨에서 이 값을 확정하지 못했습니다/);assert.equal(await page.run(()=>document.querySelector('[data-field="lesson.subject"] .correction-field-note').querySelectorAll('p').length),1);assert.equal(called('W03'),0);clean();
    }
  });
  test('경로가 없는 오류는 막힌 이유만 보이고, 아무 곳도 승인할 수 없으면 승인 버튼이 잠긴다', async () => {
    await open(1,{operation:'UPDATE'}); works().prep.errors[1] = [{ code: 'PLATFORM_RULE', message: '플랫폼 규칙에 맞지 않습니다.' }]; await pick('크몽'); await press('1곳 준비 검사', '.app-foot'); await heading(/(?:등록 내용|수정 내용|삭제할 등록물) 확인/); await main(/플랫폼 규칙에 맞지 않습니다/); assert.doesNotMatch(await text('.app-main'), /보완하기/); assert.deepEqual(await primary(), [['다시 준비', false]]); assert.equal(await count('.app-main .ui-btn--primary'), 0); clean();
  });
  test('② 수정: 이전 값과 바꿀 값을 나란히 보이고 모르는 값과 없는 값을 나눈다', async () => {
    await open(); row(1).applied[0].content = short('힙합 기초 크몽판', { notice: '예전 공지' }); works().prep.values = (x) => x; await go('#/lessons'); await go(`#/lessons/${uuid(1)}`); await seen('.ed-section'); await press('플랫폼 선택', '.app-foot'); await seen('.targets'); await pick('크몽'); await press('1곳 준비 검사', '.app-foot'); await heading(/(?:등록 내용|수정 내용|삭제할 등록물) 확인/);
    await press('변경 내용 보기','.review-card');
    assert.match(await text('.review-card'), /크몽 등록물의 내용을 바꿉니다[\s\S]*마지막으로 확인한 값[\s\S]*바꿀 값[\s\S]*레슨 제목\s*힙합 기초 크몽판\s*힙합 기초 1:1 레슨[\s\S]*이전 값 확인 못함[\s\S]*실시간 값이 아닐 수 있습니다/); assert.equal(await page.run(() => document.querySelector('.review-card a[target]').href), urlAt(1, 1)); assert.deepEqual(await primary(), [['크몽 1곳 수정 승인', true]]); assert.deepEqual(await lowContrast(), []); clean();
  });
  test('자료 제외는 이번 대상으로만 선택하고 W01에 다시 보낸다 (S56 runtime)', async () => {
    await open(2, { lessons: [lesson(2, { latest: FULL, materials: [{ url: materialAt(901), targets: ['/latest/lesson'] }] })] }); await prepare('탈잉'); await main(/자료 제외/); assert.equal(await count('.consent'), 0); assert.doesNotMatch(await text('.app-main'), /직접 등록용 작성안 열기/);
    await page.run(() => [...document.querySelectorAll('input[aria-label]')].find((x) => x.getAttribute('aria-label').includes('이번 등록에서만 자료 제외')).click()); await press('보완하고 다시 준비 검사', '.app-foot'); await until('second W01 review', async () => called('W01') === 2 && (await text('.app-foot')).includes('등록 승인')); await heading(/(?:등록 내용|수정 내용|삭제할 등록물) 확인/); assert.deepEqual(sent('W01')[1].targets, [{ lesson_id: uuid(2), platform_id: 2, omit_materials: true }]); assert.doesNotMatch(await text('.app-main'), /자료 1개를 보내지 않습니다/); assert.deepEqual(await primary(), [['탈잉 1곳에 등록 승인', true]]); clean();
  });
  test('자료 지원 플랫폼에는 material route를 보이고 비지원 sibling은 승인하지 않는다 (S56 runtime)', async () => {
    await open(2, { lessons: [lesson(2, { latest: FULL, materials: [{ url: materialAt(901), targets: ['/latest/lesson'] }] })] }); works().prep.materialsSupported = { 2: true }; works().prep.files = { 2: '커버 이미지에 사진 1장' }; await prepare('탈잉', '숨고'); await press('반영 내용 보기','.review-card:first-child'); assert.match(await text('.app-main'), /탈잉[\s\S]*등록 미리보기[\s\S]*커버 이미지에 사진 1장/); assert.match(await text('.app-main'), /숨고[\s\S]*자료 제외/); assert.deepEqual(await primary(), [['탈잉 1곳에 등록 승인', true]]); assert.equal(await page.run(()=>[...document.querySelectorAll('.app-foot .ui-btn--tertiary')].some(e=>e.checkVisibility()&&!e.disabled&&e.textContent==='보완하고 다시 준비 검사')),true);
    await approve('탈잉 1곳에 등록 승인'); await heading(/결과 확인/); assert.deepEqual(sent('W03').map((b) => b.targets.map((x) => x.platform_id)), [[2]]); clean();
  });
  test('사진이 연결된 레슨의 수정은 작성안으로 안내한다 (IF-UI-07)', async () => {
    await open(1, { operation:'UPDATE', lessons: [lesson(1, { latest: FULL, applied: [applied(1, short('크몽판'))], materials: [{ url: materialAt(901), targets: ['/latest/lesson'] }] })] }); await pick('크몽'); await press('1곳 준비 검사', '.app-foot'); await heading(/(?:등록 내용|수정 내용|삭제할 등록물) 확인/); await main(/대행 수정 불가[\s\S]*직접 등록용 작성안을 이용해 주세요/); assert.deepEqual(await primary(), [['직접 등록용 작성안 열기', false]]);
    await press('직접 등록용 작성안 열기', '.app-foot'); await shows('dialog', /새로 등록하면 같은 레슨이 두 번 올라갑니다/); clean();
  });
  test('승인이 거절되면 이전 승인을 버리고 다시 준비만 할 수 있다', async () => {
    await open(); await prepare('탈잉'); row(1).latest = short('다른 창에서 바꿈'); await approve('탈잉 1곳에 등록 승인'); await main(/준비 이후 레슨 또는 플랫폼 기준이 변경되었습니다/); assert.deepEqual(await primary(), [['다시 준비', false]]); assert.equal(await page.run(() => [...document.querySelectorAll('.app-main input')].every((x) => x.disabled)), true); page.errors.length = 0;
    await press('다시 준비', '.app-foot'); await until('새 준비', async () => (await primary())[0]?.[0] === '탈잉 1곳에 등록 승인'); await main(/다른 창에서 바꿈/); assert.equal(called('W01'), 2); assert.equal(called('W03'), 1); assert.deepEqual(await primary(), [['탈잉 1곳에 등록 승인', true]]); clean();
  });
  test('승인을 보내지 못한 것이 확인되면 같은 준비로 다시 승인할 수 있다', async () => { await open(); works().hold = 'running'; await prepare('탈잉'); t.server.fail('W03', 'before', 'UNAVAILABLE'); await approve('탈잉 1곳에 등록 승인'); await main(/승인을 보내지 못했습니다/); page.errors.length = 0; await press('탈잉 1곳에 등록 승인', '.app-foot'); await heading(/필요 시 로그인/); assert.equal([...works().rows.values()].filter(w=>w.operation!=='READ').length, 1); clean(); });
  test('승인 응답이 없으면 스스로 다시 보내지 않고, 확인을 누르면 같은 요청으로 업무를 찾는다 (S31)', async () => {
    await open(); works().hold = 'running'; await prepare('탈잉'); t.server.fail('W03', 'after', 'drop'); await approve('탈잉 1곳에 등록 승인'); await shows('dialog', /처리됐는지 확인하지 못했습니다/); assert.equal(called('W03'), 1); page.errors.length = 0; await press('닫기', 'dialog'); await main(/승인이 접수됐는지 확인하지 못했습니다/); assert.deepEqual(await primary(), [['현재 상태 확인', false]]);
    await page.go(`${t.server.origin}/?r#/work`); await main(/승인이 접수됐는지 확인하지 못했습니다/); assert.equal(called('W03'), 1); await press('현재 상태 확인', '.app-foot'); await shows('dialog', /확인하지 못했습니다/); await press('현재 상태 확인', 'dialog'); await heading(/필요 시 로그인/); assert.equal([...works().rows.values()].filter(w=>w.operation!=='READ').length, 1); assert.deepEqual(sent('W03')[0], sent('W03')[1]); assert.ok((await here()).endsWith(`#/works/${[...works().rows].filter(([,w])=>w.operation!=='READ').at(-1)[0]}`)); clean();
  });
  test('접수되지 않은 것이 확인되면 실행됐다고 하지 않고 다시 준비하게 한다', async () => {
    await open(); await prepare('탈잉'); t.server.fail('W03', 'before', 'drop'); await approve('탈잉 1곳에 등록 승인'); await seen('dialog'); row(1).latest = short('바뀜'); page.errors.length = 0; await press('현재 상태 확인', 'dialog'); await main(/접수되지 않은 것을 확인했습니다/); assert.deepEqual(await primary(), [['다시 준비', false]]); page.errors.length = 0; assert.equal([...works().rows.values()].filter(w=>w.operation!=='READ').length, 0); clean();
  });
  test('외부 삭제: 레슨도 사라지면 가장 먼저 알리고, 확인해야 승인된다. 처음 초점은 취소다', async () => {
    for (const p of t.server.state.platforms) p.operations = { ...SUPPORTED }; await start('#/settings', { lessons: workLessons() }); await seen('.switch'); await page.run(() => { sessionStorage.setItem('cju.lookup-auth.1','confirmed'); location.hash='#/platforms/1'; }); await main(/방금 조회한 결과/);await seen('.listing'); await page.run(() => [...document.querySelectorAll('.listing')].at(-1).querySelector('.ui-btn--danger-entry').click()); await heading(/(?:등록 내용|수정 내용|삭제할 등록물) 확인/); assert.equal(await count('.consent'), 0); assert.match(await text('.app-main'), /크몽 등록물을 삭제합니다[\s\S]*이 레슨도 올리오에서 함께 삭제됩니다/); assert.deepEqual(await primary(), [['외부 등록물 삭제', false]]);
    await press('외부 등록물 삭제', '.app-foot'); await seen('dialog'); const body = await text('dialog'); assert.match(body, /크몽 등록물을 삭제할까요\?[\s\S]*이 레슨도 올리오에서 함께 삭제됩니다[\s\S]*보컬 코칭[\s\S]*되돌릴 수 없습니다[\s\S]*중간에 멈출 수 없습니다/); assert.equal(await focused(), '취소'); assert.equal(await page.run(() => document.querySelector('dialog .ui-btn--danger').disabled), true); assert.deepEqual(await lowContrast(), []);
    await tick('삭제할 등록물과 효과를 확인했습니다'); await press('크몽 등록물 삭제 승인', 'dialog'); await heading(/결과 확인/); await main(/삭제했습니다/); assert.equal(row(5), undefined); await press('플랫폼으로 돌아가기'); await until('플랫폼', async () => (await here()).endsWith('#/platforms/1')); clean();
  });
  test('잠긴 단계는 옮기지 않고 이유를 알린다. 준비 화면에서 새로고침하면 다시 준비하게 한다 (S40, S42)', async () => {
    await open(); await step('결과 확인'); await shows('.toasts', /처리가 끝나면 열림/); assert.ok((await here()).endsWith('#/work')); await page.run(() => [...document.querySelectorAll('.mini-step')].find(c=>c.querySelector('.mini-step__name').textContent==='업무 확정 승인').focus()); await page.key('Enter'); await shows('.toasts', /등록물 확인 후 열림/); await prepare('탈잉');
    await page.go(`${t.server.origin}/?r#/work/review`); await heading(/플랫폼 선택|등록할 플랫폼/); await seen('.targets'); await main(/새로고침해서 준비 결과를 다시 볼 수 없습니다/); assert.match(await text('.app-main'), /새로고침/); assert.deepEqual(await primary(), [['1곳 준비 검사', false]]); assert.doesNotMatch(await stored(), /힙합|당일 취소/); await press('1곳 준비 검사', '.app-foot'); await heading(/(?:등록 내용|수정 내용|삭제할 등록물) 확인/); clean();
  });
  test('준비 검사가 실패하면 고른 곳을 그대로 두고 플랫폼에 보낸 것이 없다고 알린다', async () => { await open(); await pick('탈잉'); t.server.fail('W01', 'after', 'drop'); await press('1곳 준비 검사', '.app-foot'); await main(/준비 결과를 받지 못했습니다[\s\S]*아무것도 보내지 않았습니다/); assert.deepEqual(await primary(), [['1곳 준비 검사', false]]); page.errors.length = 0; await press('1곳 준비 검사', '.app-foot'); await heading(/(?:등록 내용|수정 내용|삭제할 등록물) 확인/); clean(); });
  test('레슨이나 플랫폼을 읽지 못하면 고를 곳이 없다고 하지 않는다', async () => { await open(); for (const id of ['P01', 'L03', 'L02']) { await go('#/settings'); await seen('.switch'); t.server.fail(id, 'before', 'UNAVAILABLE'); await go('#/work'); await main(/불러오지 못했습니다/); page.errors.length = 0; await press('다시 조회'); await seen('.targets'); } clean(); });
  test('서버가 준 글자는 글자로만 보인다', async () => { await open(); works().prep.values = () => [{ field_id: 'x', label: '<b>이름</b>', value: '<img src=x onerror=alert(1)>' }]; await prepare('탈잉'); await press('반영 내용 보기','.review-card'); await main(/<img src=x onerror=alert\(1\)>/); assert.equal(await count('.app-main img'), 0); clean(); });
});
