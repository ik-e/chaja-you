// F2: 서버 검토값(review.values) → 미리보기 표시. 값은 서버 그대로, 표시 이름만 화면이 붙인다.
import test from "node:test";
import assert from "node:assert/strict";
import { covers, formatValue, labelFor, packageRows, pick, reviewModel } from "../../../../web/js/review-values.js";
import { previewOf, reviewValuesHTML } from "../../../../web/js/review.js";
import { sampleState } from "../../../../web/js/kmong-form.js";

// R02가 12/4에 제안한 요금제 변환 예시(현행 스키마 통과 확인분).
const R02_PACKAGES = { field_key: "platform.packages", path: "/packages", presence: "VALUE", value: [
  { key: "STANDARD", title: "일대일 보컬 레슨", price: { amount: 200000, currency: "KRW", basis: "PACKAGE", tax: "INCLUDED", sessions: 4, minutes_per_session: 60 }, work_days: 14, revision_count: 0 },
] };
// R03 3a305ad7 형태(설명 포함, 세 요금제).
const pkg = (key, title, amount, minutes) => ({ key, title, description: `${title} 설명`, price: { amount, currency: "KRW", basis: "PACKAGE", tax: "INCLUDED", sessions: 4, minutes_per_session: minutes }, work_days: 30, revision_count: 0 });

test("R02 예시 요금제: 금액·통화 기준·세금·횟수·시간·작업일·수정 횟수를 서버 값 그대로 표시", () => {
  const [row] = packageRows(R02_PACKAGES.value);
  assert.equal(row.tier, "STANDARD");
  assert.equal(row.title, "일대일 보컬 레슨");
  assert.equal(row.amount, "200,000원");
  assert.equal(row.basis, "요금제 총액");
  assert.equal(row.tax, "VAT 포함");
  assert.equal(row.minutes, 60); assert.equal(row.sessions, 4);
  assert.equal(row.work_days, 14); assert.equal(row.revision_count, 0);
});

test("요금제 배열 순서는 서버 순서를 그대로 둔다(정렬하지 않음)", () => {
  const rows = packageRows([pkg("PREMIUM", "집중", 320000, 120), pkg("STANDARD", "기본", 180000, 60)]);
  assert.deepEqual(rows.map((r) => r.tier), ["PREMIUM", "STANDARD"]);
});

test("서버가 요금제만 준 경우: 요금제는 서버 값, 나머지 입력 항목은 '입력값'으로 구분(D1 안 A)", () => {
  const m = reviewModel({ review: { values: [R02_PACKAGES] }, st: sampleState() });
  assert.equal(m.hasServer, true);
  assert.deepEqual(m.server.map((s) => s.key), ["platform.packages"]);
  assert.deepEqual(m.inputOnly.map((r) => r.root), ["title", "category_path", "description", "recruitment", "delivery", "process", "preparation", "main_images"]);
  assert.equal(m.serverPackages.length, 1);
});

test("입력값과 다른 서버 값은 차이로 알린다(승인 대상은 서버 값)", () => {
  const m = reviewModel({ review: { values: [R02_PACKAGES] }, st: sampleState() });
  const amount = m.diffs.find((d) => d.path === "/packages/0/amount_vat_included_krw");
  assert.deepEqual([amount.input, amount.server], ["180000", "200000"]);
  assert.ok(m.diffs.find((d) => d.path === "/packages"), "요금제 개수 차이(입력 3 → 서버 1)");
  const same = reviewModel({ review: { values: [{ ...R02_PACKAGES, value: [] }] }, st: null });
  assert.equal(same.diffs.length, 0, "입력이 없으면 비교하지 않음");
});

