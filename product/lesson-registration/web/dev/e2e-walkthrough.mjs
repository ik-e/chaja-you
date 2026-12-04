// 홈(시안 A 온보딩) + 다섯 단계 메뉴 화면 전체 흐름 시험(모의 전용). ego-browser가 있는 개발 PC에서: ego-browser nodejs < web/dev/e2e-walkthrough.mjs
// 전제: README의 서버 3개(PG 14, R03 서버 LR_PORTS=integration LR_R05_PORTS=mock, 정적 서버 5173)가 떠 있어야 한다.
// 공유용 시연본으로 돌릴 때: ego-browser nodejs는 환경변수를 넘기지 않으므로 아래 BASE를 file:// 주소로 바꾼 사본을 쓴다.
// 시연 조건 KM-T01(정상)·T03(초안 복원)·T04(로그인 만료)·T07(응답 유실)·T08(중복 요청)을 차례로 확인한다.
// 실제 크몽에는 접속하지 않는다. 실패하면 어느 단계인지 메시지와 함께 예외로 끝난다.
const BASE = globalThis.process?.env?.LR_BASE || "http://127.0.0.1:5173/";
const task = await taskSpace("R04 홈+5단계 전체 흐름 시험");
const page = task.page("p1");
const W = '[data-panel="write"] ', L = '[data-panel="login"] ', V = '[data-panel="review"] ', T = '[data-panel="result"] ', M = "#modal-root ", G = "#guide ";
const ok = (cond, msg) => { if (!cond) throw new Error("FAIL: " + msg); console.log("ok  " + msg); };
const has = (sel) => page.evaluate((s) => !!document.querySelector(s), sel);
const text = (sel) => page.evaluate((s) => document.querySelector(s)?.textContent ?? null, sel);
const locked = (step) => page.evaluate((s) => document.querySelector(`#nav a[data-step="${s}"]`).classList.contains("locked"), step);
const onStep = (step, timeout = 15000) => page.waitForFunction((s) => location.hash === "#/" + s && !document.getElementById("v-flow").hidden, step, { timeout });
const waitText = (sel, re, timeout = 10000) => page.waitForFunction(([s, r]) => new RegExp(r).test(document.querySelector(s)?.textContent || ""), [sel, re.source], { timeout });
const scenario = (id) => page.click(`.cjm-panel button[data-sc="${id}"]`);

await page.goto(BASE);
await page.evaluate(() => sessionStorage.clear());
await page.waitForSelector("#start");
await page.waitForFunction(() => !!document.body.dataset.mode); // 모듈이 시작되어 모드를 정할 때까지
const mode = await page.evaluate(() => document.body.dataset.mode);
ok(BASE.startsWith("file:") ? mode === "demo" : mode === "live" && !(await has(".cjm-panel")), "0 기본 모드: 시연 조건 패널 없음(공유용 시연본은 항상 시연 모드)");
// 시연 조건(T03·T04·T07·T08)을 쓰므로 이후는 시연 모드(?demo=1)로 진행한다.
await page.goto(BASE + "?demo=1&t=" + Date.now());
await page.waitForSelector("#start");
await page.waitForFunction(() => document.body.dataset.booted === "1"); // 시연본은 모듈 시작이 늦으므로 첫 화면 판단이 끝난 뒤에 확인한다
ok(((await text(".hero")) || "").includes("One Lesson, Every Platform.") && ((await text(".hero h1")) || "").includes("Write ONCE!"), "0 홈: 시안 A 문구");
ok(!!(await has(".cjm-panel")), "0 시연 조건 패널 표시");
ok(await locked("plan") && await locked("login") && await locked("review") && await locked("result"), "0 작성 전에는 뒤 단계 잠김");
await page.waitForSelector("#overview section.ov");
ok(await page.evaluate(() => document.querySelectorAll("#overview section.ov").length === 5 && document.getElementById("ov-basic").classList.contains("is-now") && document.getElementById("ov-result").classList.contains("is-locked")), "0 홈 아래 진행 절차 5단계(① 지금 할 차례, 나머지 잠김)");
await page.click("#start");
await onStep("basic");
await page.waitForSelector(W + "#f-title");
ok(!!(await has(G + '[data-act="autofill"]')) && ((await text(G + "[data-g-count]")) || "").startsWith("0/"), "1 가이드 패널: 필수 입력 점검(0칸)·자동 세팅 버튼");
ok(((await page.evaluate(() => document.querySelector("#f-title").placeholder)) || "").startsWith("예)"), "1 입력칸 플레이스홀더");
await page.evaluate(() => { const s = document.querySelector('select[data-fill="f-title"]'); s.selectedIndex = 2; s.dispatchEvent(new Event("change", { bubbles: true })); });
ok((await page.evaluate(() => document.querySelector("#f-title").value)) === "직장인 퇴근 후 발성 교정 레슨", "1 예시 문장 고르기 → 입력칸에 들어감");
await page.click(W + 'input[name="f-category_path"][value="lesson/music/vocal_mock"] + span');
ok(await page.evaluate(() => document.querySelector('input[name="f-category_path"]:checked')?.value === "lesson/music/vocal_mock"), "1 카테고리 세그먼트 선택");
await page.click(W + '[data-act="next-basic"]');
await waitText(W + "[data-errsum]", /곳을 고쳐 주세요/);
ok(await locked("plan"), "1 필수값이 비면 다음 화면 잠김");

