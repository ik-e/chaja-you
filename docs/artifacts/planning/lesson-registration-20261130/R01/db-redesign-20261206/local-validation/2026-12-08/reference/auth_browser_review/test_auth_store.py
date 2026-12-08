import unittest, tempfile, os, json, io
from pathlib import Path
from dataclasses import replace
from datetime import datetime, timezone
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
from botocore.stub import Stubber
from botocore.response import StreamingBody
from botocore.config import Config
import boto3
from auth_store import *

# test-only cipher; ephemeral key, never use for production or real auth
class TestCipher:
    def __init__(self,key=None): self.key=key or AESGCM.generate_key(bit_length=256)
    def seal(self,raw,context):
        n=os.urandom(12); return n+AESGCM(self.key).encrypt(n,raw,context)
    def unseal(self,raw,context):
        try: return AESGCM(self.key).decrypt(raw[:12],raw[12:],context)
        except (InvalidTag,ValueError): raise StoreError('DECRYPT_FAILED') from None

B=Binding(Slot(15,'PL01'),'LOCAL',101,105,'2026-12-09T00:00:00Z')
STATE={'cookies':[{'name':'fixture_session','value':'SYNTHETIC_ONLY_123','domain':'example.invalid','path':'/'}],'origins':[]}
NOW=datetime(2026,12,8,tzinfo=timezone.utc)
class LocalTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.cipher=TestCipher();self.backend=FileStore(self.tmp.name,self.cipher)
        self.current=True;self.start={201};self.confirmed=set()
        self.store=AuthStore(self.backend,lambda b,a:self.current and b==B,lambda b,i,p:b==B and i in (self.start if p=='START' else self.confirmed),lambda:NOW)
    def err(self,code,f):
        with self.assertRaises(StoreError) as ctx:f()
        self.assertEqual(ctx.exception.code,code)
    def save(self):
        tag=self.store.save(B,201,STATE);self.confirmed={201};return tag
    def test_encrypted_on_disk(self):
        self.save(); p=self.backend._path(B.slot); self.assertNotIn(b'SYNTHETIC_ONLY_123',p.read_bytes());self.assertEqual(self.store.load(B),STATE)
    def test_reopen_same_key(self):
        self.save();self.store.backend=FileStore(self.tmp.name,TestCipher(self.cipher.key));self.assertEqual(self.store.load(B),STATE)
    def test_wrong_key(self):
        self.save();self.store.backend=FileStore(self.tmp.name,TestCipher());self.err('DECRYPT_FAILED',lambda:self.store.load(B))
    def test_tamper(self):
        self.save();p=self.backend._path(B.slot);v=p.read_bytes();p.write_bytes(v[:-1]+bytes([v[-1]^1]));self.err('DECRYPT_FAILED',lambda:self.store.load(B))
    def test_wrong_account(self):
        self.save();self.err('DENIED',lambda:self.store.load(replace(B,slot=Slot(16,'PL01'))))
    def test_wrong_location(self):
        self.save();self.store.current_guard=lambda *x:True;self.err("DENIED",lambda:self.store.load(replace(B,location="REMOTE")))
    def test_wrong_platform(self):
        self.save();self.err('DENIED',lambda:self.store.load(replace(B,slot=Slot(15,'PL02'))))
    def test_copied_ciphertext_to_other_slot(self):
        self.save();p=self.backend._path(Slot(16,'PL01'));p.parent.mkdir(parents=True);p.write_bytes(self.backend._path(B.slot).read_bytes());self.err('DECRYPT_FAILED',lambda:self.backend.read(Slot(16,'PL01')))
    def test_missing_record(self):self.err('DENIED',lambda:self.store.save(B,999,STATE))
    def test_unconfirmed_write_unusable(self):self.store.save(B,201,STATE);self.assertEqual(self.store.exists(B),'UNKNOWN')
    def test_missing_file(self):self.assertEqual(self.store.exists(B),'ABSENT')
    def test_revoked(self):self.save();self.current=False;self.assertEqual(self.store.exists(B),'DENIED')
    def test_expired(self):self.save();self.store.clock=lambda:datetime(2026,12,9,tzinfo=timezone.utc);self.err('DENIED',lambda:self.store.load(B))
    def test_no_blind_overwrite(self):self.save();self.err('CONFLICT',lambda:self.store.save(B,201,STATE))
    def test_refresh_and_stale_delete(self):
        tag=self.save();self.start={202};new={'cookies':[],'origins':[]};self.store.save(B,202,new,tag);self.confirmed={202};self.err('CONFLICT',lambda:self.store.delete(B,201,lambda *x:True));self.assertEqual(self.store.load(B),new)
    def test_stale_write(self):
        tag=self.save();self.start={202,203};self.store.save(B,202,STATE,tag);self.err('CONFLICT',lambda:self.store.save(B,203,STATE,tag))
    def test_reconnect_binding_mismatch(self):
        tag=self.save();other=replace(B,connection_record_id=333);self.store.current_guard=lambda *x:True;self.store.proof_guard=lambda *x:True;self.err('BINDING_MISMATCH',lambda:self.store.save(other,301,STATE,tag))
    def test_delete_after_revoked(self):self.save();self.current=False;self.assertEqual(self.store.delete(B,201,lambda *x:True),'ABSENT');self.assertFalse(self.backend._path(B.slot).exists())
    def test_delete_without_authority(self):self.save();self.err('DENIED',lambda:self.store.delete(B,201,lambda *x:False));self.assertEqual(self.store.load(B),STATE)
    def test_invalid_slot(self):self.err('INVALID_SLOT',lambda:Slot(15,'../outside'))
    def test_size(self):self.err('STATE_TOO_LARGE',lambda:self.store.save(B,201,{'cookies':['x'*(MAX_STATE+1)],'origins':[]}))
    def test_invalid_state(self):self.err('INVALID_STATE',lambda:self.store.save(B,201,{'password':'not permitted root'}))
    def test_current_authority_recheck(self):
        calls=[];self.store.current_guard=lambda *x:(calls.append(1) or len(calls)==1);self.err('DENIED',lambda:self.store.save(B,201,STATE));self.confirmed=set();self.store.current_guard=lambda *x:True;self.assertEqual(self.store.exists(B),'UNKNOWN')
    def test_dpapi_no_fallback(self):
        if sys.platform!='win32':self.err('DPAPI_UNAVAILABLE',WindowsDPAPI)

