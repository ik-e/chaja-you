import assert from 'node:assert/strict';
import test from 'node:test';
import {appSuite} from '../support/gallery-suite.mjs';
import {SUPPORTED, lesson, uuid, observed} from '../support/sample-lessons.mjs';

appSuite('HipHopPlaya fresh UPDATE observation', (t,{page,start,seen,until,text,called,at})=>{
  const click=(label,where)=>page.run((label,where)=>{
    const b=[...document.querySelectorAll(where+' button')].find(b=>b.checkVisibility()&&!b.disabled&&b.textContent.trim()===label);
    if(!b)throw Error(label);b.click();
  },label,where);
  const sent=id=>t.server.calls.filter(c=>c.id===id).map(c=>JSON.parse(c.body||'{}'));
  test('W01 receives exact linked Playa detail observation; explicit retry refreshes W02 before W01',async()=>{
    const platform={platform_id:4,name:'\ud799\ud569\ud50c\ub808\uc774\uc57c',operations:{...SUPPORTED,IMPORT:'unsupported'}};
    t.server.state.platforms.push(platform);
    try{
      const url='https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id=314';
      const a={lesson:{title:'Fixture lesson',description:'Updated body',keywords:['\ud64d\ubcf4']}};
      const obs=observed();
      await start('#/settings',{lessons:[lesson(1,{latest:a,applied:[{platform_id:4,url,content:a}],observations:[{platform_id:4,url,...obs}]})]});
      await seen('.switch');
      t.server.state.works.listings[4]=[{url,title:'Fixture lesson',observation:obs}];
      t.server.state.works.prep.errors[4]=[{code:'EXTERNAL_OBSERVATION_INCOMPLETE',message:'External observed fields incomplete'}];
      await page.run(()=>{sessionStorage.setItem('cju.lookup-auth.4','confirmed');location.hash='#/platforms/4';});
      await until('refresh action',async()=>await page.run(()=>[...document.querySelectorAll('.app-foot button')].some(b=>b.checkVisibility()&&!b.disabled&&b.textContent.trim()==='\ub2e4\uc2dc \uc870\ud68c')));
      await click('\ub2e4\uc2dc \uc870\ud68c','.app-foot');
      await until('fresh listing',async()=>/\ubc29\uae08 \uc870\ud68c\ud55c \uacb0\uacfc/.test(await text('.app-main')));
      await seen('.pick .listing');
      await click('\uc218\uc815','.pick .listing');
      await until('editor',async()=>(await at()).endsWith(uuid(1)));
      await seen('.ed-section');
      await click('\ud50c\ub7ab\ud3fc \uc120\ud0dd','.app-foot');
      await seen('.targets');
      await click('1\uacf3 \uc900\ube44 \uac80\uc0ac','.app-foot');
      await until('W01',async()=>called('W01')===1);
      const queries=sent('W02');
      assert.deepEqual(queries,[{targets:[{platform_id:4}],allow_login:false},{targets:[{platform_id:4,lesson_id:uuid(1)}],allow_login:false}]);
      assert.deepEqual(sent('W01'),[{operation:'UPDATE',targets:[{lesson_id:uuid(1),platform_id:4,observation_work_id:101}]}]);
      await until('incomplete review',async()=>(await at()).endsWith('/work/review')&&(await text('.app-main')).includes('External observed fields incomplete'));
      // The first W02 is only seconds old. A cache age check alone is insufficient:
      // explicit re-prepare must not reuse its rejected observation.
      delete t.server.state.works.prep.errors[4];
      await click('다시 준비','.app-foot');
      await until('fresh W01 after W02',async()=>called('W01')===2);
      assert.deepEqual(sent('W02'),[...queries,{targets:[{platform_id:4,lesson_id:uuid(1)}],allow_login:true}]);
      assert.deepEqual(sent('W01')[1],{operation:'UPDATE',targets:[{lesson_id:uuid(1),platform_id:4,observation_work_id:102}]});
      assert.deepEqual(t.server.calls.filter(c=>['W01','W02'].includes(c.id)).map(c=>c.id),['W02','W02','W01','W02','W01']);
      assert.equal(called('W03'),0);
      assert.deepEqual(page.errors,[]);
      assert.deepEqual(t.server.contractErrors,[]);
    }finally{t.server.state.platforms.pop();}
  });
});
