"""Owned board list observation without treating the public board as the user's list."""
import re
from urllib.parse import parse_qs, urlsplit
from datetime import datetime, timezone
from app.ports.external import ObservationStatus
from playwright.sync_api import Error as PlaywrightError

LE_OWN="https://hiphople.com/index.php?mid=main&act=dispMemberOwnDocument"
LE_ROW=".my_cnts ol.bd_lst > li"
LE_TITLE="h3.cnt_title"
LE_LINK=".rt_area a.hx, a.hx"
LE_META=".info > span"
LE_NEXT=".bd_pg a.direction"

def _next_le(url, current):
    parsed=urlsplit(url); q=parse_qs(parsed.query)
    return (parsed.scheme=="https" and parsed.netloc=="hiphople.com" and parsed.path=="/index.php"
            and not parsed.fragment and set(q)=={"mid","act","page"}
            and q["mid"]==["main"] and q["act"]==["dispMemberOwnDocument"]
            and q["page"]==[str(current+1)])

def read_le_own(page, reference, *, max_pages=20):
    selectors=(LE_ROW,LE_ROW+" "+LE_TITLE,LE_ROW+" "+LE_META,LE_NEXT)
    pinned={i.get("locator",{}).get("fixed") for pg in reference.get("pages",[]) if pg.get("page_url")==LE_OWN for i in pg.get("items",[])}
    if not all("css="+sel in pinned for sel in selectors):return ObservationStatus.UNKNOWN,[]
    seen=set();items=[];page_no=1;url=LE_OWN;total_rows=0;expected_total=None
    for _ in range(max_pages):
        response=page.goto(url,wait_until="domcontentloaded")
        if response is None or response.status!=200 or page.url!=url:
            return (ObservationStatus.PARTIAL if items else ObservationStatus.UNKNOWN),items
        if page.locator("form#message_login_form").is_visible():
            return ObservationStatus.AUTH_REQUIRED,[]
        body=page.locator("body").inner_text()
        total=re.search(r"Total:\s*(\d+)\s*Page\s*(\d+)\s*/\s*(\d+)",body)
        rows=page.locator(LE_ROW)
        if rows.count()==0:
            if page.locator(".my_cnts li.no_doc").is_visible() and total_rows==0:
                return ObservationStatus.CONFIRMED,[]
            return (ObservationStatus.PARTIAL if items else ObservationStatus.UNKNOWN),items
        if total:
            if int(total.group(2))!=page_no or (expected_total is not None and int(total.group(1))!=expected_total):
                return ObservationStatus.PARTIAL,items
            expected_total=int(total.group(1))
        for row in rows.all():
            a=row.locator(LE_LINK)
            title=row.locator(LE_TITLE)
            if a.count()!=1 or title.count()!=1:return ObservationStatus.PARTIAL,items
            href=a.evaluate("a=>a.href")
            if href in seen:return ObservationStatus.PARTIAL,items
            seen.add(href);total_rows+=1
            meta=[n.inner_text().replace(" ","").strip() for n in row.locator(LE_META).all()]
            if not any(v=="Category레슨" for v in meta):continue
            if not re.fullmatch(r"https://hiphople[.]com/market/[0-9]+",href):return ObservationStatus.PARTIAL,items
            at=datetime.now(timezone.utc).isoformat()
            items.append({"url":href,"title":title.inner_text().strip(),"observation":{
                "registration_status":{"state":"present","value":"등록됨","observed_at":at},
                "exposure_status":{"state":"unsupported","observed_at":at},
                "review":{"state":"unsupported","observed_at":at},
                "student_requests":{"state":"unsupported","observed_at":at}}})
        next_links=[a for a in page.locator(LE_NEXT).all() if "Next" in a.inner_text()]
        if not next_links:
            return (ObservationStatus.CONFIRMED if expected_total is not None and total_rows==expected_total else ObservationStatus.PARTIAL),items
        if len(next_links)!=1:return ObservationStatus.PARTIAL,items
        url=next_links[0].evaluate("a=>a.href")
        if not _next_le(url,page_no):return ObservationStatus.PARTIAL,items
        page_no+=1
    return ObservationStatus.PARTIAL,items

PLAYA_LIST="https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise"
PLAYA_OWN="https://hiphopplaya.com/g2/bbs/new.php?mb_id={memberId}&mode=latest_new"
PLAYA_MENU="#top_login"
PLAYA_OWN_LINK='#outlogin_show a[href*="mode=latest_new"]'
PLAYA_ROW=".my_article_row"
PLAYA_LINK='.my_article_col1_row2 a[href*="wr_id="]:not(.list_comment_num_a)'
PLAYA_TOTAL=".list_admin_button .float_right.hidden"


