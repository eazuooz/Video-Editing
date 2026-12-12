"""Full decode, on-screen sampling, Korean/English timing and narration checks."""
from collection_sound import *
import time
from PIL import Image, ImageDraw
from encoded_audio_alignment import measure
def receipt(e):
    _,w,o=route(e)
    return o/('render.json' if e in REMAIN else 'remix.json')
def check(e):
    s,w,o=route(e); r=load(receipt(e));qa=w/'qa';qa.mkdir(exist_ok=True)
    if (o/'checks.json').exists() and load(o/'checks.json')['receipt']==sha(receipt(e)):return
    master=o/(e+'.captioned.mp4');clean=o/(e+'.clean.mp4')
    prior=paths(e)[1]
    if e in REMAIN:
        plan0=load(w/'edit.json');assert sha(w/'edit.json')==r['editHash'];orig=w;levels=load(w/'audio/mix.json')['levels']
    else:
        plan0=load(prior/'render-plan.json');orig=prior;levels=dict(output=str(prior/'assembly/narration-balanced.wav'))
        shutil.copyfile(prior/'tts-manifest.json',w/'tts-manifest.json')
        (w/'voice').mkdir(exist_ok=True)
        for t in (prior/'voice').glob('*.timing.json'):shutil.copyfile(t,w/'voice'/t.name)
    assert sha(master)==r['hashes'][master.name] and sha(clean)==r['hashes'][clean.name]
    assert int(e[2:]) in FLEX or r['gameFrames']==round(.6*r['bodyFrames'])
    total=r['bodyFrames']+720
    for path in (clean,master):
        shared.check_picture(path,total)
        streams=shared.probe(path)['streams']
        a=next(x for x in streams if x['codec_type']=='audio')
        assert abs(float(a['duration'])-total/60)<.06,(path,a['duration'],total/60)
    cues=load(orig/'captions/captions.json')['cues'];assert cues[0]['start']>=1.99 and cues[-1]['end']<=total/60-9.97
    for lang in ['ko','en']:
        sr=o/f'{e}.{lang}.srt'
        assert sha(sr)==sha(orig/f'captions/captions.{lang}.srt') and sr.read_text('utf-8-sig').count('-->')==len(cues)
    align=measure(master,w,dict(narrationLevelPreparation=levels))
    assert align['passed']
    sample=(qa/'alignment-encoded.wav');audio,hz=sf.read(sample,dtype='float32')
    def volume(x):return 20*np.log10(max(1e-8,float(np.sqrt(np.mean(x*x)))))
    spoken=[volume(audio[round(x['start']*hz):round(x['end']*hz)])for x in cues]
    assert min(spoken)>-50
    rows=plan0['segments'];at=0;grid=[]
    for ix,row in enumerate(rows):
        if row['kind'] not in ('brand','member'):
            grid.append((at+min(int(row['frames']*.54),row['frames']-1),row['scene'],row['kind']))
        at+=row['frames']
    assert at==total
    pic=Image.new('RGB',(320*4,200*((len(grid)+3)//4)),(16,23,21));draw=ImageDraw.Draw(pic)
    # Decode the entire captioned master; retain one real frame per editorial shot.
    flags='+'.join(f'eq(n\\,{k})'for k,_,_ in grid)
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-filter_threads','2','-i',str(master),'-an','-vf',f'select={flags},scale=320:180','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'],creationflags=subprocess.CREATE_NO_WINDOW)
    size=320*180*3;assert len(raw)==size*len(grid)
    dark=[]
    for ix,(k,sid,kind) in enumerate(grid):
        a=Image.frombytes('RGB',(320,180),raw[ix*size:(ix+1)*size]);x=ix%4*320;y=ix//4*200
        if np.std(np.asarray(a)[15:145])<4:dark.append([sid,k])
        draw.text((x+5,y+1),f'{e}   {sid}   {kind}   {k//3600:02d}:{k//60%60:02d}',fill='white')
        pic.paste(a,(x,y+19))
    pic.save(qa/'shots.jpg',quality=91)
    shared.ff('-threads',3,'-filter_threads',2,'-i',clean,'-threads',2,'-f','null','-')
    save(o/'checks.json',dict(episode=e,receipt=sha(receipt(e)),decodedBoth=True,clockFrames=total,duration=total/60,
        manualCues=len(cues),gameFrames=r['gameFrames'],bodyFrames=r['bodyFrames'],gamePercentage=100*r['gameFrames']/r['bodyFrames'],
        narrationSegments=len(align['paragraphs']),maxDifferenceMs=round(max(abs(x['errorSeconds']) for x in align['paragraphs'])*1000,2),
        weakestCorrelation=round(min(x['correlation']for x in align['paragraphs']),4),cueRmsDbfs=[round(x,2)for x in np.percentile(spoken,[5,50,95])],
        nearBlackSamples=dark,shots=len(grid),humanListened=False,youtubeAuthorized=False))
    print(e,'checked',len(grid),dark,flush=True)
if __name__=='__main__':
    wait='--follow' in sys.argv
    todo=set([x for x in sys.argv[1:] if x in EPISODES] or EPISODES)
    start=time.monotonic()
    while todo:
        for e in sorted(todo):
            if not receipt(e).exists():continue
            try:check(e)
            except Exception:
                err=traceback.format_exc();(route(e)[1]/'check-error.log').write_text(err,encoding='utf8');print(e,err[-360:],flush=True)
            todo.remove(e)
        if not wait or not todo or time.monotonic()-start>7200:break
        time.sleep(8)