test("제목이 서버 값(lesson.title, /title)으로 오면 카드도 서버 값을 쓰고 출처를 남긴다", () => {
  const values = [{ field_key: "lesson.title", path: "/title", presence: "VALUE", value: "서버가 준비한 제목" }, R02_PACKAGES];
  const m = reviewModel({ review: { values }, st: sampleState() });
  assert.equal(labelFor(values[0]), "서비스 제목");
  assert.deepEqual(pick(m, "title", "입력 제목"), { value: "서버가 준비한 제목", src: "server" });
  assert.equal(m.inputOnly.some((r) => r.root === "title"), false);
  const d = previewOf(sampleState(), m);
  assert.equal(d.title, "서버가 준비한 제목"); assert.equal(d.titleSrc, "server");
  assert.equal(d.price, "200,000원");
  assert.equal(d.duration, "회당 60분 · 4회", "서버 값에는 기간 자리가 없으므로 '월'을 붙이지 않는다(D2 안 A)");
  assert.equal(d.packagesSrc, "server");
});

test("CLEAR는 '비움'으로, 표시 이름이 없는 키도 숨기지 않는다", () => {
  const m = reviewModel({ review: { values: [
    { field_key: "lesson.description", path: "/description", presence: "CLEAR" },
    { field_key: "platform.keywords", path: "/keywords", presence: "VALUE", value: ["보컬", "발성"] },
  ] }, st: null });
  assert.match(m.server[0].text, /^비움/);
  assert.equal(m.server[1].label, "표시 이름 미정 항목(platform.keywords)");
  assert.equal(m.server[1].text, "보컬 / 발성");
});

test("필수 경로(field_requirements) 중 서버 값이 없는 것은 따로 모은다", () => {
  const review = { values: [R02_PACKAGES], field_requirements: [
    { field_key: "platform.packages", path: "/packages/0/price", requirement: "REQUIRED" },
    { field_key: "platform.category", path: "/category", requirement: "REQUIRED" },
    { field_key: "platform.keywords", path: "/keywords", requirement: "OPTIONAL" },
  ] };
  const m = reviewModel({ review, st: null });
  assert.deepEqual(m.missingRequired.map((x) => x.label), ["카테고리"]);
  assert.equal(covers("/packages", "/packages/0/price"), true);
  assert.equal(covers("/packages", "/packages_extra"), false);
});

test("자료는 역할·순서로 보여 주고, digest·token 같은 내부 값은 표시하지 않는다", () => {
  assert.equal(formatValue("lesson.materials", [{ material_id: "00000000-0000-4000-8000-000000000001", role: "LISTING_MAIN", position: 0 }]), "대표 이미지(1번째)");
  const s = formatValue("platform.qa", [{ question: "질문", digest: "abc", prep_token: "t" }]);
  assert.match(s, /질문/); assert.doesNotMatch(s, /digest|abc|prep_token/);
});

test("승인할 값 표: 출처를 행마다 표시하고, 서버 값이 없는 항목은 경고, HTML은 이스케이프", () => {
  const st = { ...sampleState(), title: "<script>x</script> 레슨" };
  const html = reviewValuesHTML(reviewModel({ review: { values: [R02_PACKAGES] }, st }));
  assert.match(html, /data-review-values/);
  assert.match(html, /<tr data-src="server"><td>가격 정보<\/td>/);
  assert.match(html, /<tr data-src="input"><td>서비스 제목<\/td>/);
  assert.match(html, /data-review-gap/);
  assert.match(html, /data-review-diff/);
  assert.doesNotMatch(html, /<script>/);
  assert.equal(reviewValuesHTML(reviewModel({ review: { values: [] }, st: null })), "", "보여 줄 것이 없으면 비움");
});

// R03 220a4001이 계약(PlannedValue)에 맞는지 확인한 R02 표시 매핑 후보 형태. 서버가 아직 내리지는 않는다.
const planned = (field_key, path, value) => ({ field_key, path, presence: "VALUE", value });
const candidates = (st) => [
  planned("lesson.title", "/title", st.title),
  planned("lesson.description", "/description", st.description),
  planned("platform.category", "/category_path", String(st.category_path).split("/")),
  planned("lesson.delivery", "/delivery", { mode: st.delivery, recruitment: st.recruitment }),
  planned("lesson.procedure", "/process", [st.process]),
  planned("lesson.client_preparation", "/preparation", [st.preparation]),
  R02_PACKAGES,
];