// 1-2 자동 세팅 + KM-T03 초안 복원 선택
await page.click(G + '[data-act="autofill"]');
await page.waitForFunction(() => /^4\/4/.test(document.querySelector("#guide [data-g-count]")?.textContent || ""));
ok(true, "1 필수값 자동 세팅 → 점검표 4/4");
await page.click(W + '[data-act="save"]');
await waitText(W + "[data-status]", /서버에 저장됨/);
await page.fill(W + "#f-title", "처음 시작하는 보컬 일대일 레슨 (기기 수정)");
await scenario("restore");
await page.waitForSelector(W + "[data-restore-choice]");
await page.click(W + '[data-act="restore-device"]');
ok((await page.evaluate(() => document.querySelector("#f-title").value)).includes("기기 수정"), "1 KM-T03: 이 기기 작성분을 골라 이어 씀");
await scenario("normal");
await page.click(W + '[data-act="next-basic"]');
await onStep("plan");
await page.waitForSelector(W + "#f-pk-0-minutes_per_session");
ok(true, "1 다음 → ② 진행·가격 화면으로 전환");

// 2 크몽 규격: 50분은 입력 유지+안내+로그인 잠금, 60분은 세그먼트로 고쳐 통과
await page.fill(W + "#f-pk-0-minutes_per_session", "50");
await page.click(W + '[data-act="confirm"]');
await waitText(W + "[data-errsum]", /크몽 규격에 맞지 않는 곳/, 15000);
ok((await page.evaluate(() => document.querySelector("#f-pk-0-minutes_per_session").value)) === "50", "1 규격: 50분 입력이 그대로 유지됨");
ok(((await text(W + '[data-err="/packages/0/minutes_per_session"]')) || "").includes("회당 수업 시간"), "1 규격: 회당 시간 칸 옆에 안내");
ok(await locked("login"), "1 규격: 로그인 단계 잠금");
await page.click(W + 'button[data-fill="f-pk-0-minutes_per_session"][data-val="60"]');
ok((await page.evaluate(() => document.querySelector("#f-pk-0-minutes_per_session").value)) === "60", "2 빠른 선택 버튼(60분) → 입력칸에 들어감");
await page.click(W + '[data-act="confirm"]');
await onStep("login");
ok(!(await locked("login")), "2 규격: 60분은 통과 → ③ 크몽 로그인 화면으로 전환");
ok(((await text(L + "[data-prereq]")) || "").includes("차자유가 대신하지 않습니다"), "2 F5 로그인: 크몽 가입·본인·전문가 인증은 미리 마쳐야 한다는 안내");

