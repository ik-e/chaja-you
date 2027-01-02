from app.services.lesson.kmong_create_absence import complete_absent
import pytest

URL="https://kmong.com/gig/123"
TITLE="Trial QA"

@pytest.mark.parametrize("status,marker,items,expected",[
    ("confirmed",True,[{"url":"https://kmong.com/gig/9","title":"other"}],True),
    ("partial",True,[],False),("unknown",True,[],False),
    ("confirmed",False,[],False),("confirmed",None,[],False),
    ("confirmed",True,[{"url":URL,"title":"changed"}],False),
    ("confirmed",True,[{"url":"https://kmong.com/gig/9","title":TITLE}],False),
    ("confirmed",True,[{"url":"https://kmong.com/gig/9","error":{"code":"x"}}],False),
    ("confirmed",True,[{"url":"https://kmong.com/gig/9"},{"url":"https://kmong.com/gig/9"}],False),
])
def test_complete_owner_list_absence_required(status,marker,items,expected):
    assert complete_absent({"read_status":status,"items":items},marker,URL,TITLE) is expected
