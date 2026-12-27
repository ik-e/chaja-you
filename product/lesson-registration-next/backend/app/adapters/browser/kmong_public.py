"""Reference-pinned public Kmong detail read; never clicks or retrieves media."""
import re
import time
from urllib.parse import urlsplit
from playwright.sync_api import Error as PlaywrightError
from app.services.operations.safety import is_safe_business_url
from app.services.lesson.materials import media_reference

PUBLIC_PAGE = "https://kmong.com/gig/{gigId}"
CATEGORY = 'css=[data-testid="gig-detail-top"] a[href^="/category/"]'
SUMMARY = {
    "KMONG-P08.5-F01": 'css=[id="138"] li',
    "KMONG-P08.5-F02": 'css=[id="139"] li',
    "KMONG-P08.5-F03": 'css=[id="141"] li',
}
KIND = 'css=[id="10"] section'
LOCATION = 'css=[id="32"] section'
HEAD = 'css=[data-testid="package-table"] [data-testid="table-header"] > div'
BODY = 'css=[data-testid="package-table"] [data-testid="table-body"] > div'
CHECK = 'css=[data-testid="package-table"] [data-testid="table-body"] path[d^="M19.9245 6.41243"]'
FAQ_Q = 'css=[data-testid="gig-faq"] [data-testid="accordion"] h3'
FAQ_A = 'css=[data-testid="gig-faq"] [data-testid="accordion-details"]'
CURRICULUM = 'css=[data-testid="gig-timeline"] li'
COVER = 'css=img[data-testid="main-gallery-image"]'
DETAIL = 'css=[id="11"] [data-testid="gallery-item"] img'
VIDEO = 'css=[id="11"] iframe[data-testid="vimeo"][src]'
GALLERY = 'css=[id="11"]'
PUBLIC_TEXT = 'css=[data-testid="GigTextHTML"] [data-testid="description"]'