// 2 로그인 모달 + KM-T04 만료
await scenario("authExpired");
await page.click(L + '[data-act="open"]');
await page.waitForSelector(M + "[data-modal]");
ok(!(await page.evaluate(() => !!document.querySelector("#modal-root input"))), "2 모달: 아이디·비밀번호 입력칸 없음");
ok(((await text(M + ".cj-sites")) || "").includes("숨고준비 중"), "2 모달: 사이트별 로그인(크몽 활성, 숨고 준비 중)");
await page.waitForSelector(M + '[data-act="finish"]:not([disabled])', { timeout: 10000 });
ok(!(await page.evaluate(() => JSON.stringify({ ...sessionStorage }).includes("viewer_grant"))), "2 grant가 브라우저 저장소에 없음");
await page.click(M + '[data-act="finish"]');
await page.waitForSelector(L + '[data-login-state="expired"]', { timeout: 10000 });
ok(await locked("review"), "2 KM-T04: 세션 만료 → 미리보기 잠김, 제출 없음");
await page.click(L + '[data-act="open"]');
await page.waitForSelector(M + '[data-act="finish"]:not([disabled])', { timeout: 10000 });
await page.click(M + '[data-act="finish"]');
await onStep("review"); // 로그인 화면은 확인 즉시 ④로 넘어가므로 숨겨진다
ok(await page.evaluate(() => !!document.querySelector('[data-panel="login"] [data-login-state="ok"]')), "2 로그인 상태: 서버 확인 완료");
ok(!(await has(M + "[data-modal]")) && !(await locked("review")), "2 다시 로그인: 서버 확인 후 모달 닫힘·④ 미리보기 화면으로 전환");

// 3 승인 + KM-T07 응답 유실
await page.waitForSelector(V + '[data-act="submit"]');
ok(await page.evaluate(() => document.querySelector('[data-panel="review"] [data-act="submit"]').disabled), "3 승인: 동의 전에는 제출 버튼 잠금");
ok(((await text(V + "[data-preview-title]")) || "").includes("기기 수정"), "3 미리보기: 입력한 제목 그대로");
// F2: 서버 검토값이 있으면 서버 값, 없으면 입력값. 어느 쪽인지 항목마다 드러나야 한다(입력값을 서버 값처럼 보이지 않게).
ok(await page.evaluate(() => {
  const v = document.querySelector('[data-panel="review"]');
  const rows = [...(v.querySelector("[data-review-values]")?.querySelectorAll("tbody tr") || [])];
  const title = v.querySelector("[data-preview-title]")?.dataset.src;
  return rows.length > 0 && rows.every((r) => ["server", "input"].includes(r.dataset.src)) && ["server", "input"].includes(title)
    && (!!v.querySelector("[data-pkg-src]") || !v.querySelector("[data-pkgs]"));
}), "3 F2 미리보기: 승인할 값 표와 제목·요금제에 출처(서버 준비값·입력값) 표시");
const serverPkgs = await has(V + '[data-pkg-src="server"]');
ok(!serverPkgs || !(await page.evaluate(() => /월 총액/.test(document.querySelector('[data-panel="review"] [data-pkgs] thead')?.textContent || ""))), "3 F2·D2: 서버 요금제에는 기간(월)을 추정해 붙이지 않음" + (serverPkgs ? "" : " (서버 요금제 없음: 해당 없음)"));
await scenario("lost");
await page.click(V + "[data-agree]");
await page.click(V + '[data-act="submit"]');
await onStep("result");
await waitText(T + "[data-headline]", /접수 여부를 아직 확인하지 못했습니다/);
ok(!!(await has(T + '[data-act="recheck"]')) && !(await has(T + '[data-act="dup"]')), "3 KM-T07: 응답 유실 → 다시 제출 대신 확인만");
await page.click(T + '[data-act="recheck"]');

