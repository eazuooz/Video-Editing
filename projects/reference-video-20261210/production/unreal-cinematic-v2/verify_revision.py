"""Validate the delivered stream, speech identity and every subtitle-time sample."""
from pathlib import Path
import json,subprocess,math
from PIL import Image,ImageDraw,ImageFont
from prepare import WORK,save
from assemble_revision import BASE,D,E,read,sha,ff
from audio_revision import measure
Q=WORK/'final-qa';Q.mkdir(exist_ok=True)
def audio_hash(p):
    return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-'],text=True).strip()
def balanced(items):
    if len(items)==1:return items[0]
    mid=len(items)//2;return '('+balanced(items[:mid])+'+'+balanced(items[mid:])+')'
def main():
    timing=read(BASE/'edit/timing.json');speech=read(WORK/'audio-qa/speech-report.json');aac=WORK/'audio/final-audio.m4a';expected_audio=audio_hash(aac)
    assert sha(aac)==speech['aacSha256']
    report={'outputs':[],'humanPlayback':False,'humanListening':False,'userApproved':False,'minimumSpeechRecognitionSimilarity':min(x['matchRatio']for x in speech['paragraphs']),'speechParagraphs':len(speech['paragraphs']),'originalTimingPreserved':True,'audioPolicy':'speech-first-quieter-game-music-v1'}
    for name in ['shader-journey.clean.mp4','shader-journey.captioned.mp4']:
        p=D/name;info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]));v=next(s for s in info['streams']if s['codec_type']=='video')
        assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'60/1',timing['totalFrames'])
        digest=sha(p);receipt=Q/(name+'.decode.json')
        if not(receipt.exists()and read(receipt)['sha256']==digest):
            r=subprocess.run(['ffmpeg','-v','error','-threads','2','-i',str(p),'-f','null','-'],capture_output=True);assert r.returncode==0 and not r.stderr,r.stderr[-1000:];save(receipt,{'sha256':digest,'decodePassed':True})
        actual_audio=audio_hash(p);assert actual_audio==expected_audio,(name,actual_audio,expected_audio)
        report['outputs'].append({'file':name,'sha256':digest,'frames':int(v['nb_frames']),'decodePassed':True,'exactAuditedAACPayload':True,'audioPayloadSha256':actual_audio})
    report['encodedLoudness']=measure(aac);assert -16.5<float(report['encodedLoudness']['input_i'])<-15.5
    assert float(report['encodedLoudness']['input_tp'])<=-1.5
    cues=read(BASE/'edit/cues.json');mids=sorted(set(max(0,min(timing['totalFrames']-1,round((c['start']+c['end'])*30)))for c in cues))
    expr=balanced([f'eq(n,{f})'for f in mids]);ff(['-threads','2','-i',D/'shader-journey.captioned.mp4','-vf',f"select='{expr}'",'-fps_mode','vfr','-frames:v',len(mids),Q/'caption-%03d.png'],'qa-all-captions')
    font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',20)
    for start in range(0,len(mids),9):
        sheet=Image.new('RGB',(1920,1188),'#111');draw=ImageDraw.Draw(sheet)
        for j,frame in enumerate(mids[start:start+9]):
            x=(j%3)*640;y=(j//3)*396;im=Image.open(Q/f'caption-{start+j+1:03}.png');sheet.paste(im.resize((640,360)),(x,y+36));draw.text((x+8,y+4),f'#{start+j+1} / {frame/60:.2f}s',font=font,fill='white')
        sheet.save(Q/f'contact-{start//9:02}.jpg',quality=90)
    report['sampleFrames']=mids;report['captionContactSheets']=math.ceil(len(mids)/9);report['encodedVisualReviewPending']=True
    save(Q/'report.json',report);print('REVISION_TECHNICAL_QA_PASSED',flush=True)
if __name__=='__main__':main()
