"""Finish the article cut as each CPU voice take arrives, then conform the two masters."""
from picture import *
import shutil,time,hashlib,sys
from pathlib import Path

def sources():
    assert len(index)==28
    expected=list(index)
    seen=list(dict.fromkeys(r['block'] for r in timing()))
    assert seen==expected,(seen,expected)
    for item in index.values():
        path=gallery/item['file']
        assert e.sha(path)==item['sha256']
        if path.suffix=='.mp4':
            streams=e.probe(path)
            assert len(streams)==1 and streams[0]['codec_type']=='video'

drawing=e.sha(here/'picture.py')
def plate(key,g):
    r=g[0];n=sum(x['count'] for x in g)
    data=(drawing,key,specs[key],index[r['block']]['sha256'],r['section'],r['key'],n,e.encoder())
    digest=hashlib.sha256(repr(data).encode()).hexdigest()[:12]
    out=E/f"shot-{r['key']}-{n}-{digest}.mp4"
    if not out.is_file():
        tmp=out.with_suffix('.part.mp4')
        encode(key,g,tmp)
        tmp.replace(out)
        print('cut',r['i'],r['key'],n,flush=True)
    return dict(file=out.name,frame=r['first'],n=n,source=r['key'],line=r['i'],block=r['block'],asset=index[r['block']]['file'])

def prepare(wait,opening):
    while True:
        rows=timing()
        cuts=[]
        for k,g in arrangement(rows):
            if opening and g[0]['section']>=2:break
            if all(take(row['key']).is_file() for row in g):
                cuts.append(plate(k,g))
        target=rows if not opening else [r for r in rows if r['section']<2]
        if sum(x['n'] for x in cuts)==sum(x['count'] for x in target):break
        if not wait:raise RuntimeError('A full take is required for every shot')
        time.sleep(12)
    offset=0
    for c in cuts:
        assert c['frame']==offset
        offset+=c['n']
    return target,cuts

def mix(t,folder):
    music=root/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
    assert e.sha(music)=='06ddb8d0f2aa82e499ab2cb398b8a241c626d9d3da82bbaf274d1178435f8c08'
    assert float(e.probe(music)[0]['duration'])>265
    voice=folder/'narration.wav'
    v=e.db(voice);m=e.db(music)
    gain=-16-float(v['input_i']);mg=-34-float(m['input_i'])
    loops=max(1,math.ceil((t/60-5)/260))
    graph=''.join(f'[{j}:a]aresample=48000,atrim=end=265[m{j}];' for j in range(loops))
    end='m0'
    for j in range(1,loops):
        graph+=f'[{end}][m{j}]acrossfade=d=5:c1=qsin:c2=qsin[s{j}];'
        end=f's{j}'
    graph+=f'[{end}]atrim=end_sample={t*800},volume={mg}dB,afade=in:d=0.40,afade=out:st={t/60-1.6}:d=1.6'
    bed=folder/'music.wav'
    e.ff(['-i',music]*loops+['-filter_complex',graph,'-c:a','pcm_s24le',bed])
    assert sf.info(bed).frames==t*800
    result=folder/'final-mix.wav'
    e.ff(['-i',voice,'-i',bed,'-filter_complex',f'[0:a]pan=stereo|c0=c0|c1=c0,volume={gain-3.01}dB[x];[x][1:a]amix=inputs=2:normalize=0:duration=first,alimiter=limit=.813:level=0:attack=5:release=70:latency=1','-ar','48000','-c:a','pcm_s24le',result])
    assert sf.info(result).frames==t*800
    loud=e.db(result)
    save(folder/'mix.json',dict(voice=v,music=m,loops=loops,gain=gain,bgmGain=mg,master=loud))
    print('mix',loud['input_i'],loud['input_tp'],flush=True)

def finish(rows,cuts,opening):
    folder=w/'opening' if opening else E
    folder.mkdir(exist_ok=True)
    e.E=proof.E=folder
    total=audio_timeline(rows,folder)
    print('timeline',len(rows),len(cuts),total,total/60,flush=True)
    save(folder/'cuts.json',cuts)
    seq=''
    for c in cuts:
        src=(E/c['file']).as_posix()
        seq+=f"file '{src}'\nduration {c['n']/60:.9f}\n"
    (folder/'sequence.txt').write_text(seq,encoding='utf8')
    mix(total,folder)
    e.master(total)
    e.verify()
    proof.levels(take)
    print('passed',folder,flush=True)
if __name__=='__main__':
    sources()
    early='opening' in sys.argv
    rows,cuts=prepare('wait' in sys.argv,early)
    if 'shots' not in sys.argv:finish(rows,cuts,early)
