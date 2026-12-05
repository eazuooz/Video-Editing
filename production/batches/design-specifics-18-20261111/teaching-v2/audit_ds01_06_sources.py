"""CPU-only metadata/contact-sheet audit for the selected six revised lessons."""
import json,subprocess,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[3]
DEST=Path('D:/YamyamProduction/design-specifics-18-teaching-v2/work/source-audit')
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)],creationflags=subprocess.CREATE_NO_WINDOW))
def inventory():
    rows=[]
    for n in range(1,7):
        ep=f'DS{n:02d}'
        for key,s in load(BASE.parent/ep/'source-review.json').items():
            if not isinstance(s,dict) or not s.get('file'):continue
            path=Path(s['file']);r={'episode':ep,'source':key,'file':str(path),'exists':path.exists()}
            if path.exists():
                p=probe(path);v=next(x for x in p['streams'] if x['codec_type']=='video')
                r.update(duration=float(p['format']['duration']),dimensions=[v['width'],v['height']],fps=v['r_frame_rate'])
            rows.append(r)
    DEST.mkdir(parents=True,exist_ok=True)
    (DEST/'DS01-06-inventory.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps([{k:v for k,v in r.items() if k!='file'} for r in rows],ensure_ascii=False,indent=2))
CANDIDATES={
'DS01':[('smash',80,110.4),('fantasy',60,92)],
'DS02':[('sonic',2.6,41.8),('celeste',78,112)],
'DS03':[('mario',4.2,43),('metroid',10.5,42)],
'DS04':[('finalFight',9.2,44),('finalFight',60.8,96),('iceborne',0.2,34.8)],
'DS05':[('mario64Later',4,40),('kirby',124,155),('rayman',60.5,94.5)],
'DS06':[('residentEvil',52,87.5),('sonic',0.5,33),('luigi',0.2,44.5)]}
def contacts():
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
    for ep,windows in CANDIDATES.items():
        sources=load(BASE.parent/ep/'source-review.json');folder=DEST/ep;folder.mkdir(parents=True,exist_ok=True)
        for key,start,end in windows:
            sheet=folder/f'{key}-{start:g}-{end:g}.jpg'
            if sheet.exists():continue
            times=[start+(end-start)*i/15 for i in range(16)]
            board=Image.new('RGB',(1360,880),(15,20,18));draw=ImageDraw.Draw(board)
            for i,t in enumerate(times):
                raw=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-filter_threads','1','-ss',str(t),'-i',sources[key]['file'],'-frames:v','1','-vf','scale=340:191:force_original_aspect_ratio=decrease,pad=340:191:(ow-iw)/2:(oh-ih)/2','-f','rawvideo','-pix_fmt','rgb24','-'],creationflags=subprocess.CREATE_NO_WINDOW)
                frame=Image.frombytes('RGB',(340,191),raw);x=(i%4)*340;y=(i//4)*220;board.paste(frame,(x,y));draw.text((x+5,y+194),f'{ep} {key} {t:.2f}s',font=font,fill=(240,220,160))
            board.save(sheet,quality=85)
            print(sheet,flush=True)
EXPANDED={
'DS01':{'smash':[(80,109.5,'Continuous Bowser/Diddy exchange, recovery, approach and finish. Black transition at 110.4 excluded.')],'fantasy':[(68,92,'Continuous ship travel, shots and incoming objects; excludes parts menu visible at 60–66.4.')]},
'DS02':{'sonic':[(5.2,41.8,'Continuous Green Hill travel through rises, dips and a loop; excludes opening title overlay.')],'celeste':[(79.5,103,'Room traversal, airborne horizontal changes, wall proximity and landings; exclude room wipe at 78 and transition near 107.5.')]},
'DS03':{'mario':[(6.5,43,'World 1-1 continuous jumps onto blocks and over pipes/holes; excludes life card before play.')],'metroid':[(10.5,42,'Lower weak point then elevated magnetic platform and head-height fire, ending back at lower level; Dread timing is not NES timing.')]},
'DS04':{'finalFight':[(9.2,44,'Continuous outdoor approach and contacts, throws and recovery with changed target poses.'),(60.8,72.5,'Outdoor contacts then approach to stair; ends before black room transition.'),(77.3,96,'Interior group encounter with grounded strikes, airborne kick and target falls; after black transition.')],'iceborne':[(0.2,6.6,'Visible forward blade stroke before monster-body occlusion.'),(16,22.5,'Visible attack route within original audited window.'),(23.2,34.8,'Hunter and blade visible beside the monster with repeated controlled swings; internal micro-advance cannot be measured from this recording.')]},
'DS05':{'mario64Later':[(4,36,'Continuous orange-wall route, jump over rolling ball, landing and further path travel; exclude summit cinematic commencing near 40.')],'kirby':[(124,155,'Continuous course traversal and second-lap direction changes; keep native item effects as context.')],'rayman':[(60.5,81.5,'Continuous forward path with next obstacle and landing visible; game-authored tutorial prompt appears briefly around 71.8. Excludes later extended enemy tutorial.')]},
'DS06':{'residentEvil':[(52,87.5,'Continuous hall movement, native black/door transition, dining hall, second door and corridor. Native black is the expressly taught wait, not padding.')],'sonic':[(0.5,33,'Loading indicator, stage goal, first movement, aerial route and platform choices; internal readiness is not inferred.')],'luigi':[(0.2,42.8,'Native approach, Polterpup interaction, opening vehicle, tool reveal and light demonstration, then HUD/control prompt return.')]}}
def normalize():
    inventory_rows=load(DEST/'DS01-06-inventory.json');index={(r['episode'],r['source']):r for r in inventory_rows}
    cache={};report=[]
    for n in range(1,7):
        ep=f'DS{n:02d}';old=load(BASE.parent/ep/'source-review.json');plan=load(BASE/ep/'teaching-plan.json');sources={}
        for key,s in old.items():
            if not isinstance(s,dict) or not s.get('file') or s.get('classification') not in ('independent-gameplay','publisher-gameplay-excerpts'):continue
            p=Path(s['file'])
            if str(p) not in cache:
                with p.open('rb') as f:cache[str(p)]=hashlib.file_digest(f,'sha256').hexdigest()
            actual=cache[str(p)];expected=s.get('sha256');meta=index[(ep,key)]
            report.append({'episode':ep,'source':key,'hashMatchesPrior':actual==expected,'oldSha256':expected,'actualSha256':actual})
            if expected and actual!=expected:raise RuntimeError(f'{ep} {key} source changed: {actual} != {expected}')
            s['sha256']=actual;s['dimensions']=meta['dimensions'];s['frameRate']=meta['fps'];s['durationSeconds']=meta['duration']
            wins=s.get('verifiedWindows') or s.get('clipWindows') or []
            if not wins:
                for scene in plan['scenes'].values():
                    for ref in scene.get('sourceWindowRefs',[]):
                        if ref['source']==key:wins.append([ref['start'],ref['end'],'Retained previously reviewed source window, inherited from the selected baseline plan.'])
            clean=[]
            for w in wins:
                a,b=w[:2]
                if ep=='DS04' and key=='finalFight' and a<74<b:
                    clean.append([a,72.5,'Prior window corrected to exclude native black room transition.']);continue
                if ep=='DS01' and key=='smash' and b>109.5 and a<110:b=109.5
                if ep=='DS03' and key=='mario' and a<6.5:a=6.5
                if b>a:clean.append([a,b]+w[2:])
            clean.extend([list(w) for w in EXPANDED.get(ep,{}).get(key,[])])
            s['verifiedWindows']=clean
            sheets=[str(x) for x in (DEST/ep).glob(key+'-*.jpg')]
            s['v2VisualAudit']={'contactSheets':sheets,'sampleCountPerSheet':16,'sampleInterval':'16 equally-spaced decoded frames per stated interval','observedByAgent':bool(sheets),'continuousPlaybackClaimed':False,'granularity':'Coverage and event ordering; exact speech cues, contact-frame annotations and continuous final review remain pending.','excludedIntervals':[]}
            if ep=='DS04' and key=='finalFight':s['v2VisualAudit']['excludedIntervals']=[[72.5,77.3,'Room transition/black; not useful for this hit-stop lesson.']]
            if ep=='DS04' and key=='iceborne':s['v2VisualAudit']['excludedIntervals']=[[7.1,15.8,'Monster-body/wing occlusion makes the blade hard to read.']]
            s['useNativeAudio']=False
            sources[key]=s
        (BASE/ep/'source-review.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        # Current scripts are locked: only footage ranges and visual plans change here.
        for scene in plan['scenes'].values():
            for ref in scene.get('sourceWindowRefs',[]):
                if ep=='DS01' and ref['source']=='smash' and ref['start']<110:ref['end']=min(ref['end'],109.5)
                if ep=='DS03' and ref['source']=='mario':ref['start']=max(ref['start'],6.5)
                if ep=='DS04' and ref['source']=='finalFight' and ref['start']<74<ref['end']:ref['end']=72.5
                ref['evidenceStatus']='Same baseline SHA256 verified; source-review.json records retained and newly sampled windows; final speech cue alignment pending.'
            scene['expandedWindowOptions']=[{'source':k,'start':a,'end':b,'observation':o} for k,ws in EXPANDED.get(ep,{}).items() for a,b,o in ws if any(r['source']==k for r in scene.get('sourceWindowRefs',[]))]
        (BASE/ep/'teaching-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (DEST/'DS01-06-hash-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'sources':len(report),'allHashesMatch':all(x['hashMatchesPrior'] for x in report)},ensure_ascii=False))
if __name__=='__main__':
    import sys
    normalize() if '--normalize' in sys.argv else (contacts() if '--contacts' in sys.argv else inventory())
