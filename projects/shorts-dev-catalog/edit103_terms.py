"""Re-use the 103 flight, simulation and audio. Only the five teaching labels change."""
import hashlib
import json
import math
from pathlib import Path
import subprocess
from PIL import Image

import assembly103
import rush103
import edit103 as base
import lesson103
from lesson103 import label
from edit103 import (A, GATE, P, W, VARIANTS, audio_hash, captioned, check_pair,
                     compose, encode_args, english_report, ff, film103, guard, material,
                     measure, place_take, read, reserve, root, sf, sha, sidecar, split, stamp)
import sys


def source_pins():
    return dict(base.source_pins(), **{k:sha(P/k) for k in ('edit103_terms.py','lesson103.py')})


def parent():
    base.unchanged()
    base.preview_check()
    base.verify_mix()
    path = base.qa/'inspection.json'
    grid = read(path)
    assert grid==assembly103.grid_record(base.qa,sha(assembly103.SOURCE),base.timeline,grid['sheets'])
    assert len(grid['samples'])==862 and len(grid['sheets'])==36
    assert all(sha(base.qa/k)==h for k,h in grid['sheets'].items())
    assert sha(base.qa/'levels.json')==grid['levels']
    assert not (base.qa/'encoded.json').exists() and not any(base.dest.glob('*.mp4'))
    lesson103.checked()
    return sha(path)


def updated(old):
    assert old['sources']==base.source_pins()
    return dict(old,sources=source_pins(),priorInspection=parent())


def inputs():
    *data, old = base.inputs()
    return (*data, updated(old))


def configure():
    global plan,timeline,engine,game,pins,h,cues,dest,qa,media,gameIndex
    base.configure()
    pins = updated(base.pins)
    plan,timeline,engine,game = base.plan,base.timeline,base.engine,base.game
    h,cues,media,gameIndex = base.h,base.cues,base.media,base.gameIndex
    key = hashlib.sha256(json.dumps(pins,sort_keys=True).encode()).hexdigest()[:20]
    dest,qa = W/('edition103-'+key),root/'terms'/('edition-'+key)
    assert dest!=base.dest and qa!=base.qa
    for folder in (dest,qa):
        folder.mkdir(exist_ok=True,parents=True)
    film103.once(qa/'inputs.json',pins)
    film103.once(qa/'levels.json',base.verify_mix())
    verify_mix()


def verify_mix():
    levels = base.verify_mix()
    assert levels==read(qa/'levels.json')
    return levels


def unchanged():
    assert updated(base.pins)==read(qa/'inputs.json')==pins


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



def check_panels():
    from PIL import ImageChops
    import contrast103
    preview_check()
    result = []
    for idx,sub in enumerate(split()):
        file = f'check-{idx:02}.png'
        c = cues[sub['id']-1]
        with Image.open(base.qa/file) as old, Image.open(qa/file) as new:
            change = ImageChops.difference(old,new).getbbox()
            if lesson103.chapter(c)==base.sections[c['shot']]:
                assert change is None
            else:
                assert change and change[0]>=98 and change[1]>=300 and change[2]<=982 and change[3]<=389
                result.append(contrast103.check_title(new,c,sub))
    assert len(result)==sum(end-start+1 for start,end,_,_ in lesson103.CAPTIONS)
    assert read(qa/'english.json')==read(base.qa/'english.json')
    for name in ('ko.srt','en.srt'):
        assert sha(dest/name)==sha(base.dest/name)
    unchanged()
    film103.once(qa/'label-diff.json',dict(checks=result,prior=pins['priorInspection'],
        preview=sha(qa/'preview.json'),validator=sha(P/'contrast103.py'),humanApproved=False))


if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in ('preview','encode'):
        raise SystemExit('preview | encode')
    configure()
    parts = captions()
    if sys.argv[1]=='preview':
        with reserve('preview-103-terms'):
            unchanged()
            if not (qa/'preview.json').exists():
                pilot(parts)
                film103.once(qa/'preview.json',dict(images={f.name:sha(f) for f in sorted(qa.glob('*.png'))},
                             sheet=sha(qa/'proof.jpg'),inputs=sha(qa/'inputs.json'),
                             english=sha(qa/'english.json'),subtitles=sha(qa/'subtitles.json')))
            check_panels()
    else:
        check_panels()
        review = read(qa/'preview-check.json')
        assert review['labels']==sha(qa/'label-diff.json') and review['inspection']==pins['priorInspection']
        assert not read(qa/'english.json')['holds']
        encode(parts)
