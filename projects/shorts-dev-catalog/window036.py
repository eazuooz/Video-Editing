"""Check landmarks and nearby cues at their original 30Hz presentation times."""
from series import Q, P, D, sha, read, store, reserve
import av
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw
from fractions import Fraction


def inspect_cut(f,v,limits,panel,r):
 tag,t0,t1,hashkey=limits
 assert t0<t1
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
  rgb=frm.to_image()
  fingerprint=hashlib.sha256(rgb.tobytes()).digest()
  dupes+=int(last_hash==fingerprint);last_hash=fingerprint
  if thumb<len(targets) and sec>=targets[thumb]:
   a,b=(thumb%3)*452,(r*2+thumb//3)*280
   panel.paste(rgb.resize((450,253),Image.Resampling.LANCZOS),(a,b))
   ImageDraw.Draw(panel).text((a+5,b+256),f'{tag}   {float(sec):.4f}s')
   thumb+=1
 assert thumb==6 and frames[0]*v.time_base-first<Fraction(1,30)
 assert 0<last-frames[-1]*v.time_base<=Fraction(1,30)
 return dict(shot=tag[:2],window=tag,rangeMs=[t0,t1],viewport=[0,0,1920,1080],pts=frames,adjacentEqual=dupes,survey=hashkey)

def probe():
    b = Q/'036'
    source = P/'trials/036-game-survey.json'
    assert sha(source) == '93512eb412de1cb9f8d6edc730d9b3aa2082d053921872a043aa43f6160f94f7'
    survey = read(source)
    meta = survey['source']
    game = D/'game'/meta['id']
    assert sha(game/'evidence.json') == survey['metadata']
    assert sha(game/meta['name']) == meta['sha256']
    clips = [
        ('G1',229000,237000,'05dbf36211a1'),
        ('G2',219400,226800,'a72fa542ff37'),
        ('G3',149000,157100,'05dbf36211a1'),
        ('G4',239000,246900,'05dbf36211a1'),
    ]
    assert sha(P/'plans/034.json')==survey['priorPlanSha']
    for _,start,end,_ in clips:
        assert all(end<=a*1000 or start>=z*1000 for a,z in survey['excluded'])
    pins = {r['name'][-17:-5]: r['sha256'] for r in survey['surveys']}
    for key, digest in pins.items():
        f = Q/'034'/f"survey-{meta['id']}-{key}.json"
        assert sha(f)==digest and read(f)['file']==meta['sha256']
        assert sha(f.with_suffix('.jpg'))==read(f)['sheet']
    header = dict(input=sha(source), metadata=survey['metadata'], video=meta['sha256'], surveys=pins,
                  driver=sha(Path(__file__)), surveyRunner=sha(P/'survey.py'), analysis=sha(P/'trials/036-reference-listening.json'))
    key = hashlib.sha256(json.dumps(header,sort_keys=True).encode()).hexdigest()[:16]
    path = b/f'windows-{key}.json'
    photo = path.with_suffix('.jpg')
    if path.exists():
        assert read(path)['header']==header and sha(photo)==read(path)['photo']
        print(path, sha(path))
        return
    with reserve('landmarks-036'):
        assert not path.exists() and not photo.exists()
        sheet = Image.new('RGB',(1356,len(clips)*560),'#101725')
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
