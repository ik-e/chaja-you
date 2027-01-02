import { fieldForPointer } from '../../core/lesson-schema.js';
import { referenceInputFields, requirementsFor, matchesReferenceId } from '../../core/lesson-requirements.js';
import { button } from '../button.js';
import { el } from '../dom.js';

const GROUPS=['카테고리·키워드','레슨 소개','상품·가격','커리큘럼·수업 준비','수업 방식·장소','사진·자료','강사 소개','공지·FAQ','기타 확인'];
const FIELD_NAMES={subject:'레슨 주제·카테고리',keywords:'키워드',title:'레슨 제목',summary:'한 줄 요약',description:'상세 소개',notice:'공지',amount:'금액',unit:'요금 단위',minutes:'1회 수업 시간',count:'수업 횟수',workDays:'작업 기간',revisionCount:'수정 횟수',items:'커리큘럼',preparations:'수업 준비',min:'모집 인원',max:'모집 인원',audience:'대상자',purposes:'레슨 목적',levels:'수준',mode:'수업 방식',region:'지역',address:'상세주소',negotiable:'주소 협의',online:'온라인 수업 장소',venue:'수업 장소',classroomIncluded:'강의실 제공',service_process:'서비스 제공 절차',common_preparation:'수업 준비',activity_name:'활동명',visibility:'주소 공개 여부',tax:'세금',materialsIncluded:'자료 제공',scope:'금액 적용 범위'};
function groupOf(field){
  if(field?.startsWith('material:'))return GROUPS[5];
  if(/^lesson\.(subject|keywords)$/.test(field??''))return GROUPS[0];
  if(/^lesson\.notice$|^faq\./.test(field??''))return GROUPS[7];
  if(/^(profile|credentials|contacts|publicLinks)(\.|$)/.test(field??''))return GROUPS[6];
  if(/^packages\.\d+\.places\./.test(field??''))return GROUPS[4];
  if(/\.(items|stages|classes|preparations|common_curriculum|common_preparation)(\.|$)/.test(field??''))return GROUPS[3];
  if(field==='packages'||field?.startsWith('packages.'))return GROUPS[2];
  if(field?.startsWith('lesson.'))return GROUPS[1];
  return GROUPS[8];
}
const canonicalName=(field,p,option)=>{
  if(field==='packages')return '상품 구성';
  if(field?.startsWith('material:'))return field==='material:cover_image'?'대표 이미지':field==='material:detail_image'?'상세 이미지':'사진·자료';
  const seg=field?.split('.')??[];const packageIndex=seg[0]==='packages'?Number(seg[1])+1:null;
  const key=seg.at(-1);let name=FIELD_NAMES[key]??p.label??option.label;
  const nestedStage=field?.match(/^packages\.\d+\.rounds\.(\d+)\.stages\.(\d+)\.(title|description)$/);
  const round=field?.match(/^packages\.\d+\.rounds\.(\d+)\.(title|stages)$/);
  const curriculum=field?.match(/^packages\.\d+\.(items|stages|classes)\.(\d+)\.(title|description|items)$/);
  if(nestedStage)name=`${Number(nestedStage[1])+1}회차 단계 ${Number(nestedStage[2])+1} · ${nestedStage[3]==='title'?'이름':'설명'}`;
  else if(round)name=`${Number(round[1])+1}회차 · ${round[2]==='title'?'이름':'단계'}`;
  else if(key==='rounds')name='회차별 커리큘럼';
  else if(curriculum){const kind={items:'항목',stages:'단계',classes:'회차'}[curriculum[1]];name=`커리큘럼 ${kind} ${Number(curriculum[2])+1} · ${curriculum[3]==='title'?'이름':curriculum[3]==='description'?'설명':'구성 항목'}`;}
  else if(packageIndex&&['title','description'].includes(key))name=key==='title'?'상품 이름':'상품 설명';
  if(field?.startsWith('profile.'))name=key==='description'?'강사 설명':key==='summary'?'강사 한 줄 소개':name;
  if(packageIndex)return `상품 ${packageIndex} · ${name}`;
  return name==='보완하기'?(p.label??p.text.split(':')[0]):name;
};
/** Group only the exact same lesson and mapped editor field. Keep every distinct
 * reason and its platforms; ambiguous paths never merge unrelated requirements. */
