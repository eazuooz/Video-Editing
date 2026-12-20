"""Decode both local cuts on one clock. The caller holds the catalog reservation."""
from contextlib import ExitStack
from fractions import Fraction

import av
import numpy as np
from PIL import Image

import catalog_edit as cut
from series import A, P, read, sha
from verify103_terms import (check_clock, check_ink, check_srt, check_tile,
    chroma_reference, compare_audio, compare_view, mae, patch_errors, picture, require)


def inputs(e):
    e.unchanged()
    e.preview_check()
    e.check_inspection()
    review = read(e.qa/'preview-check.json')
    for key in ('inputs','levels','preview','inspection'):
        require(review[key]==sha(e.qa/(key+'.json')), 'Changed '+key)
    require(review['holds']==[] and review['encoded'] is False
            and review['humanApproved'] is False, 'Unresolved preview')
    rec = read(e.qa/'encoded.json')
    require(rec['plan']==e.h and rec['inputs']==sha(e.qa/'inputs.json')
            and rec['frames']==e.timeline['frames'] and rec['approved'] is False
            and rec['dest']==e.dest.as_posix() and rec['source']==sha(P/'catalog_edit.py')
            and rec['annotation']==sha(P/f'guide{e.n}.py')
            and rec['simulation']==sha(P/f'score{e.n}.py'), 'Other edition')
    require(set(rec['files'])=={'ko.srt','en.srt','clean.mp4','captioned.mp4'}
            and all(sha(e.dest/k)==v for k,v in rec['files'].items()), 'Missing or changed master')
    subs = cut.segments(e.plan['lines'], e.timeline, e.episode.SHORT)
    english = cut.english_report(subs, e.plan['lines'])
    require(not english['holds'] and read(e.qa/'english.json')==english
            and read(e.qa/'subtitles.json')==subs, 'Subtitles need review')
    for lang in ('ko','en'):
        raw = (e.dest/(lang+'.srt')).read_bytes()
        require(raw==cut.sidecar(subs,lang).encode()
                and check_srt(raw.decode(),subs,lang)==rec['frames'], 'Subtitle coverage')
    return rec, subs


def check_sound(e, rec):
    levels = e.verify_mix()
    require(rec['aac']==levels['aac']==sha(e.media/'master.m4a'), 'Different mix')
    cut.check_pair(levels['final'],rec['masterPackets'],rec['audio'])
    speech = np.zeros(rec['frames']*400,np.float32)
    for c,take in zip(e.cues,levels['items'],strict=True):
        path = A/str(e.n)/c['file']
        require(sha(path)==c['sha256'], (c['id'],'different take'))
        raw,rate = cut.sf.read(path,dtype='float32')
        require(rate==24000 and cut.place_take(speech,c,raw)==take, (c['id'],'displaced narration'))
    actual,rate = cut.sf.read(e.media/'voice.wav',dtype='float32')
    require(rate==24000 and np.array_equal(actual,speech), 'PCM changed')
    ref = compare_audio(e.media/'master.m4a',rec['frames'],(speech,levels['items']))
    for kind in ('clean','captioned'):
        decoded = compare_audio(e.dest/(kind+'.mp4'),rec['frames'])
        require(decoded['decodedAudio']==ref['decodedAudio']
                and decoded['decodedSamples']==ref['decodedSamples'], 'AAC differs in '+kind)
    return ref


def stream_frames(media, count):
    require(len(media.streams)==2 and len(media.streams.audio)==1, 'Unexpected streams')
    video, = media.streams.video
    ctx = video.codec_context
    require(ctx.name=='h264' and video.average_rate==60
            and video.duration*video.time_base==Fraction(count,60), 'Unexpected video format')
    require(all(int(getattr(ctx,key))==1 for key in ('color_primaries','color_trc','colorspace')),
            'Expected BT.709')
    video.thread_count = 2
    return iter(media.decode(video))


