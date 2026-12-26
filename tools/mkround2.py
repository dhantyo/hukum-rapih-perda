# mkround2.py <folder> <pages>: the next pages by rescored.json: before 2011 first, then newer, worst first; files with over MAX pages last
import sys,json,yaml,tempfile,subprocess,collections as C
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from hukum_rapih import text_queue as Q, textstore as T
S=Path(__import__('os').environ['PERDA_WORK']);DATA=Path(__file__).resolve().parents[1]/'data';MAX=40;SCORE=.9;HOLD={'perda-kab-gunung-mas_1_2019_9'}
VOC=set(json.load(open(S/'voc.json')))
def mirrored(jpg):
    from PIL import Image,ImageOps
    im=Image.open(jpg).convert('L');im=im.crop((int(im.width*.12),int(im.height*.09),int(im.width*.88),int(im.height*.95)))
    if sum(im.histogram()[:110])/(im.width*im.height)>=.0004: return False   # dark print: 36 of 89 finds were charts, maps, signature pages (round 6)
    import pymupdf
    from hukum_rapih.pdf.extract import _indra,_indra_lines,rows
    f=jpg.with_suffix('.flip.png')
    ImageOps.mirror(ImageOps.autocontrast(Image.open(jpg).convert('L'),cutoff=0.05)).save(f)
    try:
        with pymupdf.open(f) as d: ws=[w.lower() for w in T.WORD.findall(' '.join(rows(_indra_lines(_indra(),d[0]))))]
    finally: f.unlink()
    if len(ws)<15: return False
    kn=T.known_words(set(ws));return sum(w in kn or w in VOC for w in ws)/len(ws)>=.7
def one(a):
    id_,pages,q=a
    import httpx,pymupdf
    from hukum_rapih.pdf.extract import _one_thread
    from hukum_rapih.sources.dharmasastra import Mapping
    _one_thread()
    s=Q.stored_text(DATA,id_);need=[n for n,_ in pages];back=0
    with tempfile.TemporaryDirectory() as d:
        pdf=Path(d)/'x.pdf'
        try:
            with httpx.Client(headers={'User-Agent':T.USER_AGENT},follow_redirects=True,timeout=httpx.Timeout(30,read=120)) as c:
                T.download(c,Mapping(s.id,s.jenis,s.tahun,s.archive_url,s.sha256,s.bpk_url,None,0),pdf)
            from hukum_rapih.pdf.word import is_word,to_pdf
            if is_word(pdf): pdf=to_pdf(pdf,Path(d))
            Q.write_pictures(pdf,need,q/id_)
            for n,score in pages:
                f=q/id_/f'{n}.jpg'
                if min(pymupdf.Pixmap(str(f)).samples)>200:
                    subprocess.run(['pdftoppm','-r','150','-gray','-jpeg','-singlefile','-f',str(n),'-l',str(n),str(pdf),str(f.with_suffix(''))],check=False,capture_output=True)
                if score<.6 and mirrored(f): f.with_suffix('.txt').write_text(Q.NOTHING_PRINTED+'\n');back+=1
        except Exception as e: return f'FAIL {id_} {type(e).__name__} {str(e)[:80]}'
    (q/f'{id_}.yaml').write_text(yaml.safe_dump(Q.queue_entry(s,need,DATA),allow_unicode=True,sort_keys=False));return back
if __name__=='__main__':
    q=Path(sys.argv[1])/Q.QUEUE;q.mkdir(parents=True,exist_ok=True);N=int(sys.argv[2])
    DONE={(x.parent.name,int(x.stem)) for r in S.glob('round*') for x in (r/Q.QUEUE).glob('*/*.txt')}
    f=C.defaultdict(list);yr={}
    for i,n,y,o,w,k,p in json.load(open(S/'rescored.json')):
        if i not in HOLD and (i,n) not in DONE and (w<20 or p<SCORE): f[i].append((n,p if w>=20 else 0));yr[i]=y
    st=json.load(open(S/'served.json')) if (S/'served.json').exists() else []
    todo=[i for i in f if i not in set(st) and len(f[i])<=MAX];todo.sort(key=lambda i:(yr[i]>=2011,sum(p for _,p in f[i])/len(f[i]),i))
    print('waiting',len(todo),'files',sum(len(f[i]) for i in todo),'pages')
    take,t=[],0
    for i in todo:
        if t+len(f[i])>N: break
        take.append((i,sorted(f[i]),q));t+=len(f[i])
    with ProcessPoolExecutor(5) as x: r=list(x.map(one,take))
    ok=[a[0] for a,b in zip(take,r) if isinstance(b,int)];json.dump(st+ok,open(S/'served.json','w'))
    print(len(ok),'files ok',t,'pages, backs',sum(b for b in r if isinstance(b,int)));print(*[b for b in r if not isinstance(b,int)][:10],sep='\n')
