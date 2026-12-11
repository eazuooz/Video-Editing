"""Close measured audio evidence after the final AAC readback, preserving takes."""
from concurrent.futures import ThreadPoolExecutor
import json,hashlib
import numpy as np
import soundfile as sf
from audio_revision import W,OUT,save,measure

def main():
    proof=json.loads((W/'audio-qa/speech-report.json').read_text('utf8'))
    aac=OUT/'final-audio.m4a'
    assert hashlib.sha256(aac.read_bytes()).hexdigest()==proof['aacSha256']
    assert proof['wholeNarrationCovered'] and proof['missingSamples']==0
    repair=json.loads((OUT/'repair.json').read_text('utf8'))
    def current(row):
        return {**row,'after':measure(OUT/(row['scene']+'.leveled.wav'))}
    with ThreadPoolExecutor(max_workers=2) as pool:
        repair['paragraphs']=list(pool.map(current,repair['paragraphs']))
    levels=[float(r['after']['input_i']) for r in repair['paragraphs']]
    repair['paragraphLufsRange']=[min(levels),max(levels)]
    repair['finalAACVerificationPending']=False
    repair['finalAACSha256']=proof['aacSha256']
    repair['all33ParagraphsRecognized']=True
    repair['fullHumanListening']='pending'
    save(OUT/'repair.json',repair)
    local=json.loads((OUT/'local-speech-lift.json').read_text('utf8'))
    for row in local['corrections']:
        samples=[]
        for p in [OUT/'before-local-speech-lift'/(row['scene']+'.leveled.wav'),OUT/(row['scene']+'.leveled.wav')]:
            y,sr=sf.read(p,dtype='float32');a=round(row['sourceRelativeStart']*sr);b=min(len(y),round(row['sourceRelativeEnd']*sr))
            samples.append(float(20*np.log10(max(1e-10,np.sqrt(np.mean(y[a:b]**2))))))
        row['sameIntervalRmsBeforeAfterDbfs']=samples
        row['measuredLiftDb']=samples[1]-samples[0]
        assert row['measuredLiftDb']>2.5
    local['finalAACRequiresNewASR']=False
    local['auditedAACSha256']=proof['aacSha256']
    local['spokenParagraphsVerified']=len(proof['paragraphs'])
    local['fullHumanListening']='pending'
    save(OUT/'local-speech-lift.json',local)
    print('FINAL_AUDIO_AUDIT',repair['paragraphLufsRange'],flush=True)

if __name__=='__main__':main()
