"""Check actual integrated layouts, overlay masks and imagery, independent of TTS."""
from course_scope import *
from course_render import source,module,Motion,captions
import importlib, numpy as np, math
from PIL import Image
from course_sound import cues

def inspect(k):
    mod=importlib.import_module(module(k));script=lesson(k);pairs=cues(k)
    proof=[];root=REVIEW/'course-preflight'
    root.mkdir(exist_ok=True)
    sheet=Image.new('RGB',(4*400,math.ceil(len(pairs)/4)*225),'#122023')
    for n,scene in enumerate(script['scenes'],1):
        path,total,digest=source(k,scene)
        motion=Motion(path,total) if total else None
        if not motion:
            with Image.open(path) as im:still=im.convert('RGB')
        lines=pairs[n-1]
        data=[]
        fr=lambda u: int(mod.frame_index(k,n,scene,u,total) if hasattr(mod,'frame_index') else round(u*(total-1)))
        if motion:
            idx=[fr(q/600) for q in range(601)]
            assert min(idx)>=0 and max(idx)<total and len(set(idx))>25,(k,n,min(idx),max(idx))
        points=sorted({.015,.5,.97,*[(i+.5)/len(lines) for i in range(len(lines))]})
        for u in points:
            f=fr(u) if motion else 0;source_image=motion.get(f) if motion else still
            j=min(len(lines)-1,int(u*len(lines)))
            frame=mod.render(k,n,{**scene,'_frame':f,'_total':total,'_cue':j,'_duration':10},u,source_image,None)
            assert frame.size==(1920,1080) and frame.mode=='RGB'
            cap=captions(frame,lines[j][0])
            if u==.5:sheet.paste(cap.resize((400,225),Image.Resampling.LANCZOS),(((n-1)%4)*400,((n-1)//4)*225))
            # Quantify contrast inside the actual expected caption band.
            d=np.abs(np.asarray(cap.crop((0,920,1920,1030))).astype(np.int16)-np.asarray(frame.crop((0,920,1920,1030))))
            assert (d>35).sum()>20000
            data.append(dict(u=u,frame=f,cue=j+1))
        if motion:motion.video.close()
        proof.append(dict(scene=n,asset=path.name,sha256=digest,samples=data))
    save(root/(k+'.json'),dict(module=sha(HERE/(module(k)+'.py')),data=proof))
    sheet.save(root/(k+'.jpg'),quality=91)
    print(k,len(proof),sum(len(p['samples']) for p in proof),flush=True)
if __name__=='__main__':
    rootcheck()
    for key in (sys.argv[1:] or NEW):inspect(key)
