"""CPU contact sheets with exact time labels; not a continuous playback claim."""
import argparse,math,sys
from pathlib import Path
import av
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from make_approved_voice_v2 import read,save,sha

def sample(path,t):
    with av.open(str(path)) as c:
        s=c.streams.video[0];s.thread_count=1
        c.seek(max(0,int(t/s.time_base)),stream=s)
        for f in c.decode(s):
            if float(f.time)>=t-.001:return f.to_image()
    raise ValueError((path,t))

def main():
    p=argparse.ArgumentParser();p.add_argument('--edit',type=Path,required=True);p.add_argument('--movie',type=Path,required=True);a=p.parse_args()
    plan=read(a.edit);out=a.movie.parent/'story-review-375.jpg';rows=[];w=375;h=667
    canvas=Image.new('RGB',(w*3,(h+30)*len(plan['cuts'])),(22,22,22));draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    for i,cut in enumerate(plan['cuts']):
        for j,q in enumerate((.15,.5,.85)):
            t=(cut['startFrame']+q*cut['frames'])/60
            frame=sample(a.movie,t);frame.thumbnail((w,h))
            canvas.paste(frame,(w*j,(h+30)*i));draw.text((w*j+8,(h+30)*i+h+3),f"{plan['episode']} beat {i} {cut['kind']} {t:.3f}s",font=font,fill='white')
            rows.append(dict(beat=i,timeSeconds=t,fraction=q))
    canvas.save(out,quality=92)
    save(out.with_suffix('.json'),dict(source=str(a.movie),sha256=sha(a.movie),editSha256=sha(a.edit),samples=rows,contactSheetSha256=sha(out),continuousPlayback=False,actualHumanListening=False))
    print(out)
if __name__=='__main__':main()
