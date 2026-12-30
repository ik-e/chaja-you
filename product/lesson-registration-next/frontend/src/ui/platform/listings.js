import { checkedAt, clock, failureOf, fieldText } from '../../core/observation.js';
import { button } from '../button.js';
import { el, externalUrl } from '../dom.js';
import { openModal } from '../modal.js';

export const NO_TITLE = '제목을 확인하지 못함';
/** 플랫폼의 등록물을 새 탭에서 연다. 주소가 http(s)가 아니면 글자로만 보인다. */
export function listingLink(url) {
  const href = externalUrl(url);
  return href ? el('a', { class: 'ui-btn ui-btn--link', href, target: '_blank', rel: 'noopener noreferrer' }, '등록물 열기 ↗') : el('span', { class: 'ui-sub' }, `열 수 없는 주소: ${url}`);
}
function failureText(o) {
  const failure = failureOf(o); if (!failure) return null; const checked = checkedAt(o);
  const what = failure.partial ? `최근 조회(${clock(failure.at)})에서 일부 항목을 확인하지 못했습니다.` : `최근 조회 실패 ${clock(failure.at)}.`;
  return `${what} ${checked ? `아래는 ${clock(checked)}에 확인한 값입니다.` : '아직 확인한 값이 없습니다.'}`;
}
/** 크몽 목록은 별도 심사값 대신 판매 상태에서 승인 전/판매중을 관측한다. */
export function listingReview(url, observation) {
  const review = observation?.review;
  if (review?.state === 'present') return review;
  const registered = observation?.registration_status;
  if (/^https:\/\/kmong\.com\/gig\/\d+$/.test(url) && registered?.state === 'present') {
    const value = registered.value === '판매중' ? '승인됨' : registered.value === '승인 전' ? '승인 전' : null;
    if (value) return { ...registered, value };
  }
  return /^https:\/\/kmong\.com\/gig\/\d+$/.test(url) && review?.state === 'unsupported' ? { state:'unknown' } : review ?? { state: 'unknown' };
}
/** canonical identity는 그대로 둔다. 소유 목록에서 관측된 크몽 편집 경로만 별도 표시 링크로 사용한다. */
export function listingDestination(url, observation) {
  const href = externalUrl(url); if (!href) return null;
  const match = /^https:\/\/kmong\.com\/gig\/(\d+)$/.exec(href);
  if (!match) return { href, kind: /^https:\/\/prompie\.com\/partners\/profile\/me\/lesson\/[a-z0-9]+\/$/.test(href) ? 'edit' : 'listing' };
  const review = listingReview(href, observation);
  const registration = observation?.registration_status;
  if (registration?.state === 'absent') return null;
  if (review.state === 'present' && review.value === '승인 전') return { href: `https://kmong.com/my-gigs/edit/${match[1]}`, kind: 'edit' };
  if (review.state === 'present' && ['승인','승인됨','심사완료','판매중'].includes(review.value)) return { href, kind: 'listing' };
  return null; // 승인 여부가 확인되지 않으면 공개 주소로 보내지 않는다.
}
function observedLink(x, platformName) {
  const dest = listingDestination(x.url, x.observation);
  if (!dest) return el('span', { class: 'ui-sub' }, '조회 후 등록물 열기');
  const label = platformName === '숨고' ? '프로필 열기 ↗' : platformName === '프람피' && dest.kind === 'edit' ? '커리큘럼 편집 열기 ↗' : ['힙합플레이야','힙합LE','뮬'].includes(platformName) ? '게시글 열기 ↗' : dest.kind === 'edit' ? '편집 페이지 열기 ↗' : '등록물 열기 ↗';
  return el('a', { class: 'ui-btn ui-btn--link', href: dest.href, target: '_blank', rel: 'noopener noreferrer' }, label);
}
// Source: Kmong list_roles reads the seller status; the remaining own-list readers
// expose only identity/title/registration (Soomgo public profile, Prompie curriculum,
// and Hiphop board posts). Mule own-list support is not observed in read_roles.
const TARGET_FIELDS = {'숨고':'프로필 확인 상태','프람피':'커리큘럼 확인 상태','힙합플레이야':'게시글 확인 상태','힙합LE':'게시글 확인 상태','뮬':'게시글 확인 상태'};
export function listingFields(platformName, url, observation) {
  const o = observation ?? {};
  if (platformName === '크몽' || /^https:\/\/kmong\.com\/gig\/\d+$/.test(url)) {
    const baseReview = listingReview(url,o);
    const review = ['unsupported','not_applicable'].includes(baseReview.state) ? {state:'unknown'} : baseReview;
    const fields = [[review.state !== 'present' && o.registration_status?.state === 'present' ? '판매 상태' : '심사 상태', 'review', review.state !== 'present' && o.registration_status?.state === 'present' ? o.registration_status : review]];
    // No list role reads student requests. Display only an actually observed count,
    // not legacy unknown placeholders masquerading as support.
    if (o.student_requests?.state === 'present') fields.push(['수강 요청','student_requests',o.student_requests]);
    return fields;
  }
  if (TARGET_FIELDS[platformName]) {
    const f = o.registration_status ?? {state:'unknown'};
    if (f.state === 'unsupported' || f.state === 'not_applicable') return [];
    const observed = f.value === 'registered' ? {...f,value:'등록 확인됨'} : f;
    return [[TARGET_FIELDS[platformName], 'registration_status', observed]];
  }
  // An unrecognised platform gets only genuinely observed values, not a Kmong status template.
  return [['심사 상태','review',o.review],['수강 요청','student_requests',o.student_requests]].filter(([, ,f]) => f && f.state === 'present');
}
/** 저장된 목록과 조회 결과가 공유하는 카드. 연결된 레슨만 수정/삭제할 수 있다. */
export function listingCard(x, { platformName, onImport, onUpdate, onDelete, showActions = false, issue = null, note = null, locked = false } = {}) {
  const o = x.observation; const failure = o && failureText(o);
  const missing = x.missing || o?.registration_status?.state === 'absent'; const unsafe = missing || x.conflict || locked;
  const value = (name, f) => [fieldText(name, f), f.changed && el('b', { class: 'ui-badge ui-badge--accent' }, '직전 확인과 달라짐'), f.observed_at && el('span', { class: 'ui-sub' }, clock(f.observed_at))];
  const rows = [['연결된 레슨', x.lessonId ? el('a', { class:'pick__lesson-link', href: `#/lessons/${encodeURIComponent(x.lessonId)}` }, x.lessonTitle ?? '레슨 열기') : el('span', { class:'ui-sub' }, '—')], ...listingFields(platformName, x.url, o).map(([label,name,field]) => [label,value(name,field)])];
  return el('article', { class: 'ui-card listing' }, el('div', { class: 'ui-row listing__head' }, el('h2', {}, x.title ?? NO_TITLE), missing && el('span', { class: 'ui-badge ui-badge--warn' }, '외부 등록물 없음'), el('span', { class: 'ui-push' }), !missing && !x.conflict && observedLink(x, platformName)),
    failure && el('div', { class: 'ui-alert ui-alert--warn' }, failure), el('dl', { class: 'facts' }, rows.flatMap(([name, v]) => [el('dt', {}, name), el('dd', {}, v)])), !o && el('p', { class: 'ui-sub' }, '아직 상태를 조회하지 않았습니다.'), issue && el('p', {class:'ui-sub'}, issue), note,
    showActions && el('div',{class:'listing__actions'},
      button(x.lessonId ? '외부 변경 불러오기' : '불러오기',{grade:'secondary',disabled:unsafe || !onImport,onClick:event=>{
        if (!onImport) return;
        if (platformName !== '크몽') return onImport(event);
        const by=event.currentTarget;
        if(by.dataset.importNotice==='open')return;
        by.dataset.importNotice='open';
        openModal({title:'불러오기 주의사항',focusCancel:true,
          body:[el('p',{},'대표·상세 이미지는 확인된 파일만 가져옵니다. 영상 원본 파일은 불러올 수 없습니다. 확인된 영상 주소만 유지될 수 있으며, 가져오지 못한 자료는 직접 추가해 주세요.')],
          actions:[{label:'취소',grade:'secondary',cancel:true},{label:'불러오기',grade:'primary',onClick:m=>m.close('done')}],
          onClose:result=>{delete by.dataset.importNotice;if(result==='done'&&by.isConnected&&!by.disabled)onImport({currentTarget:by});}});
      }}),
      el('div',{class:'listing__actions-right'},button('수정',{grade:'tertiary',disabled:unsafe || !x.hasLatest || !onUpdate,onClick:onUpdate}),
        button('외부 등록물 삭제',{grade:'danger-entry',disabled:unsafe || !onDelete,onClick:onDelete}))),
    showActions && missing && el('p',{class:'ui-sub'},'외부 등록물이 없어 수정·삭제할 수 없습니다.'),
    showActions && x.lessonId && !x.hasLatest && el('p',{class:'ui-sub'},'수정하려면 레슨을 먼저 저장해 주세요.'));
}
