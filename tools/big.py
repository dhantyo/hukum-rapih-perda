# pages of hard.txt as enlarged, overlapping parts: big/<id>__<page>_<part>.jpg
import subprocess,tempfile,httpx
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from hukum_rapih import text_queue as Q
S=Path(__import__('os').environ['PERDA_WORK']);D=Path(__file__).resolve().parents[1]/'data';O=S/'big';O.mkdir(exist_ok=True);Image.MAX_IMAGE_PIXELS=None
r=lambda *a:[n for x,y in a for n in range(x,y+1)]
W={'perda-kota-sawahlunto_1_2005':(r((38,44)),0),'perda-kab-gunung-mas_1_2019_9':(r((1,4),(7,12)),0),'perda-prov-kalimantan-tengah_1_2003_4':(r((2,37)),'spread'),
 'perda-kab-kepulauan-talaud_8_2009':([8],0),'perda-kab-temanggung_3_2005':([14,15],0),'perda-prov-jawa-tengah_1_1977':([8],0),'perda-prov-jawa-tengah_2_1985':([18],0),'perda-prov-jawa-tengah_10_1999':([21],0),
 'perda-kab-kudus_2_1999':([4],180),'perda-prov-kalimantan-tengah_5_2010':([1],0),'perda-kab-tanjung-jabung-timur_1_2007':([2,3,4],0),
 'perda-prov-daerah-khusus-ibukota-jakarta_6_1999':([154],0),'perda-kab-sarolangun_9_2005':([13],0),'perda-prov-kalimantan-tengah_1_2003_2':([13],0),'perda-kab-kepulauan-siau-tagulandang-biaro_11_2010_2':([4,6],0),'perda-prov-jawa-tengah_8_1980':([10],0)}
def one(i):
    pages,how=W[i];s=Q.stored_text(D,i);done=set(s.checked.read) if s.checked else set();out=[]
    with tempfile.TemporaryDirectory() as d:
        (Path(d)/'x.pdf').write_bytes(httpx.get(s.archive_url,follow_redirects=True,timeout=90).content)
        for n in pages:
            subprocess.run(['pdftoppm','-r','260','-gray','-singlefile','-f',str(n),'-l',str(n),f'{d}/x.pdf',f'{d}/o'],capture_output=True)
            try: im=Image.open(f'{d}/o.pgm').copy()
            except Exception: out.append(f'{i} {n} not drawn');continue
            w,h=im.size
            if how=='spread': parts=[im.crop((0,0,w,h//2)).rotate(180),im.crop((0,h//2,w,h))]
            else:
                if how: im=im.rotate(how)
                w,h=im.size;a=max(w,h);k=.55
                parts=[im.crop((0,0,w,int(h*k))),im.crop((0,int(h*(1-k)),w,h))] if h>=w else [im.crop((0,0,int(w*k),h)),im.crop((int(w*(1-k)),0,w,h))]
            for j,p in enumerate(parts,1): p.thumbnail((2400,2400));p.save(O/f'{i}__{n}_{j}.jpg',quality=82)
            out.append(f'{i[6:]} {n} {w}x{h}'+(' ALREADY READ' if n in done else ''))
    return out
with ThreadPoolExecutor(6) as x:
    for l in x.map(one,W): print(*l,sep=' | ')
