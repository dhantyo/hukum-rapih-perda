# old spellings OCR saw on a page that the transcript has fewer of, with the modern form in their place
import re,json,collections as C
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from hukum_rapih.yamlio import load_yaml
S=Path(__import__('os').environ['PERDA_WORK'])
PAIRS=[('pebruari','februari'),('nopember','november'),('djakarta','jakarta'),('propinsi','provinsi'),('tehnis','teknis'),('obyek','objek'),('subyek','subjek'),('ijin','izin'),('jang','yang'),('sistim','sistem'),('kwalitas','kualitas'),('hakekat','hakikat'),('azas','asas'),('syah','sah'),('trampil','terampil'),('nasehat','nasihat'),('sekedar','sekadar'),('merubah','mengubah'),('jadual','jadwal'),('tarip','tarif'),('aktip','aktif'),('positip','positif'),('analisa','analisis'),('praktek','praktik'),('apotik','apotek')]
w=lambda t:C.Counter(re.findall(r'[a-z]+',t.lower()))
def one(y):
    e=load_yaml(y.read_text());out=[]
    for p in e['pages']:
        f=y.parent/y.stem/f"{p['page']}.txt"
        if not f.exists() or not p.get('rows'): continue
        o,t=w(' '.join(p['rows'])),w(f.read_text())
        for a,b in PAIRS:
            if o[a]>t[a] and t[b]>o[b]: out.append((str(f),a,b,min(o[a]-t[a],t[b]-o[b]),t[b]))
    return out
if __name__=='__main__':
    ys=[y for k in range(1,40) for y in (S/f'round{k}'/'queue/text-pages').glob('*.yaml')]
    with ProcessPoolExecutor(4) as x: r=[a for l in x.map(one,ys,chunksize=20) for a in l]
    json.dump(r,open(S/'modern.json','w'));print(len(ys),'files; pages',len({a[0] for a in r}),C.Counter(a[1] for a in r).most_common(),'unambiguous',sum(a[3]==a[4] for a in r))
