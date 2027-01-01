import { checkedAt, clock, failureOf, fieldText } from '../../core/observation.js';
import { button, linkButton } from '../button.js';
import { el, externalUrl } from '../dom.js';
import { openModal } from '../modal.js';

export const NO_TITLE = '제목을 확인하지 못함';
export const SOOMGO_QUOTE_MANAGEMENT = 'https://soomgo.com/mypage/quote-template';
export const isSoomgoQuote = url => /^https:\/\/api\.soomgo\.com\/v2\/quote\/bookmarks\/[1-9][0-9]*$/.test(url);
export const isSoomgoProfile = url => /^https:\/\/soomgo\.com\/profile\/users\/[1-9][0-9]*(?:\?from=my_info_preview)?$/.test(url);
/** 플랫폼의 등록물을 새 탭에서 연다. 주소가 http(s)가 아니면 글자로만 보인다. */
export function listingLink(url) {
  const href = isSoomgoQuote(url) ? SOOMGO_QUOTE_MANAGEMENT : /^https?:\/\/api\.soomgo\.com(?:\/|$)/.test(url) ? null : externalUrl(url);
  return href ? el('a', { class: 'ui-btn ui-btn--link', href, target: '_blank', rel: 'noopener noreferrer' }, isSoomgoQuote(url) ? '견적 관리 열기 ↗' : '등록물 열기 ↗') : el('span', { class: 'ui-sub' }, `열 수 없는 주소: ${url}`);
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
  if (isSoomgoQuote(url)) return {href:SOOMGO_QUOTE_MANAGEMENT,kind:'soomgo_quote'};
  if (/^https?:\/\/api\.soomgo\.com(?:\/|$)/.test(url)) return null;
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
  const label = dest.kind==='soomgo_quote' ? '견적 관리 열기 ↗' : platformName === '숨고' ? '프로필 열기 ↗' : platformName === '프람피' && dest.kind === 'edit' ? '커리큘럼 편집 열기 ↗' : ['힙합플레이야','힙합LE','뮬'].includes(platformName) ? '게시글 열기 ↗' : dest.kind === 'edit' ? '편집 페이지 열기 ↗' : '등록물 열기 ↗';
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
    const observed = f.value === 'quote_template_exists' ? {...f,value:'견적 확인됨'} : f.value === 'registered' ? {...f,value:'등록 확인됨'} : f;
    return [[isSoomgoQuote(url) ? '견적 확인 상태' : TARGET_FIELDS[platformName], 'registration_status', observed]];
  }
  // An unrecognised platform gets only genuinely observed values, not a Kmong status template.
  return [['심사 상태','review',o.review],['수강 요청','student_requests',o.student_requests]].filter(([, ,f]) => f && f.state === 'present');
}
/** 저장된 목록과 조회 결과가 공유하는 카드. 연결된 레슨만 수정/삭제할 수 있다. */
export function listingCard(x, { platformName, onImport, onUpdate, onDelete, onRecheck, showActions = false, issue = null, note = null, locked = false, canNavigate = true } = {}) {
  const o = x.observation; const failure = o && failureText(o);
  const missing = x.missing || o?.registration_status?.state === 'absent'; const unsafe = missing || x.conflict || locked;
  const value = (name, f) => [fieldText(name, f), f.changed && el('b', { class: 'ui-badge ui-badge--accent' }, '직전 확인과 달라짐'), f.observed_at && el('span', { class: 'ui-sub' }, clock(f.observed_at))];
  const rows = [['연결된 레슨', x.connectionUnknown ? el('span',{class:'ui-sub'},'확인 필요') : x.lessonId ? el('span', {}, x.lessonTitle ?? '연결됨') : el('span', { class:'ui-sub' }, '—')], ...listingFields(platformName, x.url, o).map(([label,name,field]) => [label,value(name,field)])];
  return el('article', { class: 'ui-card listing' }, el('div', { class: 'ui-row listing__head' }, el('h2', {}, x.title ?? NO_TITLE), (x.targetKind==='soomgo_quote'||isSoomgoQuote(x.url)) && el('span',{class:'ui-badge ui-badge--outline'},'자주 쓰는 견적'), (x.targetKind==='soomgo_public_profile'||isSoomgoProfile(x.url)) && el('span',{class:'ui-badge ui-badge--outline'},'공개 프로필'), missing && el('span', { class: 'ui-badge ui-badge--warn' }, '외부 등록물 없음'), el('span', { class: 'ui-push' }), !missing && !x.conflict && observedLink(x, platformName)),
    failure && el('div', { class: 'ui-alert ui-alert--warn' }, failure), el('dl', { class: 'facts' }, rows.flatMap(([name, v]) => [el('dt', {}, name), el('dd', {}, v)])), !o && el('p', { class: 'ui-sub' }, '아직 상태를 조회하지 않았습니다.'), issue && el('p', {class:'ui-sub'}, issue), note,
    showActions && el('div',{class:'listing__actions'},
      x.lessonId ? (canNavigate && !x.conflict ? linkButton('레슨으로 이동',{grade:'secondary',href:`#/lessons/${encodeURIComponent(x.lessonId)}`}) : button('레슨으로 이동',{grade:'secondary',disabled:true})) : button('불러오기',{grade:'secondary',disabled:unsafe || !onImport,onClick:event=>{
        if (!onImport) return;
        if (platformName !== '크몽' && !isSoomgoQuote(x.url)) return onImport(event);
        const by=event.currentTarget;
        if(by.dataset.importNotice==='open')return;
        by.dataset.importNotice='open';
        openModal({title:'불러오기 주의사항',focusCancel:true,
          body:[el('p',{},isSoomgoQuote(x.url)?'견적 제목·설명·금액·금액 방식만 가져옵니다. 첨부파일 원본은 가져오기 검증이 되지 않았습니다.':'대표·상세 이미지는 확인된 파일만 가져옵니다. 영상 원본 파일은 불러올 수 없습니다. 확인된 영상 주소만 유지될 수 있으며, 가져오지 못한 자료는 직접 추가해 주세요.')],
          actions:[{label:'취소',grade:'secondary',cancel:true},{label:'불러오기',grade:'primary',onClick:m=>m.close('done')}],
          onClose:result=>{delete by.dataset.importNotice;if(result==='done'&&by.isConnected&&!by.disabled)onImport({currentTarget:by});}});
      }}),
      el('div',{class:'listing__actions-right'},onRecheck?button('등록물 존재 확인',{grade:'tertiary',disabled:locked||x.conflict||!x.lessonId,onClick:onRecheck}):button('수정',{grade:'tertiary',disabled:unsafe || !x.hasLatest || !onUpdate,onClick:onUpdate}),
        button('외부 등록물 삭제',{grade:'danger-entry',disabled:unsafe || Boolean(onRecheck) || !onDelete || isSoomgoProfile(x.url),onClick:isSoomgoProfile(x.url)?null:onDelete}))),
    showActions && missing && el('p',{class:'ui-sub'},'외부 등록물이 없어 수정·삭제할 수 없습니다.'),
    showActions && x.lessonId && !x.hasLatest && el('p',{class:'ui-sub'},'수정하려면 레슨을 먼저 저장해 주세요.'));
}
