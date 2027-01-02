"""Reviewed Kmong V16 row-level curriculum image bindings."""
FIELD = "KMONG-CURRICULUM-IMAGE"
ROW = 'css=#CURRICULUM ol > li:has(textarea[name="CURRICULUM.valueData.curriculums.{index}.description"])'
INPUT = ROW + ' input[type="file"]'
READ = ROW + ' img[data-testid="thumbnail-img"]'
# Candidate only: observed row-control shape; not active until its action is verified.
DELETE = ROW + " button.border-none.bg-transparent.p-0.transition-opacity.duration-100:has(svg)"
UPLOAD = "https://kmong.com/api/gig-module/v1/gig-modules/forms/CURRICULUM/files"


def curriculum_reference(reference):
    if reference.get("version") in (19,20):
        from app.adapters.platform_seed.kmong_media_candidate import is_candidate,is_restore
        if not (is_candidate(reference) or is_restore(reference)):return False
    elif reference.get("version") not in (16, 17, 18):
        return False
    inputs, reads = [], []
    for page in reference.get("pages", []):
        if not page.get("page_url", "").startswith("https://kmong.com/my-gigs/edit/"):
            continue
        for item in page.get("items", []):
            pattern = item.get("locator", {}).get("pattern")
            if pattern == INPUT:
                inputs.extend(a for a in item.get("actions", []) if a.get("type") == "INPUT" and a.get("value_type") == "file[]")
            elif pattern == READ:
                reads.extend(a for a in item.get("actions", []) if a.get("type") == "READ" and a.get("property") == "attribute" and a.get("attribute") == "title")
    return len(inputs) == len(reads) == 1
