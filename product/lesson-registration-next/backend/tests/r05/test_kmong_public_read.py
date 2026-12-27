"""Public read -> inverse -> typed forward form. Network-free browser fixture."""
import json
import os
from pathlib import Path
import pytest
from playwright.sync_api import Error, sync_playwright
from app.adapters.browser.kmong_public import read_kmong_public_form, media_reference
from app.services.import_projection import project_kmong_form


def test_public_kmong_reads_pinned_fields_and_media_without_opening():
    ref=json.loads((Path(__file__).parents[2]/"app/adapters/platform_seed/references/kmong.json").read_text(encoding="utf-8"))["reference"]
    with sync_playwright() as pw:
        try:browser=pw.chromium.launch(channel=os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None,headless=True)
        except Error:pytest.skip("test browser unavailable")
        page=browser.new_page()
        page.route("**/*",lambda route:route.abort())
        page.set_content("""<main data-testid="gig-detail-top"><a href="/category/15">취미 레슨</a><a href="/category/1507">보컬·랩 레슨</a><a href="/category/150702">랩 레슨</a>
          <img data-testid="main-gallery-image" src="https://static.cdn.kmong.com/gigs/cover.jpg?width=600"></main>
          <div id="138"><li>대상</li></div><div id="139"><li>서비스</li></div><div id="141"><li>준비</li></div><div id="10"><section>모집 형태<br>개인레슨</section></div>
          <div id="32"><section>장소<br>오프라인<br>서울대<br>상세한 진행 장소는 협의를 통해 정해요</section></div>
          <section data-testid="package-table"><div data-testid="table-header"><div></div><div>STANDARD<br>150,000원</div></div>
          <div data-testid="table-body"><div><div>패키지 설명</div><div>입문 레슨<br>수업 내용</div></div><div><div>강의실 제공 포함</div><div><svg><path d="M19.9245 6.41243"/></svg></div></div>
          <div><div>작업일</div><div>30일</div></div><div><div>수정 횟수</div><div>0회</div></div><div><div>1회당 레슨시간 (분)</div><div>60분</div></div><div><div>레슨 횟수</div><div>4회</div></div></div></section>
          <div data-testid="GigTextHTML"><h2>서비스 설명</h2><div data-testid="description"><p>가상 설명</p><p>서비스 제공절차 (본문에 들어간 일반 문구)</p><br><b>서비스 제공절차</b><br><p>가상 제공 절차</p><br><b>의뢰인 준비사항</b><br><p>가상 준비사항</p></div></div>
          <section data-testid="gig-faq"><div data-testid="accordion"><h3>질문</h3><div data-testid="accordion-details">답변</div></div></section>
          <section data-testid="gig-timeline"><li>첫 수업</li></section>
          <div id="11"><div data-testid="gallery-item"><img src="https://static.cdn.kmong.com/gigs/detail.jpg"></div><iframe data-testid="vimeo" src="https://player.vimeo.com/video/123456?autoplay=0"></iframe></div>""")
        form=read_kmong_public_form(page,ref,"가상 랩 레슨","가상 설명")
        assert form["KMONG-P08.2-F01"]["value"]=="가상 설명\n서비스 제공절차 (본문에 들어간 일반 문구)"
        assert form["KMONG-P08.2-F06"]["value"]=="가상 제공 절차"
        assert form["KMONG-P08.2-F07"]["value"]=="가상 준비사항"
        assert form["KMONG-P08.3.1-F04"]["value"]==[150000]
        assert form["KMONG-P08.4-F03"]["value"]==["답변"]
        assert form["KMONG-P08.2-F05"]["value"][0]["url"]=="https://player.vimeo.com/video/123456"
        p=project_kmong_form(form)
        assert p and p.content["lesson"]["packages"][0]["pricing"]["amount"]==150000
        assert p.media_urls==("https://static.cdn.kmong.com/gigs/cover.jpg","https://static.cdn.kmong.com/gigs/detail.jpg","https://player.vimeo.com/video/123456")
        assert "EXTERNAL_VIDEO_LINK_NOT_MP4_FILE" in p.limitations
        assert media_reference("https://other.example/video/123456","video") is None
        assert media_reference("https://player.vimeo.com@other.example/video/123456","video") is None
        browser.close()
