import { loadConfig } from "./config.js";
import { createApi } from "./api.js";
import { createRouter } from "./router.js";
import { createProgress } from "./progress.js";
import { createLessonSession } from "./lessons.js";
import { createWorkSession } from "./works.js";
import { createAuthSession } from "./auth.js";
import { stages } from "./stages.js";
import { toast } from "./ui.js";

const config = loadConfig();
const api = createApi(config);
const progress = createProgress();

const ctx = { config, api, progress, toast, lesson: createLessonSession(api), works: createWorkSession(api), auth: createAuthSession(api), go: (s) => router.go(s) };

const router = createRouter({
  progress,
  unlockAll: config.unlockAll,
  onEnter: (stage, body) => stages[stage].mount(body, ctx),
  onLeave: (stage) => stages[stage].unmount?.(),
  onLocked: (_stage, reason) => toast(reason),
});
progress.onChange(() => router.refresh());

// 상단 연결 표시: 화면을 연 직후 한 번 확인한다.
(async () => {
  const badge = document.getElementById("conn-badge");
  const res = await api.ping();
  badge.dataset.state = res.ok ? "up" : "down";
  badge.textContent = res.ok ? "서버 연결됨" : "서버 연결 안 됨";
})();

router.start();