test("R03 후보 형태 7개가 오면 대표 이미지만 입력값으로 남고, 진행 방식 하나가 모집 형태까지 덮는다", () => {
  const st = sampleState();
  const m = reviewModel({ review: { values: candidates(st) }, st });
  assert.deepEqual(m.inputOnly.map((r) => r.root), ["main_images"]);
  const d = m.server.find((x) => x.key === "lesson.delivery");
  assert.equal(d.label, "진행 방식 · 모집 형태");
  assert.equal(d.text, "온라인(화상) · 개인 레슨");
  assert.equal(m.server.find((x) => x.key === "lesson.procedure").text, st.process);
  assert.equal(m.server.find((x) => x.key === "platform.category").label, "카테고리");
  assert.equal(m.diffs.filter((x) => x.path !== "/packages" && !x.path.startsWith("/packages/")).length, 0, "입력과 같으면 요금제 밖 차이 없음");
});

test("계약상 입력 전용 이미지도 승인 화면에 실제 참조와 digest 지문을 보여 준다", () => {
  const st = { ...sampleState(), delivery: "offline", region_detail: "서울 합성 구역 연습실", region_confirmed: true };
  const m = reviewModel({ review: { values: candidates(st) }, st });
  const rows = reviewValuesHTML(m);
  assert.match(rows, /서울 합성 구역 연습실 \(공개 범위 확인\)/);
  assert.match(rows, /참조 synthetic-image · SHA-256 845c28a150885b6b/);
  assert.match(rows, /화면에서 서버 값과 대조하지 못했습니다/);
});

test("진행 방식·모집 형태·카테고리가 입력과 다르면 각각 차이로 알리고, 카드도 서버 값을 쓴다", () => {
  const st = sampleState();
  const values = [planned("lesson.delivery", "/delivery", { mode: "offline", recruitment: "group" }), planned("platform.category", "/category_path", ["MUSIC", "VOCAL"])];
  const m = reviewModel({ review: { values }, st });
  assert.deepEqual(m.diffs.map((x) => [x.path, x.input, x.server]), [["/delivery", "온라인(화상)", "오프라인"], ["/recruitment", "개인 레슨", "그룹 교육"], ["/category_path", "레슨·실무교육 > 음악 > 보컬(모의)", "MUSIC/VOCAL"]]);
  assert.equal(previewOf(st, m).place, "오프라인");
});

// IV-IMPLEMENTATION-20261207-CODEX-20261208-09DC8D6 F01: the approval details must not truncate applied text.
test("승인 상세는 319자 설명 전문과 서버 요금제 세부값을 표시하고 기간을 추정하지 않는다", () => {
  const ending = "합성검증끝문장";
  const description = "가".repeat(319 - ending.length) + ending;
  const values = [
    planned("lesson.description", "/description", description),
    planned("platform.packages", "/packages", [
      { ...pkg("STANDARD", "기본", 230000, 75), description: "고유 요금제 설명 <확인>", work_days: 14, revision_count: 3 },
      { ...pkg("DELUXE", "집중", 320000, 120), work_days: 21, revision_count: 0 },
    ]),
  ];
  const html = reviewValuesHTML(reviewModel({ review: { values }, st: null }));
  assert.ok(html.includes(description));
  assert.match(html, /고유 요금제 설명 &lt;확인&gt;/);
  for (const expected of ["230,000원", "VAT 포함", "75분", "4회", "작업일: 14", "수정 횟수: 3", "수정 횟수: 0", "기간 단위: 서버 검토값 미제공"]) {
    assert.ok(html.includes(expected), expected);
  }
  assert.ok(html.indexOf("요금제: STANDARD") < html.indexOf("요금제: DELUXE"));
  assert.doesNotMatch(html, /월 4회|<확인>/);
});
