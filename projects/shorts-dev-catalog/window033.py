"""Check the block edits at the original millisecond timestamps."""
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
  if frames:assert 0<(frm.pts-frames[-1])*v.time_base<=Fraction(17,1000)
  frames.append(frm.pts)
  rgb=frm.to_image().crop((x,y,x+width,y+width))
  fingerprint=hashlib.sha256(rgb.tobytes()).digest()
  dupes+=int(last_hash==fingerprint);last_hash=fingerprint
  if thumb<len(targets) and sec>=targets[thumb]:
   a,b=thumb*214,r*238
   panel.paste(rgb.resize((212,212),Image.Resampling.LANCZOS),(a,b))
   ImageDraw.Draw(panel).text((a+5,b+214),f'{tag}   {float(sec):.4f}s')
   thumb+=1
 assert thumb==6 and frames[0]*v.time_base-first<Fraction(17,1000)
 assert 0<last-frames[-1]*v.time_base<=Fraction(17,1000)
 return dict(shot=tag[:2],window=tag,rangeMs=[t0,t1],square=[x,y,width],pts=frames,adjacentEqual=dupes,survey=hashkey)

def probe():
    b = Q/'033'
    source = P/'trials/033-game-survey.json'
    assert sha(source) == 'ff3db0b766117a53c2da23391637750b0e9c0f8aa8847b216a28151b1272c77b'
    survey = read(source)
    meta = survey['source']
    game = D/'game'/meta['id']
    assert sha(game/'evidence.json') == survey['metadata']
    assert sha(game/meta['name']) == meta['sha256']
    clips = [
        ('G1',638650,644480,488,0,944,'c9317f878adb'),
        ('G2',621630,626880,488,0,944,'f262d47ee92b'),
        ('G3',670830,676650,488,0,944,'0676e458d548'),
        ('G4',684490,690140,488,0,944,'e5f4c1bd936b'),
    ]
    pins = {r['name'][-17:-5]: r['sha256'] for r in survey['surveys']}
    for key, digest in pins.items():
        f = b/f"survey-{meta['id']}-{key}.json"
        assert sha(f)==digest and read(f)['file']==meta['sha256']
        assert sha(f.with_suffix('.jpg'))==read(f)['sheet']
    header = dict(input=sha(source), metadata=survey['metadata'], video=meta['sha256'], surveys=pins,
                  driver=sha(Path(__file__)), surveyRunner=sha(P/'survey.py'), draft=sha(P/'drafts/033-preflight.json'))
    key = hashlib.sha256(json.dumps(header,sort_keys=True).encode()).hexdigest()[:16]
    path = b/f'windows-{key}.json'
    photo = path.with_suffix('.jpg')
    if path.exists():
        assert read(path)['header']==header and sha(photo)==read(path)['photo']
        print(path, sha(path))
        return
    with reserve('blocks-033'):
        assert not path.exists() and not photo.exists()
        sheet = Image.new('RGB',(1284,len(clips)*238),'#101725')
        with av.open(str(game/meta['name'])) as f:
            stream = f.streams.video[0]
            stream.thread_count = 2
            assert not f.streams.audio and (stream.width,stream.height)==(1920,1080)
            assert str(stream.time_base)=='1/1000' and stream.guessed_rate==60
            items = [inspect_cut(f,stream,c,sheet,i) for i,c in enumerate(clips)]
        pts = [v for item in items for v in item['pts']]
        assert len(set(pts))==len(pts)
        for item in items:
            ts=item['pts']
            assert all(b-a in (16,17) for a,b in zip(ts,ts[1:]))
            assert 0<=ts[0]-item['rangeMs'][0]<17 and 0<item['rangeMs'][1]-ts[-1]<=17
        sheet.save(photo,quality=96)
        store(path,dict(header=header,items=items,photo=sha(photo),scale='1/1000',
                        locked=False,fullPlayback=False,publicApproval=False))
        print(path,sha(path),[(i['shot'],len(i['pts']),i['adjacentEqual']) for i in items])


if __name__=='__main__':
    probe()
