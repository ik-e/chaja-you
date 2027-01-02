import assert from 'node:assert/strict';
import test from 'node:test';
import {fieldHelp,helpDescriptions,requirementsFor,platformFormatWarnings,inputFormatWarnings} from '../../src/core/lesson-requirements.js';
test('all help fields have explicit mapped or storage-only usage, never empty classification',()=>{
 for(const key of Object.keys(helpDescriptions)){const h=fieldHelp(key);assert.ok(requirementsFor(key).length,key);assert.doesNotMatch(h.requirement,/필수·조건부 없음|사용처 미확인/);}
});
test('indirect body and conditional curriculum mapping is explicit instead of hiding behind empty labels',()=>{
 assert.match(fieldHelp('packages.0.classes.0.title').requirement,/크몽.*프람피/);
 assert.match(fieldHelp('packages.0.items.0.title').requirement,/힙합플레이야\(본문\)/);
 assert.match(fieldHelp('packages.0.tax').requirement,/프람피\(커리큘럼 설명\)/);
 assert.match(fieldHelp('credentials.0.type').requirement,/올리오\(외부 등록 미지원\)/);
 assert.match(fieldHelp('material:video_url').requirement,/외부 등록 미지원/);
});
test('common title and description guidance use intersection, individual platform rules still independent',()=>{
 assert.match(fieldHelp('lesson.title').format,/10~20자/);
 assert.match(fieldHelp('lesson.description').format,/100~1,000자/);
 const long='가'.repeat(25);const warnings=platformFormatWarnings('lesson.title',long);
 assert.ok(warnings.some(x=>x.startsWith('숨고')));assert.ok(!warnings.some(x=>x.startsWith('크몽')));
});

test('all input hints use an explicit format; Prompie composite output is not an input field bound',()=>{
 for(const key of Object.keys(helpDescriptions)){const h=fieldHelp(key);assert.ok(h.format,key);assert.notEqual(h.format,'자유 입력',key);}
 const intro=fieldHelp('lesson.description'),pack=fieldHelp('packages.0.description');
 assert.match(intro.description,/모든 상품에 공통/);assert.match(intro.requirement,/프람피\(서비스 소개\)/);
 assert.match(pack.description,/이 상품에서만/);assert.match(pack.format,/1~60자/);assert.doesNotMatch(pack.format,/10,000/);
 for(const key of ['packages.0.amount','packages.0.audience','packages.0.items.0.title','packages.0.items.0.description','packages.0.stages.0.title','packages.0.classes.0.title','packages.0.places.0.times','packages.0.places.0.region','packages.0.preparations'])assert.match(fieldHelp(key).requirement,/프람피\(커리큘럼 설명\)/,key);
 assert.match(fieldHelp('lesson.platformSource.kmong.service_process').description,/커리큘럼 학습 항목의 제목과 설명/);
});

test('common title advisory is not provider-specific before platform selection',()=>{
 assert.deepEqual(inputFormatWarnings('lesson.title','가'.repeat(9)),['레슨 제목: 10~20자 권장']);
 assert.deepEqual(inputFormatWarnings('lesson.title','가'.repeat(21)),['레슨 제목: 10~20자 권장']);
 assert.deepEqual(inputFormatWarnings('lesson.title','가'.repeat(15)),[]);
 assert.ok(platformFormatWarnings('lesson.title','가'.repeat(31)).some(x=>x.includes('크몽 제목: 10~30자')));
});

test('keyword help displays the prohibited characters directly',()=>{
 assert.ok(fieldHelp('lesson.keywords').format.includes('사용할 수 없는 특수문자: 「<」「'+String.fromCharCode(96)+'」'));
});
