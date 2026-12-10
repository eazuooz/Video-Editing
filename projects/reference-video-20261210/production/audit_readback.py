"""Compare each observed ASR take with the locked spoken script; preserve discrepancies."""
import difflib,json
from edit import P,V,read,save,sha,ALIASES,cp
import soundfile as sf
script=read(P/'production/narration.spoken-ko.json');rows=[]
for scene in script['scenes']:
 sid=scene['id'];proof=V/'asr'/(sid+'.json');wave=V/'chunks'/(sid+'-scene.wav')
 if not(proof.exists() and wave.exists()):continue
 evidence=read(proof);assert evidence['audio_sha256']==sha(wave)
 expected=scene['lines'][0];actual=evidence['text'];a=cp.normalized(expected,ALIASES);b=cp.normalized(actual,ALIASES);matcher=difflib.SequenceMatcher(None,a,b,autojunk=False)
 differences=[{'type':tag,'expected':a[i:j],'recognized':b[k:l]} for tag,i,j,k,l in matcher.get_opcodes() if tag!='equal']
 rows.append({'scene':sid,'matchRatio':matcher.ratio(),'expected':expected,'recognized':actual,'differences':differences,'audioSha256':sha(wave),'humanListening':False})
save(P/'planning/narration-readback-audit.json',{'paragraphs':rows,'expectedParagraphs':33,'ASRisEvidenceNotProofOfPronunciation':True})
for row in rows:print(row['scene'],round(row['matchRatio'],4),row['differences'])
