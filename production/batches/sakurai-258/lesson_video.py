"""Compose real-time Unity/game cuts and explanation plates against verified voice times."""
import argparse
from contextlib import contextmanager
from functools import lru_cache
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import av
from PIL import Image
from check_scenes import check
from inspect_design import ROOT, TEACH, sha, audio_hash
from inventory import HERE, LOCAL, DRIVES, load, save
from lesson_sound import make_mix

GRID=ROOT/'projects/animation-breaking-down-attack-animations/production/grid-v1'
sys.path.insert(0,str(GRID))
import caption_pipeline as captions

FRAMES=60
CARD=TEACH/'local/DS01/branding-and-membership.mp4'
CARD_HASH='a6c30d9b0d9d142ad5f9adc3dbf3ea07548a6706591b741ca0438b7d71815ac4'


class Source:
    """Use actual presentation times, including 29.97 recordings."""
    def __init__(self, path, sequential):
        self.file=av.open(str(path))
        self.video=self.file.streams.video[0]
        self.video.thread_count=2
        self.fps=float(self.video.average_rate)
        self.sequential=sequential
        self.frames=iter(())
        self.last=None
        self.index=-1

    def read(self, i):
        if self.index==i:
            return self.last
        if self.index<0 or self.index>i or (i-self.index>100 and not self.sequential):
            timestamp=0 if self.sequential else int(i/self.fps/float(self.video.time_base))
            self.file.seek(timestamp,stream=self.video,backward=True)
            self.frames=self.file.decode(self.video)
        for frame in self.frames:
            index=round(frame.time*self.fps)
            if index<i:continue
            if abs(index-i)>1:raise ValueError((self.file.name,i,index))
            self.index=index
            self.last=frame.to_image()
            return self.last
        raise EOFError((self.file.name, i))

@contextmanager
def open_media(sources):
    pool={}
    @lru_cache(12)
    def cached(k,i):
        # Panels can play different parts of one recording at the same time.
        # Reuse an advancing reader instead of seeking at every panel boundary.
        readers=pool[k]
        near=[s for s in readers if 0<=i-s.index<=100]
        if near:
            source=max(near,key=lambda s:s.index)
            readers.remove(source)
        elif len(readers)<3 and readers[0].index>=0 and not readers[0].sequential:
            source=Source(sources[k],False)
        else:
            source=readers.pop(0)
        readers.append(source)
        return source.read(i)
    def grab(k,t):
        if k not in pool:
            pool[k]=[Source(sources[k],k=='mansion')]
        return cached(k,max(0,int(t*pool[k][0].fps+1e-6)))
    try:
        yield grab
    finally:
        cached.cache_clear()
        for readers in pool.values():
            for source in readers:source.file.close()


def model(code, work):
    path,script=check(code,files=True,subtitles=True)
    source=load(path.parent/'source-review.json')['media']
    paths={k:ROOT/v['file'] for k,v in source.items()}
    paths['brand']=CARD
    assert sha(CARD)==CARD_HASH
    spec=importlib.util.spec_from_file_location('plates_'+code,path.parent/'plates.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    manifest=load(work/'tts-manifest.json')
    assert (ROOT/manifest['paths']['script']).resolve()==path.resolve()
    assert manifest['slug']=='sakurai-'+script['episode'].lower()
    return script,module,paths


def bind(module,clock):
    lengths={s['id']:(s['actionEndFrameExclusive']-s['startFrame'])/60 for s in clock['scenes']}
    module.REFERENCE_SECONDS.update(lengths)
    if hasattr(module,'CUE_FRAMES'):
        for s in clock['scenes']:
            module.CUE_FRAMES[s['id']]=[c['startFrame']-s['startFrame'] for c in clock['cues'] if c['scene']==s['id']]


def write_ass(clock,output):
    font=captions.measured_font(Path('C:/Windows/Fonts/NotoSansKR-VF.ttf'),500)
    text=captions.ass_header('Noto Sans KR')
    for cue in clock['cues']:
        span=dict(start=cue['startFrame']/60,end=cue['endFrameExclusive']/60)
        text+=captions.ass_events(span,captions.geometry(cue['ko'],font))
    output.write_text(text,encoding='utf-8-sig')


def play(module,clock,grab):
    for i in range(120):yield grab('brand',i/60)
    head=120
    for s in clock['scenes']:
        start,stop=s['startFrame'],s['actionEndFrameExclusive']
        assert head==start<stop<=s['endFrameExclusive']
        print('scene',s['id'],start,stop,flush=True)
        for i in range(stop-start):
            frame=module.render(s['id'],i/(stop-start),grab)
            yield frame
        for _ in range(s['endFrameExclusive']-stop):yield frame
        head=s['endFrameExclusive']
    assert head==120+clock['bodyFrames']
    for i in range(120,720):yield grab('brand',i/60)


def validate(video,total):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(video)]))
    v,a=data['streams']
    assert (v['width'],v['height'],v['avg_frame_rate'],v['pix_fmt'],int(v['nb_frames']))==(1920,1080,'60/1','yuv420p',total)
    assert a['codec_type']=='audio' and int(a['sample_rate'])==48000
    assert abs(float(a['duration'])-total/60)<.04
    return audio_hash(video)


