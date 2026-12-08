import hashlib, json, os, tempfile
from pathlib import Path
from auth_store import WindowsDPAPI, FileStore, AuthStore, Binding, Slot, StoreError

marker=b'SYNTHETIC_ONLY_DPAPI_COOKIE_20261208'
context=b'chaja-you-dpapi-local-validation'
state={'cookies':[{'name':'fixture_session','value':marker.decode(),'domain':'example.invalid','path':'/'}],'origins':[]}
results=[]
def check(name, fn):
    try:
        detail=fn()
        results.append({'check':name,'verdict':'PASS','detail':detail})
    except Exception as e:
        results.append({'check':name,'verdict':'FAIL','detail':type(e).__name__+': '+str(e)})
        raise
def _raises(fn):
    try: fn(); return False
    except StoreError: return True
cipher=WindowsDPAPI()
sealed=cipher.seal(marker,context)
check('dpapi_user_scope_roundtrip',lambda: 'same user recovered exact bytes' if cipher.unseal(sealed,context)==marker else (_ for _ in ()).throw(AssertionError('plaintext mismatch')))
check('ciphertext_hides_synthetic_marker',lambda: 'marker absent' if marker not in sealed else (_ for _ in ()).throw(AssertionError('marker leaked')))
check('wrong_entropy_rejected',lambda: 'rejected' if _raises(lambda:cipher.unseal(sealed,b'wrong-context')) else (_ for _ in ()).throw(AssertionError('wrong context decrypted')))
tampered=bytearray(sealed);tampered[len(tampered)//2]^=1
def tamper():
    try: cipher.unseal(bytes(tampered),context)
    except StoreError as e:
        if e.code=='DECRYPT_FAILED': return 'tampered blob rejected'
        raise
    raise AssertionError('tampered blob decrypted')
check('tampered_ciphertext_rejected',tamper)
with tempfile.TemporaryDirectory(prefix='chaja-dpapi-') as root:
    slot=Slot(810081,'PL01')
    binding=Binding(slot,'LOCAL',5101,5102,'2026-12-09T00:00:00Z')
    backend=FileStore(root,cipher)
    store=AuthStore(backend,lambda b,a:b==binding,lambda b,i,p:b==binding and i==5101,lambda:__import__('datetime').datetime(2026,12,8,tzinfo=__import__('datetime').timezone.utc))
    encrypted=store.save(binding,5101,state)
    path=backend._path(slot)
    check('file_store_ciphertext_hides_marker',lambda:'marker absent' if marker not in path.read_bytes() else (_ for _ in ()).throw(AssertionError('marker leaked')))
    check('file_store_same_user_reload',lambda:'synthetic cookie restored' if store.load(binding)==state else (_ for _ in ()).throw(AssertionError('state mismatch')))
    check('file_store_restart_reload',lambda:'new store instance restored same-user data' if AuthStore(FileStore(root,WindowsDPAPI()),lambda b,a:b==binding,lambda b,i,p:b==binding and i==5101,store.clock).load(binding)==state else (_ for _ in ()).throw(AssertionError('restart mismatch')))
    current=path.read_bytes(); path.write_bytes(current[:-1]+bytes([current[-1]^1]))
    check('file_store_tamper_detected',lambda:'tampered persisted file rejected' if _raises(lambda:backend.read(slot)) else (_ for _ in ()).throw(AssertionError('tamper accepted')))
    path.write_bytes(current)
    check('file_store_authorized_delete',lambda:'explicit authorized deletion confirmed' if store.delete(binding,5101,lambda b,i:b==binding and i==5101)=='ABSENT' and not path.exists() else (_ for _ in ()).throw(AssertionError('delete not confirmed')))
print(json.dumps({'python':__import__('sys').version,'platform':__import__('platform').platform(),'win32crypt':__import__('win32crypt').__file__,'checks':results},indent=2))

