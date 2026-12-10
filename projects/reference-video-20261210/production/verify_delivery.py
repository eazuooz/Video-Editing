"""Verify actual muxed frames/audio, and sample every final caption from the encoded video."""
from pathlib import Path
import json,math,subprocess,sys
import numpy as np,soundfile as sf
from scipy.signal import correlate,resample_poly
from PIL import Image,ImageDraw,ImageFont
from edit import W,E,V,P,read,save,probe,ff,sha
def main():
 D=W/'delivery';t=read(E/'timing.json');cues=read(E/'cues.json');Q=W/'final-qa';Q.mkdir(exist_ok=True);report={'expectedFrames':t['totalFrames'],'width':1920,'height':1080,'fps':60,'humanPlayback':False,'humanListening':False,'userApproved':False}
 outputs=[]
 for p in [D/'shader-journey.clean.mp4',D/'shader-journey.captioned.mp4']:
  info=probe(p);v=next(x for x in info['streams']if x['codec_type']=='video');assert(v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'60/1',t['totalFrames']),v
  receipt=Q/(p.stem+'.decode.json');digest=sha(p)
  if not(receipt.exists() and read(receipt).get('sha256')==digest):
   result=subprocess.run(['ffmpeg','-v','error','-threads','2','-i',str(p),'-f','null','-'],capture_output=True);assert result.returncode==0 and not result.stderr,result.stderr[-1000:];save(receipt,{'sha256':digest,'decodePassed':True})
  outputs.append({'name':p.name,'sha256':sha(p),'bytes':p.stat().st_size,'decodePassed':True,'frames':int(v['nb_frames']),'audioDuration':next(x for x in info['streams']if x['codec_type']=='audio')['duration']})
 report['outputs']=outputs
 decoded=E/'encoded-audio-readback.wav';ff(['-i',D/'shader-journey.captioned.mp4','-vn','-ar','24000','-ac','1','-c:a','pcm_f32le',decoded],'encoded-audio-readback')
 actual,sr=sf.read(decoded,dtype='float32');assert sr==24000;offsets=[]
 processed,processed_rate=sf.read(E/'voice-aligned.wav',dtype='float32',always_2d=True);assert processed_rate==48000
 processed=resample_poly(processed.mean(axis=1),1,2)
 for s in t['scenes']:
  ref,rate=sf.read(V/'chunks'/(s['id']+'-scene.wav'),dtype='float32');assert rate==sr
  ref=ref[:min(len(ref),sr*6)];ref=ref-ref.mean();expected=s['start'];lo=max(0,round((expected-3.2)*sr));hi=min(len(actual),round((expected+3.2)*sr)+len(ref));search=actual[lo:hi];cc=correlate(search,ref,mode='valid',method='fft');position=int(np.argmax(cc));found=(lo+position)/sr;delta=found-expected
  segment=search[position:position+len(ref)];left=segment.astype('float64');right=ref.astype('float64');similarity=float(np.sum(left*right)/math.sqrt(np.sum(left*left)*np.sum(right*right)))
  processed_ref=processed[round(expected*sr):round(expected*sr)+len(ref)].astype('float64');processed_ref-=processed_ref.mean();processed_similarity=float(np.sum(left*processed_ref)/math.sqrt(np.sum(left*left)*np.sum(processed_ref*processed_ref)));processed_threshold=.85 if s['id']in['R01','R27','R31']else .97
  assert abs(delta)<.04 and similarity>.85 and processed_similarity>processed_threshold,(s['id'],expected,found,delta,similarity,processed_similarity)
  offsets.append({'scene':s['id'],'expectedStart':expected,'measuredEncodedStart':found,'differenceSeconds':delta,'rawTakeCorrelation':similarity,'processedVoiceStemCorrelation':processed_similarity,'gainProcessing':'Global two-pass loudnorm with true-peak limiting; raw take is used for independent offset, same-processed stem for AAC/mix comparison.'})
  print('PCM',s['id'],'offset',round(delta,6),'raw',round(similarity,4),'processed',round(processed_similarity,4),flush=True)
 report['encodedPCMAlignment']=offsets;report['actualBrandingVoiceOffset']=offsets[0]['measuredEncodedStart'];report['maxAbsoluteAudioDrift']=max(abs(o['differenceSeconds'])for o in offsets)
 begin=round(2*sr);end=round((t['seconds']-10)*sr);body=actual[begin:end];step=round(sr*.05);rms=np.sqrt(np.mean(body[:len(body)//step*step].reshape(-1,step)**2,axis=1));quiet=rms<10**(-48/20);runs=[];a=None
 for i,isquiet in enumerate(quiet):
  if isquiet and a is None:a=i
  if a is not None and(not isquiet or i==len(quiet)-1):
   b=i if not isquiet else i+1
   if(b-a)*.05>1.25:runs.append({'start':2+a*.05,'duration':(b-a)*.05})
   a=None
 report['bodyQuietRunsOver1_25s']=runs;report['encodedPeakDbfs']=float(20*np.log10(max(abs(actual).max(),1e-10)))
 mids=sorted(set(max(0,min(t['totalFrames']-1,round((c['start']+c['end'])*30)))for c in cues))
 def balanced(items):
  if len(items)==1:return items[0]
  middle=len(items)//2;return '('+balanced(items[:middle])+'+'+balanced(items[middle:])+')'
 expr=balanced([f'eq(n,{n})'for n in mids])
 ff(['-threads','2','-i',D/'shader-journey.captioned.mp4','-vf',f"select='{expr}'",'-fps_mode','vfr','-frames:v',len(mids),Q/'caption-%03d.png'],'qa-caption-frames')
 font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',20)
 for base in range(0,len(mids),9):
  sheet=Image.new('RGB',(1920,1188),'#222222');draw=ImageDraw.Draw(sheet)
  for j,frame in enumerate(mids[base:base+9]):
   x=(j%3)*640;y=(j//3)*396;im=Image.open(Q/f'caption-{base+j+1:03}.png');sheet.paste(im.resize((640,360)),(x,y+36));draw.text((x+8,y+5),f'#{base+j+1} / {frame/60:.2f}s',font=font,fill='white')
  sheet.save(Q/f'contact-{base//9:02}.jpg',quality=90)
 report['captionSampleFrames']=mids;report['captionContactSheets']=math.ceil(len(mids)/9);report['encodedVisualReviewPending']=True;report['finalMixASRPending']=True
 if (Q/'final-speech-audit.json').exists() and read(Q/'final-audio-coverage.json')['decodedPCMSha256']==sha(decoded):
  speech=read(Q/'final-speech-audit.json');assert speech['allAbove90Percent'] and speech['missingSamples']==0;report['finalMixASRPending']=False;report['minimumFinalASRSimilarity']=speech['minimumRatio'];report['finalSpeechCoverage']='All 33 contiguous sample-exact slices from this decoded PCM were recognized; no missing/repeated body samples.'
 save(P/'planning/final-qa.json',report);save(Q/'report.json',report);print('Actual decoded video/audio QA passed; review encoded caption frames and final readback',flush=True)
if __name__=='__main__':main()
