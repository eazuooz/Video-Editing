"""Read the 119 masters against the same authored stacks, preserving prior samples."""
from contextlib import ExitStack
from io import BytesIO
from pathlib import Path
import math

import av
import numpy as np
from PIL import Image

import assembly119
import finish_pick119 as selected
import ticks119
from finish119 import encoder, require, sha, read, check, edit, check_clock, SQUARE, _sample
from series import P

# _compare uses motion.VIEWS as well as PLAN. Point this private verifier at the
# actual selected solver that authored the cut, including its G3 source binding.
solver = selected.clock.engine
verifier = selected.engine
require(__debug__ and solver.motion is ticks119 and solver.game is selected.clock.game
        and solver.build is selected.clock.build and solver.attach_game is solver.game.attach_game
        and verifier.game is solver.game and verifier.SOURCE == Path(selected.__file__)
        and sha(P/'finish_pick119.py') == 'b17ac2aab592d7ed99a8aeff258a106debf457dfc35b2e09f22b8c3606e483ba',
        'Changed edition verification')
verifier.clock119 = solver
_inputs, _compare, metadata = verifier._inputs, verifier._compare, verifier.metadata
_sound, _evidence, _extras = verifier._sound, verifier._evidence, verifier._extras
LAYOUT = verifier.LAYOUT
TICKET = 'e8c18000b7d2bac3380db8606ed204c07eded8832e2cb3aa1714dc3296ad3651'
DRIVER = sha(Path(__file__))


def compare_or_save(qa, at, full):
    names = [f'decoded-{size}-{at:04}.jpg' for size in ('full','phone')]
    if not any((qa/name).exists() for name in names):
        return _sample(qa, at, full)
    image = Image.fromarray(full)
    reduced = image.resize((375,667), Image.Resampling.LANCZOS)
    saved = {}
    for name, im in zip(names, (image,reduced)):
        blob = BytesIO()
        im.save(blob,format='JPEG',quality=94,subsampling=0)
        path = qa/name
        require(path.is_file() and not path.is_symlink() and blob.getvalue() == path.read_bytes(),
                ('Changed sample',name))
        saved[name] = sha(path)
    return saved


def check_partial(qa, dest, preview, header):
    start = qa/'decode-start.json'
    end = qa/'decoded.json'
    require(sha(start) == TICKET and read(start) == header and not start.is_symlink()
            and not end.exists() and not end.is_symlink()
            and set(p.name for p in dest.iterdir()) == encoder.FILES, 'Unexpected prior decode')
    existing = list(qa.glob('decoded-*.jpg'))
    count = len(existing)//2
    prefix = {f'decoded-{size}-{at:04}.jpg' for at in sorted(preview)[:count] for size in ('full','phone')}
    require(count >= 10 and all(not p.is_symlink() and p.is_file() for p in existing)
            and {p.name for p in existing} == prefix, 'Unexpected partial sample set')


def resume(qa, preview):
    cursor, records, images = 0, {}, {}
    for mark in sorted(qa.glob('resume-check-*.json')):
        cursor += 100
        require(mark.is_file() and not mark.is_symlink() and mark.name ==
                f'resume-check-{cursor:04}-{sha(mark)}.json', 'Changed frame checkpoint')
        rec = read(mark)
        require(rec['ticket'] == TICKET and rec['driver'] == DRIVER and rec['frames'] == cursor
                and sum(r['count'] for r in rec['checks'].values()) == cursor
                and set(rec['images']) == {f'decoded-{size}-{at:04}.jpg' for at in preview
                                           if at < cursor for size in ('full','phone')}, 'Wrong coverage')
        records, images = rec['checks'], rec['images']
    require(all(sha(qa/k) == v for k, v in images.items()), 'Changed sample')
    return cursor, records, images


def save(qa, at, records, images):
    require(sha(Path(__file__)) == DRIVER and sha(qa/'decode-start.json') == TICKET,
            'Different running code or inputs')
    part = qa/f'checkpoint-{at:04}.part'
    encoder._write(part, dict(ticket=TICKET, driver=DRIVER, frames=at, checks=records, images=images))
    part.rename(qa/f'resume-check-{at:04}-{sha(part)}.json')


