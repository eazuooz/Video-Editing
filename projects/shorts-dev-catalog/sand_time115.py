"""Read the stored 115 candidate at its real clock. A 30 fps label was rounded."""
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys

import av
from PIL import Image,ImageDraw

import sand115 as media
from series import disk,guard,sha,read,reserve

FILE=media.FOLDER/'game-avc-137.mp4'
SOURCE='105730836c5e4c15674d17ea13074f4416f10bee4f6b917ef82a0334f77f9013'
DRIVER='38496e29e34c4af0108092473a84d16e0b7028b22af1c8113d4abd631d89bb6f'
HOLD='b19fb6768b79fabb8d001e0dd8e8f3da84bece45dc6f4b3148dba64e43f03f65'
SHEET=media.ROOT/'sandboxels-actual-clock-v1.jpg'
SURVEY=SHEET.with_suffix('.json')
PROOF=media.FOLDER/'evidence.json'
RATE=Fraction(2963,100)
SCALE=Fraction(1,11852)
COUNT=7537


def inputs():
    lead=media.inputs()
    assert __debug__ and sha(media.SCRIPT)==DRIVER and sha(FILE)==SOURCE and FILE.stat().st_size==media.SIZE
    assert sha(media.RESULT)==HOLD and read(media.RESULT)==dict(start=sha(media.ATTEMPT),status='hold',
                                                               phase='probe',reason='check-stream')
    assert read(media.ATTEMPT)==dict(driver=DRIVER,lead=sha(media.LEAD),query=sha(media.QUERY),format='137',n=115)
    assert not any(p.exists() for p in (SHEET,SURVEY,PROOF))
    return lead


def analyse(pin):
    lead=inputs()
    assert sha(Path(__file__))==pin
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
          'format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,time_base,start_time',
          '-of','json',str(FILE)],stderr=subprocess.DEVNULL,timeout=60))
    v,=probe['streams']
    assert (v['codec_type'],v['codec_name'],v['width'],v['height'])==('video','h264',1920,1080)
    assert Fraction(v['r_frame_rate'])==Fraction(v['avg_frame_rate'])==RATE
    assert Fraction(v['time_base'])==SCALE and float(v['start_time'])==0
    assert abs(float(probe['format']['duration'])-COUNT/RATE)<.000001
    sheet=Image.new('RGB',(1280,3200))
    draw=ImageDraw.Draw(sheet)
    samples=[]
    with av.open(str(FILE)) as source:
        stream,=source.streams
        assert stream.time_base==SCALE and stream.average_rate==RATE
        stream.thread_count=2
        for i,frame in enumerate(source.decode(stream)):
            assert frame.time_base==SCALE and frame.pts==400*i and (frame.width,frame.height)==(1920,1080)
            j=len(samples)
            if j<64 and frame.pts*SCALE>=j*4:
                x,y=j%4*320,j//4*200
                sheet.paste(frame.reformat(320,180,'rgb24').to_image(),(x,y))
                draw.text((x+5,y+182),f'{i}   {frame.time:.3f}s')
                samples.append(dict(frame=i,pts=frame.pts))
    assert i+1==COUNT and len(samples)==64 and inputs()==lead and sha(Path(__file__))==pin
    with SHEET.open('xb') as f:
        sheet.save(f,format='JPEG',quality=95)
    media.create(SURVEY,dict(clip=media.CLIP,source=SOURCE,origin=sha(media.LEAD),hold=HOLD,
                 method=pin,actualRate=str(RATE),timeBase=str(SCALE),firstPts=0,delta=400,decoded=COUNT,
                 samples=samples,sheet=sha(SHEET),continuousVisualReview=False,publicUseConfirmed=False))
    doc={k:lead[k] for k in ('url','id','title','author','channel','license')}
    doc.update(name=FILE.name,format='137',probe=probe,sha256=SOURCE,muted=True,source=sha(media.LEAD),
               study=sha(media.QUERY),localReviewOnly=True,publicUseConfirmed=False,humanApproved=False,
               selected=False,observationOnly=True,alternateGame=True,game='Sandboxels',priorHold=HOLD,
               clock=sha(SURVEY),reportedFps=30,verifiedFps=str(RATE),decoded=COUNT)
    media.create(PROOF,doc)
    print(COUNT,sha(SURVEY),sha(PROOF))


if __name__=='__main__':
    if len(sys.argv)==1:
        print(inputs()['title'],sha(Path(__file__)))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        disk()
        assert media.slot.clear(guard())
        with reserve('sandboxels-time-115'):
            analyse(sys.argv[2])
    else:
        raise SystemExit('Inspect, then --once with the driver SHA')
