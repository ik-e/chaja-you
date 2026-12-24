const configuration = globalThis.TASK074;
const fixture = globalThis.TASK074_FIXTURE;

async function fixtureLogin() {
  const self = await chrome.tabs.getCurrent();
  const loginUrl = configuration.platform + "/login";
  const login = await chrome.tabs.create({url: loginUrl, active: true});
  try {
    for (let attempt = 0; attempt < 80; attempt += 1) {
      const current = await chrome.tabs.get(login.id);
      if (current.status === "complete" && current.url === loginUrl) {
        const response = await chrome.tabs.sendMessage(login.id, {
          kind: "fixture_login",
          values: {username: fixture.account, password: fixture.password},
        });
        if (response.account !== fixture.account) throw new Error("SYNTHETIC_LOGIN_FAILED");
        return;
      }
      await new Promise(resolve => setTimeout(resolve, 50));
    }
    throw new Error("SYNTHETIC_LOGIN_TIMEOUT");
  } finally {
    await chrome.tabs.update(self.id, {active: true});
    await chrome.tabs.remove(login.id);
  }
}

async function test() {
  const result = {};
  try {
    await fixtureLogin();
    for (const {id, reconnect} of fixture.jobs) {
      result[id] = [await chrome.runtime.sendMessage({id})];
      if (reconnect) {
        // A distinct control request and new browser tab after the lost response.
        result[id].push(await chrome.runtime.sendMessage({id}));
      }
    }
  } catch (error) {
    result.error = String(error.message);
  }
  document.querySelector("#status").textContent = result.error || "DONE";
  await fetch(configuration.control + "/fixture-complete", {
    method: "POST", credentials: "omit",
    headers: {"Content-Type": "application/json"}, body: JSON.stringify(result),
  });
}

test();
