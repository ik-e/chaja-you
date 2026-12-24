import { isFilled } from './lesson-schema.js';

/** 처음부터 보이는 입력 항목만 센다(계획안 8.3). '더 적기'에 접어 둔 항목은 세지 않는다. 저장이나 등록 조건이 아니다. */
export function countProgress({ lesson, packages, profile, credentials, contacts, faq }, files) {
  const pack = (p) => {
    const place = p.places[0];
    const where = place.mode === 'ONLINE' ? [isFilled(place.online)] : [place.venue !== '', isFilled(place.region), place.visibility !== ''];
    return [isFilled(p.title), p.undecided || isFilled(p.count), isFilled(p.amount), p.unit !== '', isFilled(p.minutes), p.noMax || isFilled(p.min) || isFilled(p.max), place.mode !== '', ...where, p.places.some((x) => x.times.length > 0)];
  };
  const sections = [
    [isFilled(lesson.title), isFilled(lesson.summary), isFilled(lesson.description), lesson.keywords.length > 0],
    packages.flatMap(pack),
    [isFilled(profile.activity_name), isFilled(profile.headline), credentials.some((c) => isFilled(c.type) && isFilled(c.description)), contacts.some((c) => isFilled(c.value)), faq.some((f) => isFilled(f.question) && isFilled(f.answer)), isFilled(lesson.notice)],
    [files > 0],
  ].map((marks) => ({ done: marks.filter(Boolean).length, total: marks.length }));
  const done = sections.reduce((n, s) => n + s.done, 0); const total = sections.reduce((n, s) => n + s.total, 0);
  return { done, total, sections, percent: done === total ? 100 : Math.min(99, Math.round((done / total) * 100)) };
}
