"""Check final B49 correspondence, including actual PTS and the revised chapter line."""
from pathlib import Path

import av
from PIL import Image, ImageDraw
import numpy as np

import lesson103 as lesson
from layout100 import font, navy, white
from series import Q,read,refs,reserve,sha,source,store

ROOT = Q/'103'


def map_cuts(job, panels):
    rows = panels['frames']
    study = read(lesson.CONTACT)
    assert panels['decision']['fullFrameLog']==job['fullFrameLog']==study['fullFrameLog']
    assert panels['decision']['scale']=='1/90000' and not panels['decision']['originalAudio']
    assert len(rows)==job['gameFrames']==630
    assert len({r['sourcePts'] for r in rows})==315
    out = []
    for key in ('G1','G2','G3'):
        info = study['shots'][key]
        cues = [c for c in job['cues'] if c['shot']==key]
        times = [t for c in cues for t in c['sourcePts']]
        frames = [r for r in rows if r['shot']==key]
        assert [r['frame'] for r in frames]==list(range(cues[0]['start'],cues[0]['start']+len(times)))
        want = [t for t in range(info['firstPts'],info['lastPts']+1,3000)for _ in range(2)]
        assert len(times)==info['outputFrames60'] and [r['sourcePts'] for r in frames]==times==want
        out.append(dict(window=key,kind=info['observation'],scale='1/90000',first=frames[0]['frame'],
                        last=frames[-1]['frame'],firstPts=times[0],lastPts=times[-1],
                        startMs=times[0]/90,lastMs=times[-1]/90))
    return out


def check_title(frame, cue, line):
    # Compare the chapter label to the final decode, including the location of the mint ink.
    wanted = np.asarray(lesson.label(cue,line).crop((78,300,1002,389)),dtype=float)
    actual = np.asarray(frame.crop((78,300,1002,389)),dtype=float)
    mask = wanted[:,:,1]>115
    combined = mask | (actual[:,:,1]>115)
    assert mask.sum()>1000
    difference = float(np.mean(np.abs(actual-wanted)[combined]))
    overlap = float(np.sum(mask & (actual[:,:,1]>115))/combined.sum())
    if difference>43 or overlap<.75:
        raise ValueError(('Check chapter text',cue['id'],difference,overlap))
    return dict(cue=cue['id'],difference=difference,overlap=overlap,chapter=lesson.chapter(cue))


def seek(reader, stream, at):
    reader.seek(int(at/stream.time_base),stream=stream)
    return next(frame for frame in reader.decode(stream) if frame.time>=at-1e-6)


def compare(qa,dest,job,panels):
    reference = refs/source('B49')['local']
    survey = read(ROOT/'reference-survey.json')['B49']
    assert sha(reference)==survey['source'] and sha(ROOT/'ref-B49-64.jpg')==survey['sheet']
    movie = dest/'captioned.mp4'
    proof = read(qa/'validation.json')
    assert sha(movie)==proof['files'][movie.name]
    assert proof['encodedSha']==sha(qa/'encoded.json') and not proof['userApproved']
    assert job==read(lesson.TIMING)
    table = lesson.checked()
    windows = map_cuts(job,panels)
    outfile = qa/'compare.json'
    plate = qa/'compare.jpg'
    if outfile.exists() or plate.exists():
        raise FileExistsError('Inspect existing comparison')
    sheet = Image.new('RGB',(1608,1520),navy)
    draw = ImageDraw.Draw(sheet)
    lines = read(lesson.PLAN)['lines']
    chapter_checks = []
    with av.open(str(reference)) as first, av.open(str(movie)) as final:
        a,b = first.streams.video[0],final.streams.video[0]
        a.thread_count=b.thread_count=2
        for j,r in enumerate(table):
            before = seek(first,a,r['sample'])
            after = seek(final,b,r['frame']/60)
            assert r['ref'][0]<=before.time<r['ref'][1] and round(after.time*60)==r['frame']
            r.update(refPts=before.pts,refTimeBase=str(a.time_base),outputPts=after.pts,outputTimeBase=str(b.time_base))
            x,y=j%4*402,j//4*380
            for left,mark,frame in [(0,'B49',before),(194,'103',after)]:
                sheet.paste(frame.to_image().resize((189,336),Image.Resampling.LANCZOS),(x+left,y))
                draw.text((x+left+4,y+340),f'{mark}  {frame.time:.3f}s',font=font(18),fill=white)
        for start,end,_,_ in lesson.CAPTIONS:
            for n in range(start,end+1):
                cue = job['cues'][n-1]
                pos = cue['start']+cue['count']//2
                frame = seek(final,b,pos/60)
                assert round(frame.time*60)==pos
                chapter_checks.append(check_title(frame.to_image(),cue,lines[n-1]))
    assert sha(movie)==proof['files'][movie.name]
    with plate.open('xb') as out:
        sheet.save(out,format='JPEG',quality=96)
    store(outfile,dict(referenceMap=table,sourceWindows=windows,cut=panels['decision'],
        original={'B49':survey['source']},result=sha(movie),sheet=sha(plate),realtime=False,
        chapterChecks=chapter_checks,impl=sha(Path(__file__)),terms=sha(Path(lesson.__file__))))
    print(sha(outfile))


if __name__=='__main__':
    import edit103 as e
    with reserve('compare-103'):
        e.configure()
        compare(e.qa,e.dest,e.timeline,e.game)
