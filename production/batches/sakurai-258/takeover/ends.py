# usage: ends.py <take folder under batch>  -> flagged scenes: endings in 10 ms steps and last words
import json, sys, numpy as np, soundfile as sf
T='production/batches/sakurai-258/'+sys.argv[1]+'/'
a=json.load(open(T+'assembly.json',encoding='utf-8'))
print(a.get('stage'), a.get('scenes'), a.get('reportSha256'), a.get('reason','')[:300])
m=json.load(open(T+'tts-manifest.json',encoding='utf-8'))
d=json.load(open(T+'voice/%s.asr-review.json'%m['slug'],encoding='utf-8'))
for r in d['scenes']:
    if r['scene'] in (a.get('scenes') or []):
        c=r['acousticChecks']
        print(r['scene'], 'sim %.3f tailRatio %.3f decay %.0fms'%(r['similarity'],c['tailRatio'],c['decayMs']))
        print('  E:', r['expected'][-46:]); print('  R:', r['recognized'][-46:])
        w,sr=sf.read(T+'voice/chunks/%s-scene.wav'%r['scene'],dtype='float32')
        n=int(sr*0.01); env=[20*np.log10(max(np.sqrt(np.mean(w[i:i+n]**2)),1e-6)) for i in range(len(w)-40*n,len(w)-n+1,n)]
        print('  last 400ms:', ' '.join('%d'%e for e in env))
