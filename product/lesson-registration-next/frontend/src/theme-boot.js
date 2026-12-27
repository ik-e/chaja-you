// 어두운 화면을 고른 사람에게 흰 바탕이 번쩍이지 않도록, 모듈보다 먼저 스타일 앞에서 돈다. 판단 규칙의 원본은 core/theme.js다.
{
  let kept = null;
  try { kept = window.localStorage.getItem('cju.theme'); } catch { /* 읽지 못하면 밝게 연다 */ }
  const dark = kept === 'dark' || (kept === 'system' && matchMedia('(prefers-color-scheme: dark)').matches);
  document.documentElement.dataset.theme = dark ? 'dark' : 'light';
}