def check_panel(rgb,ref,native,centres,game):
    # The two 2:1 cameras have different annotations. Game footage has four blank
    # or annotated margins. A camera correlation alone would miss a wrong arrow.
    bands = [np.s_[:60,:], np.s_[924:,:] if game else np.s_[492:552,:],
             np.s_[:, :60], np.s_[:,924:]]
    for band in bands:
        require(mae(rgb[band],ref[band])<8, 'Changed panel labels')
        check_ink(rgb[band],ref[band])
    boxes = ((60,60,864,864),) if game else ((60,60,864,432),(60,552,864,432))
    views = [compare_view(rgb,ref,box) for box in boxes]
    err = max(a for a,b in views)
    corr = min(b for a,b in views)
    require(err<13 and corr>.94, ('Changed camera',err,corr))
    if np.std(rgb[::10,::10,1])<=20:
        require(mae(rgb,ref)<10, 'Low contrast mismatch')
    marks = patch_errors(rgb,ref,native,centres)
    luma = max((p[1] for p in marks),default=0.)
    colour = max((p[2] for p in marks),default=0.)
    require(luma<(12 if game else 10) and colour<(15 if game else 13),
            ('Projection mismatch',luma,colour))
    return dict(error=err,correlation=corr,luma=luma,colour=colour)


def check_frame(full,base,burned,reaction,ref,native,centres,game):
    tile = base[1920:2160] if burned else base[1480:1720]
    card = check_tile(full[1480:1720],tile,burned)
    title = mae(full[:384:4,::4],base[:384:4,::4])
    require(title<6, 'Changed title')
    for area in (np.s_[:384:3,::3],np.s_[384:1380:3,:48:3],np.s_[384:1380:3,1032::3],
                 np.s_[1380:1480:3,::3],np.s_[1720:1920:3,::3]):
        check_ink(full[area],base[area])
    if reaction:
        require(mae(full[1386:1474,496:584],base[1386:1474,496:584])<10, 'Reaction changed')
    stats = check_panel(full[396:1380,48:1032],ref,native,centres,game)
    return dict(stats,tile=card,title=title)


def decode(e, subs, positions, cover_frame):
    """positions(cue, offset) validates the source clock and returns panel points."""
    count = e.timeline['frames']
    n,cover,checks,images = 0,None,[],{}
    with ExitStack() as stack:
        streams = {name:stream_frames(stack.enter_context(av.open(str(e.dest/(name+'.mp4')))),count)
                   for name in ('clean','captioned')}
        for c,sub in zip(e.cues,subs,strict=True):
            require(n==c['start']==sub['start'] and n+c['count']==sub['end'], 'Discontinuous timeline')
            base = np.asarray(e.episode.label(c,sub))
            game = 'sourcePts' in c
            worst = {name:{} for name in streams}
            for j in range(c['count']):
                centres = positions(c,j)
                ref = np.asarray(e.material(c,n),dtype=np.int16)
                native = chroma_reference(ref) if centres else None
                for name,stream in streams.items():
                    frame = next(stream,None)
                    require(frame is not None, ('Truncated movie',name,n))
                    check_clock(frame,n)
                    full = frame.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()
                    try:
                        values = check_frame(full,base,name=='captioned',c['id'] in e.episode.REACTIONS,
                                             ref,native,centres,game)
                    except ValueError as exc:
                        raise ValueError((name,c['id'],n,str(exc))) from exc
                    for key,value in values.items():
                        reduce = min if key=='correlation' else max
                        old = worst[name].get(key,(value,n))
                        worst[name][key] = reduce(old,(value,n))
                    if name=='clean' and n==cover_frame:
                        require(game,'Cover outside gameplay')
                        cover = Image.fromarray(full[396:1380,48:1032].copy())
                    if name=='captioned' and j==c['count']//2:
                        image = Image.fromarray(full)
                        for prefix,img in [('full',image),('phone',image.resize((375,667),Image.Resampling.LANCZOS))]:
                            file = f"decoded-{prefix}-{c['id']:02}.jpg"
                            images[file] = picture(e.qa/file,img,quality=96,subsampling=0)
                n += 1
            checks.append(dict(id=c['id'],start=c['start'],end=n,shot=c['shot'],
                               extrema={k:{t:list(v) for t,v in a.items()} for k,a in worst.items()}))
            print('Checked both movies',c['id'],n,count,flush=True)
        require(n==count and cover is not None and all(next(s,None) is None for s in streams.values()),
                'Wrong decoded length or missing cover')
    return checks,images,cover
