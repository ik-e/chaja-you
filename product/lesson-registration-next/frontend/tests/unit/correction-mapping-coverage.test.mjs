import test from 'node:test';
import assert from 'node:assert/strict';
import { readPrepared } from '../../src/core/preparation.js';
import { referenceInputFields } from '../../src/core/lesson-requirements.js';
import { toForm } from '../../src/core/lesson-schema.js';
import { lessonPlatformPrecheck } from '../../src/core/lesson-platform-precheck.js';
import { correctionRows, resolveCorrectionOptions, relevantCorrectionWarnings } from '../../src/ui/work/corrections.js';

import { kmongErrors, kmongMissing } from '../support/w01-3696-shape.mjs';
const names=['','크몽','숨고','프람피'];
const platforms=names.slice(1).map((name,i)=>({name,platform_id:i+1,operations:{CREATE:'supported',UPDATE:'supported',READ:'supported'}}));
const lesson={lesson_id:'synthetic',latest:{lesson:{title:'짧음',description:'수업 안내'}},applied:[],materials:[]};
const asError=([field_id,code,lesson_path])=>({field_id,code,...(lesson_path?{lesson_path}:{}),message:'조건 확인'});
const asMissing=([field_id,label,lesson_path])=>({field_id,label,...(lesson_path?{lesson_path}:{}),required:true});
const targets=[
 {platform_id:1,missing:kmongMissing.map(asMissing),errors:kmongErrors.map(asError)},
 {platform_id:2,missing:[asMissing(['SOOMGO-QUOTE-AMOUNT','견적 금액','/latest/lesson/packages'])],errors:[]},
 {platform_id:3,missing:[],errors:[{code:'PROMPIE_SERVICE_MAPPING_REQUIRED',lesson_path:'/latest/lesson/subject',message:'서비스 주제 선택'}]},
].map(t=>readPrepared({...t,lesson_id:lesson.lesson_id,executable:false,inputs:[],changes:[],effects:[]},'CREATE',lesson.latest));
const local=lessonPlatformPrecheck(toForm(lesson.latest),[],platforms,lesson);
const options={nameOf:id=>names[id],lessonTitle:()=>'',optionsFor:(t,p)=>resolveCorrectionOptions(lesson,p,names[t.platform_id],local)};
test('all 31 actual W01 issue shapes route to a known correction field without authorizing anything',()=>{
 assert.equal(targets.reduce((n,t)=>n+t.problems.length,0),31);
 for(const t of targets)for(const problem of t.problems){
  const rows=correctionRows([{...t,problems:[problem]}],options);
  assert.ok(rows.length&&rows.every(r=>r.field),`${t.platform_id} ${problem.fieldId??problem.code} ${problem.path}`);
 }
 const rows=correctionRows(targets,options),fields=rows.map(r=>r.field);
 for(const f of ['lesson.title','lesson.subject','lesson.keywords','lesson.description','material:cover_image','packages','packages.0.amount','packages.0.unit','packages.0.tax','packages.0.workDays','packages.0.revisionCount','packages.0.minutes','packages.0.count','packages.0.classroomIncluded','packages.0.min','packages.0.audience','packages.0.rounds','packages.0.places.0.mode','packages.0.title','packages.0.description'])assert.ok(fields.includes(f),f);
 assert.ok(targets.every(t=>t.state!=='ready'));
 // When a provider's missing location mode becomes IN_PERSON, its same
 // reference IDs activate the conditional location inputs, not another row.
 const f=toForm(lesson.latest);
 f.packages[0].places[0].mode='IN_PERSON';
 f.packages[0].places[0].showLocation=true;
 const warnings=lessonPlatformPrecheck(f,[],platforms,lesson);
 const relevant=relevantCorrectionWarnings(rows,warnings);
 assert.ok(relevant.some(x=>x.field==='packages.0.places.0.negotiable'));
 assert.ok(relevant.some(x=>x.field==='packages.0.places.0.region'));
});

// Additional actionable field groups observed in retained W01 history.
// Other groups are external-state / unsupported or no-change outcomes.
test('14 additional historical actionable field groups resolve without inventing an external write',()=>{
 const more=[
  [1,'KMONG-P08.2.1-ONLINE-PLACE','MAPPING_UNCONFIRMED','/latest/lesson/packages[]/schedule[]/location'],
  [1,'KMONG-P08.5-F03','LENGTH_EXCEEDED','/latest/lesson/packages[]/preparations'],
  [2,'SOOMGO-QUOTE-DESCRIPTION','MISSING','/latest/lesson/description'],
  [2,'SOOMGO-QUOTE-UNIT','MAPPING_UNCONFIRMED','/latest/lesson/packages/0/pricing/price_time_unit'],
  ...['02','03','04','05','06','07','08','10','11','12'].map(s=>[3,'PROMPIE-P18-F'+s,'MAPPING_UNCONFIRMED',null]),
 ];
 assert.equal(more.length,14);
 for(const [platform_id,field_id,code,lesson_path] of more){
  const missing=code==='MISSING'?[{field_id,label:'입력',required:true,lesson_path}]:[];
  const errors=code==='MISSING'?[]:[{field_id,code,lesson_path,message:'조건 확인'}];
  const t=readPrepared({lesson_id:lesson.lesson_id,platform_id,missing,errors,executable:false,inputs:[],changes:[],effects:[]},'CREATE',lesson.latest);
  const rows=correctionRows([t],options);
  assert.ok(rows.length&&rows.every(r=>r.field),`${platform_id} ${field_id}`);
 }
});
test('external state, unverified write and no-change failures do not invent input mappings',()=>{
 for(const [field_id,code] of [['KMONG-P08.2-F03','CURRENT_VALUE_UNKNOWN'],['KMONG-P08.2.1-F05','CONSTRAINT_UNKNOWN'],['UNMAPPED_INPUT:9bf1bd6da497','CURRICULUM_IMAGE_WRITE_UNVERIFIED'],['SOOMGO_QUOTE_NO_CHANGES','HOLD_RULE'],['PROMPIE_NO_CHANGES','HOLD_RULE'],[null,'WRITE_PLAN_UNAVAILABLE'],[null,'EXTERNAL_SCOPE_UNRESOLVED']]){
  const t=readPrepared({lesson_id:lesson.lesson_id,platform_id:1,missing:[],errors:[{field_id,code,lesson_path:'/latest/lesson',message:'외부 확인'}],executable:false,inputs:[],changes:[],effects:[]},'CREATE',lesson.latest);
  assert.equal(t.state,'blocked');assert.equal(correctionRows([t],options).length,0);
 }
});

test('ranged reference ids and concrete indices keep their exact identity',()=>{assert.ok(referenceInputFields('SOOMGO-QNA-5').includes('faq.*.answer'));assert.deepEqual(referenceInputFields('SOOMGO-QNA-6'),[]);const t=readPrepared({lesson_id:'x',platform_id:1,missing:[],errors:[{field_id:'KMONG-P08.3.1-F05',code:'MAPPING_UNCONFIRMED',lesson_path:'/latest/lesson/packages/1/platform_options/kmong/work_days',message:'missing'}],inputs:[],changes:[],effects:[],executable:false},'CREATE',{lesson:{packages:[{},{}]}});assert.equal(t.problems[0].path,'/latest/lesson/packages/1/platform_options/kmong/work_days');});
