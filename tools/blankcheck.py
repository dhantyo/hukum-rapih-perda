# blankcheck.py <round>: pages marked blank, drawn again by Poppler; a contact sheet of any whose two pictures differ, and of the rest
import sys,subprocess,tempfile,json,collections as C
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import httpx
from PIL import Image,ImageOps
from hukum_rapih import text_queue as Q, textstore as T
S=Path(__import__('os').environ['PERDA_WORK']);r=S/sys.argv[1]/Q.QUEUE;D=Path(__file__).resolve().parents[1]/'data'
seen=set(json.loads((S/'blankok.json').read_text())) if (S/'blankok.json').exists() else set()
k=[p for p in sorted(r.glob('*/*.txt')) if p.read_text().strip()=='⟦kosong⟧' and str(p) not in seen];by=C.defaultdict(list)
for p in k: by[p.parent.name].append(p)
def ink(im): 
    im=im.convert('L');im=im.crop((int(im.width*.05),int(im.height*.05),int(im.width*.95),int(im.height*.95)));return sum(im.histogram()[:128])/(im.width*im.height)
def one(i):
    out=[]
    with tempfile.TemporaryDirectory() as d:
        try:
            with httpx.Client(follow_redirects=True,timeout=40,headers={'User-Agent':T.USER_AGENT}) as c: (Path(d)/'x.pdf').write_bytes(c.get(Q.stored_text(D,i).archive_url).content)
        except Exception as e: return [(p,None,None) for p in by[i]]
        for p in by[i]:
            subprocess.run(['pdftoppm','-r','75','-gray','-singlefile','-f',p.stem,'-l',p.stem,f'{d}/x.pdf',f'{d}/o'],capture_output=True)
            try: a=Image.open(f'{d}/o.pgm').copy();out.append((p,ink(a),a));Path(f'{d}/o.pgm').unlink()
            except Exception: out.append((p,None,None))
    return out
with ThreadPoolExecutor(12) as x: res=[y for z in x.map(one,by) for y in z]
bad=[];ok=[]
for p,i,a in res:
    m=ink(Image.open(p.with_suffix('.jpg')));(bad if i is None or abs(i-m)>.004 else ok).append((p,m,i,a))
print(len(k),'blank;','differ or not drawn',len(bad));print(*[(p.parent.name[6:]+'/'+p.stem,round(m,4),None if i is None else round(i,4)) for p,m,i,_ in bad][:40],sep='\n')
def sheet(l,f):
    W,H=136,190;c=18;o=Image.new('L',(c*W,(len(l)//c+1)*H),190)
    for n,(p,m,i,a) in enumerate(l):
        im=a if a is not None and f=='bad' else Image.open(p.with_suffix('.jpg'));im=ImageOps.autocontrast(im.convert('L'),cutoff=0.05);im.thumbnail((W-4,H-4));o.paste(im,(n%c*W,n//c*H))
    o.save(S/f'sheet_{f}.png')
ok.sort(key=lambda x:-x[1]);sheet(ok,'ok');sheet(bad,'bad');(S/'blank_last.json').write_text(json.dumps([str(p) for p,*_ in ok]))
