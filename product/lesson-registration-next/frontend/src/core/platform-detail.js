import { PURPOSES, LEVELS } from './lesson-schema.js';

const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const savedContent = (lesson) => lesson?.latest ?? null;
const scalar = (value) => Array.isArray(value) && value.length === 1 ? value[0] : value;
const typedText = (value) => typeof scalar(value) === 'string' ? scalar(value) : undefined;
const choice = (value, options) => options.includes(scalar(value)) ? scalar(value) : undefined;
const price = (value) => {
  const raw = scalar(value);
  if (Number.isSafeInteger(raw) && raw >= 0) return raw;
  if (typeof raw === 'string' && /^\d{1,10}$/.test(raw)) return Number(raw);
  return undefined;
};
const packages = (content) => content?.lesson?.packages ?? [];

function curriculumSaved(content) {
  const [pkg] = packages(content);
  if (packages(content).length !== 1) return null;
  if(pkg.curriculum?.classes?.length&&pkg.curriculum.classes.every(c=>Array.isArray(c.stages)))return pkg.curriculum.classes.flatMap(c=>c.stages.map(s=>({title:s.title,description:s.description??''})));
  const items = pkg.curriculum?.items ?? [];
  const stages = pkg.curriculum?.stages ?? [];
  if ((pkg.curriculum?.classes ?? []).length || items.length === 0 || stages.length !== items.length || stages.some((stage, i) =>
    stage.item_indices?.length !== 1 || stage.item_indices[0] !== i || stage.title !== items[i].title)) return null;
  return items.map(({ title, description = '' }) => ({ title, description }));
}

function compare({ label, unit = '', fieldIds, external, saved, form_path, values, state = 'observed' }) {
  if (state !== 'observed') return { label, unit, fieldIds, state, external: null, saved: null };
  if (external === undefined) return { label, unit, fieldIds, state: 'unobserved', external: null, saved: null };
  if (saved === undefined || saved === null) return { label, unit, fieldIds, state: 'unsupported', external, saved: null };
  return { label, unit, fieldIds, state: same(external, saved) ? 'same' : 'changed', external, saved, form_path, values };
}

/**
 * Build only lossless comparisons between W04 platform_fields and L03 latest.
 * The returned form_path/values are editor-only values; this function never writes.
 */
