"""Sequential, CPU-only extraction. RapidOCR is imported lazily."""
from __future__ import annotations
import logging
from threading import RLock
from .overlap import Rect,effective_rects

_LOG=logging.getLogger("listorez2047.ocr")
_rapidocr=None
_backend_lock=RLock()
OCR_STRATEGIES=("standard","clahe","paper_normalize","adaptive","remove_lines","upscale_sharpen")

def preload_backend(name:str):
    global _rapidocr
    with _backend_lock:
        if name in ("rapidocr","both") and _rapidocr is None:
            from rapidocr_onnxruntime import RapidOCR
            _rapidocr=RapidOCR()

def _run_rapidocr(crop,engine):
    preload_backend("rapidocr")
    result,_=_rapidocr(crop,use_cls=bool(engine.get("use_angle_cls",True)))
    return " ".join(str(row[1]) for row in (result or []) if len(row)>2 and float(row[2])>=float(engine.get("drop_score",.5)))

def field_regions(field,fields):
    r=Rect(**field.rect); others=[Rect(**x.rect) for x in fields if x.id!=field.id]
    return effective_rects(r,others,field.overlap_mode)

def recognize_field(pdf,page_index,field,fields,engine,ocr_enabled:bool)->str:
    rects=field_regions(field,fields)
    if not rects:return ""
    _LOG.debug("OCR field=%s page=%s ocr=%s",field.id,page_index+1,ocr_enabled)
    if (not ocr_enabled) or (engine.get("prefer_native_text",True) and pdf.textful[page_index]):
        native=pdf.text_in_rects(page_index,rects,float(engine.get("field_padding_pct",5)))
        if native or not ocr_enabled:return native.strip()
    # One raster/crop at a time; no page parallelism. RapidOCR package manages bundled ONNX models.
    try:
        import numpy as np
        pix=pdf.render(page_index,int(engine.get("dpi",300)))
        image=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)
        r=rects[0]; x1=max(0,int(r.x*pix.width)); y1=max(0,int(r.y*pix.height)); x2=min(pix.width,int((r.x+r.w)*pix.width)); y2=min(pix.height,int((r.y+r.h)*pix.height))
        crop=image[y1:y2,x1:x2]
        if crop.size==0 or y2<=y1 or x2<=x1:return ""
        contrast=float(getattr(field,"contrast",1.0) or engine.get("ocr_contrast",1.0))
        strategy=getattr(field,"preprocess_strategy","standard")
        if contrast>1.01 or strategy!="standard":
            import cv2
            gray=cv2.cvtColor(crop,cv2.COLOR_RGB2GRAY)
            gray=cv2.createCLAHE(clipLimit=max(1.01,contrast),tileGridSize=(8,8)).apply(gray)
            if strategy=="paper_normalize":
                background=cv2.GaussianBlur(gray,(0,0),max(9,gray.shape[1]/35))
                gray=cv2.divide(gray,background,scale=255)
                gray=cv2.createCLAHE(clipLimit=max(2.0,contrast),tileGridSize=(6,6)).apply(gray)
                gray=cv2.threshold(gray,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)[1]
            elif strategy=="adaptive":
                gray=cv2.adaptiveThreshold(gray,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY,31,11)
            elif strategy=="remove_lines":
                ink=cv2.threshold(gray,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)[1]
                kernel=cv2.getStructuringElement(cv2.MORPH_RECT,(max(12,gray.shape[1]//3),1)); lines=cv2.morphologyEx(ink,cv2.MORPH_OPEN,kernel)
                gray=255-cv2.subtract(ink,lines)
            elif strategy=="upscale_sharpen":
                gray=cv2.resize(gray,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); blur=cv2.GaussianBlur(gray,(0,0),1.2); gray=cv2.addWeighted(gray,1.8,blur,-.8,0)
            crop=cv2.cvtColor(gray,cv2.COLOR_GRAY2RGB)
        return _run_rapidocr(crop,engine)
    except ImportError as exc: raise RuntimeError("OCR model/runtime is not installed") from exc
    except Exception:
        _LOG.exception("OCR crop failed field=%s page=%s",getattr(field,"id",0),page_index+1)
        return ""