def render(code,work):
    from lesson_sound import windows
    script,module,paths=model(code,work)
    ep=script['episode']
    timed=work/'clock'
    clock=load(timed/'clock.json')
    assert clock['episode']==ep and clock['fps']==60
    assert [s['id'] for s in clock['scenes']]==[s['id'] for s in script['scenes']]
    assert clock['narrationSha256']==sha(timed/'narration.wav')
    assert clock['subtitleSha256']==sha(Path(module.__file__).parent/'subtitle-pairs.json')
    assert all(s['chunkSha256']==sha(work/'voice/chunks'/(s['id']+'-scene.wav')) for s in clock['scenes'])
    bind(module,clock)
    list(windows(module,clock))
    total=clock['bodyFrames']+720
    need=8*2**30 + total*100_000
    if shutil.disk_usage(work).free<need:raise OSError('Not enough space on D for both masters and checks')
    result=work/'output'/ep
    if result.exists():raise FileExistsError(f'Protect previous result: {result}')
    stage=work/'encoding'
    stage.mkdir(exist_ok=True)
    write_ass(clock,stage/'captions.ass')
    mix=make_mix(work/'audio',module,clock,paths,timed/'narration.wav')
    args=['ffmpeg','-nostdin','-v','error','-xerror','-y','-threads','2','-filter_complex_threads','3',
          '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','pipe:0','-i',str(mix),
          '-filter_complex','[0:v]scale=out_color_matrix=bt709,format=yuv420p,split=2[clean][bg];[bg]ass=captions.ass[captioned]']
    for name in ['clean','captioned']:
        args+=['-map','['+name+']','-map','1:a:0','-c:a','copy','-c:v','libx264','-threads:v','3',
               '-preset','veryfast','-crf','16','-g','120','-video_track_timescale','60000',
               '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',
               f'{ep}.{name}.mp4']
    with open_media(paths) as grab, subprocess.Popen(args,cwd=stage,stdin=subprocess.PIPE,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS) as ff:
        for n,frame in enumerate(play(module,clock,grab),1):
            assert frame.size==(1920,1080) and frame.mode=='RGB'
            ff.stdin.write(frame.tobytes())
        ff.stdin.close()
        if ff.wait() or n!=total:raise RuntimeError((n,total))
    assert validate(stage/f'{ep}.clean.mp4',total)==validate(stage/f'{ep}.captioned.mp4',total)
    for lang in ('ko','en'):shutil.copyfile(timed/f'{ep}.{lang}.srt',stage/f'{ep}.{lang}.srt')
    save(stage/'receipt.json',dict(episode=ep,frames=total,captionPairs=len(clock['cues']),stage='encoded-awaiting-review',
          clock=sha(timed/'clock.json'),plates=sha(Path(module.__file__)),hashes={p.name:sha(p) for p in stage.glob(ep+'.*')}))
    result.parent.mkdir(exist_ok=True)
    stage.rename(result)
    print(result,flush=True)

def sample(code,work):
    """Read back material on D without making a second encode during speech generation."""
    import soundfile as sf
    script,module,paths=model(code,work)
    cues=load(Path(module.__file__).parent/'subtitle-pairs.json')['scenes']
    print('quick scene samples, not final timings')
    count=len(cues)
    sheet=Image.new('RGB',(3*375,211*count))
    with open_media(paths) as grab:
        assert all(grab('brand',i/60).size==(1920,1080) for i in (0,119,120,719))
        for j,block in enumerate(cues):
            sid=block['id']
            wav=work/'voice/chunks'/f'{sid}-scene.wav'
            if wav.is_file():
                module.REFERENCE_SECONDS[sid]=sf.info(wav).duration
            if code=='A01' and sid=='01':module.REFERENCE_SECONDS[sid]=16.6
            for col,u in enumerate((.12,.52,.88)):
                frame=module.render(sid,u,grab)
                assert frame.size==(1920,1080) and frame.mode=='RGB'
                sheet.paste(frame.resize((375,211)),(col*375,j*211))
            print(sid,flush=True)
    folder=work/'qa'
    folder.mkdir(exist_ok=True)
    sheet.save(folder/'preflight.jpg',quality=92)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--code',required=True)
    parser.add_argument('--work',type=Path,required=True)
    parser.add_argument('--render',action='store_true')
    args=parser.parse_args()
    folder=args.work.resolve()
    assert folder.drive.upper() in DRIVES and folder.is_relative_to(LOCAL)
    (render if args.render else sample)(args.code,folder)
