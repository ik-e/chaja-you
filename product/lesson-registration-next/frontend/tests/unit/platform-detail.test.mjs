import assert from 'node:assert/strict';
import test from 'node:test';
import { comparePlatformDetail } from '../../src/core/platform-detail.js';

const observed = (field_id, value, observed_at = '2026-12-29T10:00:00+09:00') => ({ field_id, state: 'present', value, observed_at, evidence_ref: `synthetic:${field_id}` });
const pkg = (amount = 65000) => ({ pricing: { amount, minutes_per_class: 90, price_time_unit: 'PER_CLASS' }, participants: { min: 1, max: 1, purposes: ['취미'], levels: ['초급'] }, curriculum: {
  items: [{ title: '기초', description: '기본 개념' }, { title: '적용', description: '핵심 연습' }],
  stages: [{ title: '기초', item_indices: [0] }, { title: '적용', item_indices: [1] }],
} });

test('Prompie detail compares exact external amount, preserves the mismatch and offers only an editor change', () => {
  const [row] = comparePlatformDetail({ platformName: '프람피', latest: { latest: { lesson: { title: '보컬' , packages: [pkg()] } } },
    platformFields: [observed('PROMPIE-P18-F08', '62500')], readStatus: 'confirmed' }).filter((x) => x.label === '회당 금액');
  assert.equal(row.state, 'changed'); assert.equal(row.external, 62500); assert.equal(row.saved, 65000); assert.equal(row.unit, '원');
  assert.deepEqual(row.values, [{ path: 'packages.0.amount', value: 62500 }]); assert.equal(row.observed_at, '2026-12-29T10:00:00+09:00');
});

test('Prompie equal, missing field, and multi-package ambiguity remain distinct', () => {
  const fields = [observed('PROMPIE-P18-F08', ['65000'])];
  const equal = comparePlatformDetail({ platformName: '프람피', latest: { latest: { lesson: { packages: [pkg()] } } }, platformFields: fields, readStatus: 'confirmed' }).find((x) => x.label === '회당 금액');
  const missing = comparePlatformDetail({ platformName: '프람피', latest: { latest: { lesson: { packages: [pkg()] } } }, platformFields: [], readStatus: 'confirmed' }).find((x) => x.label === '회당 금액');
  const ambiguous = comparePlatformDetail({ platformName: '프람피', latest: { latest: { lesson: { packages: [pkg(), pkg(70000)] } } }, platformFields: fields, readStatus: 'confirmed' }).find((x) => x.label === '회당 금액');
  assert.equal(equal.state, 'same'); assert.equal(missing.state, 'unobserved'); assert.equal(ambiguous.state, 'unsupported');
});

test('Prompie curriculum compares and applies title/content in the observed sequence', () => {
  const saved = { latest: { lesson: { packages: [pkg()] } } };
  const fields = [observed('PROMPIE-P18-F11', ['기초', '응용']), observed('PROMPIE-P18-F12', ['기본 개념', '새 연습'])];
  const row = comparePlatformDetail({ platformName: '프람피', latest: saved, platformFields: fields, readStatus: 'confirmed' }).find((x) => x.label === '커리큘럼 단계');
  assert.equal(row.state, 'changed');
  assert.deepEqual(row.values, [
    { path: 'packages.0.items', value: [{ title: '기초', description: '기본 개념' }, { title: '응용', description: '새 연습' }] },
    { path: 'packages.0.stages', value: [{ title: '기초', items: [0] }, { title: '응용', items: [1] }] },
  ]);
});

test('Soomgo activity name stays profile scoped and price-only adapters expose no invented fields', () => {
  const soomgo = comparePlatformDetail({ platformName: '숨고', latest: { latest: { profile: { activity_name: '차자유 활동명' }, lesson: { title: '레슨 제목' } } },
    platformFields: [observed('SOOMGO-P06.1-F01', '외부 활동명')], readStatus: 'confirmed' });
  const name = soomgo.find((x) => x.label === '프로필 활동명');
  assert.equal(name.state, 'changed'); assert.equal(name.form_path, 'profile.activity_name'); assert.equal(name.saved, '차자유 활동명');
  assert.equal(soomgo.some((x) => x.label === '레슨 제목'), false);
});


test('Prompie and Kmong preserve pricing units and package title mapping; ambiguous values are read-only', () => {
  const detail = (platformName, field, external, saved) => comparePlatformDetail({ platformName, platformFields: [observed(field, external)], latest: { latest: { lesson: { title: '공통 제목', packages: [saved] } } }, readStatus: 'confirmed' }).find((x) => x.fieldIds.includes(field));
  const titled = { ...pkg(), title: '상품 이름' };
  assert.deepEqual(detail('프람피', 'PROMPIE-P18-F01', '바뀐 상품', titled).values, [{ path: 'packages.0.title', value: '바뀐 상품' }]);
  const total = { ...pkg(), pricing: { amount: 260000, price_time_unit: 'TOTAL', class_count: 4, tax_included: true } };
  assert.equal(detail('프람피', 'PROMPIE-P18-F08', 62500, total).state, 'unsupported');
  assert.equal(detail('크몽', 'KMONG-P08.3.1-F04', [250000], total).state, 'changed');
  assert.equal(detail('크몽', 'KMONG-P08.3.1-F04', [250000], pkg()).state, 'unsupported');
  assert.equal(detail('프람피', 'PROMPIE-P18-F02', ['취미'], pkg()).state, 'same');
  assert.equal(detail('프람피', 'PROMPIE-P18-F02', '알 수 없는 유형', pkg()).state, 'unsupported');
});
