from base import *
from PIL import Image
d=read(R/'production/batches/shorts-game-dev-catalog-20261212/catalog.json')
w=Path('D:/YamyamProduction/shorts-game-dev-catalog/v1/work')
intervals=["0 4 19 36 49 55","0 6 14 22 30 39","0 9 17 28 35 44","0 5 11 21 29 37","0 6 13 19 26 39 46","0 10 23 36 44 54 61","0 5 8 14 18 23","0 5 12 19 30 40","0 5 11 17 23 29 40","0 5 12 19 25 41 46","0 7 14 22 32 40 48","0 8 14 19 24 32"]
records={}
for j,r in enumerate(d['rows'][:12]):
 code=r['code'];k=f'{j+1:02d}';src=d['sources'][code];rec=dict(code=code,url=src['url'],sourceSha=sha(w/src['local']),duration=src['duration'],referenceCuesSec=list(map(int,intervals[j].split())),observed=r['sequence'],replacement=r['demo'],game=episodes[k]['game'],audio='원본 전체 내레이션 청취',frames=src['frames'],includedMedia=False)
 records[k]=rec
 if j%4==0:canvas=Image.new('RGB',(1040,1480))
 with Image.open(w/(code+'.jpg')) as im:canvas.paste(im.resize((1040,368)),(0,370*(j%4)))
 if j%4==3:canvas.save(Q/f'ref-{j//4}.jpg',quality=91)
save(H/'reference-map.json',records)
