const ROUTES = new Map([['', 'entry'], ['/', 'home'], ['/lessons', 'lessons'], ['/lessons/new', 'lesson-new'], ['/platforms', 'platforms'], ['/settings', 'settings']]);

/** 'entry'는 로그인과 레슨 수로 첫 화면을 정하는 주소다. 모르는 주소도 여기로 보낸다. 'home'은 로고로 온보딩을 다시 볼 때다. */
export const parseRoute = (hash) => ROUTES.get(hash.replace(/^#/, '')) ?? 'entry';
