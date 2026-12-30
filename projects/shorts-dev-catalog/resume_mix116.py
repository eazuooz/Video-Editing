"""Recover only the prepared #116 post-decode blind readback.

Default: inspect the existing inputs without opening media streams, taking a
lease, or invoking a process. --execute: use the original ASR lease and runner.
An incomplete output directory is evidence to inspect, never a retry target.
"""
import os
from pathlib import Path
import subprocess
import sys

import psutil

import revised_mixed as mix
from revised_mixed import P, Q, W, A, R, blind, canonical, read, require, sha
from windowed_checks import Wind, finish, other_render

EDITION = '27853f26e4a8f3f52f53f380ef7fe6b7d5f9439f1d5a98f68a8eca4191476b40'
DECODED = '482aa7b81dca2259613e7d7471fbba853738138fd390f1c3c730abb74a852f6d'
JOB = '29b351cc11c7f15d45d61e82107aa7382f5f62904f3d6285425beb542e87e7e6'
LISTEN = '27a8d77e7b2f53ea5b0cbfd4cfa23d826cfd65dda1fdf10929e1d4148f3c39b5'
KEY = EDITION[:20]
QA = Q/'116'/('edition-'+KEY)
ROOT = QA/'mix-readback'
MANIFEST = P/'voice-settings'/f'116-final-{KEY}.json'
FILES = QA, W/('edition116-'+KEY), A/'116'/KEY, ROOT, MANIFEST
IDS = tuple(f'm{i:03}' for i in range(1,17))
TOOLS = {
    'series.py':'dc78672dd94a99989a6b02c8e49155dc77303b7da49ff942e239cb93d0b2e5bf',
    'windowed_checks.py':'49c41fef2819f759bf50465b99de98386d9f357b681434b094a550ed9c4b6c0d',
    'revised_encode.py':'a0bd683d8d6cc2df84a6a474e01f91123ee82e3f4c4bd5d66de9c1fc7dcda99f',
    'wind116_clock.py':'af128579b986c615290e1e9579b01c5ce6f72e6782665089958f6470b08cc60a',
}


def _names(folder):
    return {canonical(p).name for p in canonical(folder).iterdir()}


def state():
    """A complete result may be sealed. No other previous results may be touched."""
    require(_names(ROOT/'chunks') == {s+'-scene.wav' for s in IDS}, 'Unexpected blind chunks')
    names = _names(ROOT)
    prepared = {'job.json','input.json','chunks'}
    if names == prepared:
        return 'no-asr'
    complete = prepared | {'asr','mix.asr-review.json','mix.asr-review.txt'}
    require(names in (complete, complete | {'audit.json'})
            and _names(ROOT/'asr') == {s+'.json' for s in IDS}, 'Inspect partial ASR, do not restart')
    return 'sealed' if 'audit.json' in names else 'needs-audit'


def inspect():
    """Re-hash the original handoff, including all 16 blind WAVs, before any lease."""
    require(__debug__ and sha(canonical(ROOT/'job.json')) == JOB and
            set(QA.parent.glob('edition-*/mix-readback')) == {ROOT} and
            set(MANIFEST.parent.glob('116-final-*.json')) == {MANIFEST}, 'Unexpected mix job')
    meta = read(ROOT/'job.json')
    script, cfg = mix.mix103.blind(ROOT, range(1,17))
    # The original D: interpreter has its own approved E: .venv junction,
    # separate from the media-root junction handled by canonical().
    python = R/'qwen3-tts/.venv/Scripts/python.exe'
    require(blind.PYTHON == python and python.resolve(strict=True) == Path('E:/')/python.relative_to('D:/')
            and sha(python) == meta['python'], 'Different ASR interpreter')
    require(meta['inputs'] == EDITION and meta['decoded'] == DECODED and meta['n'] == 116
            and tuple(meta['chunks']) == IDS and read(canonical(MANIFEST)) == cfg
            and read(canonical(ROOT/'input.json')) == script, 'Different blind input')
    pins = {MANIFEST:meta['manifest'], ROOT/'input.json':meta['script'],
            QA/'listening-source.json':LISTEN, QA/'listen-24k.wav':meta['monitor']['pcm'],
            QA/'decoded.json':DECODED, QA/'inputs.json':EDITION, QA/'encoded.json':meta['encoded'],
            QA/'levels.json':meta['levelsSha'], P/'revised_mixed.py':meta['driver'],
            blind.RUNNER:meta['runner']}
    pins.update({ROOT/'chunks'/(k+'-scene.wav'):v for k,v in meta['chunks'].items()})
    pins.update({P/k:v for k,v in {**TOOLS, **meta['sources']}.items()})
    require(all(sha(canonical(p)) == v for p,v in pins.items()), 'Changed monitor, media ticket or tool')
    return state()


