# recon.py [--write]: keep an amount only when OCR or the second reader has the same digits; else it is ⟦?⟧
import re,sys,json,yaml,collections as C
from pathlib import Path
from hukum_rapih.yamlio import load_yaml
from hukum_rapih import text_queue as Q
S=Path(__import__('os').environ['PERDA_WORK']);D=Path(__file__).resolve().parents[1]/'data'
A=re.compile(r'(?<![\d.,])\d{1,3}(?:[.,] ?\d{3})+(?:[.,]\d{1,2})?(?!\d)')
norm=lambda x:re.sub(r'[., ]','',re.sub(r'[.,]\d{1,2}$','',x))
nums=lambda t:C.Counter(norm(x) for x in A.findall(t))
STRICT={('perda-prov-kalimantan-tengah_1_2001',n) for n in (35,36,37,38,39,40,41)}|{('perda-kab-banyumas_2_2006',n) for n in (25,26,27,28)}   # both readers guessed at shapes: only OCR confirms
tot=C.Counter();pages=[];ex=[]
for f in sorted((S/'amounts').glob('*.txt')):
    i,n=f.stem.rsplit('__',1);src=S/'heldnum'/f.name
    r=next((p for k in range(1,40) for p in (S/f'round{k}'/Q.QUEUE).glob(f'{i}.yaml') if (p.parent/i/f'{n}.jpg').exists()),None)
    if not src.exists(): src=r.parent/i/f'{n}.txt'
    ocr=nums(' '.join(next(p['rows'] for p in load_yaml(r.read_text())['pages'] if p['page']==int(n))));sec=C.Counter() if (i,int(n)) in STRICT else nums(f.read_text());c=C.Counter()
    def sub(m):
        v=norm(m[0]);k='both' if v in ocr and v in sec else 'second' if v in sec else 'ocr' if v in ocr else 'none';c[k]+=1
        if k=='none': 
            near=[s for s in sec if len(s)==len(v) and sum(a!=b for a,b in zip(s,v))<=2]
            if near: c['second differs by 1-2 digits']+=1; ex.append((i[6:],n,m[0],near[0]))
            return '⟦?⟧'
        return m[0]
    t=A.sub(sub,src.read_text());tot+=c;N=sum(c[k] for k in('both','second','ocr','none'));pages.append((round(c['none']/max(1,N),2),N,i,int(n),src.parent.name=='heldnum'))
    out=S/sys.argv[1]/Q.QUEUE/i;out.mkdir(parents=True,exist_ok=True);(out/f'{n}.txt').write_text(t)
    y=out.parent/f'{i}.yaml';e=load_yaml(y.read_text()) if y.exists() else {'sha256':load_yaml(r.read_text())['sha256'],'pages':[]}
    if not any(p['page']==int(n) for p in e['pages']): e['pages'].append({'page':int(n)})
    y.write_text(yaml.safe_dump(e))
print(dict(tot));print('pages',len(pages),'with nothing dropped',sum(p[0]==0 for p in pages),'over half dropped',sum(p[0]>.5 for p in pages));print(sorted(pages,reverse=True)[:14]);print(*ex[:14],sep='\n')
