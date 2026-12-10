"""Extract current encoded DS02 samples and telemetry; never auto-pass visuals."""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import HERE,load,save,sha

FRAMES={
 '02':[0,60,89,90,102,107,108,120,180,197,198,210,215,216,239],
 '03':[0,60,89,90,105,120,150,180,197,198,210,220,239],
 '05':[0,89,90,120,180,197,198,210,225,240,257,258,270,299],
 '07':[0,60,89,90,102,107,108,120,180,197,198,210,215,216,239],
 '08':[0,89,90,100,101,102,103,104,105,106,107,108,197,198,210,239],
 '09':[0,90,120,180,197,198,239,359,360,390,420,434,435,436,450,467,468,480,509],
 '11':[0,30,60,90,119,120,150,180,210,240,270,299,300,330,359,360,389],
 '12':[0,60,90,119,120,135,150,180,200,210,240,270,299,300,330,359,360,389],
}
def run(args):return subprocess.run([str(x) for x in args],check=True,capture_output=True).stdout
def inspect(queue,selected):
    selection=load(HERE/'local/DS02/assembly-selection.json')
    for j in load(queue)['jobs']:
        sid=j['cutId']
        if selected and sid not in selected:continue
        folder=Path(j['output']);receipt=folder/'render-success.json';movie=folder/'unity.mp4'
        if not receipt.is_file():print(sid,'capture pending',flush=True);continue
        r=load(receipt);assert r['status']=='complete' and r['totalFrames']==j['frames'] and r['completed']==j['frames']
        digest=sha(movie);out=folder/'inspection';out.mkdir(exist_ok=True)
        proof=out/'technical.json'
        if proof.is_file() and load(proof).get('assetSha256')==digest:
            print(sid,'current technical samples already available',flush=True);continue
        probe=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',movie]))
        v=next(s for s in probe['streams'] if s['codec_type']=='video')
        assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'60/1',j['frames'])
        run(['ffmpeg','-v','error','-threads','2','-filter_threads','2','-i',movie,'-threads','2','-f','null','-'])
        telemetry_path=folder/'render-telemetry.jsonl'
        wrappers=[json.loads(line) for line in telemetry_path.read_text(encoding='utf-8-sig').splitlines() if line.strip()]
        assert len(wrappers)==j['frames'] and all(t['frame']==i for i,t in enumerate(wrappers))
        telemetry=[t['state']for t in wrappers]
        assert all(t['frame']==i for i,t in enumerate(telemetry))
        assert all(abs(t['time']-i/60)<.0002 for i,t in enumerate(telemetry))
        frames=FRAMES[sid];filt="select='"+'+'.join(f'eq(n,{n})'for n in frames)+"'"
        run(['ffmpeg','-v','error','-threads','2','-filter_threads','2','-i',movie,'-vf',filt,'-fps_mode','passthrough','-frames:v',len(frames),'-q:v','2','-y',out/'sample-%03d.jpg'])
        images=[];font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',21)
        for part in range((len(frames)+15)//16):
            chosen=list(enumerate(frames))[part*16:(part+1)*16];board=Image.new('RGB',(1920,302*((len(chosen)+3)//4)+40),'#111511');d=ImageDraw.Draw(board)
            d.text((8,8),f'DS02 {sid} actual encoded native motion | SHA {digest[:16]}',font=font,fill='white')
            for n,(index,f) in enumerate(chosen):
                x=n%4*480;y=40+n//4*302;board.paste(Image.open(out/f'sample-{index+1:03d}.jpg').resize((480,270)),(x,y));d.text((x+6,y+274),f'f{f} / {f/60:.3f}s',font=font,fill='white')
            p=out/f'motion-contact-{part}.jpg';board.save(p,quality=94);images.append(dict(path=str(p),sha256=sha(p)))
        events=[]
        for side in range(2):
            active=[t['frame'] for t in telemetry if abs(t['responseInputs'][side])>.001]
            raw=[t['frame'] for t in telemetry if abs(t['rawInputs'][side])>.001]
            events.append(dict(side=side,firstRaw=raw[0]if raw else None,lastRaw=raw[-1]if raw else None,firstResponse=active[0]if active else None,lastResponse=active[-1]if active else None))
        framing=None
        if all('rendererWithinFrame' in t for t in telemetry):
            framing={
                'method':'All current native frames, all visible actor renderer AABB corners after native animation and foot grounding.',
                'allActorsInsideFrame':all(all(t['rendererWithinFrame']) for t in telemetry),
                'exceptions':[{'frame':t['frame'],'within':t['rendererWithinFrame'],'min':t['rendererViewportMin'],'max':t['rendererViewportMax']} for t in telemetry if not all(t['rendererWithinFrame'])],
                'viewportExtrema':[{'side':i,'minX':min(t['rendererViewportMin'][i]['x']for t in telemetry),'maxX':max(t['rendererViewportMax'][i]['x']for t in telemetry),'minY':min(t['rendererViewportMin'][i]['y']for t in telemetry),'maxY':max(t['rendererViewportMax'][i]['y']for t in telemetry)}for i in range(2)]}
        save(proof,dict(assetSha256=digest,receiptSha256=sha(receipt),telemetrySha256=sha(telemetry_path),fullDecode='passed',fps=60,totalFrames=j['frames'],inspectionFrames=frames,
                        contactSheets=images,events=events,selectedTelemetry=[telemetry[f]for f in frames],requiredNativeRanges=selection['requiredNativeRanges'][sid],
                        wholeCaptureFraming=framing,
                        motionInspected=False,comprehensionCheckPassed=False,humanReviewed=False))
        print(sid,'decoded and sampled',len(frames),'frames',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--queue',required=True);p.add_argument('--cuts',nargs='*');a=p.parse_args();inspect(Path(a.queue),a.cuts)
