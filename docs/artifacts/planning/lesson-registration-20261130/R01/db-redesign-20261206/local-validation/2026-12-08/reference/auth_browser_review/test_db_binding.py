"""SQLite v07 integration reference, no actual login or provider authority.
Uses existing CONFIRM_AUTH_PRESERVATION record with START before storage I/O.
"""
import unittest, tempfile, sys
from pathlib import Path
from auth_store import *
from test_auth_store import TestCipher, STATE, NOW
REF=Path(__file__).parent/'db29_reference'; sys.path.insert(0,str(REF))
import final_probe as f
b,l,r=f.b,f.l,f.r

class BindingTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/'fixture.sqlite';self.c=b.connect(self.db);self.addCleanup(self.close)
        self.c.executescript((REF/'schema_sqlite.sql').read_text());ts=b.now()
        with b.Tx(self.c):
            self.c.execute('INSERT INTO platforms VALUES(?,?,?,?,?,?)',('PL01','fixture',1,'https://example.invalid',ts,ts));self.a=b.account(self.c,'fixture-A');self.z=b.account(self.c,'fixture-B');l.connect_platform(self.c,self.a,'PL01','connect-1',dict(account_id=self.a,platform_id='PL01',identity_verified=True,verified_external_account='fixture-external'));anchor,_=l.connection_anchor(self.c,self.a,'PL01');scope=dict(kind='RETAIN',platform_id='PL01',purpose='fixture',verified_external_account='fixture-external',connection_record_id=anchor,location='LOCAL',valid_until='2026-12-09T00:00:00Z');rid=l.authority_decision(self.c,self.a,'Q25',dict(account_id=self.a,ref='condition-1',scope=scope),'APPROVE','retain-1')
        with b.Tx(self.c):
            access=dict(kind='ACCESS',platform_id='PL01',purpose='fixture',verified_external_account='fixture-external',connection_record_id=anchor,environment='LOCAL',valid_until='2026-12-09T00:00:00Z');self.access_rid=l.authority_decision(self.c,self.a,'Q24',dict(account_id=self.a,ref='access-1',scope=access),'APPROVE','access-1')
        self.binding=Binding(Slot(self.a,'PL01'),'LOCAL',anchor,rid,scope['valid_until']);self.cipher=TestCipher();self.backend=FileStore(Path(self.tmp.name)/'private',self.cipher);self.s=AuthStore(self.backend,self.current,self.proof,lambda:NOW)
    def close(self):self.c.close()
    def latest(self,x):
        rows=[q for q in r.records(self.c,x.slot.account_id,'CONFIRM_AUTH_PRESERVATION') if b.inp(q)['platform_id']==x.slot.platform_id];return rows[-1] if rows else None
    def current(self,x,action):
        if x.location!='LOCAL':return False
        try:
            s=l.valid_grant(self.c,x.slot.account_id,x.retention_record_id,'RETAIN',x.slot.platform_id,x.location,at=NOW.isoformat())
            access=l.valid_grant(self.c,x.slot.account_id,self.access_rid,'ACCESS',x.slot.platform_id,at=NOW.isoformat())
            return s['connection_record_id']==x.connection_record_id and s['valid_until']==x.expires_at and access['connection_record_id']==x.connection_record_id and access['environment']=='LOCAL'
        except (b.Reject,KeyError):return False
    def proof(self,x,i,phase):
        row=self.latest(x)
        if not row or row['id']!=i or b.inp(row)!={'platform_id':x.slot.platform_id,'location':x.location,'decision_record_id':x.retention_record_id}:return False
        end=b.end_for(self.c,i)
        if phase=='START':return end is None
        if end is None:return False
        result=b.load(end['result']);return result['outcome']=='CONFIRMED' and result['data']['preserved'] is True and l.settings(self.c,x.slot.account_id)['connections'][x.slot.platform_id]==x.location
    def begin(self):
        x=self.binding
        with b.Tx(self.c):
            assert self.current(x,'SAVE');last=self.latest(x);assert last is None or b.end_for(self.c,last['id']) is not None
            return b.add(self.c,self.a,'START','CONFIRM_AUTH_PRESERVATION',{'platform_id':'PL01','decision_record_id':x.retention_record_id,'location':x.location},[x.retention_record_id])
    def finish(self,stid,tag,rollback=False):
        x=self.binding
        with b.Tx(self.c):
            assert self.current(x,'SAVE') and self.proof(x,stid,'START')
            obj=self.backend.read(x.slot);assert obj and obj[1]==tag and decode(obj[0],x)['start_record_id']==stid
            st=l.settings(self.c,self.a);st['connections']['PL01']='LOCAL';l.set_settings(self.c,self.a,st);b.add(self.c,self.a,'END',refs=[stid],res=b.result(data={'platform_id':'PL01','location':'LOCAL','preserved':True}))
            if rollback:raise RuntimeError('fixture rollback')
    def test_actual_save_then_commit(self):
        st=self.begin();tag=self.s.save(self.binding,st,STATE);self.assertEqual(self.s.exists(self.binding),'UNKNOWN');self.assertIsNone(l.settings(self.c,self.a)['connections']['PL01']);self.finish(st,tag);self.assertEqual(self.s.load(self.binding),STATE);self.assertNotIn('SYNTHETIC_ONLY_123','\n'.join(self.c.iterdump()))
    def test_crash_after_start_before_file(self):
        st=self.begin();self.assertIsNone(self.backend.read(self.binding.slot));self.assertFalse(self.proof(self.binding,st,'CONFIRMED_CURRENT'));self.assertIsNone(b.end_for(self.c,st))
    def test_restart_after_write(self):
        st=self.begin();tag=self.s.save(self.binding,st,STATE);self.c.close();self.c=b.connect(self.db);self.s.backend=FileStore(Path(self.tmp.name)/'private',TestCipher(self.cipher.key));self.assertEqual(self.s.exists(self.binding),'UNKNOWN');self.finish(st,tag);self.assertEqual(self.s.load(self.binding),STATE)
    def test_atomic_receipt_rollback(self):
        st=self.begin();tag=self.s.save(self.binding,st,STATE)
        with self.assertRaises(RuntimeError):self.finish(st,tag,True)
        self.assertIsNone(l.settings(self.c,self.a)['connections']['PL01']);self.assertIsNone(b.end_for(self.c,st));self.assertEqual(self.s.exists(self.binding),'UNKNOWN')
    def test_refresh_pending_blocks_old_proof(self):
        st=self.begin();tag=self.s.save(self.binding,st,STATE);self.finish(st,tag);new=self.begin();self.assertNotEqual(st,new);self.assertEqual(self.s.exists(self.binding),'UNKNOWN')
    def test_revoke_before_finish(self):
        st=self.begin();tag=self.s.save(self.binding,st,STATE);x=self.binding
        with b.Tx(self.c):l.terminate(self.c,self.a,'PL01',[x.retention_record_id],'end-retain',dict(account_id=self.a,platform_id='PL01',connection_record_id=x.connection_record_id,decision_record_ids=[x.retention_record_id],access_blocked=True,disposal='PENDING'))
        with self.assertRaises(AssertionError):self.finish(st,tag)
        self.assertEqual(self.s.exists(x),'DENIED');self.assertIsNone(l.settings(self.c,self.a)['connections']['PL01'])
    def test_other_account_denied(self):
        x=Binding(Slot(self.z,'PL01'),'LOCAL',self.binding.connection_record_id,self.binding.retention_record_id,self.binding.expires_at);self.assertEqual(self.s.exists(x),'DENIED')
    def test_retention_not_access(self):
        st=self.begin();tag=self.s.save(self.binding,st,STATE);self.finish(st,tag);self.access_rid=self.binding.retention_record_id;self.assertEqual(self.s.exists(self.binding),'DENIED');self.assertTrue(self.backend._path(self.binding.slot).exists())
    def test_access_revoked_independent_of_retention(self):
        st=self.begin();tag=self.s.save(self.binding,st,STATE);self.finish(st,tag);x=self.binding
        with b.Tx(self.c):l.terminate(self.c,self.a,'PL01',[self.access_rid],'end-access',dict(account_id=self.a,platform_id='PL01',connection_record_id=x.connection_record_id,decision_record_ids=[self.access_rid],access_blocked=True,disposal='PENDING'))
        self.assertEqual(self.s.exists(x),'DENIED');self.assertTrue(self.backend._path(x.slot).exists())
    def test_schema_count(self):
        self.assertEqual(sum(len(self.c.execute(f'PRAGMA table_info({t})').fetchall()) for t in ['accounts','lessons','platforms','operations']),29)

if __name__=='__main__':unittest.main(verbosity=2)