def read_playa_own(page, reference):
    from app.adapters.browser.board import PLAYA, _id, _bind
    pinned={pg["page_url"]:{i.get("locator",{}).get("fixed") for i in pg.get("items",[])}
            for pg in reference.get("pages",[])}
    if not all("css="+s in pinned.get(PLAYA_OWN,set()) for s in (PLAYA_ROW,PLAYA_ROW+" "+PLAYA_LINK,PLAYA_TOTAL)):
        return ObservationStatus.UNKNOWN,[]
    resp=page.goto(PLAYA_LIST,wait_until="domcontentloaded")
    if resp is None or resp.status!=200 or page.url!=PLAYA_LIST:
        return ObservationStatus.UNKNOWN,[]
    marker=page.locator("#top_login .fa-user")
    if marker.count()!=1 or not marker.is_visible():
        return ObservationStatus.AUTH_REQUIRED,[]
    page.locator(PLAYA_MENU).click()
    a=page.locator(PLAYA_OWN_LINK)
    # The actual account menu injects its links asynchronously after the click.
    # Wait for the uniquely identified link to become visible, not a fixed sleep.
    try:
        a.first.wait_for(state="visible",timeout=8_000)
    except PlaywrightError:
        return ObservationStatus.UNKNOWN,[]
    if a.count()!=1 or not a.is_visible():
        return ObservationStatus.UNKNOWN,[]
    own_url=a.evaluate("a=>a.href")
    u=urlsplit(own_url);q=parse_qs(u.query)
    if (u.scheme!="https" or u.netloc!="hiphopplaya.com" or u.path!="/g2/bbs/new.php"
            or set(q)!={"mb_id","mode"} or len(q["mb_id"])!=1 or q["mode"]!=["latest_new"]):
        return ObservationStatus.UNKNOWN,[]
    resp=page.goto(own_url,wait_until="domcontentloaded")
    if resp is None or resp.status!=200 or page.url!=own_url:return ObservationStatus.UNKNOWN,[]
    rows=page.locator(PLAYA_ROW); total=page.locator(PLAYA_TOTAL)
    count=0;seen=set();items=[]
    for row in rows.all():
        link=row.locator(PLAYA_LINK)
        if link.count()!=1:return ObservationStatus.PARTIAL,items
        href=link.evaluate("a=>a.href");p=urlsplit(href);x=parse_qs(p.query)
        if p.scheme!="https" or p.netloc!="hiphopplaya.com" or p.path!="/g2/bbs/board.php" or len(x.get("wr_id",[]))!=1:
            return ObservationStatus.PARTIAL,items
        ident=(tuple(x.get("bo_table",[])),x["wr_id"][0])
        if ident in seen:return ObservationStatus.PARTIAL,items
        seen.add(ident);count+=1
        if x.get("bo_table")!=["advertise"]:continue
        val=_id(PLAYA.detail,href)
        title=link.inner_text().strip()
        if val is None or not title:return ObservationStatus.PARTIAL,items
        at=datetime.now(timezone.utc).isoformat()
        items.append({"url":_bind(PLAYA.detail,val),"title":title,"observation":{
            "registration_status":{"state":"present","value":"등록됨","observed_at":at},
            "exposure_status":{"state":"unsupported","observed_at":at},
            "review":{"state":"unsupported","observed_at":at},
            "student_requests":{"state":"unsupported","observed_at":at}}})
    match=re.fullmatch(r"총\s*([\d,]+)\s*개의 글",total.text_content().strip()) if total.count()==1 else None
    # A larger total requires independent pagination observation, never invent completeness.
    return (ObservationStatus.CONFIRMED if match and int(match[1].replace(",",""))==count else ObservationStatus.PARTIAL),items

def le_attachment_reference(url):
    """Observed native board attachment, not parser-link preview/icon or CDN rendition."""
    import re
    from urllib.parse import urlsplit
    from app.services.operations.safety import is_safe_business_url
    if not isinstance(url,str) or not is_safe_business_url(url):return None
    p=urlsplit(url)
    if p.scheme!="https" or p.hostname!="img.hiphople.com" or p.query:
        return None
    if re.fullmatch(r"/files/attach/images/.+\.(?:png|jpe?g|webp|gif)",p.path,re.I):
        return url
    return None
