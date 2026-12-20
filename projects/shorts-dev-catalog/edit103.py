"""Episode 103 local previews, mix and paired masters. No publishing."""
import functools
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image
import soundfile as sf

import film103
from guide103 import panel
from layout103 import captioned, label, sections, title
from production_scope import excluded
import rush103
from series import A, D, O, P, Q, R, W, guard, prev, read, reserve, sha, store

M = R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
GATE = film103.GATE
root = Q/'103'
VARIANTS = ('clean','captioned')


def source_pins():
    return {k:sha(P/k) for k in ('edit103.py','layout103.py','guide103.py','score103.py',
                                'film103.py','rush103.py','flight103.py','cue103.py','select103.py',
                                'scatter103.py','section103.py','horizon103.py','guide100.py',
                                'cue100.py','layout100.py','lock103.py')}


def inputs():
    if not __debug__ or 103 in excluded():
        raise ValueError('Edition blocked by scope or disabled checks')
    gate = read(GATE)
    if gate['acceptedRaw'] is not True or not gate['listened'] or gate['holds']:
        raise ValueError('Finish 103 voice review first')
    assert sha(M)==read(prev/'levels-01.json')['music']
    panels,file,receipt,pics,*_ = rush103.prepare()
    rush103.verify(panels,file,receipt,pics)
    job,rows,record,meta = film103.inputs()
    path, = (f for f in root.glob('capture-film103-*-'+meta['timing'][:12]+'.json')
             if read(f)['inputs']==meta)
    capture = read(path)
    folder = Path(capture['folder'])
    assert folder.resolve().parent==W.resolve() and folder.name.startswith('film103-')
    assert capture['config']['score']==job['scoreSha'] and capture['trace']==sha(folder/'trace.csv')
    assert capture['config']['unity']==record['inputs']['unity']
    assert capture['shown']==job['engineFrames'] and len(capture['hashes'])==len(rows)
    assert capture['maxError']<=2 and capture['pixelChecks']>=len(rows)
    assert all(sha(folder/f'{i:05}.png')==capture['hashes'][f'{i:05}.png'] for i in range(len(rows)))
    assert job['guide']==sha(P/'guide103.py')
    assert receipt['timing']==meta['timing']==gate['timing']
    assert meta['voiceGate']==receipt['voiceGate']==sha(GATE)
    assert job['frames']==len(pics)+capture['shown']
    assert len({p['frame'] for p in pics})==630
    script = read(P/'plans/103.json')
    assert ' '.join(title)==script['title'] and set(sections)=={l['shot'] for l in script['lines']}
    pins = dict(n=103,plan=job['plan'],voice=job['voice'],timing=meta['timing'],capture=sha(path),
                panels=sha(file),voiceGate=sha(GATE),music=sha(M),sources=source_pins())
    return script,job,capture,read(file),pins


def configure():
    global plan,timeline,engine,game,pins,h,cues,dest,qa,media,gameIndex
    plan,timeline,engine,game,pins = inputs()
    h = pins['plan']
    cues = timeline['cues']
    key = hashlib.sha256(json.dumps(pins,sort_keys=True).encode()).hexdigest()[:20]
    dest,media,qa = W/('edition103-'+key), A/'103'/key, root/('edition-'+key)
    gameIndex = {row['frame']:row for row in game['frames']}
    demonstration.cache_clear()
    for folder in (dest,media,qa):
        folder.mkdir(exist_ok=True,parents=True)
    film103.once(qa/'inputs.json',pins)


def unchanged():
    assert sha(GATE)==pins['voiceGate'] and sha(P/'plans/103.json')==h and sha(M)==pins['music']
    assert 103 in read(O/'status.json')['remaining'] and 103 not in excluded()
    assert not (P/'delivery/103.json').exists() and not (O/'103').exists()
    assert not (P.parent/'shorts-dev-claude/records/103.json').exists()
    assert not (D.parents[1]/'shorts-dev-claude/v1/output/103').exists()
    assert source_pins()==pins['sources'] and read(qa/'inputs.json')==pins


@functools.lru_cache(maxsize=4)
def demonstration(i,tick,index):
    filename = f'{index:05}.png'
    image = Path(engine['folder'])/filename
    assert sha(image)==engine['hashes'][filename]
    with Image.open(image) as src:
        return panel(src.convert('RGB'),i,tick)


