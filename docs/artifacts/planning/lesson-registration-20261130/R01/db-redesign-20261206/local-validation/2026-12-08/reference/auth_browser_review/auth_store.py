"""Independent storage-port prototype. Trusted internal caller only; no product API.
Never use the test cipher with real authentication state. No AWS calls in tests.
"""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock
import hashlib, json, os, re, tempfile, sys
from botocore.exceptions import ClientError, BotoCoreError

MAX_STATE = 1024 * 1024  # prototype cap, not platform limit
MAX_OBJECT = MAX_STATE + 8192
class StoreError(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code

@dataclass(frozen=True)
class Slot:
    account_id: int
    platform_id: str
    def __post_init__(self):
        if type(self.account_id) is not int or self.account_id < 1 or not re.fullmatch(r'PL0[1-7]', self.platform_id):
            raise StoreError('INVALID_SLOT')
    @property
    def key(self):
        return f'accounts/{self.account_id}/{self.platform_id}/state.json'

@dataclass(frozen=True)
class Binding:
    slot: Slot
    location: str
    connection_record_id: int
    retention_record_id: int
    expires_at: str  # exact approved deadline, UTC timestamp
    def __post_init__(self):
        if self.location not in ('LOCAL','REMOTE'): raise StoreError('INVALID_BINDING')
        if any(type(x) is not int or x < 1 for x in (self.connection_record_id,self.retention_record_id)):
            raise StoreError('INVALID_BINDING')
        try:
            t = datetime.fromisoformat(self.expires_at.replace('Z','+00:00'))
            if t.tzinfo is None: raise ValueError()
        except (ValueError, AttributeError): raise StoreError('INVALID_BINDING') from None
    def valid_time(self, now):
        return now < datetime.fromisoformat(self.expires_at.replace('Z','+00:00'))

def encode(binding, start_record_id, state):
    if type(start_record_id) is not int or start_record_id < 1: raise StoreError('INVALID_START')
    if not isinstance(state,dict) or set(state) != {'cookies','origins'} or not all(isinstance(state[k],list) for k in state):
        raise StoreError('INVALID_STATE')
    try:
        raw=json.dumps(state, ensure_ascii=False, sort_keys=True, separators=(',',':'), allow_nan=False).encode()
        if len(raw)>MAX_STATE: raise StoreError('STATE_TOO_LARGE')
        return json.dumps({'format':1,'binding':asdict(binding),'start_record_id':start_record_id,'state':state},ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    except (TypeError,ValueError): raise StoreError('INVALID_STATE') from None

def decode(raw,binding):
    try:
        x=json.loads(raw)
        if set(x)!={'format','binding','start_record_id','state'} or x['format']!=1 or x['binding']!=asdict(binding): raise StoreError('BINDING_MISMATCH')
        if encode(binding,x['start_record_id'],x['state'])!=raw: raise StoreError('INVALID_OBJECT')
        return x
    except (ValueError,TypeError,KeyError,AttributeError): raise StoreError('INVALID_OBJECT') from None

class WindowsDPAPI:
    """User-scope only. pywin32 on Windows; no fallback if unavailable."""
    def __init__(self):
        if sys.platform!='win32': raise StoreError('DPAPI_UNAVAILABLE')
        try: import win32crypt
        except ImportError: raise StoreError('DPAPI_UNAVAILABLE') from None
        self._w=win32crypt
    def seal(self,raw,context):
        try: return self._w.CryptProtectData(raw,'ChajaYou auth',context,None,None,1)
        except Exception: raise StoreError('ENCRYPT_FAILED') from None
    def unseal(self,raw,context):
        try: return self._w.CryptUnprotectData(raw,context,None,None,1)[1]
        except Exception: raise StoreError('DECRYPT_FAILED') from None

class FileStore:
    """Single trusted local agent owns private root. ACL and singleton enforced by deployment.
    Conditional compare under process lock; NOT an inter-process lock or Windows ACL installer.
    """
    location="LOCAL"
    def __init__(self,root,cipher):
        self.root=Path(root); self.root.mkdir(parents=True,exist_ok=True,mode=0o700)
        self.cipher=cipher; self.lock=RLock()
    def _path(self,slot): return self.root / slot.key.replace('/state.json','/session.enc')
    def read(self,slot):
        p=self._path(slot)
        with self.lock:
            try:
                with p.open('rb') as f: raw=f.read(MAX_OBJECT+1)
                if len(raw)>MAX_OBJECT: raise StoreError('OBJECT_TOO_LARGE')
                return self.cipher.unseal(raw,slot.key.encode()), hashlib.sha256(raw).hexdigest()
            except FileNotFoundError: return None
            except OSError: raise StoreError('STORE_UNKNOWN') from None
    def put(self,slot,raw,expected):
        if len(raw)>MAX_OBJECT: raise StoreError('OBJECT_TOO_LARGE')
        with self.lock:
            prior=self.read(slot)
            if (prior[1] if prior else None)!=expected: raise StoreError('CONFLICT')
            p=self._path(slot); p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
            sealed=self.cipher.seal(raw,slot.key.encode()); tmp=None
            try:
                fd,tmp=tempfile.mkstemp(dir=p.parent,prefix='.auth-')
                with os.fdopen(fd,'wb') as f: f.write(sealed); f.flush(); os.fsync(f.fileno())
                os.replace(tmp,p); tmp=None
                if os.name=='posix':
                    fd=os.open(p.parent,os.O_RDONLY)
                    try: os.fsync(fd)
                    finally: os.close(fd)
                return hashlib.sha256(sealed).hexdigest()
            except OSError: raise StoreError('STORE_UNKNOWN') from None
            finally:
                if tmp is not None:
                    try: os.unlink(tmp)
                    except OSError: pass
    def delete(self,slot,expected):
        with self.lock:
            prior=self.read(slot)
            if prior is None: return 'ABSENT'
            if prior[1]!=expected: raise StoreError('CONFLICT')
            try:
                p=self._path(slot); p.unlink()
                if os.name=='posix':
                    fd=os.open(p.parent,os.O_RDONLY)
                    try: os.fsync(fd)
                    finally: os.close(fd)
            except OSError: raise StoreError('STORE_UNKNOWN') from None
            return 'ABSENT' if self.read(slot) is None else 'UNKNOWN'

class S3Store:
    """General-purpose private bucket, NEVER versioned, no backup/replica.
    SDK client injected, TLS + no auto retries; deploy-time bucket/role controls required.
    """
    location="REMOTE"
    def __init__(self,client,bucket,kms_key_arn,bucket_owner):
        self.client,self.bucket,self.kms_key,self.owner=client,bucket,kms_key_arn,bucket_owner
    def _args(self,slot): return dict(Bucket=self.bucket,Key=slot.key,ExpectedBucketOwner=self.owner)
    @staticmethod
    def _error(e):
        code=e.response.get('Error',{}).get('Code') if isinstance(e,ClientError) else None
        if code in ('PreconditionFailed','412','ConditionalRequestConflict','409'): return StoreError('CONFLICT')
        return StoreError('STORE_UNKNOWN')
    def read(self,slot):
        try: r=self.client.get_object(**self._args(slot))
        except ClientError as e:
            if e.response.get('Error',{}).get('Code') == 'NoSuchKey': return None
            raise self._error(e) from None
        except BotoCoreError as e: raise self._error(e) from None
        body=r['Body']
        try:
            if r.get('VersionId') not in (None,'null'): raise StoreError('VERSIONING_UNEXPECTED')
            if r.get('ServerSideEncryption')!='aws:kms' or r.get('SSEKMSKeyId')!=self.kms_key: raise StoreError('ENCRYPTION_MISMATCH')
            if not r.get('ETag'): raise StoreError('STORE_UNKNOWN')
            raw=body.read(MAX_OBJECT+1)
            if len(raw)>MAX_OBJECT or len(raw)!=r.get('ContentLength'): raise StoreError('INVALID_OBJECT')
            return raw,r['ETag']
        except (OSError,BotoCoreError): raise StoreError('STORE_UNKNOWN') from None
        finally: body.close()
    def put(self,slot,raw,expected):
        if len(raw)>MAX_OBJECT: raise StoreError('OBJECT_TOO_LARGE')
        args=self._args(slot)|dict(Body=raw,ContentType='application/json',ServerSideEncryption='aws:kms',SSEKMSKeyId=self.kms_key,BucketKeyEnabled=False)
        args.update(IfNoneMatch='*') if expected is None else args.update(IfMatch=expected)
        try: r=self.client.put_object(**args)
        except (ClientError,BotoCoreError) as e: raise self._error(e) from None
        if r.get('VersionId') not in (None,'null'): raise StoreError('VERSIONING_UNEXPECTED')
        if not r.get('ETag') or r.get('ServerSideEncryption')!='aws:kms' or r.get('SSEKMSKeyId')!=self.kms_key: raise StoreError('STORE_UNKNOWN')
        return r['ETag']
    def delete(self,slot,expected):
        # A missing object is absence in the configured current slot only, not proof of all copies erased.
        if expected is None: raise StoreError('EXACT_DELETE_REQUIRED')
        try: r=self.client.delete_object(**self._args(slot),IfMatch=expected)
        except (ClientError,BotoCoreError) as e: raise self._error(e) from None
        if r.get('DeleteMarker') or r.get('VersionId') not in (None,'null'): raise StoreError('VERSIONING_UNEXPECTED')
        return 'ABSENT' if self.read(slot) is None else 'UNKNOWN'

class AuthStore:
    """Trusted service boundary; current_guard and proof_guard are injected authoritative checks.
    Callers must serialize each slot across storage I/O and recovery (not a DB tx over browser I/O).
    Successful save means stored bytes verified, not DB receipt committed or login validated.
    """
    def __init__(self,backend,current_guard,proof_guard,clock=lambda:datetime.now(timezone.utc)):
        self.backend,self.current_guard,self.proof_guard,self.clock=backend,current_guard,proof_guard,clock
    def _allow(self,binding,action):
        if binding.location!=self.backend.location: raise StoreError('DENIED')
        if not binding.valid_time(self.clock()) or not self.current_guard(binding,action): raise StoreError('DENIED')
    def save(self,binding,start_record_id,state,expected=None):
        self._allow(binding,'SAVE')
        if not self.proof_guard(binding,start_record_id,'START'): raise StoreError('DENIED')
        prior=self.backend.read(binding.slot)
        if (prior[1] if prior else None)!=expected: raise StoreError('CONFLICT')
        if prior is not None: decode(prior[0],binding) # never overwrite a prior different binding
        raw=encode(binding,start_record_id,state)
        tag=self.backend.put(binding.slot,raw,expected)
        check=self.backend.read(binding.slot)
        if not check or check!=(raw,tag): raise StoreError('STORE_UNKNOWN')
        self._allow(binding,'SAVE')
        return tag  # storage-local CAS token, never in account/lesson columns or public API
    def load(self,binding):
        self._allow(binding,'LOAD')
        item=self.backend.read(binding.slot)
        if item is None: raise StoreError('NOT_FOUND')
        x=decode(item[0],binding)
        if not self.proof_guard(binding,x['start_record_id'],'CONFIRMED_CURRENT'): raise StoreError('STORE_UNKNOWN')
        self._allow(binding,'LOAD')
        return x['state'] # only direct trusted browser adapter; no HTTP/record return
    def exists(self,binding):
        try: self.load(binding); return 'PRESENT'
        except StoreError as e:
            if e.code=='DENIED': return 'DENIED'
            return 'ABSENT' if e.code=='NOT_FOUND' else 'UNKNOWN'
    def delete(self,binding,expected_start_id,cleanup_authorized):
        # Revoked/expired approval cannot authorize load, but authorized cleanup must still work.
        if binding.location!=self.backend.location or not cleanup_authorized(binding,expected_start_id): raise StoreError('DENIED')
        prior=self.backend.read(binding.slot)
        if prior is None: return 'ABSENT'
        x=decode(prior[0],binding)
        if x['start_record_id']!=expected_start_id: raise StoreError('CONFLICT')
        return self.backend.delete(binding.slot,prior[1])
