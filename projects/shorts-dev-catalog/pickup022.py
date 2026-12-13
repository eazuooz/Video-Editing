"""Identify the chest placement and ore count from actual nearby source frames."""
from candidate_windows import *
def main():
 r=Q/'022';f=P/'trials/022-framing.json';d=read(f)
 assert sha(f)=='b0f2917cf80f5267c8cb88cc523a6768e4a23f4c4ba168f10732bedb1c7cc0af'
 m=read(P/'trials/022-game.json')['gameCandidate'];src=D/'game'/m['id']/m['name']
 assert sha(src)==m['sha256'] and sha(r/d['receipt'])==d['sha256']
 proof=read(r/d['receipt']);name='events-'+sha(Path(__file__))[:16]
 picture=r/(name+'.jpg');report=r/(name+'.json')
 if report.exists():
  assert sha(picture)==read(report)['sheet'];print(report);return
 with reserve('022-output-events'):
  assert not picture.exists() and not report.exists()
  sheet=Image.new('RGB',(8*156,6*176),'#101725');events=[];draw=ImageDraw.Draw(sheet)
  with av.open(str(src))as f:
   v=f.streams.video[0];v.thread_count=2
   assert v.time_base==Fraction(1,15360) and v.average_rate==60 and not f.streams.audio
   for shot,t0,step,rect in [('G2',478.55,10,(964,443,1184,663)),('G4a',551.1,20,(834,442,1024,632)),('G4b',559,44,(947,461,1063,577))]:
    trial=next(s for s in proof['items']if s['shot']==shot)
    pts=[round(t0*60+i*step)*256 for i in range(16)]
    assert all(p in trial['pts'] for p in pts)
    v0=pts[0];f.seek(v0,stream=v,backward=True);seq=f.decode(v)
    for p in pts:
     frame=next(seq)
     while frame.pts<p:frame=next(seq)
     assert frame.pts==p
     im=frame.to_image().crop(rect)
     j=len(events);x=j%8*156;y=j//8*176
     sheet.paste(im.resize((154,154),Image.Resampling.LANCZOS),(x,y))
     draw.text((x+8,y+155),f'{shot} {p/15360:.3f}')
     events.append(dict(testShot=shot,pts=p,rect=rect,raw=hashlib.sha256(im.tobytes()).hexdigest()))
  sheet.save(picture,quality=98,subsampling=0)
  store(report,dict(driver=sha(Path(__file__)),sheet=sha(picture),source=m['sha256'],events=events))
  print(picture,sha(report))
if __name__=='__main__':main()