def material(c,n):
    j = n-c['start']
    assert 0<=j<c['count']
    if c['shot'].startswith('G'):
        row = gameIndex[n]
        assert row['id']==c['id'] and row['sourcePts']==c['sourcePts'][j]
        assert row['shot']==c['shot'] and row['sourceIndex']==(c['sourceOffset']+j)//2
        file = Path(game['base'])/row['file']
        assert sha(file)==row['sha256']
        with Image.open(file) as src:
            assert src.size==(984,984)
            return src.convert('RGB')
    shot,f,index = c['views'][j]
    assert shot==c['shot'] and f==j and n not in gameIndex
    return demonstration(c['id'],c['clockFrames'][j],index)


def compose(c,n,base):
    out = base.copy()
    out.paste(material(c,n),(48,396))
    return out


# Only shorten a matching, reviewed English phrase. A pickup with a new
# translation keeps its new text and gets its own speed check.
SHORT = {
    'The camera sits just outside the air.': 'Camera just outside the air.',
    'adds up point by point.': 'adds up in steps.',
    'Just after liftoff, the sky was blue.': 'Blue sky just after liftoff.',
    'Higher up, why is the sky so dark overhead?': 'Why so dark overhead now?',
    'One camera. Two colors.': 'One view, two colors.',
    'Black above, blue below.': 'Dark above, blue below.',
    "Here's our model from the side.": 'Our model, side view.',
    'This curve is the ground.': 'The curve is land.',
    'Put the camera just outside.': 'Camera just outside.',
    'Look inside the white circle.': 'Inside the white ring.',
    'To color this pixel,': 'For this pixel,',
    'trace a line upward.': 'trace a ray up.',
    'It misses the air entirely.': 'It misses the air.',
    'No air scatters light our way.': 'No air to scatter light.',
    'This part stays dark.': 'It stays dark.',
    'Keep the camera still.': 'Same camera.',
    'Now look at the gold diamond.': 'See the gold diamond?',
    'Aim down a little.': 'Aim lower.',
    'The ray enters the air,': 'It enters air,',
    'passes just above the ground,': 'skims above land,',
    'and exits far away.': 'and exits far off.',
    'But air is transparent.': 'But air is clear.',
    'Where does the blue come from?': 'Why blue?',
    'Sunlight hits air molecules.': 'Sunlight hits molecules.',
    'Some of it changes direction.': 'Some light turns.',
    'Blue light scatters': 'Blue scatters',
    'more easily than red.': 'more than red.',
    'Sample along the gold line.': 'Sample the gold ray.',
    'Light reaching the camera': 'Incoming light',
    'adds up, sample by sample.': 'adds up point by point.',
    'See how the square turned blue?': 'The square turned blue.',
    "That's one pixel of sky.": 'One sky pixel.',
    'Even bluer farther down?': 'Bluer below?',
    'A little lower, we hit land.': 'Go lower. We hit land.',
    'Now we see the surface.': 'We see land.',
    'Find the line that just grazes it.': 'Find a ray grazing it.',
    'That is where sky meets land.': 'Sky meets land here.',
    'The blue band sits just above.': 'Blue just above it.',
    'What if we used one sky image': 'What if we used one image',
    'as a game backdrop?': 'for the sky?',
    'Both cameras rise together.': 'Both cameras rise.',
    'The horizon falls away.': 'The horizon drops.',
    'The lower sky stays blue.': 'Still blue below.',
    'Why did the top one change?': 'Why did the top change?',
    'Keep climbing.': 'Climb on.',
    'The path through air shrinks.': 'Less air to cross.',
    'The air gets thinner up here.': 'Thinner air up here.',
    'See how dark it looks inside the white circle?': 'Already black inside the ring.',
    'Only now are we above the air layer.': 'Now we clear the air layer.',
    'Less scattered light reaches us, so the sky looks darker.': 'Less scattered light, darker sky.',
    'Follow the gold line again.': 'Follow the gold ray.',
    'It still crosses denser air.': 'Still in denser air.',
    'Height and direction both matter.': 'Height and angle matter.',
    'Look beside the rocket again.': 'Beside the rocket.',
    'Black above. A blue rim below.': 'Black sky. Blue rim.',
}


def written(line,lang,count=None):
    text = line[lang]
    if lang=='en' and count is not None and (len(text)>36 or len(text)*60>18*count):
        return SHORT.get(text,text)
    return text


