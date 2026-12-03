// 5개 화면 전체 흐름 시험(모의 전용). ego-browser가 있는 개발 PC에서: ego-browser nodejs < web/dev/e2e-walkthrough.mjs
// 전제: README의 서버 3개(PG 14, R03 서버 LR_PORTS=integration LR_R05_PORTS=mock, 정적 서버 5173)가 떠 있어야 한다.
// 실제 크몽에는 접속하지 않는다. 실패하면 어느 단계인지 메시지와 함께 예외로 끝난다.
const BASE = "http://127.0.0.1:5173/";
const task = await taskSpace("R04 5단계 전체 흐름 시험");
const page = task.page("p1");
const W = "#stage-write ", R = "#stage-ready ", L = "#stage-login ", V = "#stage-review ", T = "#stage-result ";
const P = (i, k) => `${R}[data-path="/packages/${i}/${k}"]`;
const ok = (cond, msg) => { if (!cond) throw new Error("FAIL: " + msg); console.log("ok  " + msg); };
const text = (sel) => page.evaluate((s) => document.querySelector(s)?.textContent ?? null, sel);

// 1 작성: 확정 저장
await page.goto(BASE + "#write");
await page.evaluate(() => sessionStorage.clear());
await page.goto(BASE + "?t=" + Date.now() + "#write");
await page.waitForSelector(W + '[data-key="lesson.title"]');
await page.fill(W + '[data-key="lesson.title"]', "성인 입문 피아노 1:1 레슨");
await page.fill(W + '[data-key="lesson.sessions_per_month"]', "4");
await page.fill(W + '[data-key="lesson.minutes_per_session"]', "50"); // 50분: 준비가 막혀야 한다
await page.fill(W + '[data-key="lesson.price"]', "200000");
await page.click(W + '[data-act="commit"]');
await page.waitForSelector(W + '[data-act="next"]', { timeout: 8000 });
ok(true, "1 작성: 확정 저장 후 다음 단계 버튼");
await page.click(W + '[data-act="next"]');

// 2 크몽 준비: 50분은 입력 유지+안내+로그인 잠금, 60분은 준비 완료
await page.waitForSelector(R + "[data-act='prepare']");
await page.fill(R + '[data-path="/title"]', "성인 입문 피아노 1:1 레슨");
await page.selectOption(R + '[data-path="/category_path"]', "lesson/music/vocal_mock");
await page.fill(R + '[data-path="/description"]', "합성 테스트 수업 내용입니다. ".repeat(10));
await page.selectOption(R + '[data-path="/recruitment"]', "individual");
await page.selectOption(R + '[data-path="/delivery"]', "online");
await page.fill(R + '[data-path="/process"]', "합성 수업 절차 안내입니다. ".repeat(6));
await page.fill(R + '[data-path="/preparation"]', "필수 준비물은 없습니다. 참고곡은 선택입니다. ".repeat(3));
await page.click(R + "[data-image]");
for (const [i, t, amt, min] of [[0, "기본 요금제", null, null], [1, "표준 요금제", "400000", "90"], [2, "프리미엄 요금제", "500000", "120"]]) {
  await page.fill(P(i, "title"), t); await page.fill(P(i, "description"), "설명입니다");
  if (amt) await page.fill(P(i, "amount_vat_included_krw"), amt);
  await page.fill(P(i, "work_days"), "14"); await page.fill(P(i, "revision_count"), "0");
  if (min) await page.fill(P(i, "minutes_per_session"), min);
  if (i > 0) await page.fill(P(i, "sessions"), "4");
}
await page.click(R + '[data-act="prepare"]');
await page.waitForFunction(() => /확인할 항목/.test(document.querySelector("#stage-ready [data-status]")?.textContent || ""), undefined, { timeout: 10000 });
ok((await page.evaluate(() => document.querySelector('#stage-ready [data-path="/packages/0/minutes_per_session"]').value)) === "50", "2 준비: 50분 입력이 그대로 유지됨");
ok(((await text(R + '[data-issue="/packages/0/minutes_per_session"]')) || "").includes("회당 수업 시간"), "2 준비: 회당 시간 칸 옆에 안내");
ok(await page.evaluate(() => document.querySelector("#steps a[data-stage=login]").classList.contains("locked")), "2 준비: 로그인 단계 잠금");
await page.fill(P(0, "minutes_per_session"), "60");
await page.click(R + '[data-act="prepare"]');
await page.waitForFunction(() => /준비 완료/.test(document.querySelector("#stage-ready [data-status]")?.textContent || ""), undefined, { timeout: 10000 });
ok(true, "2 준비: 60분은 준비 완료");
await page.click(R + '[data-act="next"]');

// 3 로그인: 서버가 확인한 결과로만 완료
await page.click(L + '[data-act="start"]');
await page.waitForSelector(L + "[data-act='finish']");
ok(!(await page.evaluate(() => JSON.stringify({ ...sessionStorage }).includes("viewer_grant"))), "3 로그인: grant가 브라우저 저장소에 없음");
await page.click(L + '[data-act="finish"]');
await page.waitForSelector(L + "[data-act='next']", { timeout: 8000 });
ok(((await text(L + "[data-status]")) || "").includes("로그인을 확인"), "3 로그인: VERIFIED 확인 후 완료 표시");
await page.click(L + '[data-act="next"]');

// 4 승인: 체크 전 불가, 승인 뒤에도 실행 전
await page.waitForSelector(V + "[data-act='accept']");
ok(await page.evaluate(() => document.querySelector('#stage-review [data-act="accept"]').disabled), "4 승인: 체크 전에는 승인 버튼 잠금");
await page.evaluate(() => { for (const c of document.querySelectorAll("#stage-review input[type=checkbox]")) c.click(); });
await page.click(V + '[data-act="accept"]');
await page.waitForSelector(V + "[data-accepted]", { timeout: 8000 });
ok(/NOT_ATTEMPTED/.test((await text(V + "[data-effects]")) || ""), "4 승인: 승인 직후 실행 전(NOT_ATTEMPTED)");
await page.click(V + '[data-act="next"]');

// 5 결과: 끝남·CONFIRMED, 다시 읽어도 실행 1건
await page.waitForFunction(() => document.querySelector("#stage-result [data-phase]")?.textContent === "끝남", undefined, { timeout: 40000 });
ok(((await text(T + "[data-result]")) || "").includes("확인했습니다"), "5 결과: 끝남·CONFIRMED");
const started = () => text(T + "[data-started]");
const before = await started();
await page.click(T + '[data-act="reread"]');
await page.waitForFunction(() => /다시 읽었습니다/.test(document.querySelector("#stage-result [data-reread]")?.textContent || ""), undefined, { timeout: 8000 });
ok((await started()) === before && before.includes("1건"), "5 결과: 다시 읽어도 실행 시작 기록 1건 그대로(AH-01)");
console.log("ALL PASSED");
await task.finish({ keep: [] });
