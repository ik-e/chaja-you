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
export function effectText(effect, name) {
  return { EXTERNAL_CREATE: `${name}에 새 등록물을 만듭니다`, EXTERNAL_UPDATE: `${name} 등록물의 내용을 바꿉니다`, EXTERNAL_DELETE: `${name} 등록물을 삭제합니다`, LESSON_RETIRE: '이 레슨도 차자유에서 함께 삭제됩니다' }[effect] ?? `${name}에서 실행: ${effect}`;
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
};

/**
 * W01의 대상 하나를 화면이 쓸 모양으로 바꾼다.
 * state: ready(승인할 수 있음) | fix(레슨에서 고칠 수 있음) | blocked(고칠 곳을 알 수 없음)
 */
export function readPrepared(target, operation) {
  const required = target.missing.filter((m) => m.required);
  const problems = [...required.map((m) => ({ text: `${m.label} 입력이 필요합니다.`, path: m.lesson_path ?? null })), ...target.errors.map((e) => {
    const label=(target.supplement_fields ?? []).find((f) => f.field_id === e.field_id)?.label;
    return {text:label&&!e.message.startsWith(label+':')?`${label}: ${e.message}`:e.message,path:e.lesson_path??null};
  })];
  const ready = target.executable && problems.length === 0; if (!ready && problems.length === 0) problems.push({ text: '지금은 이 대상을 승인할 수 없습니다.', path: null });
  const state = ready ? 'ready' : problems.every((p) => p.path) ? 'fix' : 'blocked'; const guidance = target.errors.map((e) => ({ code: e.code, text: GUIDANCE[e.code] })).filter((x) => x.text); const changed = new Set(target.changes.map((c) => c.field_id));
  return {
    ...target, state, problems, optional: target.missing.filter((m) => !m.required).map((m) => m.label), manual: state === 'blocked' && (operation === 'CREATE' ? target.errors.some((e) => MANUAL_CREATE.includes(e.code)) : target.errors.some((e) => e.code === FILES)), guidance,
    changes: target.changes.map((c) => ({ label: c.label, before: 'before' in c ? valueText(c.before) : '이전 값 확인 못함', after: valueText(c.after), known: 'before' in c && valueText(c.before) !== EMPTY })),
    values: target.inputs.filter((i) => !changed.has(i.field_id)).map((i) => [i.label, valueText(i.value)]),
  };
}
/** names는 고른 대상마다 하나씩 있는 플랫폼 이름. 한 플랫폼에 레슨이 여럿이면 곳 대신 건으로 센다. */
export function approveLabel(operation, names) {
  const kinds = [...new Set(names)]; if (names.length === 0) return '승인할 곳 없음';
  if (operation === 'DELETE') return names.length === 1 ? `${names[0]} 등록물 삭제 승인` : `등록물 ${names.length}건 삭제 승인`;
  const count = `${names.length}${kinds.length === names.length ? '곳' : '건'}`; return `${kinds.length < 3 ? `${kinds.join('·')} ` : ''}${count}${operation === 'CREATE' ? '에 등록 승인' : ' 수정 승인'}`;
}
