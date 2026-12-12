"""New, quieter mixes of the three completed episodes. Copy the exact video streams."""
from collection_clock import *
from render_episode import mix_prepared_audio,shared
def stream(p):
    return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:v:0','-c','copy','-f','hash','-hash','sha256','-'],text=True).strip()
def remix(ep):
    s,w,o=paths(ep); prior=load(o/'delivery.json')
    work=route(ep)[1];out=route(ep)[2]
    work.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    if (out/'remix.json').exists():return
    audio=work/'remix.m4a';parts=w/'assembly'
    mix_prepared_audio(parts/'narration-balanced.wav',ROOT/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3',parts/'ambient-list.txt',prior['bodyFrames'],audio)
    checks={}
    for old in prior['files']:
        p=Path(old['path']);assert sha(p)==old['sha256']
        q=out/p.name
        if p.suffix=='.mp4':
            shared.ff('-threads',2,'-i',p,'-i',audio,'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',q)
            shared.check_picture(q,prior['bodyFrames']+720)
            assert stream(q)==stream(p)
        else:shutil.copy2(p,q)
        checks[p.name]=sha(q)
    save(out/'remix.json',dict(episode=ep,priorReceipt=sha(o/'delivery.json'),videoStreamPreserved=True,hashes=checks,bodyFrames=prior['bodyFrames'],gameFrames=prior['gameFrames']))
    print(ep,'remixed',flush=True)
if __name__=='__main__':
    for ep in ('DS01','DS02','DS05'):
        try:remix(ep)
        except Exception:traceback.print_exc()