def read_kmong_public_form(page, reference, title, description):
    if not title or not description or not isinstance(reference, dict) or reference.get("version",0)<8:
        return None
    public=next((p for p in reference.get("pages",[]) if p.get("page_url")==PUBLIC_PAGE),None)
    if not public:return None
    pinned={i.get("locator",{}).get("fixed") for i in public.get("items",[])
            if any(a.get("type")=="READ" for a in i.get("actions",[]))}
    form={}
    def present(k,v):form[k]={"state":"present","value":v}
    def missing(k,state="unknown"):form[k]={"state":state}
    def loc(sel):
        if sel not in pinned:raise ValueError("unreviewed public locator")
        return page.locator(sel)
    def texts(sel):
        return [x.strip() for x in loc(sel).all_inner_texts() if x.strip()]
    def apply_list(key,sel):
        try:
            vals=texts(sel)
            if vals:present(key,vals)
            else:missing(key)
        except (ValueError,PlaywrightError):missing(key)
    present("KMONG-P07-F01",title)
    present("KMONG-EDIT-TITLE",title)
    present("KMONG-P08.2-F01",description)
    # The rendered long-description container includes three separate editor
    # fields. Standalone platform-generated B headings identify the boundaries;
    # never split on matching words inside the user's paragraphs.
    try:
        node=loc(PUBLIC_TEXT)
        if node.count()==1:
            parts=node.evaluate(r"""n=>{const read=x=>{if(x.nodeType===Node.TEXT_NODE)return x.nodeValue;if(x.nodeType!==Node.ELEMENT_NODE)return '';if(x.tagName==='BR')return '\n';return [...x.childNodes].map(read).join('')};return [...n.children].map(x=>({tag:x.tagName,text:read(x)}))}""")
            headings=[(i,x['text'].strip()) for i,x in enumerate(parts) if x['tag']=='B']
            expected=["서비스 제공절차","의뢰인 준비사항"]
            if [label for _,label in headings]==expected and all(x['tag'] in {'P','B','BR'} for x in parts):
                a,b=[i for i,_ in headings]
                def section(items):
                    # Layout-only separator BR nodes are outside paragraphs.
                    return "\n".join(x['text'] if x['text']!='\n' else '' for x in items if x['tag']=='P').strip()
                values=[section(parts[:a]),section(parts[a+1:b]),section(parts[b+1:])]
                if all(values):
                    for key,value in zip(("KMONG-P08.2-F01","KMONG-P08.2-F06","KMONG-P08.2-F07"),values,strict=True):present(key,value)
    except (ValueError,PlaywrightError,TypeError,KeyError):pass
    try:
        cats=texts(CATEGORY)
        if len(cats)==3:
            for i,v in enumerate(cats,2):present(f"KMONG-P07-F0{i}",v)
        else:raise ValueError("category")
    except (PlaywrightError,ValueError):
        for i in range(2,5):missing(f"KMONG-P07-F0{i}")
    for key,sel in SUMMARY.items():apply_list(key,sel)
    try:
        vals=[x.strip() for x in loc(KIND).inner_text().splitlines() if x.strip()]
        if len(vals)==2 and vals[0]=="모집 형태":present("KMONG-P08.2-F02",vals[1])
        else:missing("KMONG-P08.2-F02")
    except (PlaywrightError,ValueError):missing("KMONG-P08.2-F02")
    try:
        vals=[x.strip() for x in loc(LOCATION).inner_text().splitlines() if x.strip()]
        if vals and vals[0]=="장소":
            present("PUBLIC_LOCATION",vals[1:])
            if "오프라인" in vals:present("KMONG-P08.2.1-F01",True)
            if "온라인" in vals:present("KMONG-P08.2.1-F01-ONLINE",True)
            if "상세한 진행 장소는 협의를 통해 정해요" in vals:present("KMONG-P08.2.1-F02",True)
    except (PlaywrightError,ValueError):missing("PUBLIC_LOCATION")
    try:
        qs=texts(FAQ_Q);ans=texts(FAQ_A)
        if qs and len(qs)==len(ans):
            present("KMONG-P08.4-F02",qs);present("KMONG-P08.4-F03",ans)
        else:raise ValueError("FAQ mismatch")
    except (ValueError,PlaywrightError):
        missing("KMONG-P08.4-F02");missing("KMONG-P08.4-F03")
    apply_list("KMONG-P08.5-F04",CURRICULUM)
    package_ids={"F02","F03","F04","F05","F06","F07","F08","F10"}
    try:
        heads=loc(HEAD).all()
        if len(heads) not in (2,4):raise ValueError("unexpected package count")
        n=len(heads)-1
        def number(text,suffix):
            if not re.fullmatch(r"[0-9]+(?:,[0-9]{3})*"+re.escape(suffix),text):raise ValueError("invalid number")
            return int(text[:-len(suffix)].replace(",",""))
        amounts=[]
        for h in heads[1:]:
            lines=[s.strip() for s in h.inner_text().splitlines() if s.strip()]
            if len(lines)!=2 or lines[0] not in {"STANDARD","DELUXE","PREMIUM"}:raise ValueError("unknown grade")
            amounts.append(number(lines[1],"원"))
        rows={}
        for row in loc(BODY).all():
            cells=row.locator("xpath=./div").all()
            if len(cells)!=n+1:raise ValueError("column mismatch")
            label=cells[0].inner_text().strip()
            if label in rows:raise ValueError("duplicate label")
            rows[label]=cells[1:]
        vals={}
        names=[];details=[]
        for cell in rows["패키지 설명"]:
            lines=[s.strip() for s in cell.inner_text().splitlines() if s.strip()]
            if len(lines)<2:raise ValueError("package description absent")
            names.append(lines[0]);details.append("\n".join(lines[1:]))
        vals["F02"]=names;vals["F03"]=details;vals["F04"]=amounts
        for label,fid,suffix in [("작업일","F05","일"),("수정 횟수","F06","회"),("1회당 레슨시간 (분)","F07","분"),("레슨 횟수","F08","회")]:
            vals[fid]=[number(c.inner_text().strip(),suffix) for c in rows[label]]
        # Only positively observed check icon. Unknown icons never mean false.
        if CHECK not in pinned:raise ValueError("unchecked classroom binding")
        checks=rows["강의실 제공 포함"]
        if any(c.locator('path[d^="M19.9245 6.41243"]').count()!=1 for c in checks):raise ValueError("classroom unverified")
        vals["F10"]=[True]*n
        present("KMONG-P08.3.1-F01",n>1)
        for fid,value in vals.items():present("KMONG-P08.3.1-"+fid,value)
    except (KeyError,ValueError,PlaywrightError):
        for fid in package_ids:missing("KMONG-P08.3.1-"+fid)
    for key,selector,kind in [("KMONG-P08.2-F03",COVER,"image"),("KMONG-P08.2-F04",DETAIL,"image"),("KMONG-P08.2-F05",VIDEO,"video")]:
        try:
            if kind=="video" and loc(GALLERY).count()!=1:raise ValueError("gallery unverified")
            nodes=loc(selector)
            if kind=="video":
                # The public gallery hydrates after the text/price sections. Wait
                # for a real stable media identity, without loading or playing it.
                deadline=time.monotonic()+12
                while time.monotonic()<deadline:
                    observed=[media_reference(n.evaluate("node => node.src"),kind) for n in nodes.all()]
                    if observed and all(observed):
                        page.wait_for_timeout(250)
                        if observed==[media_reference(n.evaluate("node => node.src"),kind) for n in nodes.all()]:break
                    page.wait_for_timeout(250)
            vals=[]
            for node in nodes.all():
                value=media_reference(node.evaluate("node => node.src"),kind)
                if not value or not is_safe_business_url(value):raise ValueError("unsupported media")
                if value not in vals:vals.append(value)
            if vals:present(key,[{"url":url,"file_name":urlsplit(url).path.rsplit("/",1)[-1]} for url in vals])
            else:missing(key,"unknown" if kind=="video" else "absent")
        except (ValueError,PlaywrightError,TypeError):missing(key)
    # Private-only controls cannot be inferred from the public page.
    for key in ("KMONG-P08.4-F01","KMONG-P08.4-F04","KMONG-P08.4-F06","KMONG-P08.2-F06","KMONG-P08.2-F07"):
        if key not in form:missing(key,"unsupported")
    return form
