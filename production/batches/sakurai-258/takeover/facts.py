# usage: facts.py <take folder under batch>   -> audit, scene times, mix ranges for the review note
import json, sys
T='production/batches/sakurai-258/'+sys.argv[1]+'/'
a=json.load(open(T+'qa/delivery-audit.json',encoding='utf-8'))
print({k:a[k] for k in ('id','frames','cues','hashesVerified','identicalAudio','minimumCorrelation','maxOffsetMs','cueRmsRange','voiceGainDbP01P50P99','inspect','decodedBoth','darkPictureSeconds')})
print('pages',[p['file'] for p in a['cuePages']])
c=json.load(open(T+'clock/clock.json',encoding='utf-8'))
def tc(f): s=f/60; return '%02d:%05.2f'%(s//60,s%60)
last=None
for q in c['cues']:
    if q.get('scene')!=last:
        last=q.get('scene'); print(last, tc(q['startFrame']), q['ko'].replace('\n',' ')[:36])
print('bodyEnd',tc(c['bodyFrames']+120),'total',tc(c['bodyFrames']+720), c['timingReview'])
m=json.load(open(T+'audio/mix.json',encoding='utf-8'))
for t in m['tracks']: print('sound',t['scene'],t['video'],tc(t['startFrame']),tc(t['endFrameExclusive']))
print(m['music'].split('\\')[-1], 'minCorr %.3f'%min(x['correlation'] for x in m['alignment']), 'pauses',m['musicPausesSeconds'])
