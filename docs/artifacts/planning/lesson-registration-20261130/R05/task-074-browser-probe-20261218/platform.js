// Only the self-contained, loopback test page is supported.
const config = globalThis.TASK074;

function pageValue(name, root = document) {
  return root.querySelector('[data-field="' + name + '"]')?.textContent;
}

async function sendForm(path, values = {}) {
  const form = [...document.forms].find(item => item.action === location.origin + path);
  if (!form || form.method !== "post") throw new Error("FORM_UNKNOWN");
  const data = new FormData(form);
  for (const [key, value] of Object.entries(values)) {
    if (!data.has(key)) throw new Error("FIELD_UNKNOWN");
    data.set(key, value);
  }
  return fetch(form.action, {
    method: "POST",
    body: data,
    credentials: "same-origin",
    redirect: "follow",
    cache: "no-store",
  });
}

async function execute(message) {
  if (location.origin !== config.platform) throw new Error("ORIGIN");
  if (message.kind === "fixture_login") {
    if (location.pathname !== "/login") throw new Error("LOGIN_PAGE");
    const response = await sendForm("/login", message.values);
    const observed = new DOMParser().parseFromString(await response.text(), "text/html");
    return {account: pageValue("account_ref", observed)};
  }

  const job = message.job;
  if (pageValue("account_ref") !== job.account ||
      pageValue("slot_ref") !== job.slot) throw new Error("TARGET");
  if (message.kind === "read") {
    if (location.pathname !== "/slots/" + encodeURIComponent(job.slot)) throw new Error("READ_PATH");
    return {
      match: pageValue("state") === "mock_submitted" &&
        pageValue("payload") === job.payload && pageValue("receipt_count") === "1",
      count: Number(pageValue("receipt_count")),
    };
  }

  if (message.kind !== "write" || !/^\/work\/w-[a-f0-9]+$/.test(job.path) ||
      location.pathname !== job.path || document.body.dataset.page !== "work") {
    throw new Error("WRITE_PATH");
  }
  const saved = await sendForm(job.path + "/values", {payload: job.payload});
  if (!saved.ok || saved.url !== location.href) throw new Error("INPUT_UNCONFIRMED");
  const observed = new DOMParser().parseFromString(await saved.text(), "text/html");
  if (pageValue("payload", observed) !== job.payload ||
      pageValue("account_ref", observed) !== job.account ||
      pageValue("slot_ref", observed) !== job.slot) throw new Error("INPUT_UNCONFIRMED");

  try {
    const submitted = await sendForm(job.path + "/submit");
    const result = new DOMParser().parseFromString(await submitted.text(), "text/html");
    return {ack: submitted.ok && pageValue("state", result) === "mock_submitted"};
  } catch {
    return {ack: false};
  }
}

chrome.runtime.onMessage.addListener((message, _sender, reply) => {
  execute(message).then(reply, () => reply({error: "OBSERVATION_UNKNOWN"}));
  return true;
});
