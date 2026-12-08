"""Independent, SYNTHETIC ONLY reference for retained local auth -> browser -> mock effect.
No navigation, real credentials, viewer exposure, transfer, or network effect.
The provider owns the in-memory inventory; one controller per provider. Restart
in tests means controller replacement while provider survives, not OS crash recovery.
"""
from dataclasses import dataclass, field
from copy import deepcopy
from uuid import uuid4
from auth_store import StoreError, Binding

class Refusal(Exception):
    def __init__(self, code):
        super().__init__(code); self.code=code

@dataclass(frozen=True)
class Intent:
    binding: Binding
    access_record_id: int
    acceptance_end_id: int
    item_index: int
    execution_location: str
    device_id: str

@dataclass
class Resource:
    ref: str
    epoch: str
    intent: Intent
    context: object = field(repr=False, default=None)
    page: object = field(repr=False, default=None)
    phase: str = 'ALLOCATING'
    attempt_id: int | None = None
    entered: bool = False

class Provider:
    """Test provider inventory: exact opaque ref, owner via Intent, live context.
    Not a durable registry; no OS orphan cleanup guarantee. Only one supervisor.
    """
    def __init__(self, browser):
        self.browser=browser; self.items={}; self.epoch=None
        self.inventory_available=True; self.fail_close=False
    def inventory(self):
        if not self.inventory_available or not self.browser.is_connected():
            raise Refusal('INVENTORY_UNKNOWN')
        # Dedicated provider host: unknown contexts cannot be attributed safely.
        known=[r.context for r in self.items.values() if r.context is not None]
        if any(c not in known for c in self.browser.contexts):
            raise Refusal('INVENTORY_UNKNOWN')
        return list(self.items.values())
    def allocate(self, epoch, intent, state):
        if epoch!=self.epoch or not self.browser.is_connected(): raise Refusal('RUNTIME_UNKNOWN')
        r=Resource(uuid4().hex,epoch,intent); self.items[r.ref]=r
        try:
            r.context=self.browser.new_context(storage_state=state, accept_downloads=False, service_workers='block')
            r.page=r.context.new_page(); r.phase='PREPARED'; return r
        except Exception:
            # Allocation may have created a resource before a response was returned.
            # Incomplete inventory cannot prove absence. Retain unknown resource entry.
            r.phase='CLEANUP_UNKNOWN'; raise Refusal('ALLOCATION_UNKNOWN') from None
    def close(self,r):
        if self.items.get(r.ref) is not r:
            return 'UNKNOWN'
        r.phase='BLOCKED'
        if self.fail_close or not self.browser.is_connected() or r.context is None:
            r.phase='CLEANUP_UNKNOWN'; return 'UNKNOWN'
        try:
            r.context.close()
            if r.context in self.browser.contexts or (r.page and not r.page.is_closed()):
                r.phase='CLEANUP_UNKNOWN'; return 'UNKNOWN'
            r.phase='CLOSED'; self.items.pop(r.ref,None); return 'CONFIRMED'
        except Exception:
            r.phase='CLEANUP_UNKNOWN'; return 'UNKNOWN'

