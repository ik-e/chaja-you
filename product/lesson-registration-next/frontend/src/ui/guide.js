import { el } from './dom.js';

// SCR-016 화면별 고정 문구. 승인 효과, 되돌릴 수 없음, 오류는 여기에만 두지 않는다.
const GUIDES = {
  settings: {
    now: ['로그인 정보 보관 여부를 확인합니다.'],
    tips: ['공용 PC에서는 작업이 끝나면 로그아웃하세요.', '상태를 매일 자동으로 확인하려면 보관을 켜세요.'],
    notes: ['보관을 꺼도 등록과 수정은 할 수 있습니다. 그때마다 플랫폼에 직접 로그인합니다.', '탈퇴해도 플랫폼에 올린 등록물은 지워지지 않습니다.'],
  },
};
const box = (title, list, items, now = false) => el('section', { class: `guide-box ${now ? 'guide-box--now' : ''}` }, el('h3', {}, title), el(list, {}, items.map((x) => el('li', {}, x))));

export function guideContent(id) {
  const { now, tips, notes } = GUIDES[id];
  return [box('지금 할 일', 'ol', now, true), box('추천', 'ul', tips), box('알아 두세요', 'ul', notes)];
}
