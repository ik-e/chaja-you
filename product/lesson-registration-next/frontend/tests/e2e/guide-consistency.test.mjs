import assert from 'node:assert/strict';
import test from 'node:test';
import { scenes } from '../support/scenes.mjs';
import { workSuite } from '../support/work-suite.mjs';
import { sampleLessons } from '../support/sample-lessons.mjs';

workSuite('화면별 가이드 일관성', (t,k)=>{
  const all=scenes(t,k);
  all['레슨 목록']=async(size)=>{await k.start('#/settings',{lessons:sampleLessons(),size});await k.go('#/lessons');await k.seen('.lesson-list');};
  const cases=[
    ['레슨 목록',['레슨 목록 확인하기','레슨 선택 또는 새 레슨을 작성하기'],/새 레슨:[\s\S]*검색·상태 필터:[\s\S]*마지막으로 조회한 결과/],
    ['레슨 편집',['레슨을 작성하기','대행업무에 사용할 내용 저장하기','[플랫폼 선택] 버튼 누르기'],/임시저장:[\s\S]*저장:[\s\S]*반영본 불러오기:[\s\S]*플랫폼 선택:[\s\S]*내부 레슨 삭제:/],
    ['조회 중',['조회할 플랫폼 선택하기','필요하면 로그인하기','등록물 조회하기'],/로그인 하기:[\s\S]*등록물 조회·다시 조회:[\s\S]*등록물이 없다는 뜻이 아닙니다/],
    ['조회 결과',['조회한 등록물 확인하기','필요한 등록물 선택하기','불러오기·수정·삭제 중 필요한 업무 진행하기'],/불러오기:[\s\S]*레슨으로 이동:[\s\S]*수정:[\s\S]*외부 등록물 삭제:/],
    ['등록할 플랫폼 고르기',['업무 대상 선택하기','필요한 플랫폼 로그인하기','준비 검사 결과 확인하기'],/가능한 곳 모두 선택·모두 해제:[\s\S]*준비 검사:/],
    ['확인하고 승인',['준비된 업무 내용 확인하기','승인할 대상 선택하기','확인 후 업무 승인하기'],/대상 선택:[\s\S]*보완하기:[\s\S]*승인 확인:[\s\S]*등록·수정 승인/],
    ['로그인 대기',['필요한 플랫폼 로그인하기','업무 진행 상태 확인하기','결과 보기'],/다른 화면으로 이동해도 이미 승인한 업무는 계속/],
    ['결과(완료·불명)',['플랫폼별 업무 결과 확인하기','필요한 후속 조치 선택하기'],/다시 준비:[\s\S]*다시 실행하지 말고 플랫폼에서 조회/],
  ];
  const verify=async([scene,now,note],size)=>{
    await all[scene](size);
    const mobile=size[0]<1100;
    if(mobile){await k.page.click('.app-guide');await k.seen('dialog.sheet .guide-box');}
    const host=mobile?'dialog.sheet .panel__body':'.panel--right .panel__body';
    await k.seen(`${host} .guide-box--now`);
    assert.deepEqual(await k.page.run(q=>[...document.querySelectorAll(q+' .guide-box--now li')].map(e=>e.textContent),host),now,scene);
    const read=()=>k.page.run(q=>{const e=document.querySelector(q),a=e.querySelector('.guide-box--now'),b=e.querySelector('details.guide-box');return {widths:[e.clientWidth,a.getBoundingClientRect().width,b.getBoundingClientRect().width],overflow:e.scrollHeight>e.clientHeight};},host);
    const before=await read();await k.page.click(`${host} details.guide-box summary`);
    assert.deepEqual((await read()).widths,before.widths,scene);
    const content=await k.text(host);assert.match(content,note,scene);assert.doesNotMatch(content,/막혔을 때|추천|알아 두세요|올리오는 비밀번호와 인증번호를 저장하지 않습니다|직접 등록용 작성안을 쓰세요/,scene);
    assert.equal(await k.count(`${host} details.guide-box`),1,scene);
    assert.deepEqual(await k.lowContrast(),[],scene);assert.deepEqual(k.page.errors,[],scene);
    if(scene==='레슨 편집'){assert.equal(before.overflow,false);assert.doesNotMatch(content,/대표 이미지|상세 이미지|커리큘럼 이미지|사진 · 자료에|사용처를 고르면/);assert.match(content,/외부 플랫폼 대행업무에 사용되지 않습니다[\s\S]*외부 플랫폼 대행업무에 사용할 레슨 내용/);await k.page.click(`${host} details.guide-box summary`);assert.deepEqual(await read(),before,scene);}
    if(mobile)await k.page.key('Escape');
  };
  test('실제 데스크톱 8개 화면은 순서와 기능 효과를 표시한다',async()=>{for(const c of cases)await verify(c,c[0]==='레슨 편집'?[1440,600]:[1440,900]);k.clean();});
  test('계정은 데스크톱·모바일 모두 가이드와 여백이 없다',async()=>{for(const size of [[1440,900],[360,740]]){await all['계정'](size);assert.equal(await k.count('.panel--right,.app-guide,.guide-box'),0);assert.match(await k.text('#keep-note'),/꺼도 대행업무를 이용할 수 있으며 필요하면 다시 로그인/);assert.match(await k.text('.app-main .account-caution--danger'),/되돌릴 수 없습니다/);assert.deepEqual(k.page.errors,[]);}});
  test('모바일 플랫폼 선택·승인·결과 가이드도 같은 구성과 고정 폭이다',async()=>{for(const c of [cases[1],...cases.slice(4,8)])await verify(c,[360,740]);k.clean();});
});
