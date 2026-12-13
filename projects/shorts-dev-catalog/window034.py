"""Check the roof and hallway runs at their original 30Hz presentation times."""
from series import Q, P, D, sha, read, store, reserve
import av
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw
from fractions import Fraction


def inspect_cut(f,v,limits,panel,r):
 tag,t0,t1,x,y,width,hashkey=limits
 assert 0<=x<=1920-width and 0<=y<=1080-width and t0<t1
 first,last=Fraction(t0,1000),Fraction(t1,1000)
 f.seek(int(first/v.time_base),stream=v,backward=True)
 frames=[];thumb=0;dupes=0;last_hash=None
 targets=[first+(last-first-Fraction(35,1000))*i/5 for i in range(6)]
 for frm in f.decode(v):
  sec=frm.pts*v.time_base
  if sec<first:continue
  if sec>=last:break
  assert frm.time_base==v.time_base
  if frames:assert (frm.pts-frames[-1])*v.time_base==Fraction(1,30)
  frames.append(frm.pts)
  rgb=frm.to_image().crop((x,y,x+width,y+width))
  fingerprint=hashlib.sha256(rgb.tobytes()).digest()
  dupes+=int(last_hash==fingerprint);last_hash=fingerprint
  if thumb<len(targets) and sec>=targets[thumb]:
   a,b=thumb*214,r*238
   panel.paste(rgb.resize((212,212),Image.Resampling.LANCZOS),(a,b))
   ImageDraw.Draw(panel).text((a+5,b+214),f'{tag}   {float(sec):.4f}s')
   thumb+=1
 assert thumb==6 and frames[0]*v.time_base-first<Fraction(1,30)
 assert 0<last-frames[-1]*v.time_base<=Fraction(1,30)
 return dict(shot=tag[:2],window=tag,rangeMs=[t0,t1],square=[x,y,width],pts=frames,adjacentEqual=dupes,survey=hashkey)

def probe():
    b = Q/'034'
    source = P/'trials/034-game-survey.json'
    assert sha(source) == '52ef97d7b4ce2c715b6cef0f8b556b4b1d379fc8aef6db29e22bcb9173db5881'
    survey = read(source)
    meta = survey['source']
    game = D/'game'/meta['id']
    assert sha(game/'evidence.json') == survey['metadata']
    assert sha(game/meta['name']) == meta['sha256']
    clips = [
        ('G1',106300,112900,430,0,1060,'47f0e31c4292'),
        ('G2',113900,117000,430,0,1060,'47f0e31c4292'),
        ('G3',157200,163400,430,0,1060,'bdca2a816138'),
        ('G4',212100,219300,430,0,1060,'a72fa542ff37'),
    ]
    pins = {r['name'][-17:-5]: r['sha256'] for r in survey['surveys']}
    for key, digest in pins.items():
        f = b/f"survey-{meta['id']}-{key}.json"
        assert sha(f)==digest and read(f)['file']==meta['sha256']
        assert sha(f.with_suffix('.jpg'))==read(f)['sheet']
    header = dict(input=sha(source), metadata=survey['metadata'], video=meta['sha256'], surveys=pins,
                  driver=sha(Path(__file__)), surveyRunner=sha(P/'survey.py'), draft=sha(P/'drafts/034-preflight.json'))
    key = hashlib.sha256(json.dumps(header,sort_keys=True).encode()).hexdigest()[:16]
    path = b/f'windows-{key}.json'
    photo = path.with_suffix('.jpg')
    if path.exists():
        assert read(path)['header']==header and sha(photo)==read(path)['photo']
        print(path, sha(path))
        return
    with reserve('roof-034'):
        assert not path.exists() and not photo.exists()
        sheet = Image.new('RGB',(1284,len(clips)*238),'#101725')
        with av.open(str(game/meta['name'])) as f:
            stream = f.streams.video[0]
            stream.thread_count = 2
            assert not f.streams.audio and (stream.width,stream.height)==(1920,1080)
            assert str(stream.time_base)=='1/15360' and stream.guessed_rate==30
            items = [inspect_cut(f,stream,c,sheet,i) for i,c in enumerate(clips)]
        pts = [v for item in items for v in item['pts']]
        assert len(set(pts))==len(pts)
        for item in items:
            ts=item['pts']
            assert all(b-a==512 for a,b in zip(ts,ts[1:]))
            assert ts[0]*1000==15360*item['rangeMs'][0] and (ts[-1]+512)*1000==15360*item['rangeMs'][1]
        sheet.save(photo,quality=96)
        store(path,dict(header=header,items=items,photo=sha(photo),scale='1/15360',
                        locked=False,fullPlayback=False,publicApproval=False))
        print(path,sha(path),[(i['shot'],len(i['pts']),i['adjacentEqual']) for i in items])


if __name__=='__main__':
    probe()