def quiet():
    """The catalog lease alone does not cover a sibling launch or an orphaned recognizer."""
    require(not other_render(), 'Another production is active')
    for proc in psutil.process_iter(['name']):
        name = (proc.info['name'] or '').lower()
        require(name != 'ffmpeg.exe' and not name.startswith('unrealeditor'), 'Other media work')
        if proc.pid == os.getpid() or name not in ('python.exe','pythonw.exe','py.exe','bash.exe','sh.exe'):
            continue
        try:
            args = [arg.lower().replace('\\','/') for arg in proc.cmdline()]
        except psutil.NoSuchProcess:
            continue
        except psutil.AccessDenied:
            raise ValueError('Cannot exclude another job') from None
        require(not any('shorts-dev-claude/kit/' in arg or arg.endswith(('shorts-dev-claude/build.sh',
                        'shorts-dev-claude/run.sh')) or arg.rsplit('/',1)[-1] in
                        (blind.RUNNER.name,'review_project_narration','render_revisions.py','windowed_checks.py')
                        for arg in args), 'Sibling or recognizer still active')


def owned(a, token):
    quiet()
    mix.ownership(a, token)


def validate(a, b, meta):
    """Reconstruct mixed.process inputs without using its file-creation branch."""
    require(b[0] == EDITION and b[2]['n'] == 116 and mix.paths(b) == FILES, 'Different edition')
    pins = mix.inputs(a, b, DECODED, FILES)
    job = b[2]
    data, count = mix.decode(FILES[1]/'captioned.mp4', job['samples48'])
    require(pins['audio'] == dict(samples48=job['samples48'],decodedSamples48=count,mono24=mix.digest(data)),
            'Different AAC clock')
    monitor = dict(aac=pins['aac'], file=pins['files']['captioned.mp4'], decoded=DECODED,
                   pcm=mix.wav(QA/'listen-24k.wav', data, False), pcmBytes=mix.digest(data),
                   source=pins['driver'], decodedSamples48=count, samples48=job['samples48'], rate=blind.RATE)
    rows, stats = mix.measure(job, b[4], data)
    for r in rows:
        chunk = data[2*r['startSample']:2*r['endSample']]
        r['audio'] = mix.wav(ROOT/'chunks'/(r['scene']+'-scene.wav'), chunk, False)
    require(read(QA/'listening-source.json') == monitor and
            meta == dict(pins, manifest=sha(MANIFEST), script=sha(ROOT/'input.json'), monitor=monitor,
                         chunks={r['scene']:r['audio'] for r in rows}), 'Changed readback inputs')
    return pins, rows, stats


def _launch(a, token):
    require(inspect() == 'no-asr', 'ASR appeared before launch')
    owned(a, token)
    require(state() == 'no-asr', 'Another ASR started')
    subprocess.run([blind.PYTHON, '-B', '-u', '-X', 'utf8', blind.RUNNER, '--project', P.name,
                    '--manifest', MANIFEST.relative_to(R), '--device', 'cuda', '--model', blind.speech.model],
                   cwd=R, env=dict(os.environ, HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1'),
                   creationflags=subprocess.CREATE_NO_WINDOW, check=True)
    owned(a, token)


def resume(a, token, initial):
    owned(a, token)
    require(inspect() == initial, 'Readback changed while acquiring ownership')
    if initial == 'sealed':
        return mix.run(a, DECODED, start=False)
    meta, proof = read(ROOT/'job.json'), read(QA/'decoded.json')
    require(sha(P/'revised_finish.py') == proof['verifier'] and
            finish.checked(a, proof['preview'], meta['encoded'], proof['copy'], decoded_sha=DECODED) == proof,
            'Different decoded evidence')
    b = a.inputs()
    pins, rows, stats = validate(a, b, meta)
    if initial == 'no-asr':
        _launch(a, token)
    require(inspect() == 'needs-audit' and mix.inputs(a, a.inputs(), DECODED, FILES) == pins,
            'Missing readback or changed edition')
    out = mix.report(ROOT, b[2], meta, meta['monitor'], rows, stats)
    summaries = read(ROOT/'mix.asr-review.json')['scenes']
    text = '\n\n'.join(f"[{s['scene']}] {s['recognized']}" for s in summaries)+'\n'
    require((ROOT/'mix.asr-review.txt').read_text(encoding='utf8') == text and
            all(sha(canonical(ROOT/k)) == v for k,v in out['files'].items()), 'Changed ASR records')
    owned(a, token)
    require(inspect() == 'needs-audit', 'Inspect prior mixed audit')
    mix.save(ROOT/'audit.json', out)  # exclusive create, preserve all inputs and ASR files
    require(mix.run(a, DECODED, start=False) == out, 'Read-only recheck did not reproduce the audit')
    return out


def run(execute=False):
    require(type(execute) is bool, 'Explicit boolean required')
    initial = inspect()
    if not execute:
        return dict(n=116, status=initial, decoded=DECODED, job=JOB, chunks=len(IDS))
    mix.voice.scope(116)
    quiet()
    a = Wind()
    with a.resource('asr'):
        token = a.owned('asr')[1]['token']
        result = resume(a, token, initial)
        owned(a, token)
        return dict(n=116, status='sealed', audit=sha(ROOT/'audit.json'), listenAgain=result['listenAgain'])


if __name__ == '__main__':
    require(sys.argv[1:] in ([], ['--execute']), 'Expected no arguments or --execute')
    print(run(bool(sys.argv[1:])), flush=True)