class S3Test(unittest.TestCase):
    def setUp(self):
        self.c=boto3.session.Session(aws_access_key_id='fixture',aws_secret_access_key='fixture',region_name='ap-northeast-2').client('s3',endpoint_url='https://s3.invalid',config=Config(retries={'total_max_attempts':1}));self.stub=Stubber(self.c);self.stub.activate();self.addCleanup(self.stub.deactivate);self.addCleanup(self.stub.assert_no_pending_responses)
        self.remote=replace(B,location="REMOTE");self.kms='arn:aws:kms:ap-northeast-2:000000000000:key/fixture';self.b=S3Store(self.c,'auth-fixture',self.kms,'000000000000');self.args=self.b._args(B.slot);self.raw=encode(self.remote,201,STATE);self.tag='"fixture-etag"';self.enc={'ServerSideEncryption':'aws:kms','SSEKMSKeyId':self.kms}
    def get(self,raw=None,extra=None):
        raw=self.raw if raw is None else raw;self.stub.add_response('get_object',dict(Body=StreamingBody(io.BytesIO(raw),len(raw)),ContentLength=len(raw),ETag=self.tag,**self.enc)| (extra or {}),self.args)
    def missing(self,code='NoSuchKey',status=404):self.stub.add_client_error('get_object',service_error_code=code,http_status_code=status,expected_params=self.args)
    def put(self,expected=None,err=None):
        a=self.args|dict(Body=self.raw,ContentType='application/json',ServerSideEncryption='aws:kms',SSEKMSKeyId=self.kms,BucketKeyEnabled=False)|({'IfNoneMatch':'*'} if expected is None else {'IfMatch':expected})
        if err:self.stub.add_client_error('put_object',service_error_code=err,http_status_code=412,expected_params=a)
        else:self.stub.add_response('put_object',dict(ETag=self.tag,**self.enc),a)
    def err(self,code,f):
        with self.assertRaises(StoreError) as ctx:f()
        self.assertEqual(ctx.exception.code,code)
    def test_put_contract(self):self.put();self.assertEqual(self.b.put(B.slot,self.raw,None),self.tag)
    def test_update_contract(self):self.put(self.tag);self.assertEqual(self.b.put(B.slot,self.raw,self.tag),self.tag)
    def test_read_contract(self):self.get();self.assertEqual(self.b.read(B.slot),(self.raw,self.tag))
    def test_confirmed_missing(self):self.missing();self.assertIsNone(self.b.read(B.slot))
    def test_403_unknown(self):self.missing('AccessDenied',403);self.err('STORE_UNKNOWN',lambda:self.b.read(B.slot))
    def test_generic_404_unknown(self):self.missing('404',404);self.err('STORE_UNKNOWN',lambda:self.b.read(B.slot))
    def test_wrong_kms(self):self.get(extra={'SSEKMSKeyId':'wrong'});self.err('ENCRYPTION_MISMATCH',lambda:self.b.read(B.slot))
    def test_unexpected_version(self):self.get(extra={'VersionId':'old-version'});self.err('VERSIONING_UNEXPECTED',lambda:self.b.read(B.slot))
    def test_stale_write(self):self.put(self.tag,'PreconditionFailed');self.err('CONFLICT',lambda:self.b.put(B.slot,self.raw,self.tag))
    def test_delete_readback(self):self.stub.add_response('delete_object',{},self.args|{'IfMatch':self.tag});self.missing();self.assertEqual(self.b.delete(B.slot,self.tag),'ABSENT')
    def test_delete_marker_not_disposed(self):self.stub.add_response('delete_object',{'DeleteMarker':True,'VersionId':'v1'},self.args|{'IfMatch':self.tag});self.err('VERSIONING_UNEXPECTED',lambda:self.b.delete(B.slot,self.tag))
    def test_delete_stale(self):self.stub.add_client_error('delete_object',service_error_code='PreconditionFailed',http_status_code=412,expected_params=self.args|{'IfMatch':self.tag});self.err('CONFLICT',lambda:self.b.delete(B.slot,self.tag))
    def test_delete_unknown(self):self.stub.add_response('delete_object',{},self.args|{'IfMatch':self.tag});self.missing('AccessDenied',403);self.err('STORE_UNKNOWN',lambda:self.b.delete(B.slot,self.tag))
    def test_no_blind_delete(self):self.err('EXACT_DELETE_REQUIRED',lambda:self.b.delete(B.slot,None))
    def test_save_readback(self):
        self.missing();self.put();self.get();a=AuthStore(self.b,lambda *x:True,lambda *x:True,lambda:NOW);self.assertEqual(a.save(self.remote,201,STATE),self.tag)
    def test_save_readback_mismatch(self):
        self.missing();self.put();self.get(encode(self.remote,202,STATE));a=AuthStore(self.b,lambda *x:True,lambda *x:True,lambda:NOW);self.err('STORE_UNKNOWN',lambda:a.save(self.remote,201,STATE))

if __name__=='__main__': unittest.main(verbosity=2)
