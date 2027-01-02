import { hasUpdateFields, KMONG_PRICE_FIELD, priceOnly } from './work-targets.js';
import { referenceInputFields } from './lesson-requirements.js';
const EMPTY = '값 없음';
/** 플랫폼에 넣을 값은 모양이 정해져 있지 않다. 모르는 모양도 빼지 않고 글자로 보인다. */
export function valueText(v) {
  if (v === null || v === undefined || v === '') return EMPTY;
  if (typeof v === 'number') return v.toLocaleString('ko-KR');
  if (typeof v === 'boolean') return v ? '예' : '아니요';
  if (Array.isArray(v)) return v.length > 0 ? v.map(valueText).join(v.some((x) => x !== null && typeof x === 'object') ? '\n' : ', ') : EMPTY;
  if (typeof v === 'object') return Object.entries(v).map(([k, x]) => `${k}: ${valueText(x)}`).join(', ') || EMPTY;
  return String(v);
}
const EDUCATION_FIELD = 'SOOMGO-EDUCATION-RECORDS';
export function preparedChangeText(change) {
  const {field_id, before, after} = change;
  if (field_id !== EDUCATION_FIELD || !Array.isArray(before) || !Array.isArray(after) || before.length !== after.length)
    return {before:valueText(before), after:valueText(after)};
  const same=(a,b)=>a?.type===b?.type && a?.description===b?.description &&
    a?.start_month===b?.start_month && a?.end_month===b?.end_month && a?.ongoing===b?.ongoing;
  const differences=before.map((row,i)=>same(row,after[i]) ? -1:i).filter(i=>i>=0);
  if(differences.length!==1) return {before:valueText(before),after:valueText(after)};
  const i=differences[0], fmt=row=>[
    `${i+1}번째 학력`, row?.description, [row?.start_month,row?.ongoing?'재학 중':row?.end_month].filter(Boolean).join(' ~ ')
  ].filter(Boolean).join(' · ');
  return {before:fmt(before[i]),after:fmt(after[i])};
}
export function effectText(effect, name) {
  return { EXTERNAL_CREATE: `${name}에 새 등록물을 만듭니다`, EXTERNAL_UPDATE: `${name} 등록물의 내용을 바꿉니다`, EXTERNAL_DELETE: `${name} 등록물을 삭제합니다`, LESSON_RETIRE: '이 레슨도 올리오에서 함께 삭제됩니다' }[effect] ?? `${name}에서 실행: ${effect}`;
}
/** 수정에서도 작성안을 보고 플랫폼에서 직접 고칠 수 있는 이유(IF-UI-07). */
const FILES = 'MATERIALS_NOT_SUPPORTED';
/** 다시 준비하거나 다른 업무로 풀 수 있는 이유. 직접 등록하라고 안내하면 중복 등록이 된다. */
const MANUAL_CREATE = ['SUPPORT_UNSUPPORTED'];
const GUIDANCE = {
  EXTERNAL_SCOPE_UNRESOLVED: '이전 작업이 처리 중이거나 결과를 확인하지 못한 상태입니다. 새 등록이나 직접 등록을 시작하지 말고 기존 업무 결과와 플랫폼 등록물을 확인하세요.',
  ALREADY_LINKED: '이미 연결된 등록물입니다. 기존 등록물을 조회한 뒤 수정 업무를 선택하세요.',
  APPLIED_INTEGRITY_VIOLATION: '연결된 등록물이 여러 개입니다. 임의로 고르지 말고 플랫폼에서 정확한 대상과 연결 상태를 확인하세요.',
  TARGET_NOT_LINKED: '수정·삭제할 연결이 없습니다. 플랫폼 등록물과 연결 여부를 먼저 확인하세요.',
  EXTERNAL_OBSERVATION_REQUIRED: '로그인 후 연결된 등록물을 조회해야 합니다.',
  EXTERNAL_OBSERVATION_UNCONFIRMED: '연결된 등록물의 현재 상태를 확인해 주세요.',
  EXTERNAL_OBSERVATION_INCOMPLETE: '현재 입력값을 확인하지 못했습니다. 등록물을 다시 조회해 주세요.',
  EXTERNAL_OBSERVATION_TARGET_MISMATCH: '연결된 등록물과 조회 대상이 일치하는지 확인해 주세요.',
  EXTERNAL_OBSERVATION_CONFLICT: '외부 입력값을 다시 확인해 주세요.',
};

