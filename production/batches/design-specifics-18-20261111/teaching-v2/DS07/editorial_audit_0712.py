"""CPU-only, current-source contact evidence for DS07–DS12. No render/TTS approval."""
import argparse, hashlib, json, math, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parents[1]
WINDOWS = {
    'DS07': [('kirby',117,141),('kirby',141,157),('kidIcarus',26,36.5),('kidIcarus',81.5,92),('celeste',92.5,103.6)],
    'DS08': [('smash',218.4,247),('smash',254.25,270),('celeste',118,124.8),('ocarina',85.5,91.3),('ocarina',93,97.8),('ocarina',260,265.2)],
    'DS09': [('forza',8,30),('forza',30,64),('forza',90,110.8),('forza',112.2,119),('forza',120.5,149),('rescue',86.5,123)],
    'DS10': [('puyo',8.5,19.5),('puyo',28.4,48),('smash',51.5,78),('smash',78,90),('smash',90,105.5)],
    'DS11': [('pit',8.5,13.3),('pit',43.5,57.8),('zero',8,35.5)],
    'DS12': [('cuphead',2.8,5.8),('cuphead',10.7,14.7),('smash',2,25.5),('smash',57,70.2),('puyo',21,50)],
}

def load(path): return json.loads(path.read_text(encoding='utf-8-sig'))
def save(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
    return h.hexdigest()
def run(args): return subprocess.run(args,check=True,capture_output=True).stdout

def contacts(episodes):
    cache={}
    for ep in episodes:
        registry=load(BASE/ep/'source-review.json'); report=[]
        for key,a,b in WINDOWS[ep]:
            entry=registry[key];path=Path(entry['file'])
            if not path.is_file():
                report.append(dict(source=key,window=[a,b],error='registered source file missing',file=str(path)));continue
            if str(path) not in cache:
                probe=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
                stream=next(s for s in probe['streams'] if s['codec_type']=='video')
                cache[str(path)]=(digest(path),[stream['width'],stream['height']],float(probe['format']['duration']))
            sha,dimensions,duration=cache[str(path)]
            assert sha==entry['sha256'],(ep,key,'current source hash changed')
            assert 0<=a<b<=duration,(ep,key,a,b,duration)
            target=BASE/'local'/ep/'editorial-review-20261211'
            name=f'{key}-{a:g}-{b:g}';folder=target/name;folder.mkdir(parents=True,exist_ok=True)
            count=16;step=(b-a-.04)/(count-1)
            # Decode once per window, never use GPU. Frames are explicit sample evidence.
            run(['ffmpeg','-v','error','-threads','2','-filter_threads','2','-ss',str(a),'-i',str(path),'-t',str(b-a),'-vf',f'fps=1/{step},scale=480:270:force_original_aspect_ratio=decrease,pad=480:270:(ow-iw)/2:(oh-ih)/2', '-frames:v',str(count),'-q:v','3','-y',str(folder/'%02d.jpg')])
            frames=sorted(folder.glob('*.jpg'));board=Image.new('RGB',(1920,4*302+40),'#101810');draw=ImageDraw.Draw(board)
            font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',20)
            draw.text((8,8),f'{ep} {key} source {a:g}–{b:g}s | current SHA {sha[:16]} | sampled, not full playback',fill='white',font=font)
            samples=[]
            for i,f in enumerate(frames):
                x=(i%4)*480;y=40+(i//4)*302
                board.paste(Image.open(f),(x,y));t=a+i*step
                draw.text((x+8,y+274),f'~ {t:.2f}s',fill='white',font=font);samples.append(round(t,4))
            image=target/(name+'.jpg');board.save(image,quality=90)
            report.append(dict(source=key,file=str(path),sourceSha256=sha,dimensions=dimensions,durationSeconds=duration,window=[a,b],image=str(image),sampleTimesApprox=samples,method='16 interval samples; labels approximate fps filter selection; CPU decoder/filter threads 2',visualReviewed=False,continuousPlaybackReviewed=False,audioListened=False))
            print(ep,name,flush=True)
        save(BASE/'local'/ep/'editorial-review-20261211'/'contacts.json',report)

def native_contacts(episodes):
    root=Path('D:/YamyamProduction/design-specifics-18-teaching-v2/unity-captures/native-all-0712-v4')
    for ep in episodes:
        selected=[]
        for folder in sorted((root/ep).iterdir()):
            if not folder.is_dir():continue
            frames=sorted(folder.glob('frame-*.png'))
            # Inspect outcome and a mid-action state. These remain sampled preflight,
            # never promoted to fresh/current-source runtime or motion approval.
            active=[f for f in frames if 180<=int(f.stem.split('-')[-1])<=600]
            choices=([active[len(active)//2],active[-1]] if len(active)>1 else active)
            if folder.name=='12' and ep=='DS08':choices=[frames[-4],frames[-1]]
            if not choices:choices=frames[-2:]
            for f in choices:selected.append((folder.name,f))
        for batch in range(math.ceil(len(selected)/16)):
            items=selected[batch*16:(batch+1)*16];board=Image.new('RGB',(1920,302*math.ceil(len(items)/4)+40),'#101810');draw=ImageDraw.Draw(board);font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',20)
            draw.text((8,8),f'{ep} saved native-v4 preflight | sampled historical output; current source recapture pending',font=font,fill='white')
            for i,(sid,f) in enumerate(items):
                x=i%4*480;y=40+i//4*302;board.paste(Image.open(f).resize((480,270)),(x,y));draw.text((x+5,y+274),f'{sid} frame {int(f.stem.split("-")[-1])} ({int(f.stem.split("-")[-1])/60:.2f}s)',font=font,fill='white')
            target=BASE/'local'/ep/'editorial-review-20261211'/f'native-v4-{batch+1}.jpg';board.save(target,quality=92)
            save(target.with_suffix('.json'),[dict(scene=sid,file=str(f),sha256=digest(f),receipt=str(f.parent/'preflight-success.json')) for sid,f in items]);print(target,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('episodes',nargs='*',default=list(WINDOWS));p.add_argument('--native-existing',action='store_true');args=p.parse_args();(native_contacts if args.native_existing else contacts)(args.episodes)