export function comparePlatformDetail({ platformName, platformFields = [], latest, readStatus = 'confirmed' }) {
  const content = savedContent(latest);
  const observed = new Map(platformFields.filter((field) => field?.state === 'present').map((field) => [field.field_id, field]));
  const known = [];
  const dateFor = (...ids) => ids.map((id) => observed.get(id)?.observed_at).find(Boolean) ?? null;
  const output = (config, id, saved, formPath, transform = typedText) => {
    const field = observed.get(id);
    known.push(id);
    let external;
    try { external = field ? transform(field.value) : undefined; } catch { external = undefined; }
    if (field && external === undefined) return { label: config.label, unit: config.unit, fieldIds: [id], state: 'unsupported', external: field.value, saved: saved ?? null, observed_at: field.observed_at ?? null };
    const canApply = field && external !== undefined && saved !== undefined && saved !== null;
    const result = compare({ label: config.label, unit: config.unit, fieldIds: [id], external, saved,
      form_path: canApply ? formPath : undefined, values: canApply ? [{ path: formPath, value: external }] : undefined,
      state: readStatus === 'confirmed' || field ? 'observed' : readStatus });
    result.observed_at = field?.observed_at ?? null;
    return result;
  };
  const rows = [];
  if (platformName === '프람피') {
    const [pkg] = packages(content);
    const exactPackage = packages(content).length === 1 ? pkg : null;
    const packageTitle = typeof exactPackage?.title === 'string' && exactPackage.title.trim() ? exactPackage.title : null;
    rows.push(output({ label: '레슨 제목' }, 'PROMPIE-P18-F01', exactPackage ? (packageTitle ?? content?.lesson?.title) : undefined, packageTitle ? 'packages.0.title' : 'lesson.title'));
    rows.push(output({ label: '수강 목적' }, 'PROMPIE-P18-F02', choice(exactPackage?.participants?.purposes, PURPOSES), 'packages.0.purposes', (v) => choice(v, PURPOSES)));
    rows.push(output({ label: '수강 수준' }, 'PROMPIE-P18-F03', choice(exactPackage?.participants?.levels, LEVELS), 'packages.0.levels', (v) => choice(v, LEVELS)));
    const kind = exactPackage?.participants?.min === 1 && exactPackage?.participants?.max === 1 ? 'private'
      : exactPackage?.participants?.min === 5 && exactPackage?.participants?.max == null ? 'big_group'
        : exactPackage?.participants?.min >= 2 && exactPackage?.participants?.max === 4 ? 'small_group' : undefined;
    rows.push(output({ label: '모집 형태' }, 'PROMPIE-P18-F06', kind, 'packages.0.group_kind', (v) => choice(v, ['private', 'small_group', 'big_group'])));
    rows.push(output({ label: '회당 시간', unit: '분' }, 'PROMPIE-P18-F07', exactPackage?.pricing?.minutes_per_class, 'packages.0.minutes', (v) => {
      const n = scalar(v); const match = typeof n === 'string' ? /^(\d+)분$/.exec(n) : null;
      return Number.isSafeInteger(n) ? n : match ? Number(match[1]) : undefined;
    }));
    rows.push(output({ label: '회당 금액', unit: '원' }, 'PROMPIE-P18-F08', exactPackage?.pricing?.price_time_unit === 'PER_CLASS' ? price(exactPackage.pricing.amount) : undefined, 'packages.0.amount', price));
    const titleField = observed.get('PROMPIE-P18-F11'); const textField = observed.get('PROMPIE-P18-F12');
    known.push('PROMPIE-P18-F11', 'PROMPIE-P18-F12');
    const curriculumExternal = Array.isArray(titleField?.value) && Array.isArray(textField?.value) && titleField.value.length === textField.value.length && titleField.value.every((v) => typeof v === 'string' && v.trim()) && textField.value.every((v) => typeof v === 'string')
      ? titleField.value.map((title, i) => ({ title, description: textField.value[i] })) : undefined;
    const curriculum = curriculumSaved(content);
    const savedClasses=packages(content)[0]?.curriculum?.classes;
    const isNested=Array.isArray(savedClasses)&&savedClasses.length&&savedClasses.every(c=>Array.isArray(c.stages));
    let curriculumValues;
    if(curriculumExternal&&isNested&&curriculumExternal.length===savedClasses.reduce((n,c)=>n+c.stages.length,0)){
      let index=0;
      curriculumValues=[{path:'packages.0.rounds',value:savedClasses.map(c=>({title:c.title??'',stages:c.stages.map(()=>curriculumExternal[index++])}))}];
    }else if(curriculumExternal&&!isNested)curriculumValues=[{path:'packages.0.items',value:curriculumExternal},{path:'packages.0.stages',value:curriculumExternal.map((stage,i)=>({title:stage.title,items:[i]}))}];
    const curriculumRow = compare({ label: '커리큘럼 단계', fieldIds: ['PROMPIE-P18-F11', 'PROMPIE-P18-F12'], external: curriculumExternal, saved: curriculum,
      form_path:isNested?'packages.0.rounds':'packages.0.items',values:curriculumValues,
      state: (readStatus === 'confirmed' || titleField || textField) ? 'observed' : readStatus });
    curriculumRow.observed_at = dateFor('PROMPIE-P18-F11', 'PROMPIE-P18-F12'); rows.push(curriculumRow);
  } else if (platformName === '크몽') {
    rows.push(output({ label: '서비스 제목' }, 'KMONG-P07-F01', content?.lesson?.title, 'lesson.title'));
    const [pkg] = packages(content);
    const exactPackage = packages(content).length === 1 ? pkg : null;
    rows.push(output({ label: '패키지 금액', unit: '원' }, 'KMONG-P08.3.1-F04', exactPackage?.pricing?.price_time_unit === 'TOTAL' && exactPackage.pricing.tax_included === true ? price(exactPackage.pricing.amount) : undefined, 'packages.0.amount', price));
  } else if (platformName === '숨고') {
    rows.push(output({ label: '프로필 활동명' }, 'SOOMGO-P06.1-F01', content?.profile?.activity_name, 'profile.activity_name'));
    rows.push(output({ label: '프로필 소개' }, 'SOOMGO-P06.1-F02', content?.profile?.summary ?? content?.profile?.headline, 'profile.summary'));
    rows.push(output({ label: '레슨 상세 설명' }, 'SOOMGO-P06.2-F01', content?.lesson?.description, 'lesson.description'));
  }
  for (const field of platformFields) {
    if (!known.includes(field.field_id)) rows.push({ label: field.field_id, fieldIds: [field.field_id], state: field.state === 'present' ? 'unsupported' : field.state, external: field.state === 'present' ? field.value : null, saved: null, observed_at: field.observed_at ?? null });
  }
  return rows;
}