def _decode(a, b, preview, cover):
    _, _, job, rows, _, qa, _, dest = b
    n = job['n']
    cursor, records, images = resume(qa, preview)
    previous = None
    games = {c['start']+i for c in job['cues'] if 'sourcePts' in c for i in range(c['count'])}
    with ExitStack() as ctx:
        reel, video = ctx.enter_context(a.editor(job,rows))
        streams = {v: check.stream_frames(ctx.enter_context(av.open(str(dest/(v+'.mp4')))), job['frames'])
                   for v in edit.VARIANTS}
        for at, cue, stack in encoder.stacks(job, reel, preview):
            if at % 100 == 0:
                a.owned(f'decode-{n}')
                if at > cursor:
                    save(qa, at, records, images)
                print('Check', n, at, cue['id'], flush=True)
            if at < cursor:
                for stream in streams.values():
                    check_clock(next(stream), at)
                continue
            if previous is not stack:
                data = np.asarray(stack)
                previous = stack
            on = cue['captionStart'] <= at < cue['captionEnd']
            rec = records.setdefault(str(cue['id']), dict(first=at, count=0, visible=0, clean={}, captioned={}))
            rec['count'] += 1
            rec['visible'] += int(on)
            for name, stream in streams.items():
                f = next(stream, None)
                require(f is not None, ('Truncated movie',name,at))
                check_clock(f, at)
                full = f.reformat(format='rgb24', src_colorspace='ITU709').to_ndarray()
                try:
                    stats = _compare(full, data, cue, name == 'captioned' and on, LAYOUT[n].REACTIONS)
                except ValueError as err:
                    raise ValueError((name,at,cue['id'],str(err))) from err
                for key, v in stats.items():
                    require(math.isfinite(v), ('Nonfinite quality metric', name, at, key))
                    choose = min if key == 'correlation' else max
                    rec[name][key] = choose(rec[name].get(key,[v,at]), [v,at])
                if name == 'captioned' and at in preview:
                    images.update(compare_or_save(qa, at, full))
        require(all(next(stream,None) is None for stream in streams.values())
                and video.seen == games and len(games) == job['gameFrames'], 'Wrong playback coverage')
    a.owned('decode-119')
    return records, images, verifier._cover_panel(cover)


def run(a, review_sha, encoded_sha, copy_sha):
    args = (a, review_sha, encoded_sha, copy_sha)
    b, preview, rec, doc, header = _inputs(*args)
    pin, _, job, _, _, qa, media, dest = b
    phase = f"decode-{job['n']}"
    check_partial(qa, dest, preview, header)
    with a.resource(phase):
        a.owned(phase)
        check_partial(qa, dest, preview, header)
        require(a.inputs()[0] == pin and sha(qa/'encoded.json') == encoded_sha
                and encoder._proof(a,b,review_sha) == preview and metadata(job,copy_sha)[0] == doc,
                'Inputs changed while waiting')
        audio = _sound(media, dest, job['samples48'])
        checks, images, panel = _decode(a, b, preview, header['cover'])
        a.owned(phase)
        files = {**rec['files'], **_extras(dest, LAYOUT[job['n']].TITLE, doc, panel)}
        result = dict(header, recovery=DRIVER, audio=audio, checks=checks, images=images, files=files)
        require(_inputs(*args)[-1] == header == read(qa/'decode-start.json'), 'Source changed during checks')
        _evidence(job, preview, qa, dest, rec, doc, result)
        a.owned(phase)
        encoder._write(qa/'decoded.json', result)
        print('Decoded', sha(qa/'decoded.json'), flush=True)
        return result


if __name__ == '__main__':
    run(assembly119.Assembly(), '0ee2d22dd61c0bb404fb28e748e1bac506cda5d97ee9c87200d8b516f2733a90',
        'd472924848bece5203bc1ff53a703cb30e6233ba5ddae4058f2e4cabe76c1091', 'f29fb2b93cc1ba32cadc0857b755cc3f821817df95fca5d135f862d1dd01364c')