def split():
    segments = []
    start = 0
    for i,(c,line) in enumerate(zip(cues,plan['lines'],strict=True),1):
        assert c['id']==line['id']==i and c['start']==start and c['count']>0
        end = start+c['count']
        ko,en = [written(line,lang,c['count']) for lang in ('ko','en')]
        assert all(s and s==' '.join(s.split()) for s in (ko,en))
        segments.append(dict(id=i,start=start,end=end,ko=ko,en=en))
        start = end
    assert len(segments)==55 and start==timeline['frames']
    return segments


def english_report(segments,lines):
    findings,corrections,holds = [],{},[]
    for s,line in zip(segments,lines,strict=True):
        value = s['en']
        count = s['end']-s['start']
        if value != line['en']:
            corrections[str(s['id'])] = value
        if len(value)*60>18*count or len(value)>36:
            holds.append(s['id'])
        findings.append(dict(id=s['id'],source=line['en'],text=value,frames=count,
                             chars=len(value),cps=round(len(value)*60/count,3)))
    return dict(corrections=corrections,items=findings,holds=holds)


def stamp(frame):
    n = round(frame*1000/60)
    return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'


def sidecar(seg,lang):
    return '\n\n'.join(f"{j}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c[lang]}"
                       for j,c in enumerate(seg,1))+'\n'


def captions():
    seg = split()
    film103.once(qa/'subtitles.json',seg)
    english = english_report(seg,plan['lines'])
    film103.once(qa/'english.json',english)
    if english['holds']:
        print('English reading time to review',english['holds'])
    for lang in ('ko','en'):
        data = sidecar(seg,lang).encode()
        film103.put(dest/(lang+'.srt'),data,hashlib.sha256(data).hexdigest())
    return seg


