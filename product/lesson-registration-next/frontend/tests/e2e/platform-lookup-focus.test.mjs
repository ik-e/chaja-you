import assert from 'node:assert/strict';
import test from 'node:test';
import { appSuite } from '../support/gallery-suite.mjs';
import { SUPPORTED, sampleLessons, sampleListings } from '../support/sample-lessons.mjs';

appSuite('Platform list focus across asynchronous lookup refresh', (t, {page, start, seen, until, called, text}) => {
  async function begin() {
    for (const p of t.server.state.platforms) p.operations={...SUPPORTED};
    await start('#/settings',{lessons:sampleLessons()});await seen('.switch');
    t.server.state.works.listings=sampleListings();t.server.state.works.hold='running';
    await page.run(()=>location.hash='#/platforms/1');
    await seen('.platform-list a');await until('lookup running',async()=>called('W04')>0);
  }
  async function finish() {
    const before=called('L02');t.server.state.works.hold=null;
    await until('lookup result',async()=>/방금 조회한 결과/.test(await text('.app-main')));
    await until('linked list refresh',async()=>called('L02')>before);
    await page.run(()=>new Promise(resolve=>setTimeout(resolve,350)));
    assert.deepEqual(t.server.contractErrors,[]);assert.deepEqual(page.errors,[]);
  }
  test('focused platform anchor is restored and native next Tab remains the next platform',async()=>{
    await begin();await page.run(()=>document.querySelector('.platform-list a[href="#/platforms/2"]').focus());
    await finish();assert.equal(await page.run(()=>document.activeElement.getAttribute('href')),'#/platforms/2');
    await page.key('Tab');assert.equal(await page.run(()=>document.activeElement.getAttribute('href')),'#/platforms/3');
  });
  test('platform refresh does not steal focus from an unrelated header control',async()=>{
    await begin();await page.run(()=>{const b=[...document.querySelectorAll('.app-bar button')].find(e=>e.checkVisibility()&&!e.disabled);b.focus();b.dataset.focusWitness='yes';});
    await finish();assert.equal(await page.run(()=>document.activeElement.dataset.focusWitness),'yes');
  });
});