class Controller:
    """AuthStore and DB callbacks are trusted internal ports. No exposed browser handles.
    Synchronous single-owner controller in fixture; distributed fencing is not proven.
    """
    def __init__(self,provider,store,resolve,authorize,verify,claim,finish,device_id):
        self.p=provider; self.store=store; self.resolve=resolve; self.authorize=authorize
        self.verify=verify; self.claim=claim; self.finish=finish; self.device_id=device_id
        self.epoch=uuid4().hex; self.p.epoch=self.epoch; self.ready=False
    def startup(self):
        # Provider's inventory must be authoritative for ALL resources in this namespace.
        # In this fixture it survives controller replacement. Never auto-resume work.
        self.ready=False
        if self.p.epoch!=self.epoch:
            return 'UNKNOWN'
        try:
            items=self.p.inventory()
            ok=all([self.p.close(r)=='CONFIRMED' for r in items])
            self.ready=ok and not self.p.inventory()
        except Refusal: self.ready=False
        return 'CONFIRMED' if self.ready else 'UNKNOWN'
    def gate(self,i):
        if not self.ready or self.p.epoch!=self.epoch: raise Refusal('RUNTIME_NOT_READY')
        if i.execution_location!='LOCAL' or i.binding.location!='LOCAL': raise Refusal('ROUTE_HOLD')
        if i.device_id!=self.device_id: raise Refusal('DEVICE_MISMATCH')
        item=self.resolve(i)
        if not self.authorize(i,item): raise Refusal('AUTHORITY_DENIED')
        return item
    def current(self,r):
        if self.p.epoch!=self.epoch or r.epoch!=self.epoch or self.p.items.get(r.ref) is not r:
            raise Refusal('STALE_RESOURCE')
        if r.phase!='PREPARED' or not self.p.browser.is_connected() or r.page.is_closed():
            raise Refusal('RESOURCE_UNAVAILABLE')
        return self.gate(r.intent)
    def _identity(self,r,item):
        # Real adapter must independently observe actual signed-in account. Fixture only.
        observed=self.verify(r,item)
        if not observed or observed!=item['verified_external_account']:
            raise Refusal('IDENTITY_UNCONFIRMED')
        return observed
    def prepare(self,i):
        item=self.gate(i)
        if any(r.intent.binding.slot==i.binding.slot for r in self.p.inventory()):
            raise Refusal('SLOT_BUSY')
        try: state=self.store.load(i.binding)
        except StoreError as e: raise Refusal(e.code) from None
        # This codec is deliberately limited to our own synthetic cookie; no site access.
        if state.get('origins') or len(state.get('cookies',[]))!=1:
            raise Refusal('FIXTURE_CODEC_UNSUPPORTED')
        cookie=state['cookies'][0]
        if (cookie.get('domain'),cookie.get('name'))!=('example.invalid','fixture_session'):
            raise Refusal('FIXTURE_CODEC_UNSUPPORTED')
        self.gate(i)
        r=self.p.allocate(self.epoch,i,state); del state
        try:
            self._identity(r,item);self.current(r)
            return r
        except Exception:
            self.p.close(r);raise
    def dispatch(self,r,driver,before_entry=None):
        """Return mock outcome and cleanup independently. No implicit retry.
        claim returns committed attempt ID and freshness; only fresh is dispatchable.
        Missing END after claim is unresolved, not automatically NOT_REACHED.
        """
        if self.p.epoch!=self.epoch or r.epoch!=self.epoch or self.p.items.get(r.ref) is not r:
            raise Refusal('STALE_RESOURCE')
        outcome='NOT_STARTED';attempt=None
        try:
            item=self.current(r); identity=self._identity(r,item)
            attempt,fresh=self.claim(r.intent,identity)
            if not fresh: raise Refusal('EXISTING_ATTEMPT')
            r.attempt_id=attempt; outcome='UNKNOWN'
            if before_entry: before_entry()
            item=self.current(r); self._identity(r,item)
            if r.entered: raise Refusal('ALREADY_ENTERED')
            r.entered=True
            result,proofs=driver(attempt,deepcopy(item)) # synthetic driver, no network or browser I/O
            self.finish(r.intent,attempt,result,proofs)
            outcome=result['outcome']
        except Refusal as e: code=e.code
        except Exception: code='WORK_OR_RECORD_UNKNOWN'
        else: code=None
        cleanup=self.p.close(r)
        return {'attempt_id':attempt,'outcome':outcome,'error':code,'cleanup':cleanup}
    def authority_changed(self,slot,connection_record_id):
        """Trusted termination notification after authority state changed.
        Recheck matching live resources and block/close affected ones immediately.
        No automatic provider monitoring; real distributed cutoff remains a gate.
        """
        if self.p.epoch!=self.epoch: raise Refusal('STALE_RESOURCE')
        try: items=self.p.inventory()
        except Refusal:
            self.ready=False; return 'UNKNOWN'
        result='CONFIRMED'
        for r in items:
            x=r.intent.binding
            if x.slot!=slot or x.connection_record_id!=connection_record_id: continue
            try: allowed=self.authorize(r.intent,self.resolve(r.intent))
            except Exception: allowed=False
            if not allowed and self.p.close(r)!='CONFIRMED': result='UNKNOWN'
        return result
    def close(self,r):
        if self.p.epoch!=self.epoch or r.epoch!=self.epoch or self.p.items.get(r.ref) is not r:
            raise Refusal('STALE_RESOURCE')
        return self.p.close(r)
