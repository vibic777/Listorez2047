from __future__ import annotations
from pathlib import Path
import fitz

class PdfDocument:
    def __init__(self,path:Path):
        self.path=path; self.doc=fitz.open(path)
        if self.doc.needs_pass: self.doc.close(); raise PermissionError("encrypted")
        self.textful=[self._useful(i) for i in range(len(self.doc))]
    def _useful(self,i:int)->bool:
        return len("".join(self.doc[i].get_text().split()))>=30
    @property
    def kind(self):
        return "digital" if all(self.textful) else "scan" if not any(self.textful) else "mixed"
    def render(self,i:int,dpi:int=110,rotation:float=0):
        page=self.doc[i]; matrix=fitz.Matrix(dpi/72,dpi/72).prerotate(rotation)
        return page.get_pixmap(matrix=matrix,alpha=False)
    def text_in_rects(self,i:int,rects:list, padding_pct:float=0)->str:
        page=self.doc[i]; pr=page.rect; words=page.get_text("words")
        found=[]
        for r in rects:
            pad=max(r.w*pr.width,r.h*pr.height)*padding_pct/100
            box=fitz.Rect(r.x*pr.width-pad,r.y*pr.height-pad,(r.x+r.w)*pr.width+pad,(r.y+r.h)*pr.height+pad)
            for w in words:
                if fitz.Rect(w[:4]).intersects(box): found.append((w[1],w[0],w[4]))
        return " ".join(x[2] for x in sorted(set(found)))
    def save_page(self,i:int,path:Path,rotation:float=0):
        out=fitz.open(); out.insert_pdf(self.doc,from_page=i,to_page=i)
        if rotation: out[0].set_rotation((out[0].rotation+round(rotation/90)*90)%360)
        out.save(path); out.close()
    def close(self): self.doc.close()
