"""Resume the interrupted 117 channel take. Never replace a saved first attempt."""
from pathlib import Path
import gc
import hashlib
import json
import sys
import wave

import voice117_118 as voice
from voice117_118 import VOX, require, save, digest
b = voice.binding(117)
from series import D, P, Q, approved, guard, read, sha

KEY = '675826d214d7410612d8934909faa462b3ca8875abe3491d704025a3f0c27f47'
REQUEST = '478368f353af780dd932169ad1778570718dda4aba351431049c79d0dfce2f18'
PREFIX = 'db4934a07116faba016a4beda2477804db0f4ad9531b534c07d6db5345d3faa8'
ADAPTER = 'a00fdb498186379b580a1a31d653d915ccc294ab92cb1f52962569ea6bed59c8'
DEST = b.HOME/('vox-'+KEY[:16])
NATIVE = DEST/'native'


def inventory(folder, ids, base):
    files = {}
    for item in folder.iterdir():
        b.local(item,base)
        require(item.is_file() and not item.is_symlink() and item.name.endswith('.try0.wav'),
                'Only unscored first attempts can be recovered here')
        name = item.name[:-9]
        require(name in ids, 'Unexpected shot')
        with wave.open(str(item)) as w:
            require((w.getnchannels(),w.getsampwidth(),w.getframerate())==(1,2,48000),'Format changed')
            count = w.getnframes()
            require(count and not count%2 and len(w.readframes(count))==2*count,'Incomplete recording')
        files[name] = sha(item)
    require(files and list(sorted(files))==ids[:len(files)], 'Expected a continuous prefix')
    return files


def preview():
    doc = voice.inspect(117)
    require(__debug__ and doc['adapter']==ADAPTER and sha(P/'voice117_118.py')==ADAPTER and digest(doc)==KEY,
            'Recording identity changed')
    b.local(NATIVE,D)
    require(set(b.HOME.iterdir())=={DEST} and set(DEST.iterdir())=={NATIVE,DEST/'request.json'}
            and sha(b.local(DEST/'request.json',D))==REQUEST and read(DEST/'request.json')==doc,
            'Check earlier recording or transcription')
    ids = [s['id'] for s in doc['scenes']]
    files = inventory(NATIVE,ids,D)
    require(len(files)>=11 and digest({k:files[k] for k in ids[:11]})==PREFIX,
            'The original eleven readings must stay byte-exact')
    return doc,dict(source=KEY,request=REQUEST,driver=sha(Path(__file__)),saved=files,missing=ids[len(files):])


def read_attempts(vox,doc,info,check):
    # The interrupted driver had finished synthesis only. Apply its Korean Ear first.
    import torch
    require(approved.headroom()[0]>=9216,'Not enough room for read-back')
    check()
    ear = None
    key = hashlib.sha256(json.dumps({k:vox.CONFIG[k] for k in
         ('id','model','lora','reference','cfg','steps')},sort_keys=True).encode()).hexdigest()[:12]
    book = {}
    for i,txt,_ in voice.jobs(doc,NATIVE)[:len(info['saved'])]:
        check()
        wav = NATIVE/(i+'.try0.wav')
        require(sha(wav)==info['saved'][i],'Recording changed')
        identity = dict(request=REQUEST,shot=i,audio=info['saved'][i],driver=info['driver'],voice=key)
        path = b.local(Q/'117'/('ear-'+digest(identity)+'.json'),D)
        if not path.exists():
            if ear is None:
                ear = vox.Ear()
            check()
            heard = ear.hear(wav,'ko')
            require(sha(wav)==info['saved'][i],'Changed audio after reading')
            save(path,dict(identity=identity,heard=heard))
        memo = read(path)
        require(memo['identity']==identity and isinstance(memo['heard'],str),'Different read-back source')
        heard = memo['heard']
        off = min(vox.off(txt,heard),vox.off(vox.aloud(txt),heard))
        book[i] = dict(text=txt,voice=key,seed=1,heard=heard,off=off,score=vox.score(txt,heard),tries=1,last=1)
    del ear
    gc.collect()
    torch.cuda.empty_cache()
    check()
    return book


def resume(pin):
    doc,info = preview()
    require(pin==digest(info),'Review the current saved files')
    voice.verify(117,doc)
    g = guard()
    voice.base.field.idle(g)
    require(approved.headroom()[0]>=9216 and preview()==(doc,info),'Capacity or saved audio changed')
    worker = g.SingleWorker(path=voice.WORKER)
    worker.acquire()
    try:
        sys.path.insert(0,str(VOX))
        import channel_voice as vox
        require(Path(vox.__file__).resolve()==VOX/'channel_voice.py' and vox.CONFIG==read(VOX/'voice.json')
                and not g.busy_reason() and preview()==(doc,info),'Check driver and scope')
        vox.reserve(P.name,wait=0)
        token = read(g.LEASE)['token']
        def check():
            voice.check_active(g,worker,token)
            voice.scope(117)
            b.local(NATIVE,D)
            require(sha(b.PLAN)==doc['planSha'] and sha(b.PILOT)==doc['pilotSha'] and sha(b.TRIAL)==doc['trial']
                    and sha(Path(__file__))==info['driver'] and sha(DEST/'request.json')==REQUEST
                    and not (DEST/'result.json').exists() and not (DEST/'asr').exists(),'Check unfinished audio')
        check()
        qc = Q/'117'/('first-read-'+pin+'.json')
        if qc.exists():
            old = read(qc)
            require(old['inputs']==info and set(old['book'])==set(info['saved']),'Review earlier read-back')
            book = old['book']
        else:
            book = read_attempts(vox,doc,info,check)
            save(qc,dict(inputs=info,book=book))
        require(preview()==(doc,info) and read(qc)==dict(inputs=info,book=book),'Attempt list changed')
        check()
        remaining = voice.jobs(doc,NATIVE)[len(book):]
        require([j[0] for j in remaining]==info['missing'],'Recording scope changed')
        if remaining:
            vox.record(remaining,NATIVE,before=check)
        check()
        log = NATIVE/'takes.json'
        added = read(log) if remaining else {}
        require(set(added)==set(info['missing']) and not (added.keys() & book.keys()),'Unexpected channel log')
        if remaining:
            with (DEST/'new-takes.json').open('xb') as f:
                f.write(log.read_bytes())
        for i,pin0 in info['saved'].items():
            wav = NATIVE/(i+'.try0.wav')
            final = NATIVE/(i+'.wav')
            require(sha(wav)==pin0,'Attempt changed')
            with final.open('xb') as f:
                f.write(wav.read_bytes())
            require(sha(final)==pin0,'Attempt copy changed')
        check()
        book.update(added)
        with log.open('w' if remaining else 'x',encoding='utf8') as f:
            json.dump(book,f,ensure_ascii=False,indent=1)
        held = [s['id'] for s in doc['scenes'] if book[s['id']]['off']>1]
        require(voice.inspect(117)==doc and read(log)==book,'Check completed recording')
        check()
        voice.stage(doc,DEST,vox,held)
        print('Staged',len(book),'retained',len(info['saved']),'review',held,sha(DEST/'result.json'),flush=True)
        return 3 if held else 0
    finally:
        worker.close()


if __name__=='__main__':
    if len(sys.argv)==1:
        _,snapshot = preview()
        print('Read first',list(snapshot['saved']),'missing',len(snapshot['missing']),'key',digest(snapshot))
    elif len(sys.argv)==3 and sys.argv[1]=='--resume':
        sys.exit(resume(sys.argv[2]))
    else:
        raise SystemExit('Preview, then --resume KEY')
