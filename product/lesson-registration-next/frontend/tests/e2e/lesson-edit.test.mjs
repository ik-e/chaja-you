import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite, continuePlatformPrecheck } from '../support/gallery-suite.mjs';
import { FULL, lesson, sampleLessons, uuid } from '../support/sample-lessons.mjs';

const field = (path) => `[data-field="${path}"] input, [data-field="${path}"] textarea`;
appSuite('I2 레슨: 목록과 편집', (t, { page, count, focused, lowContrast, text, until, seen, at, start, called, type }) => {
  const press = async (label, inside = '#root') => {await page.run((l, s) => { const e = [...document.querySelectorAll(`${s} button, ${s} a`)].find((x) => x.checkVisibility() && (x.textContent.trim() === l || x.getAttribute('aria-label') === l)); if (!e) throw new Error(`버튼 없음: ${l}`); e.focus(); e.click(); }, label, inside);if(label==="플랫폼 선택")await continuePlatformPrecheck(page);};
  const edit = async (n = 1, more = {}) => { await start(`#/lessons/${uuid(n)}`, { lessons: sampleLessons(), ...more }); await seen('.page-head'); };
  const clean = () => { assert.deepEqual(page.errors, []); assert.deepEqual(t.server.contractErrors, []); };

  test('빈 상태: 주 버튼은 새 레슨 하나이고 가져오기는 보조 버튼이다', async () => {
    await start('#/lessons'); await seen('.empty'); assert.match(await text('.empty'), /아직 레슨이 없습니다/); assert.equal(await text('.ui-btn--primary'), '＋ 새 레슨 작성'); assert.equal(await text('.ui-btn--secondary'), '플랫폼에서 가져오기');
    await press('＋ 새 레슨 작성'); await seen('.ed-section'); assert.match(await at(), /#\/lessons\/new$/); clean();
  });
  test('목록: 거르기·검색·초기화, 다른 레슨에 다녀와도 필터가 남는다', async () => {
    await start('#/lessons', { lessons: sampleLessons() }); await seen('.lesson-list'); assert.equal(await count('.list-item'), 5); assert.match(await text('.lesson-list'), /크몽 심사중 · 탈잉 요청 2건[\s\S]*숨고 최근 조회 실패/);
    assert.doesNotMatch(await text('[aria-label="레슨 거르기"]'), /확인 필요/); await press('임시저장 3'); assert.equal(await count('.list-item'), 3); await type('[type=search]', '힙합'); assert.equal(await count('.list-item'), 1);
    await page.click('.list-item'); await seen('.ed-section'); assert.equal(await count('.list-item'), 1); assert.equal(await text('.app-main h1'), '힙합 기초 1:1 레슨'); assert.equal(await count('.list-item[aria-current=page]'), 1);
    await type('[type=search]', '없는 제목'); assert.match(await text('.lesson-list'), /조건에 맞는 레슨이 없습니다/); await press('필터 초기화'); assert.equal(await count('.list-item'), 5); clean();
  });
  test('제목 칸 도움말은 입력 내용·플랫폼 조건·형식만 표시하고 화면 낭독기도 읽게 잇는다', async () => {
    await edit(); await page.click(field('lesson.title')); await seen('[data-field="lesson.title"] .lesson-field-help'); assert.match(await text('[data-field="lesson.title"] .lesson-field-help'), /공통 권장: 10~20자/);
    assert.match(await page.run((s) => document.querySelector(s).getAttribute('aria-describedby').split(' ').map((id) => document.getElementById(id).textContent).join(''), field('lesson.title')), /형식: 공통 권장: 10~20자/); assert.doesNotMatch(await text('[data-field="lesson.title"] .lesson-field-help'),/검사합니다|검사에서 확인/); clean();
  });
  test('최신본이 없으면 빈 입력폼과 가능한 불러오기 버튼을 표시한다',async()=>{
    await edit(3);await seen('.ed-section');assert.equal(await page.run(s=>document.querySelector(s).value,field('lesson.title')),'');
    assert.equal(await page.run(()=>document.querySelectorAll('.ed-section')[1].open),false);
    await page.click('.ed-section:nth-of-type(2) > summary');await seen('[data-field="packages.0.amount"] input');
    assert.equal(await page.run(()=>document.querySelectorAll('.ed-section')[1].open),true);
    assert.doesNotMatch(await text('.app-main'),/작성 중인 레슨이 있습니다/);await press('임시저장본 불러오기');
    await until('임시저장본',()=>page.run(s=>document.querySelector(s).value==='랩 메이킹 클래스',field('lesson.title')));
    assert.equal(await page.run(()=>document.querySelectorAll('.ed-section')[1].open),true);assert.equal(called('L04')+called('L05'),0);
    await edit(5);await seen('.ed-section');assert.equal(await page.run(s=>document.querySelector(s).value,field('lesson.title')),'');
    assert.equal(await page.run(()=>[...document.querySelectorAll('button')].some(b=>b.checkVisibility()&&b.textContent==='반영본 불러오기')),true);clean();
  });
  test('임시저장본·반영본 복원, 미저장 내용이 있으면 먼저 묻는다',async()=>{
    await edit();await press('임시저장본 불러오기');await until('임시저장본',()=>page.run(s=>document.querySelector(s).value==='힙합 기초 (고치는 중)',field('lesson.title')));
    await type(field('lesson.title'),'더 고친 제목');await press('반영본 불러오기');assert.equal(await count('dialog .option'),2);await press('이 내용 가져오기','dialog');
    await until('확인 창',async()=>/현재 작성 중인 내용이 사라지고/.test(await text('dialog')));assert.equal(await focused(),'취소');await press('불러오기','dialog');
    await until('반영본',()=>page.run(s=>document.querySelector(s).value==='힙합 기초 크몽판',field('lesson.title')));assert.equal(called('L04')+called('L05'),0);clean();
  });
  test('상품 추가·삭제, 미정, 조건부 입력과 빈 선택항목 저장', async () => {
    await start('#/lessons/new', { lessons: 1 }); await seen('.ed-section');
    assert.match(await text('.write-card'),/입력 형식 오류 없음/); assert.equal(await count('.write-card .progress'),0);
    await page.click('[data-field="packages.0.count"] input[type=checkbox]'); await press('＋ 상품 추가');
    assert.equal(await page.run(() => document.activeElement.closest('[data-field]').dataset.field), 'packages.1.title');
    await type(field('packages.1.title'), '둘째 상품'); await press('상품 2 삭제'); await seen('dialog'); await press('상품 삭제', 'dialog'); await until('삭제', async () => (await count('.ed-pack')) === 1);
    await type(field('lesson.title'), '제목'); await page.click('[data-field="packages.0.places.0.mode"] .ui-choice:nth-child(2)');
    await press('저장'); await until('저장', async () => t.server.state.lessons.length === 2); clean();
  });
  test('레슨 입력 중 형식 오류를 저장 전 표시하고 정상 값으로 수정하면 해제한다',async()=>{
    await start('#/lessons/new',{lessons:1});await seen('.ed-section');const path='packages.0.amount',selector=field(path);
    assert.equal(await count('[data-field="packages.0.amount"] .format-hint'),0);
    await page.click(selector);await seen('[data-field="packages.0.amount"] .lesson-field-help');assert.match(await text('[data-field="packages.0.amount"] .field-format'),/0 이상의 정수/);await page.send('Input.insertText',{text:'많이'});
    await until('아직 초점이 있는 금액 오류',()=>page.run(s=>document.activeElement===document.querySelector(s)&&document.activeElement.getAttribute('aria-invalid')==='true',selector));
    assert.match(await text('[data-field="packages.0.amount"] .ui-field__error'),/숫자만/);
    await page.run(s=>{const n=document.querySelector(s);n.value='50000';n.dispatchEvent(new Event('input',{bubbles:true}));},selector);
    await until('오류 해제',()=>page.run(s=>!document.querySelector(s).hasAttribute('aria-invalid'),selector));assert.equal(called('L01')+called('L04')+called('L05')+called('W01'),0);
    await press('＋ 시간 추가');await type('[aria-label="시작 시간"]','20:00');await page.click('[aria-label="끝나는 시간"]');await page.send('Input.insertText',{text:'19:00'});
    await until('추가 전 시간 오류',async()=>/시작보다 늦어야/.test(await text('[data-schedule-entry="pending"] .ui-field__error')));assert.equal(await count('.ui-chip'),0);clean();
  });
  test('플랫폼별 기준 초과는 입력 중 경고하고 레슨 저장과 플랫폼 선택을 막지 않는다',async()=>{
    for(const p of t.server.state.platforms)if(['크몽','숨고'].includes(p.name))p.operations={...p.operations,CREATE:'supported',UPDATE:'supported',READ:'supported'};
    await start('#/lessons/new',{lessons:1});await seen('.ed-section');await type(field('lesson.title'),'짧은 제목');
    assert.match(await text('[data-field="lesson.title"] .format-advisory'),/레슨 제목: 10~20자 권장/);assert.doesNotMatch(await text('[data-field="lesson.title"] .format-advisory'),/크몽|숨고|10~30자/);
    assert.equal(await page.run(s=>document.querySelector(s).hasAttribute('aria-invalid'),field('lesson.title')),false);
    await press('저장');await until('저장 완료',async()=>/저장했습니다/.test(await text('.toast')));assert.equal(called('L01'),1);
    await until('저장 후 활성화',()=>page.run(()=>!document.querySelector('.app-foot .ui-btn--primary').disabled));
    await page.run(()=>document.querySelector('.app-foot .ui-btn--primary').click());
    await seen('dialog.lesson-precheck-dialog');assert.match(await text('dialog.lesson-precheck-dialog'),/크몽[\s\S]*보완 필요/);
    assert.doesNotMatch(await text('dialog.lesson-precheck-dialog'),/레슨 주제 또는 키워드|수업 준비 안내/);assert.equal(await count('dialog.lesson-precheck-dialog'),1);
    assert.equal(await text('dialog.lesson-precheck-dialog .modal__head h2'),'플랫폼별 등록 형식');
    assert.deepEqual(await page.run(()=>[...document.querySelectorAll('dialog.lesson-precheck-dialog .modal__foot button')].map(b=>b.textContent)),['돌아가기','플랫폼 선택하기']);
    await press('돌아가기','dialog');await until('팝업 닫기',async()=>await count('dialog.lesson-precheck-dialog')===0);
    assert.equal(await page.run(()=>document.querySelector('[data-field="lesson.title"]').classList.contains('precheck-mark')),true);assert.match(await text('[data-field="lesson.keywords"] .precheck-note'),/크몽.*레슨 주제 또는 키워드/);assert.match(await text('[data-field="lesson.title"] .precheck-note'),/크몽.*10~30자/);
    await type(field('lesson.title'),'열정적인 실용 음악 기초 레슨');await until('제목 주의 해제',()=>page.run(()=>!document.querySelector('[data-field="lesson.title"]').classList.contains('precheck-mark')));
    await type(field('lesson.title'),'짧음');await until('제목 주의 재표시',()=>page.run(()=>document.querySelector('[data-field="lesson.title"]').classList.contains('precheck-mark')));
    await type(field('lesson.title'),'열정적인 실용 음악 기초 레슨');await until('제목 주의 재해제',()=>page.run(()=>!document.querySelector('[data-field="lesson.title"]').classList.contains('precheck-mark')));

    await page.run(()=>{for(const [path,value] of [['lesson.description','수업 내용에 대한 안내'],['packages.0.amount','10000']]){const n=document.querySelector('[data-field="'+path+'"] :is(input,textarea)');n.value=value;n.dispatchEvent(new Event('input',{bubbles:true}));}const b=[...document.querySelectorAll('[data-field="packages.0.unit"] button')].find(x=>x.textContent==='전체');b.click();});
    await press('저장');await until('최신본 저장',async()=>called('L05')===1&&!await page.run(()=>document.querySelector('.app-foot .ui-btn--primary').disabled));
    await page.run(()=>document.querySelector('.app-foot .ui-btn--primary').click());await seen('dialog.lesson-precheck-dialog');
    assert.deepEqual(await page.run(()=>[...document.querySelectorAll('.lesson-precheck-dialog .precheck-platform-row')].map(r=>[r.querySelector('strong').textContent,r.querySelector('.ui-badge').textContent])),[['크몽','보완 필요'],['숨고','형식 충족']]);
    await press('플랫폼 선택하기','dialog');
    await until('플랫폼 선택',()=>page.run(()=>location.hash==='#/work'));assert.equal(called('L05'),1);
    assert.equal(called('W01'),0);assert.equal(called('W03'),0);clean();
  });
  test('지원 플랫폼 입력 형식이 모두 충족되어도 플랫폼별 상태와 두 선택 버튼을 표시한다',async()=>{
    const original=t.server.state.platforms.map(p=>p.operations);
    try {
      for(const p of t.server.state.platforms)p.operations={...p.operations,CREATE:p.name==='숨고'?'supported':'unsupported',UPDATE:p.name==='숨고'?'supported':'unsupported',READ:p.name==='숨고'?'supported':'unsupported'};
      await start('#/lessons/'+uuid(1),{lessons:[lesson(1,{latest:{lesson:{title:'실용 음악 기초 레슨',description:'수업 안내입니다.',packages:[{title:'기초반',pricing:{amount:10000,price_time_unit:'TOTAL'}}]}}})]});await seen('.ed-section');
      await page.run(()=>document.querySelector('.app-foot .ui-btn--primary').click());await seen('dialog.lesson-precheck-dialog');
      assert.deepEqual(await page.run(()=>[...document.querySelectorAll('.lesson-precheck-dialog .precheck-platform-row')].map(r=>[r.querySelector('strong').textContent,r.querySelector('.ui-badge').textContent])),[['숨고','형식 충족']]);
      assert.deepEqual(await page.run(()=>[...document.querySelectorAll('dialog.lesson-precheck-dialog .modal__foot button')].map(b=>b.textContent)),['돌아가기','플랫폼 선택하기']);
      await press('플랫폼 선택하기','dialog');await until('플랫폼 선택',()=>page.run(()=>location.hash==='#/work'));assert.equal(called('W01')+called('W03'),0);clean();
    } finally {t.server.state.platforms.forEach((p,i)=>p.operations=original[i]);}
  });
  test('숨고 프로필과 견적, 프람피 서비스와 커리큘럼의 보완을 각각 입력칸에 표시한다',async()=>{
    const original=t.server.state.platforms.map(p=>p.operations),originalLength=t.server.state.platforms.length;
    try{
      if(!t.server.state.platforms.some(p=>p.name==='프람피'))t.server.state.platforms.push({platform_id:99,name:'프람피',operations:{CREATE:'supported',UPDATE:'supported',READ:'supported',DELETE:'unsupported',IMPORT:'unverified'}});
      for(const p of t.server.state.platforms){const op=['숨고','프람피'].includes(p.name)?'supported':'unsupported';p.operations={...p.operations,CREATE:op,UPDATE:op,READ:op};}
      const content={lesson:{title:'실용 음악 기초 레슨',subject:'보컬',description:'수업 안내',packages:[{title:'기초반',pricing:{amount:10000,price_time_unit:'TOTAL',class_count:2,minutes_per_class:60},participants:{min:1,max:1,purposes:['취미'],levels:['초급']},schedule:[{location:{mode:'ONLINE',online_meeting_place:'Zoom'}}],curriculum:{items:[{title:'기초',description:'발성 연습'}]}}]}};
      await start('#/lessons/'+uuid(1),{lessons:[lesson(1,{latest:content})]});await seen('.ed-section');
      await page.run(()=>document.querySelectorAll('.ed-section')[2].open=true);
      await type(field('profile.summary'),'가'.repeat(81));await type(field('profile.description'),'가'.repeat(29));await type(field('lesson.title'),'가'.repeat(21));await type(field('packages.0.amount'),'10001');
      await page.run(()=>{const n=document.querySelector('[data-field="lesson.subject"] select');n.value='음향';n.dispatchEvent(new Event('change',{bubbles:true}));});
      await page.run(()=>document.querySelector('.app-foot .ui-btn--primary').click());await seen('dialog.lesson-precheck-dialog');
      assert.deepEqual(await page.run(()=>[...document.querySelectorAll('.lesson-precheck-dialog .precheck-platform-row')].map(r=>[r.querySelector('strong').textContent,r.querySelector('.ui-badge').textContent])),[['숨고','보완 필요'],['프람피','보완 필요']]);
      await press('돌아가기','dialog');await until('팝업 닫기',async()=>await count('dialog.lesson-precheck-dialog')===0);
      for(const [path,pattern] of [['profile.summary',/숨고\(프로필 수정\).*1~80자/],['profile.description',/숨고\(프로필 수정\).*30자 이상/],['lesson.title',/숨고\(견적\).*20자/],['lesson.subject',/프람피\(서비스\).*지원되는 음악/],['packages.0.amount',/프람피\(커리큘럼\).*회당 정수/]])assert.match(await text('[data-field="'+path+'"] .precheck-note'),pattern);
      await type(field('profile.summary'),'정상 소개');await type(field('profile.description'),'가'.repeat(30));await type(field('lesson.title'),'실용 음악 기초 레슨');await type(field('packages.0.amount'),'10000');
      await page.run(()=>{const n=document.querySelector('[data-field="lesson.subject"] select');n.value='보컬';n.dispatchEvent(new Event('change',{bubbles:true}));});
      await page.run(()=>document.querySelector('.app-foot .ui-btn--primary').click());await seen('dialog.lesson-precheck-dialog');assert.deepEqual(await page.run(()=>[...document.querySelectorAll('.lesson-precheck-dialog .ui-badge')].map(r=>r.textContent)),['형식 충족','형식 충족']);
      assert.equal(called('W01')+called('W03'),0);clean();
    }finally{t.server.state.platforms.splice(originalLength);t.server.state.platforms.forEach((p,i)=>p.operations=original[i]);}
  });
  test('입력 다듬기와 오류: 칸을 벗어나야 알리고, 저장하면 첫 오류 칸을 펴서 옮긴다', async () => {
    await start('#/lessons/new', { lessons: 1 }); await seen('.ed-section'); await type(field('packages.0.amount'), '50000'); assert.equal(await page.run((s) => document.querySelector(s).value, field('packages.0.amount')), '50,000');
    await type(field('packages.0.amount'), '많이'); assert.notEqual(await text('[data-field="packages.0.amount"] .ui-field__error'), ''); assert.equal(await page.run((s) => document.querySelector(s).getAttribute('aria-invalid'), field('packages.0.amount')), 'true');
    await type(field('packages.0.amount'), ''); await page.run(() => { document.querySelectorAll('.ed-section')[2].open = true; }); await type(field('credentials.0.start'), '2020년 3월'); assert.equal(await page.run((s) => document.querySelector(s).value, field('credentials.0.start')), '2020-03');
    await type(field('credentials.0.start'), '언젠가'); await page.run(() => { document.querySelectorAll('.ed-section')[2].open = false; }); await press('저장'); await until('오류 칸', async () => (await page.run(() => document.activeElement.closest('[data-field]')?.dataset.field ?? '')).startsWith('credentials.0')); assert.equal(called('L01'), 0); assert.match(await text('.ui-alert--error'), /고칠 칸이 \d개/); clean();
  });
  test('상품이 여럿이면 첫 상품만 펴고, 접힌 상품의 고칠 칸은 펴서 옮긴다', async () => {
    await edit(1); assert.equal(await page.run(()=>document.querySelectorAll('.ed-section')[1].open), false); await page.run(()=>document.querySelectorAll('.ed-section')[1].open=true); await seen('.ed-pack'); const folds = () => page.run(() => [...document.querySelectorAll('.ed-pack > details:first-of-type')].map((d) => d.open)); assert.deepEqual(await folds(), [true, false]); assert.match(await text('.ed-pack:nth-of-type(2) > details > summary'), /상품 2 입력 내용\s+온라인반/); assert.equal(await count('[data-field="packages.0.places.0.mode"] .ui-choice'), 2);
    await page.run(() => { document.querySelectorAll('.ed-pack > details:first-of-type')[1].open = true; }); await type(field('packages.1.amount'), '많이'); await page.run(() => { document.querySelectorAll('.ed-pack > details:first-of-type')[1].open = false; }); await press('저장'); await until('고칠 칸', () => page.run(() => document.activeElement.closest('[data-field]')?.dataset.field === 'packages.1.amount' && document.activeElement.checkVisibility())); assert.equal((await folds())[1], true); assert.equal(called('L05'), 0); clean();
  });
  test('검색 키워드 선택 및 독립 일정 중복 검사', async () => {
    await start('#/lessons/new', { lessons: 1 }); await seen('.ed-section');
    await press('랩','[data-field="lesson.keywords"]'); await press('보컬','[data-field="lesson.keywords"]'); await press('기타','[data-field="lesson.keywords"]'); assert.equal(await count('[data-field="lesson.keywords"] [aria-pressed=true]'),3);
    await press('랩','[data-field="lesson.keywords"]'); assert.equal(await count('[data-field="lesson.keywords"] [aria-pressed=true]'),2);
    await press('＋ 시간 추가'); await type('[aria-label="시작 시간"]', '18'); await type('[aria-label="끝나는 시간"]', '2100'); await press('추가', '.ed-time'); assert.match(await text('.ui-chip'), /월 18:00~21:00/);
    await press('＋ 시간 추가'); await type('[aria-label="시작 시간"]', '20:00'); await type('[aria-label="끝나는 시간"]', '22:00'); await press('추가', '.ed-time'); assert.equal(await count('.ui-chip'), 1); assert.notEqual(await text('[data-schedule-entry="pending"] .ui-field__error'), ''); clean();
  });
  test('기존 자료와 일정 연결을 보존하며 장소/일정을 독립 추가·삭제한다', async () => {
    const slot={day:'MON',start:'10:00',end:'11:00'};
    const content={lesson:{title:'테스트',keywords:['옛 자유 태그','랩'],packages:[{title:'상품',pricing:{note:'작업 기간 30일 · 수정 0회'},schedule:[{location:{mode:'IN_PERSON',venue_type:'OTHER_SITE',region:'서울'},available_times:[slot]},{location:{mode:'IN_PERSON',region:'부산'}}]}]},profile:{summary:'요약',headline:'별도 소개',contacts:[{type:'FAX',value:'000',public:false},{type:'PHONE',value:'111',public:false}]}};
    const materials=[{url:'https://outside.mock.example/a.jpg',targets:['/latest/lesson/packages/0/schedule/0/location','/latest/lesson/packages/0/schedule/0/available_times/0','/draft/lesson']}];
    await start('#/lessons/'+uuid(9),{lessons:[lesson(9,{latest:content,draft:content,materials})]});await seen('.ed-section');
    assert.match(await text('[data-field="packages.0.note"]'),/금액에 포함된 서비스 및 조건/);
    assert.equal(await count('[data-field="packages.0.places.0.venue"]'),0);assert.match(await text('[data-schedule-row="0"]'),/기존 장소 유형/);
    await page.run(()=>document.querySelectorAll('.ed-section')[2].open=true);
    assert.equal(await count('[data-field="profile.headline"]'),0);assert.equal(await count('[data-field="profile.summary"]'),1);
    assert.equal(await count('[data-field^="contacts."][data-field$=".type"]'),0); assert.match(await page.run(()=>document.querySelectorAll('.ed-section')[2].textContent),/기존 팩스/);
    await press('옛 자유 태그 삭제');
    // Hover/focus may scroll the viewport back to the previous control.
    // Re-measure after moving the pointer and verify the hit before typing.
    const profileField=field('profile.summary');
    await until('소개 입력 위치 안정',async()=>{const b=await page.box(profileField);await page.move(b.x+b.w/2,b.y+b.h/2);return page.run((s,x,y)=>document.elementFromPoint(x,y)===document.querySelector(s),profileField,b.x+b.w/2,b.y+b.h/2);});
    await type(profileField,'새 소개');
    await press('장소 1 삭제');await press('＋ 장소 추가');await page.click('[data-field="packages.0.places.2.mode"] .ui-choice:nth-child(2)');await type(field('packages.0.places.2.online'),'Zoom');
    await press('＋ 시간 추가');await type('[aria-label="시작 시간"]','12:00');await type('[aria-label="끝나는 시간"]','13:00');await press('추가','.ed-time');
    await press('저장');await until('저장 완료',async()=>called('L05')===1);
    const saved=t.server.state.lessons[0];assert.deepEqual(saved.latest.lesson.packages[0].schedule,[{available_times:[slot]},{location:{mode:'IN_PERSON',region:'부산'}},{location:{mode:'ONLINE',online_meeting_place:'Zoom'}},{available_times:[{day:'MON',start:'12:00',end:'13:00'}]}]);
    assert.deepEqual(saved.latest.lesson.keywords,['랩']);assert.deepEqual(saved.latest.profile,{...content.profile,summary:'새 소개'});
    assert.deepEqual([...saved.materials[0].targets].sort(),['/draft/lesson','/latest/lesson/packages/0/schedule/0/available_times/0'].sort());clean();
  });
  test('일정 삭제 시 기존 장소와 연결이 남고 신규 연락처는 전화만 등록한다',async()=>{
    const slot={day:'MON',start:'10:00',end:'11:00'};
    const content={lesson:{title:'테스트',packages:[{title:'상품',schedule:[{location:{mode:'IN_PERSON',venue_type:'INSTRUCTOR_SITE',region:'서울'},available_times:[slot]}]}]},profile:{headline:'기존 소개',contacts:[{type:'FAX',value:'000',public:false}]}};
    const materials=[{url:'https://outside.mock.example/a.jpg',targets:['/latest/lesson/packages/0/schedule/0/location','/latest/lesson/packages/0/schedule/0/available_times/0']}];
    await start('#/lessons/'+uuid(9),{lessons:[lesson(9,{latest:content,materials})]});await seen('.ed-section');
    await press('월 10:00~11:00 삭제');
    await page.run(()=>document.querySelectorAll('.ed-section')[2].open=true);
    await press('연락처 1 삭제');await type(field('contacts.0.value'),'010-0000-0000');
    assert.equal(await page.run(()=>document.querySelector('[aria-label="연락처"] input[type=checkbox]').checked),false);
    await page.click('[aria-label="연락처"] input[type=checkbox]');await press('＋ 연락처 추가');
    await type(field('contacts.1.value'),'010-1111-1111');
    await press('저장');await until('저장됨',async()=>called('L05')===1);
    const row=t.server.state.lessons[0];assert.deepEqual(row.latest.lesson.packages[0].schedule,[{location:content.lesson.packages[0].schedule[0].location}]);
    assert.deepEqual(row.materials[0].targets,['/latest/lesson/packages/0/schedule/0/location']);
    assert.deepEqual(row.latest.profile,{headline:'기존 소개',contacts:[{type:'PHONE',value:'010-0000-0000',public:true},{type:'PHONE',value:'010-1111-1111',public:false}]});clean();
  });
  test('전체 항목이 있는 레슨을 열기만 하면 바뀐 것으로 보지 않고 값을 잃지 않는다', async () => {
    await start(`#/lessons/${uuid(1)}`, { lessons: [lesson(1, { latest: FULL })] }); await seen('.ed-section'); assert.equal(await text('.app-foot .ui-btn--primary'), '플랫폼 선택'); await type(field('lesson.summary'), '새 요약'); assert.equal(await text('.app-foot .ui-btn--primary'), '플랫폼 선택');
    await press('저장'); await until('저장', async () => (await count('.toast')) > 0); assert.deepEqual(t.server.state.lessons[0].latest, { ...FULL, lesson: { ...FULL.lesson, summary: '새 요약' } }); clean();
  });
  test('나갈 때: 주소를 되돌리고 묻는다. 계속·버리기·임시저장', async () => {
    const opened = async () => { await edit(2); await seen('.ed-section'); await type(field('lesson.title'), '고친 제목'); await press('플랫폼', '.app-bar'); await seen('dialog'); assert.match(await at(), new RegExp(uuid(2))); assert.equal(await focused(), '계속 편집'); };
    await opened(); await page.key('Enter'); assert.equal(await count('dialog'), 0); assert.equal(await page.run((s) => document.querySelector(s).value, field('lesson.title')), '고친 제목');
    await press('플랫폼', '.app-bar'); await seen('dialog'); await press('버리고 나가기', 'dialog'); await until('이동', async () => (await at()).endsWith('#/platforms')); assert.equal(await page.run(() => sessionStorage.length), 0);
    await opened(); await press('임시저장하고 나가기', 'dialog'); await until('이동', async () => (await at()).endsWith('#/platforms')); assert.equal(t.server.state.lessons[1].draft.lesson.title, '고친 제목'); assert.equal(t.server.state.lessons[1].latest.lesson.title, '재즈 피아노 입문'); clean();
  });
  test('반영본 불러오기는 확인된 플랫폼만 표시한다',async()=>{
    await start('#/settings',{lessons:sampleLessons()});t.server.state.works.hold='running';t.server.state.works.rows.set(5,{operation:'CREATE',targets:[{lesson_id:uuid(1),platform_id:3}]});await page.run(id=>sessionStorage.setItem('cju.works',JSON.stringify([{id:5,operation:'CREATE',targets:[{lesson_id:id,platform_id:3}],from:{lesson_id:id}}])),uuid(1));await page.go(`${t.server.origin}/?r#/lessons/${uuid(1)}`);await seen('.ed-section');await press('반영본 불러오기');
    assert.equal(await count('dialog .option'),2);assert.match(await text('dialog'),/크몽[\s\S]*탈잉/);assert.doesNotMatch(await text('dialog'),/숨고/);clean();
  });
  test('새로고침: 저장하지 않은 입력이 있으면 브라우저가 묻고, 새로 열면 서버의 내용을 보인다', async () => {
    await edit(2); await seen('.ed-section'); const asked = page.asked; await page.go(`${t.server.origin}/?a#/lessons/${uuid(2)}`); await seen('.ed-section'); assert.equal(page.asked, asked, '쓴 것이 없으면 묻지 않는다');
    await type(field('lesson.title'), '쓰던 제목'); await page.go(`${t.server.origin}/?r#/lessons/${uuid(2)}`); await seen('.ed-section'); assert.equal(page.asked, asked + 1); assert.equal(await page.run((s) => document.querySelector(s).value, field('lesson.title')), '재즈 피아노 입문'); assert.equal(await page.run(() => sessionStorage.length), 0); clean();
  });
  test('조회 실패와 없는 레슨', async () => {
    await start('#/settings', { lessons: sampleLessons() }); t.server.fail('L02', 'before', 'UNAVAILABLE'); await page.run(() => { location.hash = '#/lessons'; }); await until('목록 실패', async () => /목록을 불러오지 못했습니다/.test(await text('.app-main'))); assert.equal(await count('.empty'), 0); await press('다시 조회'); await seen('.lesson-list');
    t.server.fail('L03', 'before', 'UNAVAILABLE'); await page.click('.list-item'); await until('내용 실패', async () => /레슨 내용을 불러오지 못했습니다/.test(await text('.app-main'))); await press('다시 조회'); await seen('.ed-section');
    await page.run((id) => { location.hash = `#/lessons/${id}`; }, uuid(77)); await until('없음', async () => /찾을 수 없습니다/.test(await text('.app-main'))); assert.equal(await count('.ed-section'), 0);
  });
  test('폭별: 넘침 0, 대비 4.5:1, 모바일 누르는 곳 44px, 뒤로 가기', async () => {
    for (const w of [1440, 1100, 1099, 860, 859, 360]) {
      await edit(1, { size: [w, 800] }); await seen('.ed-section'); await page.run(() => document.querySelectorAll('.ed-section, .ed-more').forEach((d) => { d.open = true; })); assert.ok(await page.run(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth), `${w}px 넘침`);
      const spill = await page.run(() => [...document.querySelectorAll('.app-main .ed-section *')].filter((e) => e.checkVisibility() && e.getBoundingClientRect().right > e.closest('.ed-section').getBoundingClientRect().right + 1).map((e) => e.className || e.tagName)); assert.deepEqual(spill, [], `${w}px`); assert.deepEqual(await lowContrast(), [], `${w}px 대비`);
    }
    const small = await page.run(() => [...document.querySelectorAll('button, input:not([type=checkbox]):not([hidden]), select, summary, .ui-check, .app-back')].filter((e) => e.checkVisibility()).map((e) => [e.getAttribute('aria-label') ?? e.textContent.slice(0, 20), Math.round(e.getBoundingClientRect().height), Math.round(e.getBoundingClientRect().width)]).filter(([, h, w]) => h < 44 || w < 44)); assert.deepEqual(small, []);
    assert.equal(await count('.panel--left .panel__body'), 0); await page.click('.app-back'); await seen('.lesson-list'); assert.match(await at(), /#\/lessons$/); assert.equal(await count('.app-main h1'), 0); assert.deepEqual(await lowContrast(), []);
    await page.click('.list-item'); await seen('.ed-section'); clean();
  });
  test('S52 레슨 화면에서도 패널을 접고 새로고침해도 접힌 채로 연다', async () => {
    await edit(2); await seen('.ed-section'); await type(field('lesson.title'), '쓰던 제목'); for (const s of ['.app-panel-toggle--left', '.app-panel-toggle--right']) { await page.run((q) => document.querySelector(q).focus(), s); await page.key('Enter'); } assert.equal(await page.run((s) => document.querySelector(s).value, field('lesson.title')), '쓰던 제목');
    await page.go(`${t.server.origin}/?r#/lessons/${uuid(2)}`); await seen('.ed-section'); assert.deepEqual([await count('.panel__body'), await count('.mini-step')], [0, 4]); clean();
  });
  test('버튼 위계: 화면마다 주 버튼은 하나이고 이름 없는 입력칸이 없다', async () => {
    for (const n of [1, 3]) { await edit(n); await seen('.ed-section'); assert.equal(await count('.ui-btn--primary'), 1); }
    await edit(); await seen('.ed-section'); await page.run(() => document.querySelectorAll('details').forEach((d) => { d.open = true; })); assert.deepEqual(await page.run(() => [...document.querySelectorAll('.app-main input, .app-main select, .app-main textarea')].filter((e) => e.checkVisibility() && !e.getAttribute('aria-label') && !e.labels?.length).map((e) => e.outerHTML)), []);
    assert.deepEqual(await page.run(() => { const ids = [...document.querySelectorAll('[id]')].map((e) => e.id); return ids.filter((x, i) => ids.indexOf(x) !== i); }), []);
  });
});
