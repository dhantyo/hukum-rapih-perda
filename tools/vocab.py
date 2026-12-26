# words printed on typed (not OCR'd) pages of at least MINF Perda files, then every waiting page scored again with them
import re,json,collections as C,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from hukum_rapih import textstore as T
R=Path(__file__).resolve().parents[1]/'data/sources/text/perda';S=Path(__import__('os').environ['PERDA_WORK']);MINF=3
def L(t,k):
    m=re.search(rf'^\s+{k}: \[([^\]]*)\]',t,re.M);return {int(x) for x in m[1].split(',') if x.strip()} if m else set()
def meta(y):
    t=y.read_text();o=re.search(r'^ocr:([\s\S]*?)^\w',t,re.M);oc=L(o[1],'pages') if o else set()
    w=(L(t,'doubtful_pages')|L(t,'low_pages')|L(t,'blank_pages'))-L(t,'read')-L(t,'same')-L(t,'unreadable');return oc,w,L(t,'low_pages')
def words(ys):
    c=C.Counter();q=[]
    for y in ys:
        x=y.with_suffix('.txt')
        if not x.exists(): continue
        oc,w,low=meta(y);ps=x.read_text().split('\f\n');s=set()
        for n,p in enumerate(ps,1):
            if n not in oc and n not in low: s.update(m.lower() for m in T.WORD.findall(p))
            if n in w: q.append((y.stem,n,int(y.parent.name),n in oc,[m.lower() for m in T.WORD.findall(p)]))
        c.update(s)
    return c,q
if __name__=='__main__':
    ys=sorted(R.glob('*/*.yaml'));tot=C.Counter();q=[]
    with ProcessPoolExecutor(4) as ex:
        for c,k in ex.map(words,[ys[i::64] for i in range(64)]): tot.update(c);q+=k
    voc={w for w,n in tot.items() if n>=MINF};allw={w for r in q for w in r[4]};kn=T.known_words(allw);print('vocabulary',len(voc),'waiting pages',len(q),'words',len(allw),'known to dictionaries',len(kn),'more from typed pages',len((allw&voc)-kn))
    out=[(i,n,y,o,len(ws),round(sum(w in kn for w in ws)/max(1,len(ws)),3),round(sum(w in kn or w in voc for w in ws)/max(1,len(ws)),3)) for i,n,y,o,ws in q]
    json.dump(out,open(S/'rescored.json','w'))
    for a,b in((0,1990),(1990,2003),(2003,2011),(2011,2100)):
        x=[r for r in out if a<=r[2]<b];print(a,len(x),'typed',sum(not r[3] for r in x),'under 20 words',sum(r[4]<20 for r in x),{t:sum(r[4]>=20 and r[6]<t for r in x) for t in(.7,.8,.85,.9,.95)})
    json.dump(sorted(voc),open(S/'voc.json','w'))
