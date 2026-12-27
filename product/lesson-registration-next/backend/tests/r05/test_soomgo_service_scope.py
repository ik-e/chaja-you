"""Read-only Soomgo service scope checks; no real account changes."""
import pytest
from playwright.sync_api import sync_playwright
from app.adapters.browser.soomgo_services import (URL,ServiceObservation,read_services,exact_row,
    read_request_preferences,service_delta,lesson_crud_scope_supported)


def test_service_identity_and_delta_not_lesson_crud():
    a=ServiceObservation("랩 레슨",False,True)
    b=ServiceObservation("음향/레코딩 레슨",True,True)
    c=ServiceObservation("랩 레슨",True,True)
    assert service_delta([a],[a,b],"음향/레코딩 레슨","CREATE")
    assert not service_delta([a],[b],"음향/레코딩 레슨","CREATE")
    assert service_delta([a],[c],"랩 레슨","UPDATE")
    assert service_delta([a,b],[a],"음향/레코딩 레슨","DELETE")
    assert not lesson_crud_scope_supported()


def test_verified_service_row_and_request_preference_fixture():
    with sync_playwright() as pw:
        try:browser=pw.chromium.launch(headless=True)
        except Exception as e:pytest.skip(f"browser not available: {type(e).__name__}")
        ctx=browser.new_context()
        html="""<main><ul><li><p>랩 레슨</p><p>세부 항목 미설정 · 요청 받는 중</p><button>Edit</button><button>Delete</button></li>
        <li><p>음향/레코딩 레슨</p><p>세부 항목 설정됨 · 요청 받는 중</p><button>Edit</button><button>Delete</button></li></ul>
        <div role="dialog">우선 받고 싶은 요청을 선택해 주세요
        <label><input type="checkbox" checked>취미</label><label><input type="checkbox">입시 준비</label></div></main>"""
        ctx.route("**/*",lambda r:r.fulfill(status=200,content_type="text/html; charset=utf-8",body=html) if r.request.url==URL and r.request.method=="GET" else r.abort())
        try:
            page=ctx.new_page();page.goto(URL)
            values=read_services(page)
            assert values== (ServiceObservation("랩 레슨",False,True),ServiceObservation("음향/레코딩 레슨",True,True))
            assert exact_row(page,"랩 레슨").locator("button").count()==2
            with pytest.raises(ValueError):exact_row(page,"레슨")
            assert read_request_preferences(page.locator('[role="dialog"]'))=={"취미":True,"입시 준비":False}
        finally:ctx.close();browser.close()

def test_profile_update_plan_groups_changes_and_never_infers_category_removal():
    from app.adapters.browser.soomgo_services import plan_soomgo_profile_update
    before={"SOOMGO-P06.1-F01":"Teacher","SOOMGO-P06.2-F01":"Old description","SOOMGO-OFFERED-SERVICES":["Rap","Recording"]}
    desired={"SOOMGO-P06.1-F01":"Teacher","SOOMGO-P06.2-F01":"New description"}
    plan=plan_soomgo_profile_update(before,desired)
    assert plan=={"description":[{"field":"SOOMGO-P06.2-F01","before":"Old description","after":"New description"}]}
    plan=plan_soomgo_profile_update(before,desired,offered_categories=["Rap","Guitar"],selectable_categories=["Guitar"])
    assert plan["services"][0]["after"]==["Rap","Guitar"]
    with pytest.raises(ValueError):
        plan_soomgo_profile_update(before,desired,offered_categories=["Rap","Unknown"],selectable_categories=["Guitar"])
    with pytest.raises(ValueError):
        plan_soomgo_profile_update(before,{"SOOMGO-QNA-1":"New answer"})
