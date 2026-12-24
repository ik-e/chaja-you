importScripts("config.js");
const config = globalThis.TASK074;

// A new disposable profile loads the harness after the extension is installed.
chrome.runtime.onInstalled.addListener(() => {
  chrome.tabs.create({url: chrome.runtime.getURL("runner.html"), active: true});
});

async function control(path, payload) {
  const response = await fetch(config.control + path, {
    method: "POST",
    credentials: "omit",
    redirect: "error",
    cache: "no-store",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error("CONTROL");
  return response.json();
}

function sameJob(left, right) {
  return ["id", "account", "slot", "path", "payload"].every(key => left[key] === right[key]);
}

async function withBackgroundTab(url, message) {
  const [foreground] = await chrome.tabs.query({active: true, currentWindow: true});
  const tab = await chrome.tabs.create({url, active: false});
  try {
    for (let attempt = 0; attempt < 80; attempt += 1) {
      const loaded = await chrome.tabs.get(tab.id);
      if (loaded.status === "complete") {
        const [stillForeground] = await chrome.tabs.query({active: true, currentWindow: true});
        if (loaded.url !== url || loaded.active || stillForeground?.id !== foreground?.id) {
          throw new Error("TAB_CONTEXT");
        }
        // Reads can wait for the listener. A write is sent at most once.
        return {background: true, observed: await chrome.tabs.sendMessage(tab.id, message)};
      }
      await new Promise(resolve => setTimeout(resolve, 50));
    }
    throw new Error("TAB_TIMEOUT");
  } finally {
    await chrome.tabs.remove(tab.id);
  }
}

async function reconcile(job) {
  const {observed, background} = await withBackgroundTab(
    config.platform + "/slots/" + encodeURIComponent(job.slot), {kind: "read", job}
  );
  const effect = observed.match ? "CONFIRMED" : "UNKNOWN";
  try {
    await control("/effect", {id: job.id, path: "READ_ONLY", effect});
  } catch {
    // Retain the local state so that a later signal still takes the read-only branch.
  }
  return {state: "READ_ONLY_" + effect, background};
}

async function run(jobId) {
  const job = await control("/job", {id: jobId});
  if (job.id !== jobId || job.origin !== config.platform ||
      !/^\/work\/w-[a-f0-9]+$/.test(job.path)) throw new Error("JOB_SCOPE");
  const key = "task:" + job.id;
  const previous = (await chrome.storage.local.get(key))[key];
  if (previous) {
    if (!sameJob(previous, job)) throw new Error("JOB_CHANGED");
    return reconcile(previous);
  }

  try {
    const permit = await control("/permit", {id: job.id});
    if (!permit.approved || !sameJob(permit.job, job) ||
        permit.job.origin !== config.platform) return {state: "APPROVAL_UNKNOWN"};
  } catch {
    return {state: "APPROVAL_UNKNOWN"};
  }

  // Persist before touching the form. Any repeat of this job goes to read-back.
  await chrome.storage.local.set({[key]: job});
  const wrote = await withBackgroundTab(config.platform + job.path, {kind: "write", job});
  if (!wrote.observed.ack) return {state: "RESULT_UNKNOWN", background: wrote.background};
  const {observed} = await withBackgroundTab(
    config.platform + "/slots/" + encodeURIComponent(job.slot), {kind: "read", job}
  );
  const effect = observed.match ? "CONFIRMED" : "UNKNOWN";
  try {
    await control("/effect", {id: job.id, path: "AFTER_WRITE", effect});
  } catch {
    return {state: "REPORT_ACK_UNKNOWN", background: wrote.background};
  }
  return {state: effect, background: wrote.background};
}

let busy = false;
chrome.runtime.onMessage.addListener((message, sender, reply) => {
  if (sender.url !== chrome.runtime.getURL("runner.html") || busy) {
    reply({state: "DENIED"});
    return;
  }
  busy = true;
  run(message.id).then(reply, () => reply({state: "OBSERVATION_UNKNOWN"}))
    .finally(() => { busy = false; });
  return true;
});
