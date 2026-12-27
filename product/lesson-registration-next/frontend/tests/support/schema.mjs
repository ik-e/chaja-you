// OpenAPI 17.5가 쓰는 JSON Schema 키워드만 검사한다. 모르는 키워드는 조용히 넘기지 않고 오류로 알린다.
import { isDeepStrictEqual } from 'node:util';

const NOTES = new Set(['description', 'title', 'default', 'examples', 'example', '$comment', '$id', '$schema', '$defs', 'deprecated', 'readOnly', 'writeOnly']);
const KNOWN = new Set(['$ref', 'type', 'properties', 'required', 'additionalProperties', 'items', 'minItems', 'maxItems', 'uniqueItems', 'contains','minContains','maxContains',
  'minLength', 'maxLength', 'pattern', 'format', 'minimum', 'maximum', 'exclusiveMinimum', 'enum', 'const', 'allOf', 'anyOf', 'oneOf', 'not',
  'if', 'then', 'else', 'dependentRequired', 'minProperties', 'maxProperties']);
const FORMATS = {
  uuid: (v) => /^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(v),
  uri: (v) => URL.canParse(v),
  'date-time': (v) => /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?(Z|[+-]\d\d:\d\d)$/.test(v) && !Number.isNaN(Date.parse(v)),
};
const isObject = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
const TYPES = {
  object: isObject, array: Array.isArray, string: (v) => typeof v === 'string', boolean: (v) => typeof v === 'boolean',
  integer: Number.isInteger, number: (v) => typeof v === 'number' && Number.isFinite(v), null: (v) => v === null,
};

export function createValidator(root) {
  const resolve = (ref) => ref.slice(2).split('/').reduce((node, key) => {
    const next = node?.[key.replaceAll('~1', '/').replaceAll('~0', '~')];
    if (next === undefined) throw new Error(`$ref를 찾을 수 없음: ${ref}`);
    return next;
  }, root);

  function check(schema, value, at = '') {
    if (schema === true) return [];
    if (schema === false) return [`${at || '/'}: 허용하지 않는 값`];
    for (const key of Object.keys(schema)) {
      if (!KNOWN.has(key) && !NOTES.has(key)) throw new Error(`검사기가 모르는 키워드: ${key}`);
    }
    const errors = [];
    const fail = (text) => errors.push(`${at || '/'}: ${text}`);
    const ok = (sub, v = value) => check(sub, v, at).length === 0;
    const s = schema;
    if (s.$ref) errors.push(...check(resolve(s.$ref), value, at));
    if (s.type && ![s.type].flat().some((t) => TYPES[t](value))) { fail(`${[s.type].flat().join('|')} 형식이 아님`); return errors; }
    if ('const' in s && !isDeepStrictEqual(s.const, value)) fail(`${JSON.stringify(s.const)}이 아님`);
    if (s.enum && !s.enum.some((v) => isDeepStrictEqual(v, value))) fail('허용 목록에 없음');
    if (typeof value === 'string') {
      const length = [...value].length;
      if (length < (s.minLength ?? 0)) fail('너무 짧음');
      if (length > (s.maxLength ?? Infinity)) fail('너무 김');
      if (s.pattern && !new RegExp(s.pattern, 'u').test(value)) fail('pattern 불일치');
      if (s.format) {
        if (!FORMATS[s.format]) throw new Error(`검사기가 모르는 format: ${s.format}`);
        if (!FORMATS[s.format](value)) fail(`${s.format} 형식이 아님`);
      }
    }
    if (typeof value === 'number') {
      if (value < (s.minimum ?? -Infinity)) fail('minimum 미만');
      if (value > (s.maximum ?? Infinity)) fail('maximum 초과');
      if ('exclusiveMinimum' in s && value <= s.exclusiveMinimum) fail('exclusiveMinimum 이하');
    }
    if (Array.isArray(value)) {
      if (value.length < (s.minItems ?? 0)) fail('항목 부족');
      if (value.length > (s.maxItems ?? Infinity)) fail('항목 초과');
      if (s.uniqueItems && value.some((v, i) => value.slice(0, i).some((w) => isDeepStrictEqual(v, w)))) fail('중복 항목');
      if (s.contains !== undefined) { const n = value.filter((v) => ok(s.contains, v)).length; if (n < (s.minContains ?? 1)) fail('minContains 미만'); if (n > (s.maxContains ?? Infinity)) fail('maxContains 초과'); }
      if (s.items !== undefined) value.forEach((v, i) => errors.push(...check(s.items, v, `${at}/${i}`)));
    }
    if (isObject(value)) {
      const props = s.properties ?? {};
      for (const key of s.required ?? []) if (!Object.hasOwn(value, key)) fail(`필수 ${key} 없음`);
      if (Object.keys(value).length < (s.minProperties ?? 0)) fail('속성 부족');
      if (Object.keys(value).length > (s.maxProperties ?? Infinity)) fail('속성 초과');
      for (const [key, needs] of Object.entries(s.dependentRequired ?? {})) {
        if (Object.hasOwn(value, key)) for (const need of needs) if (!Object.hasOwn(value, need)) fail(`${key}이 있으면 ${need} 필요`);
      }
      for (const [key, v] of Object.entries(value)) {
        if (Object.hasOwn(props, key)) errors.push(...check(props[key], v, `${at}/${key}`));
        else if (s.additionalProperties !== undefined) errors.push(...check(s.additionalProperties, v, `${at}/${key}`));
      }
    }
    for (const sub of s.allOf ?? []) errors.push(...check(sub, value, at));
    if (s.anyOf && !s.anyOf.some((sub) => ok(sub))) fail('anyOf 불충족');
    if (s.oneOf) { const n = s.oneOf.filter((sub) => ok(sub)).length; if (n !== 1) fail(`oneOf ${n}개 일치`); }
    if (s.not !== undefined && ok(s.not)) fail('not 위반');
    if (s.if !== undefined) { const branch = ok(s.if) ? s.then : s.else; if (branch !== undefined) errors.push(...check(branch, value, at)); }
    return errors;
  }
  return check;
}
