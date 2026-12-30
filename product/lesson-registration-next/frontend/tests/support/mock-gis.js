// Google Identity Services의 대역. redirect 방식처럼 쿠키와 양식 값을 같게 넣어 login_uri로 보낸다.
{
  let options;
  window.google = { accounts: { id: {
    initialize: (o) => { options = o; window.mockGis = o; },
    prompt: () => { window.mockGisPrompted = true; },
    renderButton(host) {
      const form = Object.assign(document.createElement('form'), { method: 'post', action: options.login_uri });
      const field = (name, value) => Object.assign(document.createElement('input'), { type: 'hidden', name, value });
      const token = crypto.randomUUID();
      const submit = Object.assign(document.createElement('button'), { type: 'submit', textContent: 'Google로 로그인' });
      submit.style.cssText = 'width:300px;height:44px;border:1px solid;border-radius:12px;background:none;font-weight:700';
      form.append(field('credential', window.mockCredential ?? 'mock-credential'), field('g_csrf_token', token), submit);
      form.addEventListener('submit', () => { document.cookie = `g_csrf_token=${token}; path=/`; });
      host.replaceChildren(form);
    },
  } } };
}
