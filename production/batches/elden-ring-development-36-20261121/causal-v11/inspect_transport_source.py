"""Decode bounded TS sources once; record actual presentation times, never approximate seeks."""
import argparse,json,hashlib,math
from pathlib import Path
import av
from PIL import Image,ImageDraw,ImageFont

def main():
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);p.add_argument('--times',nargs='+',type=float,required=True);a=p.parse_args()
    targets=sorted(a.times);rows=[];pictures=[];index=0
    with av.open(str(a.source)) as container:
        stream=container.streams.video[0];stream.thread_count=1
        for frame in container.decode(stream):
            t=float(frame.time)
            if index<len(targets) and t>=targets[index]-.001:
                assert t-targets[index]<.10,(targets[index],t)
                im=frame.to_image();assert im.width>=1920 and im.height>=1080
                pictures.append(im);rows.append(dict(requested=targets[index],actualPtsSeconds=t));index+=1
                if index==len(targets):break
    assert index==len(targets),(rows,targets)
    w=500;h=281;canvas=Image.new('RGB',(1500,math.ceil(len(rows)/3)*(h+30)),(20,20,20));d=ImageDraw.Draw(canvas);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    for i,(im,row) in enumerate(zip(pictures,rows)):
        im.thumbnail((w,h));x=i%3*w;y=i//3*(h+30);canvas.paste(im,(x,y));d.text((x+8,y+h+2),f"PTS {row['actualPtsSeconds']:.3f}s",font=font,fill='white')
    a.output.parent.mkdir(parents=True,exist_ok=True);canvas.save(a.output,quality=94)
    digest=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
    a.output.with_suffix('.json').write_text(json.dumps(dict(source=str(a.source),sha256=digest(a.source),frames=rows,contactSheetSha256=digest(a.output),method='sequential full decoder; actual PTS retained',continuousPlayback=False,audioListening=False),indent=2)+'\n','utf8')
    print(a.output,flush=True)
if __name__=='__main__':main()
