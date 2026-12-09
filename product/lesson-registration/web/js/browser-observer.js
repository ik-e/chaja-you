/** Local MOCK demo: view backend automation frames without sending browser input. */
const LOCAL_HOSTS = new Set(["127.0.0.1", "localhost", "::1", "[::1]"]);

export function createBrowserObserver() {
  let root = null, socket = null, retry = null, workId = null, enabled = false, canvas = null, status = null;
  const local = LOCAL_HOSTS.has(location.hostname);

  function stopSocket() {
    clearTimeout(retry); retry = null;
    const current = socket; socket = null;
    if (current && current.readyState < WebSocket.CLOSING) current.close(1000, "viewer closed");
  }

  function showMessage(message) {
    if (status) status.textContent = message;
  }

  function connect() {
    if (!root || !enabled || socket || retry || !workId) return;
    showMessage("백엔드 브라우저 실행을 기다리는 중입니다…");
    const url = new URL("/remote/viewer/observe", location.origin);
    url.protocol = location.protocol === "https:" ? "wss:" : "ws:";
    const current = new WebSocket(url);
    socket = current;
    current.onopen = () => current.send(JSON.stringify({ t: "observe", work_id: workId }));
    current.onmessage = (event) => {
      if (socket !== current || !enabled) return;
      let message;
      try { message = JSON.parse(event.data); } catch { return; }
      if (message.t === "status") {
        showMessage(message.state === "observing" ? "백엔드 자동화 브라우저에 연결됨 · 읽기 전용"
          : message.state === "unavailable" ? "이번 실행의 브라우저 화면을 사용할 수 없습니다."
            : "백엔드 브라우저 실행을 기다리는 중입니다…");
      } else if (message.t === "frame" && typeof message.data === "string") {
        const image = new Image();
        image.onload = () => {
          if (canvas && enabled && socket === current) {
            canvas.width = message.w || image.naturalWidth;
            canvas.height = message.h || image.naturalHeight;
            canvas.getContext("2d").drawImage(image, 0, 0, canvas.width, canvas.height);
            showMessage("백엔드 자동화 브라우저 화면 · 읽기 전용 · 녹화하지 않음");
          }
        };
        image.src = `data:image/jpeg;base64,${message.data}`;
      }
    };
    current.onerror = () => current.close();
    current.onclose = () => {
      if (socket !== current) return;
      socket = null;
      if (enabled) retry = setTimeout(() => { retry = null; connect(); }, 800);
    };
  }

  function mount(container) {
    root = container;
    if (!local) { root.hidden = true; return; }
    root.innerHTML = `<div class="cj-observer-heading"><h3>백엔드 자동화 브라우저 · MOCK</h3><button type="button" class="p-btn cj-observer-toggle" data-observer-toggle aria-expanded="false">크게 보기</button></div><p class="p-fine" data-observer-status aria-live="polite">실행 중인 화면만 표시합니다. 읽기 전용이며 저장하지 않습니다.</p><canvas class="cj-automation-viewer" aria-label="백엔드 자동화 브라우저 화면(읽기 전용)"></canvas>`;
    canvas = root.querySelector("canvas");
    status = root.querySelector("[data-observer-status]");
    const toggle = root.querySelector("[data-observer-toggle]");
    toggle?.addEventListener("click", () => {
      const expanded = root.classList.toggle("is-expanded");
      toggle.setAttribute("aria-expanded", String(expanded));
      toggle.textContent = expanded ? "작게 보기" : "크게 보기";
    });
  }

  function update(nextWorkId, active, completed) {
    if (!local || !root) return;
    const nextId = active && typeof nextWorkId === "string" ? nextWorkId : null;
    if (nextId !== workId) stopSocket();
    workId = nextId;
    enabled = !!workId && active;
    if (!enabled) {
      stopSocket();
      if (canvas) canvas.width = canvas.height = 0;
      showMessage(completed ? "백엔드 브라우저 관찰이 끝났습니다. 위 실행 결과를 확인해 주세요."
        : "제출 실행 중에 백엔드 브라우저 화면이 표시됩니다.");
      return;
    }
    if (!socket && !retry) connect();
  }

  return {
    mount,
    update,
    close() { enabled = false; stopSocket(); if (canvas) canvas.width = canvas.height = 0; },
  };
}
