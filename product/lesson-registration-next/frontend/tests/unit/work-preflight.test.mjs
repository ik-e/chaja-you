import assert from 'node:assert/strict';
import test from 'node:test';
import {checkExternalTarget,readTargetFor} from '../../src/core/work-preflight.js';
import {lesson,short,applied,uuid,urlAt,observed} from '../support/sample-lessons.mjs';
const linked=lesson(1,{latest:short('시험 레슨'),applied:[applied(1,short('이전 레슨'))]});
const bare=lesson(1,{latest:short('시험 레슨')});
const pick={platform_id:1,lesson_id:uuid(1)};
const item={url:urlAt(1,1),lesson_id:uuid(1),title:'이전 레슨',observation:observed()};
const confirmed={platform_id:1,lesson_id:uuid(1),read_status:'confirmed',items:[item]};
test('수정 대상은 정확한 기존 URL·계정 연결 확인으로만 확정한다',()=>{
 assert.deepEqual(readTargetFor(pick,linked),{platform_id:1,lesson_id:uuid(1)});
 assert.equal(checkExternalTarget(pick,linked,[confirmed]).ok,true);
 for(const r of [{...confirmed,read_status:'partial'},{...confirmed,items:[]},{...confirmed,items:[{...item,url:urlAt(1,2)}]},{...confirmed,items:[{...item,lesson_id:null}]}]){
  const result=checkExternalTarget(pick,linked,[r]);assert.equal(result.ok,false);assert.equal(result.operation,'UPDATE');
 }
});
test('등록 대상은 확인된 전체 목록이 필요하고 동일 제목 미연결이나 미확인 항목은 차단한다',()=>{
 assert.deepEqual(readTargetFor(pick,bare),{platform_id:1});
 const list={platform_id:1,read_status:'confirmed',items:[]};
 assert.equal(checkExternalTarget(pick,bare,[list]).ok,true);
 for(const r of [{...list,read_status:'auth_required'},{...list,read_status:'partial'},{...list,items:[{...item,lesson_id:null,title:'시험 레슨'}]},{...list,items:[{...item,lesson_id:undefined}]}])assert.equal(checkExternalTarget(pick,bare,[r]).ok,false);
 assert.equal(checkExternalTarget(pick,bare,[{...list,items:[{...item,lesson_id:null,title:'다른 항목'}]}]).ok,true);
});