// 4 결과: 접수 확인, 다시 읽어도 실행 1건 + KM-T08 중복 요청
await waitText(T + "[data-headline]", /크몽 심사 접수를 확인했습니다/, 45000);
ok(await page.evaluate(() => (document.querySelector('[data-panel="review"] [data-effects]')?.textContent || "").length > 0), "4 승인 기록 표시");
ok(await page.evaluate(() => document.querySelector('[data-panel="result"] [data-line="receipt"]').classList.contains("is-ok")), "4 결과: 심사 접수 줄만 확인됨");
const started = () => text(T + "[data-started]");
// 결과 헤드라인이 이력보다 먼저 바뀔 수 있으므로, 실행 기록을 읽어 온 뒤에 기준값을 잡는다.
await waitText(T + "[data-started]", /[1-9]\d*건/, 15000);
const before = await started();
await page.click(T + '[data-act="reread"]');
await waitText(T + "[data-reread]", /다시 읽었습니다/);
ok((await started()) === before && before.includes("1건"), "4 결과: 다시 읽어도 실행 시작 기록 1건 그대로(AH-01)");
await scenario("duplicate");
await page.waitForSelector(T + '[data-act="dup"]');
await page.click(T + '[data-act="dup"]');
await waitText(T + "[data-dup]", /새로 제출하지 않았습니다/);
ok(((await text(T + "[data-dup]")) || "").includes("1건 → 1건"), "4 KM-T08: 같은 요청으로 확인, 실행 1건 그대로");
await scenario("normal");
await page.click("a.logo");
await page.waitForFunction(() => !document.getElementById("v-home").hidden && document.getElementById("ov-result")?.classList.contains("is-done"), undefined, { timeout: 15000 });
ok(((await text("#ov-result [data-ov-verdict]")) || "").includes("크몽 심사 접수를 확인했습니다") && ((await text("#ov-plan")) || "").includes("크몽 규격 확인 완료"), "5 홈으로 돌아오면 진행 절차에 다섯 단계 완료·결과가 한눈에 보임");
// 6 KM-T06 크몽 명시 거부: 서버가 결과를 정하므로 시연본(file:)에서만. 사유는 이력 항목의 reason_code로 표시(F1).
if (BASE.startsWith("file:")) {
  await page.click('#nav a[data-step="result"]');
  await onStep("result");
  await page.click(T + '[data-act="write"]');
  await onStep("basic");
  await page.fill(W + "#f-title", "처음 시작하는 보컬 일대일 레슨 (거부 시험)");
  await page.click(W + '[data-act="next-basic"]');
  await onStep("plan");
  await page.click(W + '[data-act="confirm"]');
  await page.waitForFunction(() => location.hash === "#/login" || location.hash === "#/review", undefined, { timeout: 15000 });
  if (await page.evaluate(() => location.hash === "#/login")) {
    await page.click(L + '[data-act="open"]');
    await page.waitForSelector(M + '[data-act="finish"]:not([disabled])', { timeout: 10000 });
    await page.click(M + '[data-act="finish"]');
    await onStep("review");
  }
  await scenario("rejected");
  await page.waitForSelector(V + "[data-agree]");
  await page.click(V + "[data-agree]");
  await page.click(V + '[data-act="submit"]');
  await onStep("result");
  await waitText(T + "[data-headline]", /크몽이 접수를 거부했습니다/, 45000);
  ok(await page.evaluate(() => document.querySelector('[data-panel="result"] [data-reason]')?.dataset.reasonCode === "VALIDATION_FAILED"), "6 KM-T06: 사유 코드 VALIDATION_FAILED를 이력 항목에서 읽어 표시");
  ok(((await text(T + "[data-reason]")) || "").includes("크몽 입력 규격에 맞지 않는 값"), "6 KM-T06: 사유 문구 표시");
  ok(((await text(T + '[data-line="content"]')) || "").includes("반영값으로 기록하지 않음"), "6 KM-T06: 거부된 내용은 반영값으로 기록하지 않음");
  await scenario("normal");
}
console.log("ALL PASSED");
await task.finish({ keep: [] });
