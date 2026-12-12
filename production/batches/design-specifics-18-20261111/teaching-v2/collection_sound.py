from collection_edits import *
from render_episode import audio_mix, validate_body_alignment
from timing_integrity import validate_voice_timing
from sequence import shared,verify_media,windows
import json,hashlib
def fingerprint(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
def facts(ep,p,reg):
    src,w,o=route(ep);stem=load(w/'tts-manifest.json')['tts']['filenameStem'];v=w/'voice'/(stem+'.wav')
    proof=validate_voice_timing(load(v.with_suffix('.timing.json')),load(src/'narration.json'),v,v.parent/'chunks')
    validate_body_alignment(p,load(src/'narration.json'),proof,load(w/'captions/captions.json'))
    session={};seen={};tracks=[]
    for row in p['segments']:
        if row['kind']!='game':tracks.append([row['kind'],row['frames']]);continue
        key=row['source'];item=reg[key]
        assert item['classification'] in ('publisher-gameplay-excerpts','independent-gameplay') or (ep=='DS12' and key=='smashControlVideo' and item['sha256']=='9471e8da6befebb2155454ea625df486f7fe3ad46117b2859dd46072f7349280')
        if key not in session:
            data=shared.probe(item['file'])['streams'];pic=next(x for x in data if x['codec_type']=='video')
            assert pic['width']>=1080 and pic['height']>=1080,(ep,key)
            assert any(x['codec_type']=='audio' for x in data) or not item.get('useNativeAudio',True),(ep,key,'audio missing')
            session[key]=True
        a=row['offset'];b=a+row['frames']*row['rate']/60
        assert any(l-.0001<=a and b<=r+.001 for l,r in windows(item)),(key,a,b)
        k=row['actionId']
        if row['rate']==1:seen[k]=(a,b)
        else:assert seen[k][0]-.001<=a<b<=seen[k][1]+.001
        tracks.append([item['sha256'],a,row['frames'],row['rate'],item.get('useNativeAudio',True)])
    return v,fingerprint([tracks,sha(v),sha(HERE/'render_episode.py'),sha(HERE/'narration_levels.py')])
def sound(ep):
    src,w,o=route(ep);p=plan(ep);reg=load(src/'source-review.json');v,key=facts(ep,p,reg)
    dest=w/'audio';dest.mkdir(exist_ok=True)
    receipt=dest/'mix.json';audio=dest/'final.m4a'
    if receipt.exists() and load(receipt)['key']==key and sha(audio)==load(receipt)['sha256']:return
    info=audio_mix(p['segments'],reg,p['bodyFrames'],dest,v,audio)
    save(receipt,dict(key=key,sha256=sha(audio),levels=info))
if __name__=='__main__':
    for ep in sys.argv[1:] or ['DS07','DS09','DS10','DS11','DS12','DS13','DS14','DS15','DS16','DS17','DS18','DS08','DS06','DS04','DS03']:
        try:
            print(ep,'mixing',flush=True);sound(ep);print(ep,'ready',flush=True)
        except Exception:
            print(ep,traceback.format_exc()[-290:],flush=True);(route(ep)[1]/'sound-error.log').write_text(traceback.format_exc(),encoding='utf8')
