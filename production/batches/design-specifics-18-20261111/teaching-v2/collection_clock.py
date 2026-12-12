"""Prepare current sound and ASR clocks for the finite long-form review cut."""
from config import *
import shutil, os, traceback, sys, contextlib
import soundfile as sf
import numpy as np
BATCH=HERE/'local'/'cohort-20261212'
REMAIN=tuple(x for x in EPISODES if x not in ('DS01','DS02','DS05'))
def route(ep):
    s,w,o=paths(ep)
    return s,BATCH/ep,BATCH/'output'/ep
def prepare_clock(ep):
    import caption_readback as cap, timing_draft as td
    s,original,_=paths(ep)
    _,w,_=route(ep)
    w.mkdir(exist_ok=True,parents=True)
    m=load(original/'tts-manifest.json')
    stem=m['tts']['filenameStem']
    v=w/'voice'
    (v/'chunks').mkdir(exist_ok=True,parents=True)
    shutil.copy2(original/'tts-manifest.json',w/'tts-manifest.json')
    t=load(original/'voice'/(stem+'.timing.json'))
    n=load(s/'narration.json')
    raw=original/'voice'
    updated=[]; pieces=[]; origin=0
    for scene in n['scenes']:
        sid=scene['id']
        src=raw/'chunks'/f'{sid}-scene.wav'
        audio,rate=sf.read(src,dtype='float32')
        proof=load(original/'asr'/f'{sid}.json')
        assert proof['audio_sha256']==sha(src)
        rows=[r.copy() for r in t['entries'] if r['scene_id']==sid]
        dst=v/'chunks'/src.name
        if ep=='DS03' and sid=='06':
            fix=load(original/'opening-repair-v3/candidate-review.json')
            assert len(rows)==1 and rows[0]['text']==fix['expected'] and fix['firstPhraseRecognized'] and sha(fix['candidatePath'])==fix['candidateSha256']
            audio,sr=sf.read(fix['candidatePath'],dtype='float32')
            assert rate==sr
            sf.write(dst,audio,rate,subtype='FLOAT')
            rows[0]['end']=rows[0]['start']+len(audio)/rate
            proof=dict(words=fix['asr']['chunks'],text=fix['recognized'],audio_sha256=sha(dst),humanListened=False,source='opening-repair-v3')
        else:shutil.copy2(src,dst)
        if pieces:
            silence=np.zeros(round(.28*rate),np.float32)
            pieces.append(silence);origin+=len(silence)
        shift=origin/rate-rows[0]['start']
        for r in rows:
            r['start']+=shift;r['end']+=shift;updated.append(r)
        pieces.append(audio);origin+=len(audio)
        # Whisper can return two overlapping word intervals at a chunk boundary.
        # Retain the union of their measured samples as a single multi-word unit.
        words=[];joins=[]
        for term in proof['words']:
            a,b=term['timestamp'];assert a is not None and b is not None
            if words and (b<=a or a<words[-1]['timestamp'][1]):
                prev=words.pop()
                joins.append([prev,term])
                words.append(dict(text=prev['text']+term['text'],timestamp=[min(a,prev['timestamp'][0]),max(b,prev['timestamp'][1])]))
            else:words.append(term)
        assert ''.join(r['text'] for r in words)==''.join(r['text'] for r in proof['words'])
        save(w/'asr'/f'{sid}.json',dict(proof,words=words,mergedIntervals=joins))
    if ep=='DS03':
        sf.write(v/(stem+'.wav'),np.concatenate(pieces),rate,subtype='FLOAT')
        save(v/(stem+'.timing.json'),dict(t,duration_seconds=origin/rate,entries=updated))
    else:
        for ext in ('.wav','.timing.json'):shutil.copy2(raw/(stem+ext),v/(stem+ext))
    cap.paths=td.paths=route
    old=cap.caption_pipeline.build
    def build(data,out):
        for p in data['paragraphs']:
            p['aliases'].update({'Y':'와이','X':'엑스','F':'에프','seed':'시드','Seed':'시드','SEED':'시드'})
            if ep=='DS15' and p['scene']=='07':p['aliases'].update({'Smash':'스매시','Ultimate':'얼티밋','47':'사십칠','.18':'점 일팔','51':'오십일','.43':'점 사삼','%':'퍼센트','87':'여든일곱','47.18%':'사십칠 점 일팔 퍼센트','51.43%':'오십일 점 사삼 퍼센트'})
            if ep=='DS03':
                p['aliases'].update({'03':{'5':'다섯','4':'넷','3':'셋','2':'둘','1':'하나','0':'영'},'04':{'0':'영'},'13':{'2':'투'}}.get(p['scene'],{}))
        return old(data,out)
    cap.caption_pipeline.build=build
    try:cap.main(ep);td.main(ep)
    finally:cap.caption_pipeline.build=old
if __name__=='__main__':
    for ep in sys.argv[1:] or REMAIN:
        w=route(ep)[1];w.mkdir(exist_ok=True,parents=True)
        try:
            with (w/'clock.log').open('w',encoding='utf8') as dest,contextlib.redirect_stdout(dest):prepare_clock(ep)
            print(ep,'ok')
        except Exception as exc:
            (w/'clock-error.txt').write_text(traceback.format_exc(),encoding='utf8')
            print(ep,str(exc)[:125])
