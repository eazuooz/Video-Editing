"""Inspect bounded source instants with CPU decoding and explicit sample provenance."""
import argparse, math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from inspect_picture_beats import sample
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from make_approved_voice_v2 import save,sha

def main():
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--times',nargs='+',type=float,required=True);p.add_argument('--width',type=int,default=480)
    a=p.parse_args();w=a.width;h=round(w*9/16);cols=3
    canvas=Image.new('RGB',(cols*w,math.ceil(len(a.times)/cols)*(h+28)),(20,20,20));d=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    for i,t in enumerate(a.times):
        frame=sample(a.source,t);assert frame.width>=1920 and frame.height>=1080
        frame.thumbnail((w,h));x=(i%cols)*w;y=(i//cols)*(h+28)
        canvas.paste(frame,(x,y));d.text((x+8,y+h+3),f'{t:.3f}s',font=font,fill='white')
    a.output.parent.mkdir(parents=True,exist_ok=True);canvas.save(a.output,quality=92)
    save(a.output.with_suffix('.json'),dict(source=str(a.source),sha256=sha(a.source),
       samplesSeconds=a.times,sheetSha256=sha(a.output),continuousPlayback=False,audioListening=False))
    print(a.output)
if __name__=='__main__':main()
