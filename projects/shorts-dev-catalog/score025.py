"""Native shots for the dressing-room experiment. All world distances in cm."""
from pilot025 import capture, root, sha, store, read, P, W
import csv
from PIL import Image,ImageDraw


def shot(cue, view, x, y, span, yaw=0, pitch=0, heel=0, lift=0, shorten=0,
         sit=0, action=0, phase=0, step=0, toe=0, breath=0):
    assert 0<=heel<=8 and 0<=shorten<=8 and 0<=lift<=8 and 0<=sit<=1
    return dict(id=cue,view=view,cx=x,cy=y,size=span,yaw=yaw,pitch=pitch,
        heel=heel,lift=lift,shorten=shorten,sit=sit,action=action,phase=phase,step=step,toe=toe,breath=breath)


def samples():
    return [
        shot(3,0,-16,88,220,21,6),
        shot(3,0,-16,88,220,21,6,sit=.52),
        shot(4,0,-16,68,172,15,5,sit=1),
        shot(5,1,6,13,53),
        shot(6,1,6,13,53,heel=8),
        shot(7,1,6,13,53,heel=8,lift=8),
        shot(8,0,-16,88,220,21,6,8,8),
        shot(9,2,-27,41,105,6,1,8,8,sit=1),
        shot(10,3,8,102,166,8,3,phase=1),
        shot(10,3,22,112,72,0,0,8,8,phase=1),
        shot(11,3,22,112,72,0,0,8,8,phase=1,action=1),
        shot(12,2,-27,41,105,6,1,8,8,sit=1),
        shot(13,4,0,88,221,phase=.1),
        shot(13,4,0,88,221,phase=1),
        shot(14,4,0,128,120,0,0,8,8,phase=1),
        shot(15,4,0,137,51,0,0,8,8,phase=1),
        shot(16,0,-12,89,212,10,2),
        shot(17,1,5,29,75,heel=8,lift=8,shorten=8),
        shot(18,1,5,29,75),
        shot(19,1,5,29,75,heel=8,lift=8,shorten=8),
        shot(20,2,-27,41,105,6,1,8,8,8,sit=1),
        shot(20,3,14,106,127,0,0,8,8,8,phase=1),
        *[shot(21,5,0,86,214,18,5,phase=i/8) for i in (0,2,4,7)],
        shot(22,6,7,10,43),
        shot(23,6,7,10,43,heel=8,lift=8,shorten=8),
        shot(24,6,7,10,43,heel=8,lift=8,shorten=8,toe=1),
        *[shot(24,7,3,47,116,heel=8,lift=8,shorten=8,step=x,toe=1)for x in (-15,0,15)],
        shot(25,8,-9,44,121,heel=8,lift=8,shorten=8,step=-38,toe=1),
        shot(25,8,-9,44,121,heel=8,lift=8,shorten=8,step=-32,toe=1)
    ]


def inspect(folder,config):
    version,n,seat=(folder/'done.txt').read_text('utf-8-sig').split()
    assert version==config['engine']['version'] and int(n)==len(samples())==config['count']
    logs=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    assert len(logs)==len(samples())
    grid=Image.new('RGB',(5*216,7*234),'#14233a')
    ink=ImageDraw.Draw(grid)
    hashes={}
    for i,row in enumerate(logs):
        assert int(row['frame'])==i and int(row['id'])==samples()[i]['id']
        path=folder/f'{i:05}.png'
        hashes[path.name]=sha(path)
        x=i%5*216;y=i//5*234
        with Image.open(path) as im:
            assert im.size==(1080,1080)
            grid.paste(im.resize((215,215),Image.Resampling.LANCZOS),(x,y))
        ink.text((x+4,y+216),f"{i:02}  line {row['id']}  view {row['view']}")
    piece=root/(folder.name+'.png')
    if not piece.exists():grid.save(piece)
    assert Image.open(piece).tobytes()==grid.tobytes()
    doc=dict(config=config,folder=folder.name,trace=sha(folder/'trace.csv'),images=hashes,plate=sha(piece),seatCm=float(seat),reviewed=False)
    f=piece.with_suffix('.json')
    if not f.exists():store(f,doc)
    assert read(f)==doc
    print(piece.name,sha(f),seat)

if __name__=='__main__':
    inspect(*capture('pilot',samples()))
