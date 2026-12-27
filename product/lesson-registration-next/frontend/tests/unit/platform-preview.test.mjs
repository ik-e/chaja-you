import assert from 'node:assert/strict';
import test from 'node:test';
import { previewLayout } from '../../src/ui/work/preview.js';
const field = (field_id, label, value) => ({ field_id, label, value });
test('게시글 미리보기는 W01 본문 원문과 순서를 바꾸지 않는다', () => {
  const html = '<p>소개</p><p>상품<br>커리큘럼</p><p>요금</p><p>FAQ</p>';
  const layout = previewLayout({ inputs: [field('HIPHOPPLAYA-P05-F03','본문',html),field('HIPHOPPLAYA-P05-F01','분류','홍보'),field('HIPHOPPLAYA-P05-F02','제목','레슨')], omitted_materials: [{url:'omitted'}] });
  assert.equal(layout.board.body.value, html);
  assert.equal(layout.board.html, true); assert.equal(layout.board.title.value,'레슨'); assert.equal(layout.fields.length,0);
});
test('실제 전송 값 0/false는 유지하고 빈 선택값과 제외 자료는 표시하지 않는다', () => {
  const layout = previewLayout({ inputs: [field('a','횟수',0),field('b','공개',false),field('c','빈 값',''),field('d','사진',['file'])],
    material_routes: [{field_id:'d',label:'대표 사진',urls:['file']}], omitted_materials: [{url:'not sent'}] });
  assert.deepEqual(layout.fields.map(i=>i.value),[0,false]);
  assert.equal(layout.routes.length,1);
  assert.equal(layout.routes[0].urls[0],'file');
});
test('힙합LE는 평문 본문, 실제 첨부·가격을 별도 표시한다',()=>{
  const layout=previewLayout({inputs:[field('HIPHOPLE-P05-F01','제목','레슨'),field('HIPHOPLE-P05-F02','본문','A\nB'),field('HIPHOPLE-P05.2-F02','가격','30000')]});
  assert.equal(layout.board.html,false);assert.equal(layout.board.body.value,'A\nB');assert.equal(layout.fields[0].value,'30000');
});
test('크몽의 실제 화면 대분류 순서와 이미지 위치를 유지한다',async()=>{
  const {orderedFormGroups}=await import('../../src/ui/work/preview.js');
  const result=orderedFormGroups({inputs:[
    field('KMONG-P08.5-F05','요일',['월']),field('KMONG-P08.4-F01','키워드',['랩']),
    field('KMONG-P07-F01','제목','레슨'),field('KMONG-EDIT-TITLE','편집 제목','레슨'),
    field('KMONG-P08.3.1-F04','가격',[1000]),field('KMONG-P08.2-F01','서비스 설명','설명'),
    field('KMONG-P08.2-F03','대표 이미지',['file']),field('KMONG-P08.5-F04','커리큘럼',['첫째','둘째'])],
    material_routes:[{field_id:'KMONG-P08.2-F03',label:'메인 이미지',urls:['file']}]});
  assert.deepEqual(result.map(g=>g.name),['제목 및 카테고리','상세 정보','가격 정보','판매 핵심 정보','추가 정보']);
  assert.equal(result[0].cards.length,1);assert.deepEqual(result[1].cards.map(c=>c.type),['field','media']);
  assert.equal(result[4].cards[0].data.field_id,'KMONG-P08.5-F04');
});
test('프람피 실제 입력 화면에서 가격은 레슨 설명보다 앞이다',async()=>{
  const {orderedFormGroups}=await import('../../src/ui/work/preview.js');
  const result=orderedFormGroups({inputs:[field('PROMPIE-P18-F10','설명','text'),field('PROMPIE-P18-F08','비용','30000'),field('PROMPIE-P18-F01','제목','a'),field('PROMPIE-P18-F06','모집','private'),field('PROMPIE-P18-F07','시간','60분')]});
  assert.deepEqual(result.map(g=>g.name),['제목','기본 정보','레슨 비용','레슨 설명']);
  assert.deepEqual(result[2].cards.map(c=>c.data.field_id),['PROMPIE-P18-F07','PROMPIE-P18-F08']);
});