/**
 * W01의 대상 하나를 화면이 쓸 모양으로 바꾼다.
 * state: ready(승인할 수 있음) | fix(레슨에서 고칠 수 있음) | blocked(고칠 곳을 알 수 없음)
 */
const amount = (value) => Array.isArray(value) && value.length===1 && Number.isSafeInteger(value[0]) && value[0]>=0;
const amountText = (value) => amount(value) ? value[0].toLocaleString('ko-KR')+'원' : '확인하지 못함';
const scopeGuide = {code:'PRICE_SCOPE_RECHECK',text:'연결된 크몽의 개별 상세 정보를 다시 조회한 뒤 금액만 수정 준비 검사를 다시 해 주세요.'};
function readPricePrepared(target, operation) {
  const inputs=target.inputs??[];
  const changes=target.changes??[];
  const input=inputs.length===1 && inputs[0].field_id===KMONG_PRICE_FIELD && amount(inputs[0].value) ? inputs[0] : null;
  const change=changes.length===1 && changes[0].field_id===KMONG_PRICE_FIELD && amount(changes[0].before) && amount(changes[0].after) ? changes[0] : null;
  const required=(target.missing??[]).filter((m)=>m.required);
  const errors=target.errors??[];
  const effects=target.effects??[];
  const noProblems=!required.length&&!errors.length;
  const exact=priceOnly(target)&&operation==='UPDATE'&&/^https:\/\/kmong\.com\/gig\/[0-9]+$/.test(target.target_url??'');
  const ready=exact&&target.update_status==='ready'&&target.executable===true&&noProblems&&input&&change&&change.after[0]===input.value[0]&&change.before[0]!==change.after[0]&&effects.length===1&&effects[0]==='EXTERNAL_UPDATE';
  const noChange=exact&&target.update_status==='no_change'&&target.executable===false&&noProblems&&input&&changes.length===0&&effects.length===0;
  const problems=[...required.map((m)=>({text:`${m.label} 입력이 필요합니다.`,path:m.lesson_path??null,kind:'required',label:m.label,fieldId:m.field_id})),...errors.map((e)=>({text:e.message,path:e.lesson_path??null,kind:e.code==='MAPPING_UNCONFIRMED'?'mapping':'condition',code:e.code,fieldId:e.field_id}))];
  if(!ready&&!noChange&&!problems.length) problems.push({text:'금액만 수정할 범위 또는 현재 금액을 확인하지 못했습니다. 승인할 수 없습니다.',path:null});
  return {...target,state:ready?'ready':noChange?'no_change':problems.every((p)=>p.path)?'fix':'blocked',priceScope:true,problems,optional:[],manual:false,guidance:ready||noChange?[]:[scopeGuide],effects:ready?effects:[],changes:ready?[{label:'패키지 금액',before:amountText(change.before),after:amountText(change.after),known:true}]:[],values:!ready&&input?[['패키지 금액',amountText(input.value)]]:[]};
}
// W01 may omit lesson_path for multi-source transforms. Resolve known fields
// to the existing canonical lesson controls, never to a second approval form.
const correctionPath = (field, original, latest, code=null) => {
  if(['CURRENT_VALUE_UNKNOWN','CONSTRAINT_UNKNOWN','EXTERNAL_SCOPE_UNRESOLVED','WRITE_PLAN_UNAVAILABLE','SUPPORT_UNSUPPORTED','CURRICULUM_IMAGE_WRITE_UNVERIFIED','HOLD_RULE','EXTERNAL_OBSERVATION_UNCONFIRMED','PROMPIE_SERVICE_REGISTRATION_REQUIRED'].includes(code))return null;
  if(code&& !['MAPPING_UNCONFIRMED','LENGTH_TOO_SHORT','LENGTH_EXCEEDED','NUMBER_OUT_OF_RANGE','COUNT_EXCEEDED','VALUE_NOT_ALLOWED','CHARACTER_NOT_ALLOWED','FORBIDDEN_TEXT','FORMAT_INVALID','FILE_REQUIRED','FILE_SIZE_EXCEEDED','FILE_DIMENSIONS_INVALID','FILE_FORMAT_INVALID','FILE_FORMAT_NOT_ALLOWED','PROMPIE_SERVICE_MAPPING_REQUIRED'].includes(code))return original??null;
  if (!latest) return original ?? null;
  if(original&&!original.includes('[]')&&/\/packages\/\d+\/.+\/[^/]+$/.test(original)&&!['KMONG-P08.2-F06','KMONG-P08.2-F07'].includes(field)&&!/\/(pricing|curriculum|participants|location|schedule)$/.test(original))return original;
  const packages=latest.lesson?.packages??[];
  const paths={
    'KMONG-P07-F02':'/latest/lesson/subject','KMONG-P07-F03':'/latest/lesson/subject','KMONG-P07-F04':'/latest/lesson/subject',
    'KMONG-P08.2-F07':'/latest/lesson/platform_source/kmong/common_preparation',
    'KMONG-P08.2-F06':'/latest/lesson/platform_source/kmong/service_process',
    'KMONG-P08.2-F03':'/latest/lesson','KMONG-P08.2-F04':'/latest/lesson',
  };
  if (paths[field]) return paths[field];
  const options={
    'KMONG-P08.3.1-F05':['platform_options/kmong/work_days',p=>Number.isInteger(p.platform_options?.kmong?.work_days)&&p.platform_options.kmong.work_days>=1&&p.platform_options.kmong.work_days<=90],
    'KMONG-P08.3.1-F06':['platform_options/kmong/revision_count',p=>Number.isInteger(p.platform_options?.kmong?.revision_count)&&p.platform_options.kmong.revision_count>=0&&p.platform_options.kmong.revision_count<=15],
    'KMONG-P08.5-F01':['participants/description',p=>Boolean(p.participants?.description?.trim())],
    'KMONG-P08.2-F02':['participants/min',p=>Number.isInteger(p.participants?.min)],
    'KMONG-P08.5-F02':['curriculum',p=>Boolean(p.curriculum?.items?.length||p.curriculum?.classes?.some(c=>c.stages?.length))],
    'KMONG-P08.5-F03':['preparations',p=>Boolean(p.preparations?.length)],
    'KMONG-P08.3.1-F10':['pricing/classroom_included',p=>typeof p.pricing?.classroom_included==='boolean'],
    'PROMPIE-P18-F02':['participants/purposes',p=>Boolean(p.participants?.purposes?.length)],
    'PROMPIE-P18-F03':['participants/levels',p=>Boolean(p.participants?.levels?.length)],
    'PROMPIE-P18-F06':['participants/min',p=>Number.isInteger(p.participants?.min)],
  };
  const option=options[field];
  if (option) {
    const index=packages.findIndex(p=>!option[1](p));
    return `/latest/lesson/packages/${Math.max(index,0)}/${option[0]}`;
  }
  const locationKeys={'KMONG-P08.2.1-F02':'negotiable','KMONG-P08.2.1-F03':'region','KMONG-P08.2.1-F04':'region','KMONG-P08.2.1-F05':'address'};
  if(locationKeys[field]){
    const i=packages.findIndex(p=>p.schedule?.some(s=>s.location?.mode==='IN_PERSON'));
    const j=packages[Math.max(i,0)]?.schedule?.findIndex(s=>s.location?.mode==='IN_PERSON')??0;
    return `/latest/lesson/packages/${Math.max(i,0)}/schedule/${Math.max(j,0)}/location/${locationKeys[field]}`;
  }
  return original??(referenceInputFields(field).length?'/latest/lesson':null);
};
export function readPrepared(target, operation, latest = null) {
  if (hasUpdateFields(target)) return readPricePrepared(target,operation);
  const required = target.missing.filter((m) => m.required);
  const problems = [...required.map((m) => {const packageCount=m.field_id==='SOOMGO-QUOTE-AMOUNT'&&m.lesson_path==='/latest/lesson/packages';return { text: packageCount?'견적 상품 1개 필요':`${m.label} 입력이 필요합니다.`, path: correctionPath(m.field_id,m.lesson_path,latest), ...(correctionPath(m.field_id,m.lesson_path,latest)!==(m.lesson_path??null)?{sourcePath:m.lesson_path??null}:{}), kind:'required', label:packageCount?'견적 상품의 개수':m.label, fieldId:m.field_id };}), ...target.errors.map((e) => {
    const label=(target.supplement_fields ?? []).find((f) => f.field_id === e.field_id)?.label;
    return {text:label&&!e.message.startsWith(label+':')?`${label}: ${e.message}`:e.message,path:correctionPath(e.field_id,e.lesson_path,latest,e.code),...(correctionPath(e.field_id,e.lesson_path,latest,e.code)!==(e.lesson_path??null)?{sourcePath:e.lesson_path??null}:{}),kind:e.code==='MAPPING_UNCONFIRMED'?'mapping':'condition',label,code:e.code,fieldId:e.field_id};
  })];
  const noChange = operation === 'UPDATE' && target.update_status === 'no_change' && !target.executable && !problems.length && !target.changes.length && !target.effects.length;
  const ready = target.executable && problems.length === 0;
  if (!ready && !noChange && problems.length === 0) problems.push({ text: '지금은 이 대상을 승인할 수 없습니다.', path: null });
  const state = ready ? 'ready' : noChange ? 'no_change' : problems.every((p) => p.path) ? 'fix' : 'blocked'; const guidance = target.errors.map((e) => ({ code: e.code, text: GUIDANCE[e.code] })).filter((x) => x.text); const changed = new Set(target.changes.map((c) => c.field_id));
  return {
    ...target, state, observedCurrent: operation==='UPDATE' && target.update_status==='ready', problems, optional: target.missing.filter((m) => !m.required).map((m) => m.label), manual: state === 'blocked' && (operation === 'CREATE' ? target.errors.some((e) => MANUAL_CREATE.includes(e.code)) : target.errors.some((e) => e.code === FILES)), guidance,
    changes: target.changes.map((c) => { const text=preparedChangeText(c); return { label:c.label, before:'before' in c ? text.before : '이전 값 확인 못함', after:text.after, known:'before' in c && text.before !== EMPTY }; }),
    values: target.inputs.filter((i) => !changed.has(i.field_id)).map((i) => [i.label, valueText(i.value)]),
  };
}
/** names는 고른 대상마다 하나씩 있는 플랫폼 이름. 한 플랫폼에 레슨이 여럿이면 곳 대신 건으로 센다. */
export function approveLabel(operation, names) {
  const kinds = [...new Set(names)]; if (names.length === 0) return '승인할 곳 없음';
  if (operation === 'DELETE') return names.length === 1 ? `${names[0]} 등록물 삭제 승인` : `등록물 ${names.length}건 삭제 승인`;
  const count = `${names.length}${kinds.length === names.length ? '곳' : '건'}`; return `${kinds.length < 3 ? `${kinds.join('·')} ` : ''}${count}${operation === 'CREATE' ? '에 등록 승인' : ' 수정 승인'}`;
}
