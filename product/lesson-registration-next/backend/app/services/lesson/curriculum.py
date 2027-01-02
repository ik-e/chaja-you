"""Ordered curriculum projection; the nested format has no cross-index references."""
import re

def nested_classes(curriculum):
    classes=curriculum.get("classes", [])
    return bool(classes) and all(isinstance(c,dict) and isinstance(c.get("stages"),list) for c in classes)

def stage_rows(curriculum):
    """Yield (relative source pointer, parent title, stage title, description)."""
    if nested_classes(curriculum):
        for ci,c in enumerate(curriculum["classes"]):
            for si,stage in enumerate(c["stages"]):
                yield f"classes/{ci}/stages/{si}",c.get("title"),stage.get("title"),stage.get("description")
    else:
        groups=[*curriculum.get("stages",[]),*curriculum.get("classes",[])]
        for i,item in enumerate(curriculum.get("items",[])):
            titles=[g["title"] for g in groups if i in g.get("item_indices",[]) and isinstance(g.get("title"),str)]
            yield f"items/{i}"," · ".join(titles),item.get("title"),item.get("description")

def row_text(parent,title,description):
    if isinstance(title,str) and re.fullmatch(r"\d+\ud68c\ucc28",title):
        title += " \uc218\uc5c5 \ub0b4\uc6a9"
    return " · ".join(v.strip() for v in (parent,title,description) if isinstance(v,str) and v.strip())

def curriculum_text_rows(curriculum):
    return [(path,row_text(parent,title,description)) for path,parent,title,description in stage_rows(curriculum)]

def flattened_items(curriculum):
    if not nested_classes(curriculum):
        return curriculum.get("items",[])
    return [{"title":title,"description":description} for _,_,title,description in stage_rows(curriculum)]
