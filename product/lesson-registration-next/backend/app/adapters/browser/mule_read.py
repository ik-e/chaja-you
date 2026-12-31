"""Local QA only: owned Mule board observation, never a generic POST permission."""
from dataclasses import dataclass, field
from datetime import datetime, UTC
from functools import lru_cache
import re
from time import monotonic
from urllib.parse import parse_qsl, urlsplit

from app.ports.external import ObservationStatus
from app.services.operations.digest import canonical_digest
from playwright.sync_api import Error as PlaywrightError

ORIGIN = "https://www.mule.co.kr"
OWN = ORIGIN + "/mymule/mybbs"
SECTION = '.mymule-box:has(.my-title:text-matches("^나의 글"))'
TITLE = ".my-title"
ACTION = ".more-btn"
TABLE = "table.small-table"
ROW = TABLE + " tr:has(td + td)"
READ_ENDPOINTS = frozenset({ORIGIN+"/api/getMyBbs", ORIGIN+"/api/getMyBbsCount"})
LIST_ENDPOINT = ORIGIN+"/api/getMyBbs"
INITIAL_LABEL = "조회하시려면, 클릭하세요"
MORE_LABEL = "더보기"
MAX_EXPANSIONS = 4
LOGIN_MARKER = "css=ul.header-icon li.l-logout"
LOGIN_FORM = "css=.profile-box.l-login"
HOME_LOGIN_FORM = "css=ul.header-icon li.l-login"

@lru_cache(maxsize=1)
def _pin():
    from app.adapters.platform_seed import load_seeds
    return canonical_digest(next(seed.reference for seed in load_seeds() if seed.key == "mule"))

def _has_own_list_actions(reference):
    selectors = {i.get("locator",{}).get("fixed") for page in reference.get("pages",[])
                 if page.get("page_url")==OWN for i in page.get("items",[])}
    return all("css="+SECTION+" "+s in selectors for s in (ACTION,TITLE,ROW))


def pinned_reference(reference):
    """Existing admitted V2 local workbench reference; do not widen the live gate."""
    return (isinstance(reference, dict) and reference.get("version") == 2
            and canonical_digest(reference) == _pin() and _has_own_list_actions(reference))


def own_read_reference_compatible(reference):
    """Owner-only read contract compatibility; not platform/access admission."""
    from app.adapters.browser.mule_form import pinned_owner_qa_observation
    return pinned_reference(reference) or (pinned_owner_qa_observation(reference)
                                           and _has_own_list_actions(reference))


@dataclass
class MuleOwnReadGate:
    """One UI click, one request per exact endpoint, on the authenticated main frame only."""
    page: object | None = None
    active: bool = False
    attempted: set[str] = field(default_factory=set)
    completed: set[str] = field(default_factory=set)
    failure: str | None = None
    timeout_ms: int = 8_000

    def arm(self, page):
        if self.active or page.url != OWN or self.failure is not None:
            raise ValueError("invalid own-list scope")
        self.page = page
        self.active = True
        self.attempted.clear()
        self.completed.clear()

    def disarm(self):
        self.active = False
        self.page = None

    def accepts(self, request):
        if (not self.active or self.failure is not None or self.page is None
                or request.method.upper() != "POST" or request.url not in READ_ENDPOINTS
                or request.resource_type not in {"xhr","fetch"}):
            return False
        try:
            scoped=(request.redirected_from is None and not request.is_navigation_request()
                    and request.frame is self.page.main_frame
                    and request.frame.page is self.page
                    and request.frame.url == OWN and self.page.url == OWN)
            if scoped and request.url in self.attempted:
                self.failure="mule_read_duplicate"
                return False
            return scoped
        except (PlaywrightError, AttributeError):
            return False

    def forward(self, route):
        """Forward only the browser-originated read action, with no redirect or retry."""
        request = route.request
        if not self.accepts(request):
            raise ValueError("own-list POST is outside scope")
        self.attempted.add(request.url)
        try:
            # A 307/308 must NEVER forward the POST to another URL. Do not use
            # route.continue_ here; inspect the first response before fulfillment.
            response = route.fetch(max_redirects=0, max_retries=0, timeout=self.timeout_ms)
            status = response.status
            if response.url != request.url or 300 <= status < 400:
                self.failure = "mule_read_redirect"
                route.abort("blockedbyclient")
                return
            if status != 200:
                self.failure = "http_429" if status == 429 else "http_403" if status == 403 else "http_error"
                route.abort("blockedbyclient")
                return
            route.fulfill(response=response)
            self.completed.add(request.url)
        except PlaywrightError:
            self.failure = "platform_unreachable"
            route.abort("blockedbyclient")

def post_identity(url):
    """Strict observed board path + numeric v=v/idx identity; no credentials or extras."""
    if not isinstance(url,str):
        return None
    try:
        p=urlsplit(url)
        pairs=parse_qsl(p.query, keep_blank_values=True, strict_parsing=True)
        query=dict(pairs)
    except ValueError:
        return None
    if (p.scheme!="https" or p.netloc!="www.mule.co.kr" or p.fragment
            or not re.fullmatch(r"/bbs/[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)+",p.path)
            or len(pairs)!=2 or set(query)!={"v","idx"} or query["v"]!="v"
            or not re.fullmatch(r"[1-9][0-9]{0,15}",query["idx"])):
        return None
    return p.path,query["idx"]

def exact_lesson_url(url):
    ident=post_identity(url)
    return ident is not None and ident[0]=="/bbs/info/lesson" and url==ORIGIN+ident[0]+"?v=v&idx="+ident[1]

def _one_visible(locator):
    return locator.count()==1 and locator.is_visible()

def _text(locator):
    return " ".join(locator.inner_text().split())