def pilot(segs):
    sheet = Image.new('RGB',(6*225,400*math.ceil(len(segs)/6)),'#322734')
    for i,s in enumerate(segs):
        c = cues[s['id']-1]
        n = (s['start']+s['end'])//2
        im = captioned(compose(c,n,label(c,s)))
        with (qa/f'check-{i:02}.png').open('xb') as out:
            im.save(out,format='PNG')
        with (qa/f'phone-{i:02}.png').open('xb') as out:
            im.resize((375,667),Image.Resampling.LANCZOS).save(out,format='PNG')
        sheet.paste(im.resize((225,400),Image.Resampling.LANCZOS),(i%6*225,i//6*400))
    with (qa/'proof.jpg').open('xb') as out:
        sheet.save(out,format='JPEG',quality=96)
    print('Preview',qa,sha(qa/'proof.jpg'))

def ff(*args):
    subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-xerror','-threads','3',*map(str,args)],check=True)


def measure(path, *, music_samples=None):
    args = ['ffmpeg','-hide_banner','-nostdin','-xerror','-threads','3']
    filters = []
    if music_samples is not None:
        args.extend(['-stream_loop','-1','-ss','13'])
        filters.extend(['aresample=48000','aformat=channel_layouts=stereo',f'atrim=end_sample={music_samples}'])
    filters.append('loudnorm=print_format=json')
    result = subprocess.run([*args,'-i',str(path),'-vn','-af',','.join(filters),'-f','null','-'],
                            capture_output=True,check=True).stderr.decode('utf8',errors='replace')
    levels = json.loads(result[result.rindex('{'):result.rindex('}')+1])
    if not all(math.isfinite(float(levels[k])) for k in ('input_i','input_tp')):
        raise ValueError('Unmeasurable audio')
    return levels


def place_take(target,c,x):
    """One line, one gain. Never alter the internal timing or use the game audio."""
    start = (c['start']+c['lead'])*400
    end = start+len(x)
    if (x.ndim!=1 or len(x)!=c['samples'] or len(x)<480 or not np.isfinite(x).all()
            or c['lead']<0 or start<0 or end>(c['start']+c['count'])*400 or end>len(target)):
        raise ValueError((c['id'],'voice format or placement changed'))
    blocks = x[:len(x)//480*480].reshape(-1,480)
    db = 10*np.log10(np.mean(blocks*blocks,axis=1)+1e-10)
    active = blocks[db>max(-48,db.max()-25)]
    if not len(active):
        raise ValueError((c['id'],'silent take'))
    db_in = float(10*np.log10(np.mean(active*active)+1e-10))
    gain = min(10,max(-10,-21.5-db_in),-1-20*math.log10(abs(x).max()))
    target[start:end] = x*10**(gain/20)
    return dict(id=c['id'],source=c['sha256'],gain=round(gain,3),samples=len(x),
                startSample=start,endSample=end,activeDb=round(db_in,3),afterDb=round(db_in+gain,3))


def mix_filters(n,voice_gain,music_gain):
    return (f'[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={voice_gain}dB,asplit=2[vo][key];'
            f'[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={music_gain}dB,atrim=end_sample={n},'
            f'afade=t=in:d=0.18,afade=t=out:st={n/48000-.75}:d=0.75[bg];'
            '[bg][key]sidechaincompress=threshold=0.045:ratio=3.2:attack=15:release=350:makeup=1[duck];'
            f'[vo][duck]amix=inputs=2:normalize=0,atrim=end_sample={n},alimiter=limit=0.78:level=false:latency=true[mix]')


def verify_mix():
    levels = read(qa/'levels.json')
    assert levels['plan']==h and levels['frames']==timeline['frames']*800
    assert levels['aac']==sha(media/'master.m4a') and levels['music']==sha(M)
    assert levels['voice']==sha(media/'voice.wav') and levels['mix']==sha(media/'mix.wav')
    assert [v['source'] for v in levels['items']]==[c['sha256'] for c in cues]
    assert float(levels['final']['input_tp'])<=-1.5
    return levels


def sound():
    out, master = qa/'levels.json', media/'master.m4a'
    if out.exists():
        return verify_mix()
    with reserve('mix-103'):
        unchanged()
        if out.exists():
            return verify_mix()
        assert not list(media.iterdir()), 'Inspect partial mix first'
        raw,mix = media/'voice.wav', media/'mix.wav'
        n = timeline['frames']*800
        voice = np.zeros(n//2,np.float32)
        details = []
        for c in cues:
            f = A/'103'/c['file']
            assert sha(f)==c['sha256']
            x,sr = sf.read(f,dtype='float32')
            assert sr==24000
            details.append(place_take(voice,c,x))
        sf.write(raw,voice,24000,subtype='FLOAT')
        narration = measure(raw)
        bg = measure(M,music_samples=n)
        gain = -16-float(narration['input_i'])
        music_gain = -32-float(bg['input_i'])
        ff('-i',raw,'-stream_loop','-1','-ss','13','-i',M,'-filter_complex',mix_filters(n,gain,music_gain),
           '-map','[mix]','-c:a','pcm_f32le',mix)
        assert sf.info(mix).frames==n and sf.info(mix).samplerate==48000 and sf.info(mix).channels==2
        correction = 0
        for j in range(3):
            test = media/f'test-{j}.m4a'
            ff('-i',mix,'-af',f'volume={correction}dB','-c:a','aac','-b:a','256k',test)
            final = measure(test)
            if float(final['input_tp'])<=-1.5:
                break
            correction += -1.85-float(final['input_tp'])
        else:
            raise ValueError('Review AAC true peak')
        with master.open('xb') as target, test.open('rb') as src:
            shutil.copyfileobj(src,target)
        assert sha(master)==sha(test)
        unchanged()
        film103.once(out,dict(plan=h,items=details,voice=sha(raw),music=sha(M),gainDb=gain,
                              narration=narration,background=bg,musicGainDb=music_gain,
                              correction=correction,final=final,mix=sha(mix),frames=n,aac=sha(master)))
        print('Speech and music',n,final['input_i'],final['input_tp'])
        return verify_mix()


def encode_args(folder,master):
    filters = ('[0:v]scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,'
               'split=2[all][sub];[all]crop=1080:1920:0:0,split=2[clean][base];'
               '[sub]crop=1080:240:0:1920[box];[base][box]overlay=x=0:y=1480[captioned]')
    opts = ['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-n','-filter_complex_threads','4',
            '-f','rawvideo','-pix_fmt','rgb24','-s','1080x2160','-framerate','60','-i','pipe:0',
            '-i',str(master),'-filter_complex',filters]
    for name in VARIANTS:
        opts.extend(['-map','['+name+']','-map','1:a:0','-c:v','libx264','-threads','5','-crf','16',
                     '-preset','veryfast','-g','120','-bf','0','-pix_fmt','yuv420p','-colorspace','bt709',
                     '-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-video_track_timescale',
                     '60000','-movflags','+faststart',str(folder/(name+'.mp4'))])
    return opts


def audio_hash(path):
    return subprocess.run(['ffmpeg','-v','error','-nostdin','-xerror','-i',str(path),'-map','0:a:0',
                           '-c:a','copy','-f','hash','-hash','sha256','-'],
                          capture_output=True,check=True,text=True).stdout.strip()


def check_pair(levels,stream_hash,variants):
    if set(variants)!=set(VARIANTS) or not stream_hash.startswith('SHA256=') or len(stream_hash)!=71:
        raise ValueError('Expected two editions and a measured AAC packet hash')
    for name,entry in variants.items():
        if entry['packets']!=stream_hash:
            raise ValueError((name,'AAC packets differ from the master'))
        for key in ('input_i','input_tp'):
            value, target = float(entry['levels'][key]), float(levels[key])
            if not math.isfinite(value) or not math.isfinite(target) or abs(value-target)>.05:
                raise ValueError((name,'audio levels changed',key))
        if float(entry['levels']['input_tp'])>-1.5:
            raise ValueError((name,'true peak too high'))


def preview_check():
    doc = read(qa/'preview.json')
    assert doc['inputs']==sha(qa/'inputs.json') and doc['sheet']==sha(qa/'proof.jpg')
    assert set(doc['images'])=={f'{s}-{j:02}.png' for j in range(55) for s in ('check','phone')}
    assert all(sha(qa/file)==digest for file,digest in doc['images'].items())
    assert doc['english']==sha(qa/'english.json') and doc['subtitles']==sha(qa/'subtitles.json')


def encode(segs):
    levels = verify_mix()
    output = qa/'encoded.json'
    master = media/'master.m4a'
    if output.exists():
        record = read(output)
        assert record['plan']==h and record['inputs']==sha(qa/'inputs.json')
        assert record['aac']==levels['aac'] and record['frames']==timeline['frames']
        assert all(sha(dest/file)==digest for file,digest in record['files'].items())
        check_pair(levels['final'],record['masterPackets'],record['audio'])
        return
    opts = encode_args(dest,master)
    worker = guard()
    ticket = worker.SingleWorker(path=W/'encode103-worker.json')
    ticket.acquire()
    try:
        with reserve('encode-103'):
            unchanged()
            preview_check()
            review = read(qa/'preview-check.json')
            assert review['preview']==sha(qa/'preview.json') and review['holds']==[]
            assert review['levels']==sha(qa/'levels.json') and review['inputs']==sha(qa/'inputs.json')
            assert levels==verify_mix() and not any(dest.glob('*.mp4'))
            with subprocess.Popen(opts,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
                try:
                    ticket.update(child=worker.identity(proc.pid))
                    for sub in segs:
                        c = cues[sub['id']-1]
                        base = label(c,sub)
                        print('Encoding',sub['id'],sub['start'],sub['end'],flush=True)
                        for n in range(sub['start'],sub['end']):
                            proc.stdin.write(compose(c,n,base).tobytes())
                finally:
                    proc.stdin.close()
                assert proc.wait()==0
            audio = {name:dict(packets=audio_hash(dest/(name+'.mp4')),levels=measure(dest/(name+'.mp4')))
                     for name in VARIANTS}
            packets = audio_hash(master)
            check_pair(levels['final'],packets,audio)
            unchanged()
            assert levels==verify_mix()
            film103.once(output,dict(plan=h,inputs=sha(qa/'inputs.json'),source=sha(Path(__file__)),
                         annotation=sha(P/'guide103.py'),simulation=sha(P/'score103.py'),dest=dest.as_posix(),
                         frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},
                         aac=levels['aac'],masterPackets=packets,audio=audio,approved=False))
    finally:
        ticket.close()


def main(mode):
    if mode not in ('mix','preview','encode'):
        raise ValueError('preview | mix | encode')
    configure()
    segs = captions()
    if mode=='preview':
        if (qa/'preview.json').exists():
            return preview_check()
        with reserve('preview-103'):
            unchanged()
            if not (qa/'preview.json').exists():
                pilot(segs)
                film103.once(qa/'preview.json',dict(images={f.name:sha(f) for f in sorted(qa.glob('*.png'))},
                             sheet=sha(qa/'proof.jpg'),inputs=sha(qa/'inputs.json'),
                             english=sha(qa/'english.json'),subtitles=sha(qa/'subtitles.json')))
            preview_check()
    elif mode=='mix':
        sound()
    else:
        encode(segs)


if __name__=='__main__':
    main(sys.argv[1])
