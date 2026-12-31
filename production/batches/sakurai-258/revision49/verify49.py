"""Run a low-priority full decode of each finished revision, caching only stable results.

Run with no arguments to check all ready files. Optional episode codes narrow the run.
--status reads the cache without decoding. --cpu disables NVIDIA video decoding.
"""
import argparse
from datetime import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

import av

ROOT = Path('D:/YamyamProduction/sakurai-revision49')
SOURCE = ROOT.parent / 'sakurai-audit-20261230/summary.json'
QA = ROOT / 'qa/verify'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'audit-20261230'))
from inspect_three import srt

SCHEMA = 1


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def inputs(code):
    folder = ROOT/code
    return dict(video=folder/f'{code}.captioned.mp4', ko=folder/f'{code}.ko.srt',
                en=folder/f'{code}.en.srt', notes=folder/'changes.json')


def signature(files):
    try:
        stats = {name:path.stat() for name,path in files.items()}
    except FileNotFoundError:
        return None
    if any(not st.st_size for st in stats.values()):
        return None
    return {k:[s.st_size,s.st_mtime_ns,s.st_ino] for k,s in stats.items()}


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def inspect_clock(path, result):
    with av.open(str(path)) as movie:
        v, a = movie.streams.video[0], movie.streams.audio[0]
        vpts, apts = [], []
        for packet in movie.demux(v,a):
            if packet.size and packet.pts is not None:
                if packet.stream.index == v.index:
                    vpts.append(packet.pts)
                else:
                    apts.append((packet.pts,packet.duration))
        # B-frames can arrive in a different order from their display time.
        vpts.sort()
        deltas = [(b-a)*float(v.time_base) for a,b in zip(vpts,vpts[1:])]
        jumps = [i for i,x in enumerate(deltas) if abs(x-1/60) > .0005]
        gaps = [(b-a-width)*float(movie.streams.audio[0].time_base)
                for (a,width),(b,_) in zip(apts,apts[1:]) if width]
        duration = float(v.duration*v.time_base)
        audio_duration = float(a.duration*a.time_base)
        result.update(width=v.width, height=v.height, fps=round(float(v.average_rate),6),
                      duration=round(duration,6), frames=len(vpts), declaredFrames=v.frames,
                      audioSeconds=round(audio_duration,6), audioRate=a.rate, channels=a.channels,
                      videoStart=round(float(vpts[0]*v.time_base),6),
                      audioStart=round(float((a.start_time or 0)*a.time_base),6),
                      audioDelta=round(audio_duration-duration,6), intervalErrors=len(jumps),
                      badFrameTimes=[round(float(vpts[i]*v.time_base),6) for i in jumps[:8]],
                      audioJumps=sum(abs(x)>.001 for x in gaps))
    flags=result['flags']
    if (result['width'],result['height']) != (1920,1080) or abs(result['fps']-60)>.01:
        flags.append('picture-format')
    if jumps or abs(len(vpts)/60-duration)>.002 or (result['declaredFrames'] and result['declaredFrames']!=len(vpts)):
        flags.append('frame-clock')
    if abs(result['videoStart']-result['audioStart'])>.03 or abs(result['audioDelta'])>.1:
        flags.append('av-clock')
    if result['audioJumps'] or not gaps:
        flags.append('audio-clock')