def _count(section):
    label=section.locator(TITLE)
    if not _one_visible(label):
        return None
    match=re.fullmatch(r"나의\s*글\s*\(\s*([0-9]+(?:,[0-9]{3})*)\s*\)",_text(label))
    return int(match[1].replace(",","")) if match else None

def _snapshot(section):
    expected=_count(section)
    table=section.locator(TABLE)
    if expected is None or not _one_visible(table):
        return None
    identities=[]; lessons=[]; valid=True
    for row in section.locator(ROW).all():
        # Unknown / ambiguous row shape is incomplete, never counted as a verified post.
        cells=row.locator("td").all()
        links=row.locator("a[href]").all()
        if len(cells)<2 or len(links)!=1:
            valid=False
            continue
        url=links[0].evaluate("a=>a.href")
        ident=post_identity(url)
        title=_text(links[0])
        if ident is None or not title or ident in identities:
            valid=False
            continue
        is_lesson=ident[0]=="/bbs/info/lesson"
        explicit_lesson=any(_text(cell)=="개인레슨" for cell in cells)
        if is_lesson!=explicit_lesson or (is_lesson and not exact_lesson_url(url)):
            valid=False
            continue
        identities.append(ident)
        if is_lesson:
            lessons.append((url,title))
    return expected,identities,lessons,valid

def _items(lessons):
    at=datetime.now(UTC).isoformat()
    return [{"url":url,"title":title,"observation":{
        "registration_status":{"state":"present","value":"등록됨","observed_at":at},
        **{k:{"state":"unsupported","observed_at":at} for k in ("exposure_status","review","student_requests")}
    }} for url,title in lessons]

def _incomplete(lessons,reason):
    # Even an empty subset of a known nonempty account is NOT a confirmed empty list.
    return (ObservationStatus.PARTIAL if lessons else ObservationStatus.UNKNOWN),_items(lessons),reason

def _action(page,section,gate,label,*,initial,previous_rows,settle_ms):
    btn=section.locator(ACTION).filter(has_text=re.compile("^"+re.escape(label)+"$"))
    if not _one_visible(btn) or page.url!=OWN:
        return None,"structure_changed"
    gate.arm(page)
    gate.timeout_ms=max(1,min(settle_ms,8_000))
    try:
        btn.click(timeout=settle_ms)
        deadline=monotonic()+settle_ms/1000
        zero_candidate=None
        while monotonic()<deadline:
            if gate.failure or page.url!=OWN:
                return None,gate.failure or "mule_read_redirect"
            ready=(gate.completed==READ_ENDPOINTS if initial else LIST_ENDPOINT in gate.completed)
            if ready:
                data=_snapshot(section)
                if data is not None:
                    total,rows,_,valid=data
                    # Require evidence of the initial load and, for further clicks,
                    # actual row growth. Zero is accepted only after BOTH initial responses.
                    if initial and total==0 and not rows and valid:
                        # Initial zero may persist temporarily after responses.
                        # Wait the full settle window, and still do not claim empty.
                        zero_candidate=data
                    elif not valid or (initial and rows) or (not initial and len(rows)>previous_rows):
                        return data,None
            page.wait_for_timeout(50)
        if zero_candidate is not None:
            return zero_candidate,None
        return None,"mule_page_incomplete"
    except PlaywrightError:
        return None,gate.failure or "platform_unreachable"
    finally:
        gate.disarm()

def read_mule_own(page,profile,reference,gate,*,settle_ms=8_000,max_expansions=MAX_EXPANSIONS):
    if (not own_read_reference_compatible(reference) or profile.origin!=ORIGIN
            or profile.logged_in_selector!=LOGIN_MARKER
            or profile.login_form_selector!=(HOME_LOGIN_FORM if reference.get("version")==9 else LOGIN_FORM)):
        return _incomplete([],"structure_changed")
    response=page.goto(OWN,wait_until="domcontentloaded")
    status=response.status if response else None
    if status!=200 or page.url!=OWN:
        return _incomplete([],"http_403" if status==403 else "http_429" if status==429 else "platform_unreachable")
    marker=page.locator(profile.logged_in_selector) if profile.logged_in_selector else None
    if marker is None or not _one_visible(marker):
        if _one_visible(page.locator(profile.login_form_selector)):
            return ObservationStatus.AUTH_REQUIRED,[],"login_required"
        return _incomplete([],"ownership_unconfirmed")
    section=page.locator(SECTION)
    if not _one_visible(section):
        return _incomplete([],"structure_changed")
    data,reason=_action(page,section,gate,INITIAL_LABEL,initial=True,previous_rows=0,settle_ms=settle_ms)
    if data is None:
        return _incomplete([],reason)
    total,rows,lessons,valid=data
    if total==0 and not rows:
        return _incomplete([], "mule_empty_unconfirmed")
    if not valid or len(rows)>total:
        return _incomplete(lessons,"structure_changed")
    for _ in range(max(0,max_expansions-1)):
        if len(rows)==total:
            return ObservationStatus.CONFIRMED,_items(lessons),None
        # Only the existing pinned button selector, scoped to the verified section,
        # and exactly observed '더보기' UI text can be clicked. All other controls are untouched.
        data,reason=_action(page,section,gate,MORE_LABEL,initial=False,previous_rows=len(rows),settle_ms=settle_ms)
        if data is None:
            return _incomplete(lessons,reason)
        next_total,next_rows,next_lessons,valid=data
        if not valid or next_total!=total or next_rows[:len(rows)]!=rows or len(next_rows)>total:
            return _incomplete(lessons,"mule_page_incomplete")
        rows,lessons=next_rows,next_lessons
    if len(rows)==total:
        return ObservationStatus.CONFIRMED,_items(lessons),None
    return _incomplete(lessons,"mule_page_incomplete")
