const ROUTES = new Map([['', 'entry'], ['/', 'home'], ['/lessons', 'lessons'], ['/lessons/new', 'lesson-new'], ['/work', 'work'], ['/work/review', 'review'], ['/platforms', 'platforms'], ['/settings', 'settings'], ['/settings/privacy-consent', 'privacy-consent']]);
const LESSON = /^#\/lessons\/([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})$/i;
const PLATFORM = /^#\/platforms\/([1-9]\d{0,15})$/;
const MEMBERSHIP = /^#\/work\/service\/([1-9]\d{0,15})(?:\/([1-9]\d{0,15}))?$/;
const WORK = /^#\/works\/([1-9]\d{0,15})$/;

/** 'entry'는 로그인과 레슨 수로 첫 화면을 정하는 주소다. 모르는 주소도 여기로 보낸다. 'home'은 로고로 온보딩을 다시 볼 때다. */
export const parseRoute = (hash) => (LESSON.test(hash) ? 'lesson' : platformIdOf(hash) !== null ? 'platform' : workIdOf(hash) !== null ? 'works' : membershipIdOf(hash) !== null ? 'membership' : ROUTES.get(hash.replace(/^#/, '')) ?? 'entry');
export const lessonIdOf = (hash) => LESSON.exec(hash)?.[1] ?? null;
const idOf = (pattern, hash) => { const id = Number(pattern.exec(hash)?.[1] ?? NaN); return Number.isSafeInteger(id) ? id : null; };
export const platformIdOf = (hash) => idOf(PLATFORM, hash);
export const workIdOf = (hash) => idOf(WORK, hash);

export const membershipIdOf = (hash) => idOf(MEMBERSHIP, hash);
export const membershipWorkIdOf = (hash) => {const id=Number(MEMBERSHIP.exec(hash)?.[2]??NaN);return Number.isSafeInteger(id)?id:null;};
