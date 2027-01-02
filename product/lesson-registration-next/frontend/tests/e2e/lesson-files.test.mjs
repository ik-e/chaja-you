import { COMMON_IMAGE } from '../support/common-image.mjs';
import assert from 'node:assert/strict';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test, { after, before } from 'node:test';
import { appSuite, continuePlatformPrecheck } from '../support/gallery-suite.mjs';
import { FULL, lesson, sampleLessons, uuid } from '../support/sample-lessons.mjs';

const PNG = COMMON_IMAGE;
appSuite('I2 레슨: 사진과 자료', (t, { page, count, lowContrast, text, until, seen, start, called, type }) => {
  let dir; const file = (name) => join(dir, name);
  before(async () => { dir = await mkdtemp(join(tmpdir(), 'cju-files-')); await writeFile(file('사진.png'), PNG); await writeFile(file('영상.mp4'), Buffer.from('00000018667479706d703432000000006d70343269736f6d', 'hex')); await writeFile(file('메모.txt'), '글'); await writeFile(file('작은.png'), Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGNIaFgAAALEAYFIUgTEAAAAAElFTkSuQmCC', 'base64')); await writeFile(file('큰.png'), Buffer.alloc(5 * 1024 * 1024 + 1)); await writeFile(file('기존형식.gif'), Buffer.from('R0lGODlhAQABAAAAACw=', 'base64')); });
  after(() => rm(dir, { recursive: true, force: true }));
  const press = async (label, inside = '#root') => {await page.run((l, s) => { const e = [...document.querySelectorAll(`${s} button, ${s} a`)].find((x) => x.checkVisibility() && (x.textContent.trim() === l || x.getAttribute('aria-label') === l)); if (!e) throw new Error(`버튼 없음: ${l}`); e.focus(); e.click(); }, label, inside);if(label==="플랫폼 선택")await continuePlatformPrecheck(page);};
  const panel = (target = '/lesson', purpose = target === '/lesson' ? 'cover_image' : 'curriculum_image') => `[data-material-target="${target}"][data-material-purpose="${purpose}"]`;
  const openPanel = (target = '/lesson', purpose) => page.run((sel) => { const box = document.querySelector(sel); for(let n = box; n; n=n.parentElement) if(n.tagName === 'DETAILS') n.open = true; if (box.querySelector('details')) box.querySelector('details').open = true; }, panel(target,purpose));
  const chooseFor = async (target, purpose, ...names) => { await openPanel(target, purpose); const { root } = await page.send('DOM.getDocument'); const { nodeId } = await page.send('DOM.querySelector', { nodeId: root.nodeId, selector: `${panel(target,purpose)} input[type=file]` }); await page.send('DOM.setFileInputFiles', { nodeId, files: names.map(file) }); };
  const chooseAt = (target,...names) => chooseFor(target,target === '/lesson' ? 'cover_image' : 'curriculum_image',...names);
  const choose = (...names) => chooseAt('/lesson', ...names);
  const chooseVideo = (...names) => chooseFor('/lesson','intro_video',...names);
  const blankCurriculum = async (n=0) => { await page.run((n)=>{const field=document.querySelector('[data-field="packages.'+n+'.rounds"]');for(let e=field;e;e=e.parentElement)if(e.tagName==='DETAILS')e.open=true;field.querySelector('button').click();},n); };
  const addCurriculum = async (n=0) => { if(!await count('[data-field="packages.'+n+'.rounds.0.stages.0.title"]'))await blankCurriculum(n); await type('[data-field="packages.'+n+'.rounds.0.stages.0.title"] input','커리큘럼 항목'); };
  const open = async (more) => { await start(`#/lessons/${uuid(2)}`, { lessons: sampleLessons(), ...more }); await seen('.ed-section'); await openPanel(); };
  const blocked = () => page.run(() => {
    // External/internal deletion and other footer actions are not saves.
    // Bind to the three controls sharing the editor's save-block reason;
    // a positional slice also included the new hidden external-delete action.
    const saves = [...document.querySelectorAll('.app-foot button[aria-describedby="save-why"]')];
    if (saves.length !== 3) throw new Error('Expected draft, save and platform-selection controls');
    const disabled = saves.map((b) => b.disabled);
    if (disabled.some(Boolean) !== disabled.every(Boolean)) throw new Error('Save controls disagree about blocking');
    return disabled.every(Boolean);
  }); const row = () => t.server.state.lessons.find((l) => l.lesson_id === uuid(2)); const done = () => until('업로드 완료', async () => /업로드 완료/.test(await text('.file-list')));

  const clean = () => assert.deepEqual(t.server.contractErrors, []);

  test('올리는 동안 저장을 막고, 끝나면 연결해서 저장한다', async () => {
    await open(); t.server.state.storage = 'hold'; await blankCurriculum(); await chooseAt('/lesson/packages/0/curriculum/classes/0/stages/0', '사진.png'); await until('막힘', blocked); assert.match(await text('#save-why'), /업로드가 끝나야/); await until('전송', async () => Boolean(t.server.state.release)); t.server.state.release(); await done(); assert.equal(await blocked(), false); assert.equal(called('L05'), 0, '올리기만으로 저장하지 않는다');
    await type('[data-field="packages.0.title"] input', '기초반'); await addCurriculum(); await press('저장'); await until('저장', async () => row().materials.length === 1); assert.deepEqual(row().materials[0].targets, ['/latest/lesson/packages/0/curriculum/classes/0/stages/0']); assert.equal(row().materials[0].purpose,'curriculum_image');
    await until('저장됨', async () => /저장됨/.test(await text('.file-list'))); assert.deepEqual(page.errors, []); clean();
  });
  test('빈 상품에 붙인 자료는 다른 항목으로 자동 이동하지 않는다', async () => {
    await open(); await blankCurriculum(); await chooseAt('/lesson/packages/0/curriculum/classes/0/stages/0', '사진.png'); await done(); await press('저장'); await until('저장 차단', async () => /고칠 칸/.test(await text('.ui-alert--error'))); assert.equal(called('L05'), 0); assert.equal(row().materials.length, 0);
    await type('[data-field="packages.0.title"] input', '상품 이름'); await addCurriculum(); await press('저장'); await until('저장', async () => row().materials.length === 1); assert.deepEqual(row().materials[0].targets, ['/latest/lesson/packages/0/curriculum/classes/0/stages/0']); assert.equal(row().materials[0].purpose,'curriculum_image'); clean();
  });
  test('실패한 파일은 다시 시도하거나 지워야 저장할 수 있다', async () => {
    await open(); t.server.state.storage = 'fail'; await choose('사진.png'); await until('실패', async () => /올리지 못함/.test(await text('.file-list'))); assert.equal(await blocked(), true); assert.match(await text('#save-why'), /삭제하고 다시 추가/); t.server.state.storage = 'ok'; await press('사진.png 삭제'); await choose('사진.png'); await done(); assert.equal(await blocked(), false);
    for (const [code, op] of [['UPLOAD_QUOTA_EXCEEDED', 'F01'], ['UNAVAILABLE', 'F01']]) { t.server.fail(op, 'before', code); await choose('사진.png'); await until(code, async () => /올리지 못함/.test(await text('.file-list'))); await press('사진.png 삭제','.file-row:has(.ui-field__error)'); assert.equal(await blocked(), false); } clean();
  });
  test('형식과 크기가 맞지 않으면 보내지 않는다', async () => {
    await open(); await choose('메모.txt', '큰.png'); await until('거부', async () => (await count('.file-row .ui-field__error')) === 2); assert.equal(called('F01'), 0); assert.equal(await count('.file-row .ui-btn--tertiary'), 0, '다시 해도 같은 파일에는 다시 시도를 보이지 않는다'); await press('메모.txt 삭제'); await press('큰.png 삭제'); assert.equal(await blocked(), false);
  });
  test('올리오 이미지 크기 및 항목당 개수 제한은 업로드 전에 적용한다',async()=>{
    await open();await choose('작은.png');await until('이미지 크기 오류',async()=>/652~2,000px/.test(await text('.file-row .ui-field__error')));assert.equal(called('F01'),0);await press('작은.png 삭제');
    await blankCurriculum();await chooseAt('/lesson/packages/0/curriculum/classes/0/stages/0','사진.png');await done();
    await chooseAt('/lesson/packages/0/curriculum/classes/0/stages/0','사진.png');await until('개수 제한',async()=>/최대 1장/.test(await text('.file-row .ui-field__error')));assert.equal(called('F01'),1);
  });
  test('새 이미지 선택은 공통 PNG/JPEG만 받아 GIF는 업로드 전에 안내한다',async()=>{
    await open();await choose('기존형식.gif');await until('공통 형식 안내',async()=>/PNG 또는 JPEG/.test(await text('.file-row .ui-field__error')));assert.equal(called('F01'),0);
    await press('기존형식.gif 삭제');assert.equal(await blocked(),false);clean();
  });
  test('올리는 중에 취소하면 연결하지 않는다', async () => {
    await open(); t.server.state.release = null; t.server.state.storage = 'hold'; await choose('사진.png'); await until('전송', async () => Boolean(t.server.state.release)); await press('사진.png 삭제'); t.server.state.release(); assert.equal(await count('.file-row'), 0); assert.equal(await blocked(), false);
  });
  test('자료 입력란 안에서 사진을 확인하고 삭제한다', async () => {
    for (const size of [[1440,900],[360,740]]) { await open({size}); await choose('사진.png'); await done();
      await until('그림',()=>page.run(()=>document.querySelector('.file-row__thumb img')?.naturalWidth===652));
      assert.equal(await count('.file-row button'),1);assert.match(await text('.file-row'),/삭제/);await press('사진.png 삭제');await until('빠짐',async()=>await count('.file-row')===0);
    }
    assert.deepEqual(page.errors,[]);
  });
  test('저장된 자료는 차자유 주소로 보이고, 바깥 주소는 스스로 불러오지 않는다', async () => {
    await open(); await choose('사진.png'); await done(); await press('저장'); await until('저장', async () => row().materials.length === 1); const [saved] = row().materials; await page.go(`${t.server.origin}/?r#/lessons/${uuid(2)}`); await seen('.ed-section'); await openPanel(); await until('그림', () => page.run(() => document.querySelector('.file-row__thumb img')?.naturalWidth === 652)); assert.ok(called('F02') > 0);
    await start(`#/lessons/${uuid(9)}`, { lessons: [lesson(9, { latest: { lesson: { title: '바깥 자료' } }, materials: [{ url: 'https://outside.mock.example/a.png', targets: ['/latest/lesson'] }] })] }); await seen('.ed-section'); await openPanel(); assert.equal(await count('.file-row img'), 0); assert.equal(await count('.ed-material-legacy .file-row button'),1); assert.ok(saved.url); clean();
  });
  test('상품 삭제는 해당 연결만 해제하고 남은 인덱스를 이동한다', async () => {
    await start(`#/lessons/${uuid(9)}`, { lessons: [lesson(9, { latest: { lesson: { title: '두 상품', packages: [{ title: 'A' }, { title: 'B' }] } }, materials: [{ url: 'https://outside.mock.example/a.png', targets: ['/latest/lesson/packages/0'] }, { url: 'https://outside.mock.example/b.png', targets: ['/latest/lesson/packages/1'] }] })] }); await seen('.ed-section'); await page.run(()=>document.querySelectorAll('.ed-section')[1].open=true);
    await press('상품 1 삭제'); await press('상품 삭제', 'dialog'); await until('알림', async () => /자료 연결.*해제했습니다/.test(await text('.toast'))); await press('저장'); await until('저장', async () => t.server.state.lessons[0].latest.lesson.packages.length === 1); assert.deepEqual(t.server.state.lessons[0].materials.map((m) => m.targets), [[], ['/latest/lesson/packages/0']]); clean();
  });
  test('파일을 올리는 중에 나가면 임시저장을 권하지 않고 묻는다', async () => {
    await open(); t.server.state.storage = 'hold'; await choose('사진.png'); await until('막힘', blocked); await press('플랫폼', '.app-bar'); await seen('dialog'); assert.doesNotMatch(await text('dialog'), /임시저장하고/); await press('버리고 나가기', 'dialog'); await until('이동', async () => /아직 이 플랫폼을 조회하지|저장된 정보|직접 고치거나|조회를 지원하는지 확인 전/.test(await text('.app-main'))); await until('전송', async () => Boolean(t.server.state.release)); t.server.state.release(); await type('body', '').catch(() => {}); assert.deepEqual(page.errors.filter((e) => !/Failed to load/.test(e)), []);
  });
  const intro = () => panel('/lesson','intro_video'); const video = async (value) => { await openPanel('/lesson','intro_video'); return type(`${intro()} input[type=url]`, value); }; const names = () => page.run(() => [...document.querySelectorAll('.file-row strong')].filter((e) => e.checkVisibility()).map((e) => e.textContent));
  test('유튜브 주소는 바깥 자료로 저장하고, 플랫폼별 등록 가능 여부는 준비 검사에서 확인한다', async () => {
    await open(); await openPanel('/lesson','intro_video'); await page.click(`${intro()} input[type=url]`); await seen(`${intro()} .ui-field .lesson-field-help`); assert.equal(await text(`${intro()} label[for^="video-url-"]`), '영상 주소'); assert.equal(await page.run(()=>document.querySelector('[data-material-purpose="intro_video"] input[type=url]').placeholder),'영상 주소를 입력하세요'); assert.match(await text(`${intro()} .ui-field .lesson-field-help`), /형식:[\s\S]*올리오: 공개 HTTPS 영상 주소/); await video('https://youtu.be/abcdefghijk?si=x'); assert.equal(await blocked(), true); assert.match(await text('#save-why'), /영상 주소를 추가하거나 지우면/);
    await press('영상 추가'); assert.equal(await blocked(), false); assert.deepEqual(await names(), ['유튜브 영상 abcdefghijk']); assert.match(await text('.file-row'), /저장 전/); assert.doesNotMatch(await text('.file-row'), /업로드/); assert.equal(await count('.file-row'),1); assert.equal(await page.run(() => document.activeElement.matches('[data-material-purpose="intro_video"] input[type=url]')), true);
    await press('저장'); await until('저장', async () => row().materials.length === 1); assert.deepEqual(row().materials, [{ url: 'https://www.youtube.com/watch?v=abcdefghijk', targets: ['/latest/lesson'], purpose:'intro_video' }]); await until('저장됨', async () => /저장됨/.test(await text('.file-row'))); assert.equal(called('F01'), 0);
    await page.go(`${t.server.origin}/?r#/lessons/${uuid(2)}`); await seen('.ed-section'); await openPanel(); assert.deepEqual(await names(), ['유튜브 영상 abcdefghijk']); assert.equal(await count('.file-row img'), 0);
    await press('유튜브 영상 abcdefghijk 삭제'); await press('저장'); await until('해제', async () => row().materials.every((m) => m.targets.length === 0)); assert.deepEqual(page.errors, []); clean();
  });
  test('영상 주소를 추가하기 전 안내 및 입력 중 형식 오류를 확인한다',async()=>{
    await open();await openPanel('/lesson','intro_video');const selector=`${intro()} input[type=url]`;
    assert.equal(await count(`${intro()} .format-hint`),0);
    await page.click(selector);await seen(`${intro()} .lesson-field-help`);assert.match(await text(`${intro()} .field-format`),/공개 HTTPS 영상 주소/);assert.doesNotMatch(await text(`${intro()} .lesson-field-help`),/로그인·인증 정보 없는|준비 검사/);await page.send('Input.insertText',{text:'https://example.com/video?token=secret'});
    await until('영상 추가 전에 오류',()=>page.run(s=>document.activeElement===document.querySelector(s)&&document.activeElement.getAttribute('aria-invalid')==='true',selector));
    assert.match(await text(`${intro()} [id$="-error"]`),/공개 HTTPS 영상 주소를/);
    await page.run(s=>{const n=document.querySelector(s);n.value='https://youtu.be/abcdefghijk';n.dispatchEvent(new Event('input',{bubbles:true}));},selector);
    await until('영상 오류 해제',()=>page.run(s=>!document.querySelector(s).hasAttribute('aria-invalid'),selector));
    assert.equal(await count(`${intro()} .file-row`),0);assert.equal(called('L05'),0);clean();
  });
  test('공개 영상 주소는 제공자와 무관하게 공통 레슨에 저장하고 외부 포맷은 검사에서 확인한다',async()=>{
    await open();await openPanel('/lesson','intro_video');await video('https://video.example.com/watch/abc');await press('영상 추가');
    assert.equal(await blocked(),false);await video('https://vimeo.com/123456');await press('영상 추가');assert.equal(await blocked(),false);
    await press('저장');await until('주소 저장',async()=>row().materials.length===2);
    assert.deepEqual(row().materials.map(m=>m.url),['https://video.example.com/watch/abc','https://player.vimeo.com/video/123456']);assert.equal(called('F01'),0);assert.equal(called('W03'),0);clean();
  });
  test('안전하지 않거나 이미 넣은 주소는 이유를 알리고, 지우면 다시 저장할 수 있다', async () => {
    await open({ size: [360, 740] }); for (const bad of ['https://example.com/x?token=secret', 'javascript:alert(1)']) { await video(bad); await press('영상 추가'); assert.match(await text(`${intro()} [id$="-error"]`), /공개 HTTPS 영상 주소를/); assert.equal(await page.run(() => document.activeElement.matches('[data-material-purpose="intro_video"] input[type=url]')), true); }
    await video('youtube.com/shorts/abcdefghijk'); assert.equal(await text(`${intro()} [id$="-error"]`), ''); await press('영상 추가'); await video('https://youtu.be/abcdefghijk'); await press('영상 추가'); assert.match(await text(`${intro()} [id$="-error"]`), /이미 추가한/); assert.equal((await names()).length, 1); await video(''); assert.equal(await blocked(), false);
    assert.equal(await page.run(() => document.documentElement.scrollWidth <= innerWidth), true); assert.equal(called('L05'), 0); clean();
  });
  test('MP4로 F01 업로드 후 신규 L01, L04 임시 저장, L05 수정 및 저장 후 플랫폼 이동', async () => {
    await start('#/lessons/new', { lessons: 1 }); await seen('.ed-section'); await openPanel('/lesson'); await type('[data-field="lesson.title"] input', '영상 레슨'); await chooseVideo('영상.mp4'); await done(); await press('저장'); await until('L01', async () => called('L01') === 1 && t.server.state.lessons.length === 2);
    const created = t.server.state.lessons.at(-1); assert.deepEqual(created.materials[0].targets, ['/latest/lesson']); assert.equal(created.materials[0].purpose,'intro_video'); const url = created.materials[0].url;
    await type('[data-field="lesson.title"] input', '수정 레슨'); await press('임시저장'); await until('L04', async () => called('L04') === 1 && Boolean(created.draft)); assert.deepEqual(created.materials[0].targets.sort(), ['/draft/lesson', '/latest/lesson']);
    await press('플랫폼 선택'); await until('이동', () => page.run(() => location.hash === '#/work')); assert.equal(created.latest.lesson.title, '수정 레슨'); assert.equal(created.materials[0].url, url); assert.equal(called('L05'), 1); clean();
  });
  test('기존 복수 target과 다른 snapshot을 보존하면서 특정 target만 해제한다', async () => {
    const url = 'https://outside.mock.example/a.png'; const content = { lesson: { title: '기존', packages: [{ title: '첫 상품' }, { title: '둘째 상품' }] }, profile: { headline: '강사' } };
    await start(`#/lessons/${uuid(9)}`, { lessons: [lesson(9, { latest: content, draft: content, materials: [{ url, targets: ['/latest/lesson/packages/0', '/latest/profile', '/draft/lesson'] }] })] }); await seen('.ed-section'); await page.run(()=>{document.querySelectorAll('.ed-section,.ed-more,.ed-subsection').forEach(d=>d.open=true);document.querySelector('[data-legacy-target="/lesson/packages/0"] button').click()}); await press('저장'); await until('저장', async () => called('L05') === 1); assert.deepEqual(t.server.state.lessons[0].materials[0].targets.sort(), ['/draft/lesson', '/latest/profile']); clean();
  });
  test('복수 장소 입력은 유지하고 장소에는 첨부 없이 상품 이미지 위치를 저장한다', async () => {
    await open(); await type('[data-field="packages.0.title"] input', '장소 두 곳'); await page.click('[data-field="packages.0.places.0.mode"] .ui-choice:nth-child(2)'); await type('[data-field="packages.0.places.0.online"] input','Zoom'); await press('＋ 장소 추가'); await page.click('[data-field="packages.0.places.2.mode"] .ui-choice:nth-child(2)'); await type('[data-field="packages.0.places.2.online"] input','Meet'); assert.equal(await page.run(() => Boolean(document.querySelector('[data-material-target*="/schedule/"]'))), false); await addCurriculum(); await chooseAt('/lesson/packages/0/curriculum/classes/0/stages/0','사진.png'); await done(); await press('저장'); await until('저장',async()=>row().materials.length===1); assert.equal(row().latest.lesson.packages[0].schedule.length,2); assert.deepEqual(row().materials[0].targets,['/latest/lesson/packages/0/curriculum/classes/0/stages/0']); assert.equal(row().materials[0].purpose,'curriculum_image'); clean();
  });
  test('업로드 도중 앞 상품을 삭제하면 남은 상품 포인터를 유지한다', async () => {
    await start(`#/lessons/${uuid(9)}`, { lessons: [lesson(9, { latest: { lesson: { title: '두 상품', packages: [{ title: 'A' }, { title: 'B', curriculum:{items:[{title:'B 내용'}]} }] } } })] }); await seen('.ed-section'); t.server.state.storage = 'hold'; t.server.state.release = null; await chooseAt('/lesson/packages/1/curriculum/items/0', '사진.png'); await until('전송', async () => Boolean(t.server.state.release)); await press('상품 1 삭제'); await press('상품 삭제','dialog');
    // Product removal runs from the dialog close event, not the confirm click.
    // Keep the transfer held until that event has actually rebased the DOM.
    await until('deleted product and rebased curriculum panel', () => page.run((next, previous) =>
      !document.querySelector('dialog') && document.querySelectorAll('[data-package-index]').length === 1 &&
      Boolean(document.querySelector(next)) && !document.querySelector(previous),
      panel('/lesson/packages/0/curriculum/items/0'), panel('/lesson/packages/1/curriculum/items/0')));
    t.server.state.release(); await openPanel('/lesson/packages/0/curriculum/items/0'); await done(); await press('저장'); await until('저장', async () => t.server.state.lessons[0].materials.length === 1); assert.equal(t.server.state.lessons[0].latest.lesson.packages[0].title, 'B'); assert.deepEqual(t.server.state.lessons[0].materials[0].targets,['/latest/lesson/packages/0/curriculum/items/0']); assert.equal(t.server.state.lessons[0].materials[0].purpose,'curriculum_image'); clean();
  });
  test('대표·상세·소개 동영상·커리큘럼 역할을 각각 저장하며 강사 신규 입력은 없다', async () => {
    const content=structuredClone(FULL); content.lesson.packages[1].curriculum={items:[{title:'온라인 항목'}]};
    await start('#/lessons/'+uuid(9), { lessons: [lesson(9, { latest: content })] }); await seen('.ed-section');
    const expected=[['cover_image','/lesson'],['detail_image','/lesson'],['intro_video','/lesson'],...Array.from({length:3},(_,i)=>['curriculum_image','/lesson/packages/0/curriculum/items/'+i]),['curriculum_image','/lesson/packages/1/curriculum/items/0']];
    const actual=await page.run(()=>[...document.querySelectorAll('[data-material-purpose]')].map(e=>[e.dataset.materialPurpose,e.dataset.materialTarget])); assert.deepEqual(actual,expected);
    const controls=await page.run(()=>[...document.querySelectorAll('[data-material-purpose]')].map(e=>({purpose:e.dataset.materialPurpose,accept:e.querySelector('input[type=file]').accept,url:Boolean(e.querySelector('input[type=url]'))})));
    for(const c of controls){assert.equal(c.accept.includes('video/mp4'),c.purpose==='intro_video');assert.equal(c.url,c.purpose==='intro_video');}
    assert.equal(await count('[aria-label*="사용처 고르기"]'),0);
    for(const [role,target] of expected){await chooseFor(target,role,role==='intro_video'?'영상.mp4':'사진.png');await until('각 위치 업로드 완료',async()=>!await blocked() && /업로드 완료/.test(await text(panel(target,role)+' .file-list')));}
    await press('저장'); await until('저장', async()=>t.server.state.lessons[0].materials.length===expected.length);
    assert.deepEqual(t.server.state.lessons[0].materials.map(m=>[m.purpose,m.targets]),expected.map(([role,target])=>[role,['/latest'+target]])); clean();
  });
  test('이미지 입력에 MP4 전송 금지, 소개 영상 URL 중복 차단', async () => {
    await start('#/lessons/'+uuid(9), { lessons: [lesson(9, { latest: FULL })] }); await seen('.ed-section');
    for(const [role,target] of [['cover_image','/lesson'],['detail_image','/lesson'],['curriculum_image','/lesson/packages/0/curriculum/items/0']]){
      await chooseFor(target,role,'영상.mp4'); await until('파일 형식 오류',async()=>/이미지 파일만 첨부/.test(await text(panel(target,role)+' .file-list'))); await press('영상.mp4 삭제',panel(target,role));
    }
    assert.equal(called('F01'),0); await openPanel('/lesson','intro_video'); await video('https://youtu.be/abcdefghijk'); await press('영상 추가',intro()); await video('https://www.youtube.com/watch?v=abcdefghijk'); await press('영상 추가',intro()); assert.match(await text(intro()+' [id$="-error"]'), /이미 추가한 영상/); await video(''); await press('저장');await until('저장',async()=>t.server.state.lessons[0].materials.length===1);assert.equal(t.server.state.lessons[0].materials[0].purpose,'intro_video');assert.deepEqual(t.server.state.lessons[0].materials[0].targets,['/latest/lesson']);clean();
  });
  test('이전 가격/시간 등의 자료는 신규 입력 없이 정확한 기존 pointer로 표시·보존하며 선택 해제만 가능', async () => {
    const url = 'https://outside.mock.example/legacy.png'; const targets = ['/latest/lesson/packages/0/pricing','/latest/lesson/packages/0/schedule/0/location','/latest/profile','/draft/lesson'];
    await start(`#/lessons/${uuid(9)}`, { lessons: [lesson(9,{latest:FULL,draft:FULL,materials:[{url,targets}]})] }); await seen('.ed-section'); const summary = '.ed-material-legacy'; await page.run(()=>document.querySelectorAll('.ed-section,.ed-more,.ed-subsection').forEach(d=>d.open=true)); assert.equal(await count(summary+' .file-row'),3);
    assert.equal(await count(summary+' input'),0);
    await type('[data-field="lesson.title"] input','기존 자료 유지'); await press('저장'); await until('저장',async()=>called('L05')===1); assert.deepEqual(t.server.state.lessons[0].materials[0].targets.slice().sort(),targets.slice().sort());
    await page.run(()=>document.querySelector('[data-legacy-target="/lesson/packages/0/pricing"] button').click()); await press('저장'); await until('해제 저장',async()=>called('L05')===2); assert.deepEqual(t.server.state.lessons[0].materials[0].targets.slice().sort(),targets.filter(t=>!t.endsWith('/pricing')).sort()); clean();
  });
});