// The reference's single native VAT-included price derives from several
// canonical inputs. Identify only the prerequisites that actually fail.
const kmongPriceInputs={
  amount:['amount','금액','KMONG_PRICE_AMOUNT',v=>Number.isSafeInteger(v)&&v>=0],
  unit:['price_time_unit','금액 기준','KMONG_PRICE_UNIT',v=>['TOTAL','PER_CLASS','PER_HOUR'].includes(v)],
  tax:['tax_included','세금 포함 선택','KMONG_PRICE_TAX',v=>v===true],
  count:['class_count','수업 횟수','KMONG_PRICE_COUNT',v=>Number.isSafeInteger(v)&&v>=1],
  minutes:['minutes_per_class','회당 시간','KMONG_PRICE_MINUTES',v=>Number.isSafeInteger(v)&&v>=1],
};
export function kmongPriceOptions(lesson,p){
  if(p.fieldId!=='KMONG-P08.3.1-F04')return null;
  const packages=lesson?.latest?.lesson?.packages??[];
  const index=p.path?.match(/\/packages\/(\d+)\//)?.[1];
  const rows=index!==undefined?[[Number(index),packages[Number(index)]]]:packages.length?packages.map((pkg,i)=>[i,pkg]):[[0,{}]];
  const result=[];
  for(const [i,pkg] of rows){
    const price=pkg?.pricing??{};
    const applicable=['amount','unit','tax'];
    if(['PER_CLASS','PER_HOUR'].includes(price.price_time_unit))applicable.push('count');
    if(price.price_time_unit==='PER_HOUR')applicable.push('minutes');
    for(const field of applicable){
      const [key,label,code,valid]=kmongPriceInputs[field];
      if(!valid(price[key]))result.push({label:'보완하기',field:`packages.${i}.${field}`,reason:{path:`/latest/lesson/packages/${i}/pricing/${key}`,kind:'required',label,text:label,code}});
    }
    if(applicable.every(field=>kmongPriceInputs[field][3](price[kmongPriceInputs[field][0]]))){
      let total=BigInt(price.amount);
      if(price.price_time_unit!=='TOTAL')total*=BigInt(price.class_count);
      if(price.price_time_unit==='PER_HOUR'){
        total*=BigInt(price.minutes_per_class);
        total=total%60n===0n?total/60n:null;
      }
      if(total===null||total<5000n||total>99900000n||total%1000n!==0n)result.push({label:'보완하기',field:`packages.${i}.amount`,reason:{path:`/latest/lesson/packages/${i}/pricing/amount`,kind:'condition',label:'금액',text:'세금 포함 전체 금액 5,000~99,900,000원, 1,000원 단위',code:'NUMBER_OUT_OF_RANGE'}});
    }
  }
  return result.length?result:null;
}
// Use the same reference membership used by input help and the current local
// precheck; an array/composite path does not identify one specific editor field.
const sourceIds=p=>p.fieldId?[p.fieldId]:p.code==='PROMPIE_SERVICE_MAPPING_REQUIRED'?['PROMPIE_SERVICE_V4']:[];
const corresponds=(warning,ids,platform)=>warning.platform===platform&&requirementsFor(warning.field).some(r=>r[0].startsWith(platform)&&r.slice(2).some(pattern=>ids.some(id=>matchesReferenceId(pattern,id))));
export function relevantCorrectionWarnings(items,local){
  return local.filter(w=>items.some(row=>row.reasons.some(r=>r.platforms.includes(w.platform)&&(row.field===w.field||corresponds(w,sourceIds(r),w.platform)))));
}
export function referenceCorrectionOptions(lesson,p,platform,local=[]){
  const ids=sourceIds(p);
  if(!ids.length||!ids.some(id=>referenceInputFields(id).length))return null;
  if(p.kind!=='required'&&!['MAPPING_UNCONFIRMED','LENGTH_TOO_SHORT','LENGTH_EXCEEDED','NUMBER_OUT_OF_RANGE','COUNT_EXCEEDED','VALUE_NOT_ALLOWED','CHARACTER_NOT_ALLOWED','FORBIDDEN_TEXT','FORMAT_INVALID','FILE_REQUIRED','FILE_SIZE_EXCEEDED','FILE_DIMENSIONS_INVALID','FILE_FORMAT_INVALID','FILE_FORMAT_NOT_ALLOWED','PROMPIE_SERVICE_MAPPING_REQUIRED'].includes(p.code))return null;
  const original=Object.hasOwn(p,'sourcePath')?p.sourcePath:p.path;
  const exact=original&&!original.includes('[]')&&fieldForPointer(original,lesson?.latest);
  const broad=!original||original.includes('[]')||/^\/latest\/lesson(?:\/packages(?:\/\d+)?)?$/.test(original)||/\/(?:pricing|curriculum|participants|location|schedule)$/.test(original);
  let matched=local.filter(w=>corresponds(w,ids,platform));
  // An explicit package index is authoritative even for a composite field.
  const packageIndex=original?.match(/\/packages\/(\d+)(?:\/|$)/)?.[1];
  if(packageIndex!==undefined)matched=matched.filter(w=>w.field.startsWith(`packages.${packageIndex}.`));
  if(exact&&!broad){matched=matched.filter(w=>w.field===exact);}
  // Alternatives are not cumulative requirements. Where the native procedure
  // can be written directly or derived, show the direct editable procedure.
  if(p.fieldId==='KMONG-P08.2-F06')matched=local.filter(w=>w.platform===platform&&w.field==='lesson.platformSource.kmong.service_process');
  if(p.kind==='required'&&broad)matched=matched.filter(w=>w.kind==='required');
  if(!matched.length&&ids.some(id=>/^KMONG-P08\.2\.1-/.test(id)||id==='PROMPIE-P18-F04')){
    matched=local.filter(w=>w.platform===platform&&/packages\.\d+\.places\.\d+\.mode$/.test(w.field));
  }
  if(!matched.length)return null;
  return [...new Map(matched.map(w=>[w.field,{label:'보완하기',field:w.field,reason:{fieldId:ids[0],kind:w.kind,code:'LOCAL_PRECHECK',text:w.message,label:w.message}}])).values()];
}
export function resolveCorrectionOptions(lesson,p,platform,local=[]){
  const price=kmongPriceOptions(lesson,p);if(price)return price;
  const mapped=referenceCorrectionOptions(lesson,p,platform,local);if(mapped)return mapped;
  // An indexed curriculum field is already precise; do not replace it with the add-item control.
  if(/\/packages\/\d+\/curriculum(?:\/|$)/.test(p.path??'')&&!p.path.includes('[]')){const field=fieldForPointer(p.path,lesson?.latest);if(field)return [{label:'보완하기',field}];}
  if (/커리큘럼/.test(p.text) && /\/packages(?:\[\]|\/|$)/.test(p.path??'')) {
    const packages=lesson?.latest?.lesson?.packages??[], exact=p.path.match(/\/packages\/(\d+)/)?.[1];
    const curriculumField=i=>fieldForPointer(`/latest/lesson/packages/${i}/curriculum`,lesson?.latest??{})??`packages.${i}.rounds`;
    if(exact!==undefined)return [{label:'커리큘럼 보완',field:curriculumField(exact)}];
    if(packages.length<=1)return [{label:'커리큘럼 보완',field:curriculumField(0)}];
    return packages.map((pkg,i)=>({label:`커리큘럼 보완 (${pkg.title??'상품 '+(i+1)})`,field:curriculumField(i)}));
  }
  if(/대표 이미지|썸네일|메인 이미지/.test(p.text)) return [{label:'이미지 추가',field:'material:cover_image'}];
  if(/상세 이미지/.test(p.text)) return [{label:'이미지 추가',field:'material:detail_image'}];
  return [{label:'보완하기'}];
}
export function correctionRows(targets,{nameOf,lessonTitle,optionsFor}){
  const rows=new Map();
  for(const t of targets)for(const original of t.problems.filter(x=>x.path))for(const option of optionsFor(t,original)){
    const p={...original,...option.reason};
    const groupField=!option.field&&p.fieldId==='SOOMGO-QUOTE-AMOUNT'&&p.path==='/latest/lesson/packages'?'packages':null;
    const field=groupField??option.field??fieldForPointer(p.path);const broad=/^\/(?:latest\/)?lesson(?:\/packages(?:\/\d+)?)?$/.test(p.path);const exact=field&&(!broad||option.field||groupField);
    const key=JSON.stringify([t.lesson_id,exact?field:p.path,exact?'':p.label??p.text]);
    let row=rows.get(key);
    if(!row){row={key,lesson_id:t.lesson_id,lessonTitle:lessonTitle(t.lesson_id),path:p.path,field:exact?field:null,group:exact?groupOf(field):p.path.includes('/packages')?GROUPS[2]:GROUPS[8],title:canonicalName(exact?field:null,p,option),label:p.text,action:exact?option.label:'레슨 확인',reasons:[]};rows.set(key,row);}
    const kind=p.kind??'condition';const text=p.text;let reason=row.reasons.find(r=>r.kind===kind&&r.text===text&&(r.code??null)===(p.code??null)&&(r.fieldId??null)===(p.fieldId??null)&&(r.path??null)===(p.path??null));
    if(!reason){reason={kind,text,label:p.label??null,code:p.code??null,fieldId:p.fieldId??null,path:p.path,platforms:[]};row.reasons.push(reason);}
    const name=nameOf(t.platform_id);if(!reason.platforms.includes(name))reason.platforms.push(name);
  }
  return [...rows.values()].sort((a,b)=>GROUPS.indexOf(a.group)-GROUPS.indexOf(b.group));
}
// Keep server reasons in the model. The inline editor already exposes
// field help; only the concise action (or the actual unique condition) is shown.
const shortReasons={
  LENGTH_TOO_SHORT:'최소 길이 미달',LENGTH_EXCEEDED:'최대 길이 초과',
  NUMBER_OUT_OF_RANGE:'허용 범위 확인',COUNT_EXCEEDED:'개수 확인',VALUE_NOT_ALLOWED:'선택값 확인',
  CHARACTER_NOT_ALLOWED:'허용 문자 확인',FORBIDDEN_TEXT:'허용 문구 확인',FORMAT_INVALID:'형식 확인',
  FILE_REQUIRED:'자료 추가 필요',FILE_SIZE_EXCEEDED:'파일 용량 확인',FILE_DIMENSIONS_INVALID:'이미지 크기 확인',
  FILE_FORMAT_INVALID:'파일 형식 확인',FILE_FORMAT_NOT_ALLOWED:'파일 형식 확인',
  EXTERNAL_VIDEO_LINK_NOT_MP4_FILE:'MP4 파일 추가',EXTERNAL_MEDIA_SOURCE_REQUIRED:'원본 파일 추가',
  PROMPIE_SERVICE_MAPPING_REQUIRED:'지원 레슨 주제 선택',
  CURRICULUM_IMAGE_MAPPING_INVALID:'항목당 PNG·JPEG 1장',
  CURRICULUM_IMAGE_WRITE_UNVERIFIED:'커리큘럼 이미지 등록 미검증',
  KMONG_MATERIALS_INCLUDED_WRITE_UNVERIFIED:'준비물 포함 설정 등록 미검증',
};
// Local checks may retire a warning, but they never issue a new W01 approval.
// Unknown provider/runtime conditions stay until the authoritative recheck.
const localCodeMatch={
  LENGTH_TOO_SHORT:/자|길이/,LENGTH_EXCEEDED:/자|길이/,
  NUMBER_OUT_OF_RANGE:/원|분|회|명|단위|범위/,COUNT_EXCEEDED:/개|장|개수/,
  CHARACTER_NOT_ALLOWED:/특수문자|문자/,FORBIDDEN_TEXT:/특수문자|문구|문자/,
  FILE_SIZE_EXCEEDED:/MB|용량/,FILE_DIMENSIONS_INVALID:/px|해상도|가로|세로/,
  FILE_FORMAT_NOT_ALLOWED:/PNG|JPEG|MP4|형식/,MAPPING_UNCONFIRMED:/선택|변환|분류|주제|동일|명확/,
  PROMPIE_SERVICE_MAPPING_REQUIRED:/주제/
};
const matchedLocal=(reason,warning)=>reason.kind==='required'
  ? warning.kind==='required'
  : Boolean(localCodeMatch[reason.code]?.test(warning.message??warning.text));
const canonicalAt=(content,path)=>{
  const parts=path?.replace(/^\/latest(?=\/)/,'').split('/').slice(1)??[];
  if(!parts.length||parts.some(p=>p.includes('[]')))return undefined;
  return parts.reduce((v,p)=>v?.[p.replace(/~1/g,'/').replace(/~0/g,'~')],content);
};
const supplied=v=>typeof v==='string'?Boolean(v.trim()):typeof v==='boolean'||Number.isSafeInteger(v)||
  (Array.isArray(v)&&v.length>0&&v.every(x=>typeof x==='string'&&Boolean(x.trim())));
export function liveCorrectionNotes(row,{before,after,initial=[],current=[],errors=new Map()}={}){
  const currentFor=current.filter(w=>w.field===row.field);
  const initialFor=initial.filter(w=>w.field===row.field);
  const pending=[];
  const localPlatforms=new Set();
  for(const reason of row.reasons)for(const platform of reason.platforms){
    localPlatforms.add(platform);
    const known=initialFor.some(w=>w.platform===platform&&matchedLocal(reason,w));
    const now=canonicalAt(after,reason.path??row.path),prior=canonicalAt(before,reason.path??row.path);
    const invalid=errors.has(row.field)||[...errors.keys()].some(k=>k.startsWith(row.field+'.'));
    // Required exact scalar values can be verified even when no local platform
    // rule exists. An empty or ambiguous composite must not count as fixed.
    const filledMissing=reason.kind==='required'&&fieldForPointer(reason.path??row.path)===row.field&&!supplied(prior)&&supplied(now)&&!invalid;
    const priceRule=Object.values(kmongPriceInputs).find(x=>x[2]===reason.code);
    if(reason.code==='LOCAL_PRECHECK'){if(invalid)pending.push({...reason,platforms:[platform]});continue;}
    if(priceRule?(!priceRule[3](now)||invalid):(!known&&!filledMissing||invalid))pending.push({...reason,platforms:[platform]});
  }
  const notes=conciseCorrectionReasons(pending,currentFor);
  for(const warning of currentFor.filter(w=>localPlatforms.has(w.platform))){
    if(warning.kind==='required'&&pending.some(r=>r.platforms.includes(warning.platform)&&r.code?.startsWith('KMONG_PRICE_')))continue;
    const text=(warning.text??warning.message).replace(/^[^·]+ · (?:필수 · )?/,'');
    const existing=notes.find(n=>n.text===text);
    if(existing){if(!existing.platforms.includes(warning.platform))existing.platforms.push(warning.platform);}
    else notes.push({text,platforms:[warning.platform]});
  }
  return notes;
}

export function conciseCorrectionReasons(reasons,local=[]){
  const grouped=new Map();
  for(const reason of reasons)for(const platform of reason.platforms){
    const matching=local.filter(x=>x.platform===platform);
    // The prior W01 stays authoritative; local checks only supply specific
    // known format hints for the already-marked field, not a new approval.
    const byCode={LENGTH_TOO_SHORT:/자|길이/,LENGTH_EXCEEDED:/자|길이/,NUMBER_OUT_OF_RANGE:/원|분|회|명|단위|범위/,COUNT_EXCEEDED:/개|장|개수/,CHARACTER_NOT_ALLOWED:/특수문자|백틱|문자/,FORBIDDEN_TEXT:/백틱|문구|문자/,FILE_SIZE_EXCEEDED:/MB|용량/,FILE_DIMENSIONS_INVALID:/px|해상도|가로|세로/,FILE_FORMAT_NOT_ALLOWED:/PNG|JPEG|MP4|형식/,MAPPING_UNCONFIRMED:/선택|변환|분류|주제|동일|명확/};
    const re=byCode[reason.code];
    const hint=reason.kind==='required'?(matching.find(x=>x.kind==='required')??matching[0]):re?matching.find(x=>re.test(x.message??x.text)):matching.find(x=>x.kind===reason.kind);
    const raw=reason.label&&reason.text.startsWith(reason.label+': ')?reason.text.slice(reason.label.length+2):reason.text;
    const generic=/(?:저장된 레슨에서 이 값을 확정하지 못했습니다|값을 확정하지 못했습니다|최소 글자 수를 충족하지 못했습니다|최대 글자 수를 초과했습니다|허용된 숫자 범위에 맞춰 입력해 주세요|허용된 입력 개수에 맞춰 조정해 주세요|플랫폼에서 허용하지 않는 값입니다|플랫폼에서 허용하지 않는 문자가 포함되어 있습니다|플랫폼의 입력 형식에 맞지 않습니다|플랫폼 파일 크기 제한을 초과했습니다|플랫폼 이미지 해상도 조건에 맞지 않습니다|플랫폼에서 지원하지 않는 파일 형식입니다|플랫폼에 필요한 자료가 없습니다)/.test(raw);
    const canUseHint=reason.kind==='required'||generic;
    let text;
    if(reason.code?.startsWith('KMONG_PRICE_'))text=reason.text;
    else if(reason.fieldId==='SOOMGO-QUOTE-AMOUNT'&&reason.label==='견적 상품의 개수')text='견적 상품 1개 필요';
    else if(hint&&canUseHint){const value=hint.text??hint.message;text=value.replace(/^[^·]+ · (?:필수 · )?/,'');}
    else if(reason.kind==='required')text='입력 필요';
    else if(reason.code==='MAPPING_UNCONFIRMED'&&generic)text='';
    else if(shortReasons[reason.code]&&generic)text=shortReasons[reason.code];
    else if(['FILE_FORMAT_INVALID','EXTERNAL_VIDEO_LINK_NOT_MP4_FILE','EXTERNAL_MEDIA_SOURCE_REQUIRED','PROMPIE_SERVICE_MAPPING_REQUIRED','CURRICULUM_IMAGE_MAPPING_INVALID','CURRICULUM_IMAGE_WRITE_UNVERIFIED','KMONG_MATERIALS_INCLUDED_WRITE_UNVERIFIED'].includes(reason.code))text=shortReasons[reason.code];
    else text=raw;
    if(!grouped.has(text))grouped.set(text,[]);
    if(!grouped.get(text).includes(platform))grouped.get(text).push(platform);
  }
  return [...grouped].map(([text,platforms])=>({text,platforms}));
}
const kindName={required:'필수 입력',mapping:'변환 확인',condition:'입력 조건'};
export function correctionPanel(rows,{onFix,editor=false,many=false}={}){
  if(!rows.length)return null;
  const buckets=new Map();for(const r of rows){const key=many?r.lessonTitle+' · '+r.group:r.group;if(!buckets.has(key))buckets.set(key,[]);buckets.get(key).push(r);}
  return el('section',{class:'ui-card correction-panel','aria-label':editor?'지난 준비 검사 보완 항목':'보완 항목'},
    el('div',{class:'ui-row'},el('h2',{},editor?'보완 항목 확인':'보완할 항목'),el('span',{class:'ui-badge ui-badge--warn'},`${rows.length}개`)),
    el('p',{class:'ui-sub'},editor?'지난 검사 결과입니다. 입력하고 다시 준비하면 최종 확인합니다.':'같은 입력란은 한 번만 보완하면 됩니다. 보완 후 저장하고 다시 준비하세요.'),
    [...buckets].map(([group,list],i)=>el('details',{class:'correction-group',open:i===0||list.length<=2},el('summary',{},el('strong',{},group),el('span',{class:'ui-sub'},`${list.length}개`)),
      el('div',{class:'correction-rows'},list.map(row=>{
        const names=[...new Set(row.reasons.flatMap(r=>r.platforms))];
        const action=button(row.action==='보완하기'?'보완하기':row.action,{grade:'secondary',onClick:()=>onFix(row)});
        if(row.action==='보완하기')action.setAttribute('aria-label',`${row.label} 보완하기`);
        return el('article',{class:'correction-row','data-correction-key':row.key},el('div',{class:'correction-row__body'},el('div',{class:'ui-row'},el('strong',{},row.title),names.map(name=>el('span',{class:'ui-badge ui-badge--outline'},name))),
          row.reasons.map(r=>el('div',{class:'correction-reason'},el('span',{class:'ui-badge '+(r.kind==='mapping'?'ui-badge--idle':'ui-badge--warn')},kindName[r.kind]??'확인'),el('span',{title:r.text},(r.kind==='required'||r.kind==='mapping')&&r.label?r.label:r.text),row.reasons.length>1&&el('span',{class:'ui-sub'},r.platforms.join(' · '))))),action);
      })))));
}