def decode(path, result, cpu):
    # Decode into the null sink. Hardware frames need no GPU-to-CPU copies.
    command = ['ffmpeg','-nostdin','-hide_banner','-nostats','-xerror','-threads','1',
               '-filter_threads','1','-filter_complex_threads','1']
    args = ['-i',str(path),'-map','0:v:0','-map','0:a:0','-fps_mode','passthrough',
            '-af','silencedetect=n=-59dB:d=1.1,ebur128=peak=sample:framelog=verbose',
            '-progress','pipe:1','-f','null','-']
    for mode in (['cpu'] if cpu else ['nvdec','cpu']):
        options = [] if mode=='cpu' else ['-hwaccel','cuda','-hwaccel_output_format','cuda']
        proc = subprocess.run(command+options+args, capture_output=True, text=True,
                              encoding='utf-8',errors='replace', timeout=1800,
                              creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
        if not proc.returncode:
            break
        if mode=='cpu':
            raise RuntimeError(proc.stderr[-800:])
        result['hardwareFallback']=proc.stderr[-300:]
    progress = dict(line.split('=',1) for line in proc.stdout.splitlines() if '=' in line)
    summary = proc.stderr.rsplit('Summary:',1)[-1]
    def number(label):
        match = re.search(r'\b'+label+r':\s+([-.\d]+)',summary)
        if not match or not math.isfinite(float(match[1])):
            raise ValueError(f'No {label} measurement')
        return float(match[1])
    result.update(decoder=mode, decodedFrames=int(progress['frame']),
                  decodedSeconds=int(progress['out_time_us'])/1_000_000,
                  lufs=number('I'), peak=number('Peak'), lra=number('LRA'))
    if (progress.get('progress')!='end' or result['frames']!=result['decodedFrames']
            or abs(result['decodedSeconds']-result['duration'])>.12):
        result['flags'].append('decode-length')
    if not -21<=result['lufs']<=-12 or result['peak']>=-.1:
        result['flags'].append('audio-level')
    starts = re.findall(r'silence_start:\s*([\d.]+)',proc.stderr)
    ends = re.findall(r'silence_end:\s*([\d.]+)',proc.stderr)
    result['bodySilences'] = [[float(a),float(b)] for a,b in zip(starts,ends)
                              if min(float(b),result['duration']-10)-max(float(a),2)>=1.1]
    if result['bodySilences']:
        result['flags'].append('body-silence')


def captions(files, result):
    for lang in ('ko','en'):
        cues, file_sha = srt(files,lang)
        result[lang] = len(cues)
        result[lang+'Sha256'] = file_sha
        previous = 0
        errors = []
        for n,(a,b,text,idx) in enumerate(cues,1):
            if (idx!=n or a+.0005<previous or not 0<=a<b or b>result['duration']+.06
                    or not text.strip() or '\ufffd' in text):
                errors.append(idx)
            previous=b
        result[lang+'Issues']=errors
        if errors or not cues:
            result['flags'].append(lang+'-cues')
    changes=load(files['notes'])
    result['changeCount']=len(changes)
    if not changes or any(not (0<=x['at']<result['duration'] and x['change'].strip()) for x in changes):
        result['flags'].append('change-points')


def run_one(code, old, options):
    files=inputs(code)
    before=signature(files)
    if before is None:
        return 'pending'
    target=QA/f'{code}.json'
    previous=load(target) if target.is_file() else {}
    if not options.force and previous.get('schema')==SCHEMA and previous.get('inputs')==before:
        return 'flagged' if previous['flags'] else 'cached'
    if options.status:
        return 'stale'
    print('Checking',code,flush=True)
    record=dict(code=code,schema=SCHEMA,inputs=before,flags=[],sha256=None,
                duration=None,fps=None,lufs=None,peak=None,ko=None,en=None)
    try:
        record['sha256']=digest(files['video'])
        inspect_clock(files['video'],record)
        record['durationChange']=round(record['duration']-old['metrics']['duration'],4)
        decode(files['video'],record,options.cpu)
        captions(files,record)
    except Exception as error:
        record['flags'].append('check-error')
        record['error']=str(error)[:900]
    if before!=signature(files):
        return 'stale'
    record['checkedAt']=datetime.now().astimezone().isoformat(timespec='seconds')
    temp=target.with_suffix(f'.{os.getpid()}.tmp')
    temp.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    temp.replace(target)
    print(code,record['duration'],record['lufs'],record['flags'] or 'OK', flush=True)
    return 'flagged' if record['flags'] else 'checked'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('codes',nargs='*')
    parser.add_argument('--status',action='store_true')
    parser.add_argument('--force',action='store_true')
    parser.add_argument('--cpu',action='store_true')
    args=parser.parse_args()
    rows={x['id']:x for x in load(SOURCE)['rows'] if x['rank']<4}
    if len(rows)!=49 or set(args.codes)-rows.keys():
        parser.error('Select one or more codes from the 49 requested videos')
    QA.mkdir(parents=True,exist_ok=True)
    os.environ.update(TEMP=str(QA),TMP=str(QA))
    groups={}
    # Check newly rendered picture and sound before old-picture caption remuxes.
    for code in args.codes or sorted(rows,key=lambda c:(rows[c]['rank'],rows[c]['metrics']['duration'])):
        groups.setdefault(run_one(code,rows[code],args),[]).append(code)
    for status,codes in groups.items():
        print(status,len(codes),' '.join(codes),flush=True)
    return 1 if 'flagged' in groups else 0


if __name__=='__main__':
    sys.exit(main())
