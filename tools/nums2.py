# nums2.py <round...>: pages not stored yet whose numbers need a second reader: amounts (8+) or table counts (25+) under 95% / 90% the same in OCR
import re,sys,json,collections as C
from pathlib import Path
from hukum_rapih.yamlio import load_yaml
from hukum_rapih import text_queue as Q
S=Path(__import__('os').environ['PERDA_WORK']);D=Path(__file__).resolve().parents[1]/'data'
A=re.compile(r'(?<![\d.,])\d{1,3}(?:[.,] ?\d{3})+(?:[.,]\d{1,2})?(?!\d)');N=re.compile(r'(?<![\w.,/-])\d{2,}(?![\w/-])')
norm=lambda x:re.sub(r'[., ]','',re.sub(r'[.,]\d{1,2}$','',x))
share=lambda a,o:sum((C.Counter(a)&C.Counter(o)).values())/max(1,len(a))
new=[];R=[];k=[]
for r in sys.argv[1:]:
    for y in (S/r/Q.QUEUE).glob('*.yaml'):
        q={p['page']:' '.join(p['rows']) for p in load_yaml(y.read_text())['pages']};s=Q.stored_text(D,y.stem);done=set(s.checked.read)|set(s.checked.unreadable) if s.checked else set()
        for t in (y.parent/y.stem).glob('*.txt'):
            n=int(t.stem)
            if n in done: continue
            x=t.read_text();new.append(t)
            if x.strip()=='⟦kosong⟧': k.append(str(t));continue
            tab='\n'.join(l for l in x.splitlines() if ' | ' in l);o=q.get(n,'')
            a=[norm(v) for v in A.findall(x)];b=N.findall(A.sub(' ',tab))
            sa=share(a,[norm(v) for v in A.findall(o)]);sb=share(b,N.findall(A.sub(' ',o)))
            if len(a)>=8 and sa<.95: R.append((r,y.stem,n,len(a),round(sa,2),str(t),'amounts'))
            elif len(b)>=25 and sb<.9: R.append((r,y.stem,n,len(b),round(sb,2),str(t),'counts'))
print('new',len(new),'blank',len(k),'second reader',C.Counter(i[6] for i in R));json.dump(R,open(S/'nums2.json','w'));json.dump(k,open(S/'newblank.json','w'))
print(*[i[1:5] for i in R if i[6]=='counts'][:12],sep='\n')
