import { platformName, titleOf } from '../../core/lesson-list.js';
import { watchWork } from '../../core/work-state.js';
import { linkButton } from '../button.js';
import { el } from '../dom.js';

const DOES = { CREATE: (names) => `${names}에 등록`, UPDATE: (names) => `${names} 등록물 수정`, DELETE: (names) => `${names} 등록물 삭제` };
const STATES = { accepted: ['접수됨', 'accent'], running: ['실행 중', 'accent'], settling: ['결과 정리 중', 'accent'], lost: ['지금 상태 확인 못함', 'idle'] };

/**
 * FN-WORK-10. 이 탭이 아는 업무 가운데 끝나지 않은 것을 레슨 목록 위에 보인다. 업무가 없으면 element가 null이다.
 * 결과를 본 것으로 치는 일은 결과 화면의 몫이라, 끝난 업무는 줄만 치우고 기록은 남긴다(상단의 진행 중 업무 링크로 본다).
 */
export function createWorksNow({ api, desk, toast, lessons, names }) {
  if (desk.works.length === 0) return { element: null, dispose() {} };
  const titles = new Map(lessons.map((l) => [l.lesson_id, titleOf(l)])); const heading = el('h3'); const element = el('section', { class: 'works-now', 'aria-label': '진행 중인 업무' }, heading); const watches = []; const rows = new Set();
  const count = () => { heading.textContent = `진행 중인 업무 ${rows.size}건`; element.hidden = rows.size === 0; };
  function addRow({ id, operation, targets }) {
    const ids = [...new Set(targets.map((t) => t.lesson_id))]; const title = `${titles.get(ids[0]) ?? '(삭제된 레슨)'}${ids.length > 1 ? ` 외 ${ids.length - 1}개` : ''}`;
    const badge = el('span', { role: 'status' }); const link = linkButton('', { grade: 'tertiary', href: `#/works/${id}` });
    const row = el('div', { class: 'works-now__row' }, el('span', { class: 'works-now__main' }, el('strong', {}, title), el('span', { class: 'ui-sub' }, DOES[operation]([...new Set(targets.map((t) => platformName(names, t.platform_id)))].join('·')))), badge, link);
    // 요소를 바꾸지 않고 글자만 고쳐, 상태가 바뀌어도 버튼의 초점을 잃지 않게 한다.
    function draw(text, tone, login = false) {
      if (badge.textContent === text) return; badge.textContent = text; badge.className = `ui-badge ui-badge--${tone}`;
      const label = login ? '이어서 하기' : '진행 상태 보기'; link.textContent = label; link.className = `ui-btn ui-btn--${login ? 'primary' : 'tertiary'}`; link.setAttribute('aria-label', `${label}: ${title}`);
    }
    function remove() { const focused = row.contains(document.activeElement); row.remove(); rows.delete(row); count(); if (focused) (element.querySelector('a') ?? document.querySelector('.app-works'))?.focus(); }
    let known = false; draw('상태 확인 중', 'idle'); rows.add(row); element.append(row);
    const watch = watchWork({ call: api.call, workId: id, onChange({ phase, interaction }) {
      if (phase === 'ended' || phase === 'gone') { watch.stop(); remove(); if (phase === 'gone') desk.seen(id); else if (known) toast.show(`${title}: 업무가 끝났습니다. ‘진행 중 업무’에서 결과를 확인해 주세요.`); return; }
      known = true; if (phase === 'login') draw(`${platformName(names, interaction.platform_id)} 로그인 필요`, 'warn', true); else draw(...STATES[phase]);
    } });
    watches.push(watch);
  }
  desk.works.forEach(addRow); count();
  return { element, dispose() { watches.forEach((w) => w.stop()); } };
}
