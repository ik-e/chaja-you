from tests.r03.test_conversion_reference_constraints import convert
from tests.r03.test_preparation import FakeConverter,harness,seed_lesson,prepare
from app.services.preparation.conversion import ConversionResult
import pytest

@pytest.mark.parametrize("value,bounds,code,phrase",[("가",{"min":5},"LENGTH_TOO_SHORT","최소 5자"),("가나다라",{"max":3},"LENGTH_EXCEEDED","최대 3자")])
def test_ref_length_reason_visible_in_actual_w01_contract(value,bounds,code,phrase):
 result=convert(value,{"kind":"string_length","value":bounds})
 assert result.unresolved[0]["reason_code"]==code
 assert phrase in result.unresolved[0]["detail"]
 h=harness(FakeConverter(result));user=h.sign_in(); lid=seed_lesson(h,user[2])
 res=prepare(user,"CREATE",(lid,1))
 assert res.status_code==200,res.text
 target=res.json()["data"]["targets"][0]
 err=target["errors"][0]
 assert not target["executable"] and err["code"]==code
 assert err["message"].startswith("제목: ") and phrase in err["message"]
 assert err["lesson_path"]=="/latest/lesson/title"

def test_mapping_failure_identifies_field_without_guessed_value():
 result=ConversionResult("NEEDS_USER","NOT_READY",[],[{"target":"PROMPIE-P18-F04","field_name":"레슨 장소","reason_code":"MAPPING_UNCONFIRMED","owner":"USER","impact":"업무"}],None)
 h=harness(FakeConverter(result)); user=h.sign_in(); lid=seed_lesson(h,user[2])
 res=prepare(user,"CREATE",(lid,1)); assert res.status_code==200,res.text
 target=res.json()["data"]["targets"][0]
 assert not target["executable"] and "레슨 장소: 저장된 레슨에서" in target["errors"][0]["message"]
