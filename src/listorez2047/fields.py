from __future__ import annotations
from dataclasses import dataclass, field
import logging

LOGGER = logging.getLogger("listorez2047.fields")

@dataclass
class Field:
    id:int; label:str=""; pattern:str=""; rect:dict=field(default_factory=lambda:{"x":.1,"y":.1,"w":.3,"h":.08})
    ocr_langs:list[str]=field(default_factory=list); overlap_mode:str="recognize"; contrast:float=1.0; preprocess_strategy:str="standard"; default_value:str=""; default_is_expression:bool=False; remember_last_value:bool=True
    values:dict[int,str]=field(default_factory=dict); statuses:dict[int,str]=field(default_factory=dict); candidates:dict[int,list[str]]=field(default_factory=dict)
    def value(self,page:int)->str: return self.values.get(page,"")
    def portable(self)->dict:
        return {"id":self.id,"label":self.label,"pattern":self.pattern,"rect":dict(self.rect),
                "ocr_langs":list(self.ocr_langs),"overlap_mode":self.overlap_mode,"contrast":self.contrast,"preprocess_strategy":self.preprocess_strategy,"default_value":self.default_value,
                "default_is_expression":self.default_is_expression,"remember_last_value":self.remember_last_value}
    @classmethod
    def from_dict(cls,d:dict):
        return cls(id=int(d.get("id",1)),label=str(d.get("label","")),pattern=str(d.get("pattern","")),
                   rect=dict(d.get("rect") or {"x":.1,"y":.1,"w":.3,"h":.08}),
                   ocr_langs=list(d.get("ocr_langs") or []),overlap_mode=str(d.get("overlap_mode","recognize")),
                   contrast=float(d.get("contrast",1.0)),preprocess_strategy=str(d.get("preprocess_strategy","standard")),default_value=str(d.get("default_value","") or ""),
                   default_is_expression=bool(d.get("default_is_expression",False)),remember_last_value=bool(d.get("remember_last_value",True)))

def remember_applied_value(field:Field,value:str)->None:
    """Store the last confirmed value as the next-page default. OCR hits are ignored until Apply/Save."""
    if not field.remember_last_value:return
    text=(value or "").strip()
    if text:
        field.default_value=text
        LOGGER.debug("Field %d remember last value=%r", field.id, text)

def field_choice_items(scan_hits:list[str]|None,default_value:str="")->list[tuple[str,str]]:
    """Unique dropdown rows: OCR/scan results first, then the field default if it differs."""
    items=[]; seen:set[str]=set()
    for hit in scan_hits or []:
        text=(hit or "").strip()
        if text and text not in seen:
            items.append(("scan",text)); seen.add(text)
    default=(default_value or "").strip()
    if default and default not in seen:items.append(("default",default))
    return items

def empty_fields(fields:list[Field],page:int)->list[Field]:
    """Fields that must be resolved before Auto may save this page."""
    return [item for item in fields if item.statuses.get(page) in {"empty","ambiguous"} or not item.value(page).strip()]

def auto_page_plan(status:str)->str:
    """Return skip, reuse, or recognize for a subsequent Auto run."""
    if status in {"saved","skipped"}: return "skip"
    if status == "recognized": return "reuse"
    return "recognize"
