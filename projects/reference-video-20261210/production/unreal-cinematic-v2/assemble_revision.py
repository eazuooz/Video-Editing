"""Preserve the full teaching sequence; replace selected views and exact AAC mix."""
from pathlib import Path
import json,hashlib,subprocess,shutil,sys
from prepare import ROOT,WORK,save
BASE=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1')
E=WORK/'edit';D=WORK/'delivery';E.mkdir(exist_ok=True);D.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'projects/reference-video-20261210/production'))
from edit import NATIVE_TITLES
FONT='C\\:/Windows/Fonts/malgunbd.ttf'

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def ff(args,key):
    with (E/(key+'.log')).open('wb') as log:
        r=subprocess.run(['ffmpeg','-y','-hide_banner','-nostdin','-filter_threads','1','-filter_complex_threads','1',*map(str,args)],cwd=E,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
    if r.returncode:raise RuntimeError((E/(key+'.log')).read_text('utf8',errors='replace')[-3000:])
def enc():return ['-c:v','libx264','-preset','veryfast','-crf','18','-threads','3','-g','120','-bf','0','-r','60','-pix_fmt','yuv420p','-video_track_timescale','60000','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']
def header(mode):
    title=NATIVE_TITLES[mode];subtitle='언리얼 · 같은 캐릭터와 장면으로 보기'
    if mode=='mesh':subtitle='기준 포즈 · 원본 모델을 단순화하여 삼각형 연결을 관찰합니다'
    if mode=='vertices':subtitle='실제 정점 위치 중 일부를 표시했습니다'
    if mode=='skinning':subtitle='기존 애니메이션에서 읽은 실제 뼈 위치 · 피부와 함께 움직임'
    if mode=='water_render':subtitle='실제 컴퓨트 계산 높이표 → 언리얼 표면에 재생'
    if mode=='weights':subtitle='아래팔 회전 뼈의 실제 영향 · 파랑은 작음, 주황은 큼'
    if mode=='normal':subtitle='노란 점은 광원 · 청록 화살표는 표면의 법선'
    if mode=='interior':subtitle='창문 표면은 평면 · 시점에 따라 안쪽이 다르게 보입니다'
    for name,text in [(mode+'-title',title),(mode+'-detail',subtitle)]: (E/(name+'.txt')).write_text(text,encoding='utf8')
    return f"drawbox=x=0:y=0:w=1920:h=148:color=black@0.76:t=fill,drawtext=fontfile='{FONT}':textfile='{mode}-title.txt':x=64:y=36:fontsize=42:fontcolor=0xe8cf83,drawtext=fontfile='{FONT}':textfile='{mode}-detail.txt':x=66:y=99:fontsize=25:fontcolor=0xb9cac4"

def main():
    timing=read(BASE/'edit/timing.json');cuts=read(BASE/'edit/cut-ledger.json');out=E/'segments';out.mkdir(exist_ok=True)
    changed_graphics={'weight-data','uv-data','post-handoff','bloom-stages','depth-reuse'}
    still_map={'mesh':('mesh',240),'normal':('normal',360),'occlusion':('occlusion',240),'postprocess-linear-depth':('depth',240)}
    ledger=[]
    for old in cuts:
        q=dict(old);source=Path(q['source']);stem=source.stem;new=False;label=None;is_still=q['kind'] in ('graphic','unity-still')
        # Keep the verified direct draw-order experiment. UE opaque sorting is not
        # exposed by this project, so never relabel unchanged UE captures as it.
        if q['kind']=='native' and stem not in ('order_far','order_near'):
            source=WORK/'captures'/(stem+'.mp4');new=True;label=stem
        elif q['kind']=='graphic' and stem in changed_graphics:source=WORK/'graphics'/(stem+'.png');new=True
        elif q['kind']=='unity-still':
            label,frame=still_map[stem];source=WORK/'captures'/label/f'{frame:06}.png';new=True;q['kind']='unreal-still'
        assert source.exists(),source
        dest=out/(q['key']+'.mp4');spec={**q,'source':str(source),'sourceSha256':sha(source),'headerVersion':2 if label else None,'preservedBaselineCut':not new}
        receipt=dest.with_suffix('.json')
        if not(dest.exists() and receipt.exists() and read(receipt)==spec):
            if not new:
                baseline=BASE/'edit/segments'/(q['key']+'.mp4');br=read(baseline.with_suffix('.json'));assert br['sourceSha256']==sha(source)
                shutil.copy2(baseline,dest)
            else:
                inputs=['-loop','1','-framerate','60','-i',source] if is_still else ['-ss',q['sourceIn'],'-threads','2','-i',source]
                vf='fps=60,setsar=1'+(','+header(label) if label else '')
                ff([*inputs,'-vf',vf,'-frames:v',q['frames'],'-an',*enc(),dest],'cut-'+q['key'])
            save(receipt,spec);print('REVISION_CUT',q['key'],'new' if new else 'preserved',flush=True)
        ledger.append({**spec,'file':str(dest),'sha256':sha(dest)})
    assert sum(x['frames'] for x in ledger)==timing['totalFrames']
    save(E/'cut-ledger.json',ledger)
    concat=E/'concat.txt';concat.write_text(''.join("file '"+Path(r['file']).as_posix()+"'\n" for r in ledger),encoding='utf8')
    ff(['-f','concat','-safe','0','-i',concat,'-c','copy','-an',E/'visuals.mp4'],'concat')
    for lang in ('ko','en'):
        shutil.copy2(BASE/f'edit/captions.{lang}.ass',E/f'captions.{lang}.ass');shutil.copy2(BASE/f'edit/captions.{lang}.srt',D/f'shader-journey.{lang}.srt')
    audio=WORK/'audio/final-audio.m4a';assert read(WORK/'audio-qa/speech-report.json')['aacSha256']==sha(audio)
    clean=D/'shader-journey.clean.mp4';captioned=D/'shader-journey.captioned.mp4'
    ff(['-i',E/'visuals.mp4','-i',audio,'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart','-t',timing['seconds'],clean],'mux')
    ff(['-threads','2','-i',clean,'-vf',"ass=filename='captions.ko.ass'",'-frames:v',timing['totalFrames'],*enc(),'-c:a','copy','-movflags','+faststart',captioned],'captions')
    save(D/'delivery.json',{'title':'게임은 설치했는데, 셰이더는 왜 내 PC에서 또 만들까?','revision':'unreal-cinematic-v2','duration':timing['seconds'],'frames':timing['totalFrames'],'width':1920,'height':1080,'fps':60,'files':[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)}for p in [clean,captioned,D/'shader-journey.ko.srt',D/'shader-journey.en.srt']],'audioPolicy':'speech-first-quieter-game-music-v1','review':{'technical':'pending','humanListened':False,'userApproved':False},'youtubeUploaded':False,'preservedBaseline':str(BASE/'delivery'),'notes':['Direct draw-order experiment retains its verified Unity recording.','Water: real WGSL GPU compute readback replayed on a UE material.','Existing narration, timing, teaching sequence and complete bilingual captions preserved.']})
    print('REVISION_DELIVERY_READY',timing['seconds'],flush=True)
if __name__=='__main__':main()
