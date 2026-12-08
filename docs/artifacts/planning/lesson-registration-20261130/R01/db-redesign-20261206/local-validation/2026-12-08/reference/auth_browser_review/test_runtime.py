"""Real Chromium contexts + actual encrypted synthetic state + SQLite v07 facts.
NO navigation (environment policy), external auth, production R05 execution or AWS.
"""
import unittest,tempfile,sys,os
from pathlib import Path
from dataclasses import replace
from playwright.sync_api import sync_playwright,Error
from auth_store import *
from test_auth_store import TestCipher,NOW
from runtime import *
REF=Path(__file__).parent/'db29_reference';sys.path.insert(0,str(REF))
import final_probe as f
b,l,r=f.b,f.l,f.r
STATE={'cookies':[{'name':'fixture_session','value':'SYNTHETIC_ONLY_123','domain':'example.invalid','path':'/','expires':-1,'httpOnly':True,'secure':True,'sameSite':'Lax'}],'origins':[]}

class BrowserDB(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw=sync_playwright().start();cls.browser=cls.pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--disable-background-networking','--disable-component-update']);print('Chromium',cls.browser.version,flush=True)
    @classmethod
    def tearDownClass(cls):
        cls.browser.close();cls.pw.stop()
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/'fixture.sqlite';self.c=b.connect(self.db);self.addCleanup(lambda:self.c.close())
        self.c.executescript((REF/'schema_sqlite.sql').read_text());ts=b.now()
        self.c.executemany('INSERT INTO platforms VALUES(?,?,?,?,?,?)',[(p,p,1,'https://example.invalid',ts,ts) for p in b.CAT])
        with b.Tx(self.c):
            self.a=b.account(self.c,'fixture-A');self.z=b.account(self.c,'fixture-B')
            self.lid=f.save_with_uploads(self.c,self.a,'Q11',{'content':{'profile':{},'lesson':{'title':'A'}},'upload_refs':['u']},'lesson',{'u':{'owner':self.a,'immutable_verified':True,'rights_confirmed':True,'material':b.MAT}})['data']['receipt']['lesson_id']
        self.calls=[];self.identity='fixture-user';self.authorized=True;self.fail_finish=False
        self.p=Provider(self.browser);self.addCleanup(self.cleanup_contexts)
        with b.Tx(self.c):
            l.connect_platform(self.c,self.a,'PL01','conn',dict(account_id=self.a,platform_id='PL01',identity_verified=True,verified_external_account='fixture-user'))
            anchor,_=l.connection_anchor(self.c,self.a,'PL01');sc=dict(platform_id='PL01',purpose='fixture',verified_external_account='fixture-user',connection_record_id=anchor,valid_until='2026-12-09T00:00:00Z')
            retain=l.authority_decision(self.c,self.a,'Q25',dict(account_id=self.a,ref='retain',scope=sc|dict(kind='RETAIN',location='LOCAL')),'APPROVE','retain')
            self.access=l.authority_decision(self.c,self.a,'Q24',dict(account_id=self.a,ref='access',scope=sc|dict(kind='ACCESS',environment='LOCAL')),'APPROVE','access')
            item=b.fixture_items(self.lid)[0]
            b.check_item(self.c,self.a,item)
            approved=b.request(self.c,self.a,'Q27',{'kind':'MUTATE','condition_ref':'fixture-review','decision':'APPROVE','reviewed_goals':[item]},'slot-1-approval',[anchor])[0]
            self.ae=b.accept(self.c,self.a,[item['goal']],[{'approval_record_id':approved,'item_index':0}],'slot-1-accept')
        self.binding=Binding(Slot(self.a,'PL01'),'LOCAL',anchor,retain,sc['valid_until']);self.i=Intent(self.binding,self.access,self.ae,0,'LOCAL','fixture-device')
        self.cipher=TestCipher();self.backend=FileStore(Path(self.tmp.name)/'private',self.cipher);self.store=AuthStore(self.backend,self.store_guard,self.proof,lambda:NOW)
        with b.Tx(self.c):self.st=b.add(self.c,self.a,'START','CONFIRM_AUTH_PRESERVATION',{'platform_id':'PL01','decision_record_id':retain,'location':'LOCAL'},[retain])
        self.tag=self.store.save(self.binding,self.st,STATE);self.commit_save()
        self.rt=self.controller();self.assertEqual(self.rt.startup(),'CONFIRMED')
    def cleanup_contexts(self):
        for ctx in list(self.browser.contexts):ctx.close()
    def controller(self):return Controller(self.p,self.store,self.resolve,self.authorize,self.verify,self.claim,self.finish,'fixture-device')
    def resolve(self,i):
        try:
            x=b.accepted_item(self.c,i.binding.slot.account_id,i.acceptance_end_id,i.item_index)
            b.require(x['goal']['platform_id']==i.binding.slot.platform_id,'platform mismatch');b.check_item(self.c,i.binding.slot.account_id,x)
            # Exact current connection anchor must be present among immutable approval refs.
            # No new column; for composite approvals resolve the unique applicable anchor.
            end=b.owned(self.c,i.binding.slot.account_id,i.acceptance_end_id,'END')
            approved=b.load(end['result'])['data']['accepted']['accepted_items'][i.item_index]
            ar=b.owned(self.c,i.binding.slot.account_id,approved['approval_record_id'],'REQUEST')
            anchors=[]
            for rid in b.load(ar['record_refs']):
                rr=b.owned(self.c,i.binding.slot.account_id,rid)
                if rr['type']!='END':continue
                start=b.owned(self.c,i.binding.slot.account_id,b.load(rr['record_refs'])[0],'START')
                if b.op(start)['definition_id']=='CONNECT_PLATFORM' and b.inp(start)['platform_id']==i.binding.slot.platform_id and b.load(rr['result'])['outcome']=='CONFIRMED':
                    anchors.append(rid)
            current,identity=l.connection_anchor(self.c,i.binding.slot.account_id,i.binding.slot.platform_id)
            b.require(anchors==[current] and current==i.binding.connection_record_id and identity==x['verified_external_account'],'approval connection lifetime')
            return x
        except b.Reject:raise Refusal('GOAL_DENIED') from None
    def authorize(self,i,item):
        x=i.binding
        try:
            s=l.valid_grant(self.c,x.slot.account_id,x.retention_record_id,'RETAIN',x.slot.platform_id,x.location,at=self.store.clock().isoformat())
            a=l.valid_grant(self.c,x.slot.account_id,i.access_record_id,'ACCESS',x.slot.platform_id,at=self.store.clock().isoformat())
            return self.authorized and s['connection_record_id']==x.connection_record_id and a['connection_record_id']==x.connection_record_id and a['environment']==i.execution_location and s['verified_external_account']==item['verified_external_account'] and a['verified_external_account']==item['verified_external_account'] and s['valid_until']==x.expires_at
        except b.Reject:return False
    def store_guard(self,x,action):return x==self.binding and self.authorize(self.i,self.resolve(self.i))
    def proof(self,x,stid,phase):
        rows=[q for q in r.records(self.c,x.slot.account_id,'CONFIRM_AUTH_PRESERVATION') if b.inp(q)['platform_id']==x.slot.platform_id]
        if not rows or rows[-1]['id']!=stid or b.inp(rows[-1])!={'platform_id':x.slot.platform_id,'decision_record_id':x.retention_record_id,'location':x.location}:return False
        end=b.end_for(self.c,stid)
        return end is None if phase=='START' else bool(end and b.load(end['result'])['outcome']=='CONFIRMED' and b.load(end['result'])['data']['preserved'] and l.settings(self.c,x.slot.account_id)['connections'][x.slot.platform_id]==x.location)
    def commit_save(self):
        with b.Tx(self.c):
            st=l.settings(self.c,self.a);st['connections']['PL01']='LOCAL';l.set_settings(self.c,self.a,st);b.add(self.c,self.a,'END',refs=[self.st],res=b.result(data={'platform_id':'PL01','location':'LOCAL','preserved':True}))
    def verify(self,res,item):
        # Fixture-only account verification via synthetic marker, NOT actual identity evidence.
        return self.identity if res.context.storage_state()==STATE else None
    def claim(self,i,identity):
        with b.Tx(self.c):return r.protected_claim(self.c,i.binding.slot.account_id,i.acceptance_end_id,i.item_index,identity)
    def finish(self,i,st,result,proofs):
        with b.Tx(self.c):
            r.unmapped_finish(self.c,i.binding.slot.account_id,st,result,proofs)
            if self.fail_finish:raise RuntimeError('fixture commit failure')
    def driver(self,attempt,item):
        # exact committed start before invocation; synthetic evidence only
        assert not self.c.in_transaction and b.row(self.c,attempt)['type']=='START';self.calls.append(attempt)
        return b.fixture_proof(self.c,attempt)
    def err(self,code,fn):
        with self.assertRaises(Refusal) as e:fn()
        self.assertEqual(e.exception.code,code)
    def revoke(self):
        x=self.binding
        with b.Tx(self.c):l.terminate(self.c,self.a,'PL01',[self.access],'revoke',dict(account_id=self.a,platform_id='PL01',connection_record_id=x.connection_record_id,decision_record_ids=[self.access],access_blocked=True,disposal='PENDING'))
    def test_01_actual_state_restore(self):
        res=self.rt.prepare(self.i);self.assertEqual(res.context.storage_state(),STATE);self.assertEqual(res.page.context,res.context);self.assertNotIn(b'SYNTHETIC_ONLY_123',self.backend._path(self.binding.slot).read_bytes());self.assertEqual(self.rt.close(res),'CONFIRMED')
    def test_02_context_cookie_isolation(self):
        res=self.rt.prepare(self.i);other=self.browser.new_context();self.assertEqual(other.cookies(),[]);self.assertEqual(res.context.cookies(),STATE['cookies']);other.close();self.rt.close(res)
    def test_03_context_cleanup_preserves_store(self):
        res=self.rt.prepare(self.i);self.assertEqual(self.rt.close(res),'CONFIRMED');self.assertTrue(res.page.is_closed());self.assertEqual(self.store.load(self.binding),STATE)
    def test_04_happy_mock_effect(self):
        res=self.rt.prepare(self.i);out=self.rt.dispatch(res,self.driver);self.assertEqual((out['outcome'],out['cleanup']),('CONFIRMED','CONFIRMED'));self.assertEqual(len(self.calls),1);self.assertIsNotNone(b.end_for(self.c,out['attempt_id']));self.assertNotIn('SYNTHETIC_ONLY_123','\n'.join(self.c.iterdump()))
    def test_05_wrong_owner(self):self.err('GOAL_DENIED',lambda:self.rt.prepare(replace(self.i,binding=replace(self.binding,slot=Slot(self.z,'PL01')))))
    def test_06_wrong_platform(self):self.err('GOAL_DENIED',lambda:self.rt.prepare(replace(self.i,binding=replace(self.binding,slot=Slot(self.a,'PL02')))))
    def test_07_wrong_device(self):self.err('DEVICE_MISMATCH',lambda:self.rt.prepare(replace(self.i,device_id='other-device')))
    def test_08_remote_route_hold(self):self.err('ROUTE_HOLD',lambda:self.rt.prepare(replace(self.i,execution_location='REMOTE')))
    def test_09_retain_not_access(self):self.err('AUTHORITY_DENIED',lambda:self.rt.prepare(replace(self.i,access_record_id=self.binding.retention_record_id)))
    def test_10_revoked_before_prepare(self):self.revoke();self.err('AUTHORITY_DENIED',lambda:self.rt.prepare(self.i));self.assertEqual(self.p.items,{})
    def test_11_expired(self):self.store.clock=lambda:datetime(2026,12,9,tzinfo=timezone.utc);self.err('AUTHORITY_DENIED',lambda:self.rt.prepare(self.i))
    def test_12_identity_mismatch(self):self.identity='other';self.err('IDENTITY_UNCONFIRMED',lambda:self.rt.prepare(self.i));self.assertEqual(self.p.items,{})
    def test_13_identity_unknown(self):self.identity=None;self.err('IDENTITY_UNCONFIRMED',lambda:self.rt.prepare(self.i));self.assertEqual(self.p.items,{})
    def test_14_identity_changed_before_claim(self):
        res=self.rt.prepare(self.i);self.identity='other';out=self.rt.dispatch(res,self.driver);self.assertEqual(out['error'],'IDENTITY_UNCONFIRMED');self.assertEqual(self.calls,[]);self.assertEqual(len(b.execution_starts(self.c)),0)
    def test_15_revoke_before_claim(self):
        res=self.rt.prepare(self.i);self.revoke();out=self.rt.dispatch(res,self.driver);self.assertEqual(out['error'],'AUTHORITY_DENIED');self.assertEqual(self.calls,[])
    def test_16_revoke_after_claim(self):
        res=self.rt.prepare(self.i);out=self.rt.dispatch(res,self.driver,before_entry=self.revoke);self.assertEqual(out['outcome'],'UNKNOWN');self.assertEqual(self.calls,[]);self.assertIsNone(b.end_for(self.c,out['attempt_id']))
    def test_17_identity_after_claim(self):
        res=self.rt.prepare(self.i);out=self.rt.dispatch(res,self.driver,before_entry=lambda:setattr(self,'identity','other'));self.assertEqual(out['outcome'],'UNKNOWN');self.assertEqual(self.calls,[])
    def test_18_existing_attempt_no_replay(self):
        res=self.rt.prepare(self.i);self.rt.dispatch(res,self.driver);res2=self.rt.prepare(self.i);out=self.rt.dispatch(res2,self.driver);self.assertEqual(out['error'],'EXISTING_ATTEMPT');self.assertEqual(len(self.calls),1)
    def test_19_unknown_external_result(self):
        res=self.rt.prepare(self.i)
        def loss(st,item):self.calls.append(st);raise RuntimeError('simulated lost result')
        out=self.rt.dispatch(res,loss);self.assertEqual(out['outcome'],'UNKNOWN');self.assertIsNone(b.end_for(self.c,out['attempt_id']));self.assertEqual(out['cleanup'],'CONFIRMED');self.assertEqual(self.rt.dispatch(self.rt.prepare(self.i),self.driver)['error'],'EXISTING_ATTEMPT');self.assertEqual(len(self.calls),1)
    def test_20_db_end_rollback_no_repeat(self):
        res=self.rt.prepare(self.i);self.fail_finish=True;out=self.rt.dispatch(res,self.driver);self.assertEqual(out['outcome'],'UNKNOWN');self.assertIsNone(b.end_for(self.c,out['attempt_id']));self.assertEqual(self.rt.dispatch(self.rt.prepare(self.i),self.driver)['error'],'EXISTING_ATTEMPT');self.assertEqual(len(self.calls),1)
    def test_21_cleanup_failure_not_effect_failure(self):
        res=self.rt.prepare(self.i);self.p.fail_close=True;out=self.rt.dispatch(res,self.driver);self.assertEqual((out['outcome'],out['cleanup']),('CONFIRMED','UNKNOWN'));self.err('SLOT_BUSY',lambda:self.rt.prepare(self.i));self.p.fail_close=False;new=self.controller();self.assertEqual(new.startup(),'CONFIRMED');self.assertTrue(res.page.is_closed())
    def test_22_restart_closes_orphans_no_resume(self):
        old=self.rt.prepare(self.i);new=self.controller();self.assertEqual(new.startup(),'CONFIRMED');self.assertTrue(old.page.is_closed());self.err('STALE_RESOURCE',lambda:self.rt.dispatch(old,self.driver));self.assertEqual(self.calls,[]);self.assertEqual(len(b.execution_starts(self.c)),0)
    def test_23_restart_with_unresolved_attempt(self):
        old=self.rt.prepare(self.i);st,fresh=self.claim(self.i,'fixture-user');self.assertTrue(fresh);old.attempt_id=st;new=self.controller();self.assertEqual(new.startup(),'CONFIRMED');self.c.close();self.c=b.connect(self.db);out=new.dispatch(new.prepare(self.i),self.driver);self.assertEqual(out['error'],'EXISTING_ATTEMPT');self.assertIsNone(b.end_for(self.c,st));self.assertEqual(self.calls,[])
    def test_24_inventory_unknown_blocks(self):
        old=self.rt.prepare(self.i);self.p.inventory_available=False;new=self.controller();self.assertEqual(new.startup(),'UNKNOWN');self.err('RUNTIME_NOT_READY',lambda:new.prepare(self.i));self.p.inventory_available=True;self.assertEqual(new.startup(),'CONFIRMED');self.assertTrue(old.page.is_closed())
    def test_25_restart_cleanup_unknown_blocks(self):
        old=self.rt.prepare(self.i);self.p.fail_close=True;new=self.controller();self.assertEqual(new.startup(),'UNKNOWN');self.err('RUNTIME_NOT_READY',lambda:new.prepare(self.i));self.p.fail_close=False;self.assertEqual(new.startup(),'CONFIRMED');self.assertTrue(old.page.is_closed())
    def test_26_same_slot_busy(self):
        res=self.rt.prepare(self.i);self.err('SLOT_BUSY',lambda:self.rt.prepare(self.i));self.rt.close(res)
    def test_27_stale_handle_cannot_close_new(self):
        old=self.rt.prepare(self.i);new=self.controller();new.startup();fresh=new.prepare(self.i);self.err('STALE_RESOURCE',lambda:self.rt.close(old));self.assertFalse(fresh.page.is_closed());new.close(fresh)
    def test_28_store_pending_blocks(self):
        with b.Tx(self.c):b.add(self.c,self.a,'START','CONFIRM_AUTH_PRESERVATION',{'platform_id':'PL01','decision_record_id':self.binding.retention_record_id,'location':'LOCAL'},[self.binding.retention_record_id])
        self.err('STORE_UNKNOWN',lambda:self.rt.prepare(self.i));self.assertEqual(self.p.items,{})
    def test_29_store_tampered(self):
        p=self.backend._path(self.binding.slot);v=p.read_bytes();p.write_bytes(v[:-1]+bytes([v[-1]^1]));self.err('DECRYPT_FAILED',lambda:self.rt.prepare(self.i));self.assertEqual(self.p.items,{})
    def test_30_state_unknown_codec(self):
        # fixture-only codec refuses nonempty origins, never attempts navigation.
        prior=self.store.load;self.store.load=lambda _:dict(cookies=STATE['cookies'],origins=[{'origin':'https://example.invalid','localStorage':[]}]);self.err('FIXTURE_CODEC_UNSUPPORTED',lambda:self.rt.prepare(self.i));self.store.load=prior
    def test_31_schema_unchanged(self):self.assertEqual(sum(len(self.c.execute(f'PRAGMA table_info({t})').fetchall()) for t in ('accounts','lessons','platforms','operations')),29)
    def test_32_no_auth_secret_in_record(self):
        self.rt.dispatch(self.rt.prepare(self.i),self.driver);self.assertNotIn('SYNTHETIC_ONLY_123','\n'.join(self.c.iterdump()));self.assertNotIn('fixture_session','\n'.join(self.c.iterdump()))

    def test_33_stale_controller_cannot_reconcile_new(self):
        old=self.rt;new=self.controller();self.assertEqual(new.startup(),'CONFIRMED');res=new.prepare(self.i);self.assertEqual(old.startup(),'UNKNOWN');self.assertFalse(res.page.is_closed());self.assertEqual(new.close(res),'CONFIRMED')
    def test_34_unattributed_context_blocks_recovery(self):
        other=self.browser.new_context();page=other.new_page();new=self.controller();self.assertEqual(new.startup(),'UNKNOWN');self.err('RUNTIME_NOT_READY',lambda:new.prepare(self.i));self.assertFalse(page.is_closed());other.close();self.assertEqual(new.startup(),'CONFIRMED')
    def test_35_closed_page_before_entry(self):
        res=self.rt.prepare(self.i);out=self.rt.dispatch(res,self.driver,before_entry=res.page.close);self.assertEqual(out['outcome'],'UNKNOWN');self.assertEqual(self.calls,[]);self.assertIsNone(b.end_for(self.c,out['attempt_id']))
    def test_36_cleanup_on_refusal_not_delete_retained_file(self):
        res=self.rt.prepare(self.i);self.revoke();out=self.rt.dispatch(res,self.driver);self.assertEqual(out['cleanup'],'CONFIRMED');self.assertTrue(res.page.is_closed());self.assertTrue(self.backend._path(self.binding.slot).exists());self.assertEqual(self.store.exists(self.binding),'DENIED')
    def test_37_confirmed_wrong_attempt_proof_rejected(self):
        res=self.rt.prepare(self.i)
        def wrong(st,item):
            self.calls.append(st);result,proofs=b.fixture_proof(self.c,st)
            for pr in proofs.values():pr['attempt_id']=st+1000
            return result,proofs
        out=self.rt.dispatch(res,wrong);self.assertEqual(out['outcome'],'UNKNOWN');self.assertIsNone(b.end_for(self.c,out['attempt_id']))
    def test_38_support_changed_before_entry(self):
        # No external I/O was made. New action remains blocked after support changes.
        res=self.rt.prepare(self.i)
        def support_off():
            with b.Tx(self.c):self.c.execute("UPDATE platforms SET is_supported=0 WHERE id='PL01'")
        out=self.rt.dispatch(res,self.driver,before_entry=support_off);self.assertEqual(out['outcome'],'UNKNOWN');self.assertEqual(self.calls,[])

    def test_39_authority_notification_cuts_off_waiting_context(self):
        res=self.rt.prepare(self.i);self.revoke();self.assertEqual(self.rt.authority_changed(self.binding.slot,self.binding.connection_record_id),'CONFIRMED');self.assertTrue(res.page.is_closed());self.err('STALE_RESOURCE',lambda:self.rt.dispatch(res,self.driver));self.assertEqual(self.calls,[])
    def test_40_authority_notification_exact_scope(self):
        res=self.rt.prepare(self.i);self.revoke();self.rt.authority_changed(self.binding.slot,self.binding.connection_record_id+1000);self.assertFalse(res.page.is_closed());self.rt.authority_changed(self.binding.slot,self.binding.connection_record_id);self.assertTrue(res.page.is_closed())
    def test_41_cutoff_cleanup_unknown_is_not_disposed(self):
        res=self.rt.prepare(self.i);self.revoke();self.p.fail_close=True;self.assertEqual(self.rt.authority_changed(self.binding.slot,self.binding.connection_record_id),'UNKNOWN');self.assertEqual(res.phase,'CLEANUP_UNKNOWN');self.assertFalse(res.page.is_closed());self.err('AUTHORITY_DENIED',lambda:self.rt.prepare(self.i));self.p.fail_close=False;self.assertEqual(self.rt.authority_changed(self.binding.slot,self.binding.connection_record_id),'CONFIRMED');self.assertTrue(res.page.is_closed())
    def test_42_authority_notification_retained_file_unchanged(self):
        res=self.rt.prepare(self.i);self.revoke();self.rt.authority_changed(self.binding.slot,self.binding.connection_record_id);self.assertTrue(self.backend._path(self.binding.slot).exists());self.assertEqual(self.store.exists(self.binding),'DENIED');self.assertEqual(len(b.execution_starts(self.c)),0)

    def test_43_reflect_confirmed_mock_effect(self):
        out=self.rt.dispatch(self.rt.prepare(self.i),self.driver);end=b.end_for(self.c,out['attempt_id']);self.assertEqual(out['outcome'],'CONFIRMED');self.assertIsNone(b.lesson(self.c,self.a,self.lid)['applied'])
        with b.Tx(self.c):self.assertEqual(r.reflect(self.c,self.a,end['id'])['outcome'],'CONFIRMED')
        ap=b.load(b.lesson(self.c,self.a,self.lid)['applied']);self.assertEqual(ap[0]['record_id'],end['id']);self.assertEqual(ap[0]['target']['id'],'external-fixture-1')
    def test_44_reflection_rollback_preserves_outcome(self):
        out=self.rt.dispatch(self.rt.prepare(self.i),self.driver);end=b.end_for(self.c,out['attempt_id'])
        with self.assertRaises(RuntimeError):
            with b.Tx(self.c):r.reflect(self.c,self.a,end['id']);raise RuntimeError('fixture rollback')
        self.assertIsNone(b.lesson(self.c,self.a,self.lid)['applied']);self.assertEqual(b.load(b.end_for(self.c,out['attempt_id'])['result'])['outcome'],'CONFIRMED');self.assertEqual(self.rt.dispatch(self.rt.prepare(self.i),self.driver)['error'],'EXISTING_ATTEMPT');self.assertEqual(len(self.calls),1)

    def test_45_unanchored_approval_blocks_before_context(self):
        with b.Tx(self.c):ae=r.accepted(self.c,self.a,self.lid,'unanchored')
        self.err('GOAL_DENIED',lambda:self.rt.prepare(replace(self.i,acceptance_end_id=ae)));self.assertEqual(self.p.items,{})
    def test_46_reconnect_same_external_account_old_approval_denied(self):
        x=self.binding
        with b.Tx(self.c):
            l.terminate(self.c,self.a,'PL01',[self.access,x.retention_record_id],'revoke-both',dict(account_id=self.a,platform_id='PL01',connection_record_id=x.connection_record_id,decision_record_ids=[self.access,x.retention_record_id],access_blocked=True,disposal='PENDING'))
        self.assertEqual(self.store.delete(x,self.st,lambda bb,stid:bb==x and stid==self.st),'ABSENT')
        with b.Tx(self.c):
            l.disconnect(self.c,self.a,'PL01','disconnect',dict(account_id=self.a,platform_id='PL01',connection_record_id=x.connection_record_id,access_blocked=True,all_authority_terminated=True,disposal='CONFIRMED'))
            l.connect_platform(self.c,self.a,'PL01','connect-again',dict(account_id=self.a,platform_id='PL01',identity_verified=True,verified_external_account='fixture-user'))
            anchor,_=l.connection_anchor(self.c,self.a,'PL01');sc=dict(platform_id='PL01',purpose='fixture',verified_external_account='fixture-user',connection_record_id=anchor,valid_until=x.expires_at)
            retain=l.authority_decision(self.c,self.a,'Q25',dict(account_id=self.a,ref='retain-new',scope=sc|dict(kind='RETAIN',location='LOCAL')),'APPROVE','retain-new')
            access=l.authority_decision(self.c,self.a,'Q24',dict(account_id=self.a,ref='access-new',scope=sc|dict(kind='ACCESS',environment='LOCAL')),'APPROVE','access-new')
        new=replace(self.i,binding=replace(x,connection_record_id=anchor,retention_record_id=retain),access_record_id=access)
        self.assertNotEqual(anchor,x.connection_record_id);self.err('GOAL_DENIED',lambda:self.rt.prepare(new));self.assertEqual(self.calls,[])

if __name__=='__main__':unittest.main(verbosity=2)
