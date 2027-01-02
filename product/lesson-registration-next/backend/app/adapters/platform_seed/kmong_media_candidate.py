"""Provisional local-only Kmong media controls; never load this into release seeds.

Observed on the owner's approved private QA draft (synthetic target) on 2027-01-02:
the IMAGE_GALLERY and VIDEO_GALLERY rows have distinct delete buttons; the
curriculum attachment has a distinct unlabeled row-local icon. Native delete/
replace effects are not yet proven. This candidate is scoped to the named test
and must be exercised through the normal preparation/approval/readback path.
"""
from copy import deepcopy
from app.adapters.platform_seed import PlatformSeed, load_seeds
from app.adapters.platform_seed.release_references import REVIEWED_RELEASE_PINS
from app.adapters.browser.kmong_curriculum_image import DELETE
from app.services.operations.digest import canonical_digest

QA_URL="https://kmong.com/gig/0"
QA_LESSON="00000000-0000-0000-0000-000000000001"
VERSION=19
RESTORE_VERSION=20
FIELDS=frozenset({"KMONG-P08.2-F04","KMONG-P08.2-F05","KMONG-CURRICULUM-IMAGE"})

def base_seed():
    seed=next(s for s in load_seeds() if s.key=="kmong")
    if (seed.reference.get("version"),canonical_digest(seed.reference))!=REVIEWED_RELEASE_PINS[seed.homepage_url]:
        raise ValueError("base reference not exact reviewed generation")
    return seed

def candidate_seed():
    seed=base_seed()
    ref=deepcopy(seed.reference)
    ref["version"]=VERSION
    editors=[p for p in ref["pages"] if p["page_url"].startswith("https://kmong.com/my-gigs/edit/") and any(i.get("locator",{}).get("fixed","").startswith("css=#MAIN_GALLERY button:has-text") for i in p["items"])]
    if len(editors)!=1:raise ValueError("ambiguous candidate editor")
    page=editors[0]
    for locator in ({"fixed":'css=#IMAGE_GALLERY button:has-text("\uc0ad\uc81c")'},
                    {"fixed":'css=#VIDEO_GALLERY button:has-text("\uc0ad\uc81c")'},
                    {"pattern":DELETE}):
        if any(i.get("locator")==locator for i in page["items"]):raise ValueError("candidate locator already exists")
        page["items"].append({"locator":locator,"actions":[{"type":"CLICK"}]})
    return PlatformSeed(seed.key,seed.name,seed.homepage_url,ref)

def is_candidate(reference):
    return isinstance(reference,dict) and reference.get("version")==VERSION and canonical_digest(reference)==canonical_digest(candidate_seed().reference)

def restore_seed():
    seed=base_seed()
    ref=deepcopy(seed.reference)
    ref["version"]=RESTORE_VERSION
    return PlatformSeed(seed.key,seed.name,seed.homepage_url,ref)

def is_restore(reference):
    return isinstance(reference,dict) and reference.get("version")==RESTORE_VERSION and canonical_digest(reference)==canonical_digest(restore_seed().reference)

def local_candidate_enabled(env):
    return env.get("CHAJAYOU_DEPLOYMENT_ENV")=="local" and env.get("CHAJAYOU_LOCAL_QA_MANUAL_EXECUTION_ENABLED")=="true"

def candidate_write_allowed(reference, version, target, purpose, inputs, env):
    from app.services.kmong_media_delta import valid_media_guard
    if (not local_candidate_enabled(env) or version!=VERSION or not is_candidate(reference)
            or purpose!="UPDATE" or target.get("url")!=QA_URL or str(target.get("lesson_id"))!=QA_LESSON
            or not isinstance(inputs,list) or len(inputs)!=1):
        return False
    guard=inputs[0].get("kmong_delta_guard")
    return (inputs[0].get("field_id") in FIELDS and valid_media_guard(guard)
            and guard["field"]==inputs[0]["field_id"])
