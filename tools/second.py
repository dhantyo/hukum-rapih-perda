import json,pymupdf,httpx,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from hukum_rapih import text_queue as Q
S=Path(__import__('os').environ['PERDA_WORK']);D=Path(__file__).resolve().parents[1]/'data'
R=[r for r in json.load(open(S/'nums.json')) if r[4]<.95];(S/'second').mkdir(exist_ok=True);(S/'heldnum').mkdir(exist_ok=True)
for r in R:
    if r[0] in ('round6','round7'): shutil.move(r[5],S/'heldnum'/f'{r[1]}__{r[2]}.txt')
def one(i):
    out=[]
    try: b=httpx.get(Q.stored_text(D,i).archive_url,follow_redirects=True,timeout=60).content;doc=pymupdf.open(stream=b,filetype='pdf')
    except Exception as e: return [f'FAIL {i} {e}'[:120]]
    for r in R:
        if r[1]==i:
            p=doc[r[2]-1];w,h=p.rect.width,p.rect.height
            parts=[(0,.55),(.45,1)]                                  # two overlapping halves, twice as large
            for k,(a,z) in enumerate(parts,1): p.get_pixmap(dpi=min(260,int(260*842/max(w,h))),colorspace=pymupdf.csGRAY,clip=pymupdf.Rect(p.rect.x0,p.rect.y0+h*a,p.rect.x1,p.rect.y0+h*z)).save(S/'second'/f'{i}__{r[2]}_{k}.jpg',jpg_quality=80)
            out.append('ok')
    return out
with ThreadPoolExecutor(8) as x: o=[a for l in x.map(one,sorted({r[1] for r in R})) for a in l]
print(len(R),o.count('ok'),[a for a in o if a!='ok'])
