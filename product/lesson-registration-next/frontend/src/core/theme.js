export const THEME_KEY = 'cju.theme';
export const THEMES = Object.freeze([['light', '밝게'], ['dark', '어둡게'], ['system', '기기 설정 따르기']].map(([id, name]) => Object.freeze({ id, name })));

/**
 * 화면 밝기(FN-COM-07). target은 dataset을 가진 대상(보통 documentElement), device는 기기의 어두운 화면 설정을 알려 주는 MediaQueryList다.
 * 기억한 값이 없거나 읽지 못하면 밝게 연다. 같은 판단을 theme-boot.js가 첫 그림 전에 한 번 하므로 함께 고친다.
 */
export function createTheme({ target, storage, device }) {
  const load = () => { try { return THEMES.find((t) => t.id === storage.getItem(THEME_KEY))?.id ?? 'light'; } catch { return 'light'; } };
  const watchers = [];
  let choice = load();
  const isDark = () => choice === 'dark' || (choice === 'system' && device.matches);
  const apply = () => { target.dataset.theme = isDark() ? 'dark' : 'light'; watchers.forEach((f) => f()); };
  device.addEventListener('change', apply);
  apply();
  return {
    get choice() { return choice; },
    get dark() { return isDark(); },
    /** 저장소가 막힌 브라우저에서는 false를 돌려주고 이 화면에서만 적용한다. */
    choose(next) { choice = next; apply(); try { storage.setItem(THEME_KEY, next); return true; } catch { return false; } },
    watch(f) { watchers.push(f); },
  };
}
