from walk_cut import *
from PIL import Image
import math
def test(key):
    print('layout',key,flush=True)
    obj=current(key);s=obj['scenes'];pairs=lines(key)
    sheet=Image.new('RGB',(4*360,math.ceil(len(s)/4)*203))
    audit=[]
    for n,(scene,lang) in enumerate(zip(s,pairs,strict=True),1):
        if key=='6.1':row=read(dest(key)/'timeline.json')[n-1]
        else:row=dict(scene=n,frames=600,cues=[[i*600//len(lang),ko,en] for i,(ko,en) in enumerate(lang)])
        frames.begin(key,row,None)
        path,total,_=r.source(key,scene)
        v=r.Motion(path,total) if total else None
        if not v:
            with Image.open(path) as ref:still=ref.convert('RGB')
        spec=dict(**scene,_duration=row['frames']/60,_cues=row['cues'],_total=total)
        checks=[0,.5,.99]
        if v:
            picks=[frames.frame_index(key,n,scene,u/600,total) for u in range(601)]
            assert min(picks)>=0 and max(picks)<total and len(set(picks))>25
        else:
            beats=frames.layout(key,n,spec)
            checks+=[min(1,q+.06) for q in frames.synced(key,n,beats,spec) for q in [q/spec['_duration']]]
            for start,length,_,_ in frames.walk_traces.windows(key,n,row):
                checks.extend(min(1,(start+q*length)/spec['_duration']) for q in (.18,.52,.81))
            if (key,n) in frames.walk_traces.WORLD:checks.extend([.19,.35,.64,.84,.95])
            assert max(frames.times(key,n,scene,row))==row['frames']-1
        for u in sorted(set(checks)):
            f=frames.frame_index(key,n,scene,u,total) if total else 0
            im=frames.render(key,n,dict(**spec,_frame=f),u,v.get(f) if v else still)
            assert im.size==(1920,1080)
            if u==.5:
                cap=r.captions(im,lang[len(lang)//2][0])
                sheet.paste(cap.resize((360,203),Image.Resampling.BILINEAR),((n-1)%4*360,(n-1)//4*203))
        if v:v.video.close()
        audit.append(dict(scene=n,source=path.name,samples=len(set(checks))))
    sheet.save(REVIEW/'course-preflight'/(key+'-walk.jpg'),quality=91)
    save(HOME/(key+'-layout.json'),dict(key=key,steps=audit,code=sha(HERE/'walk_frames.py'),
        traces=sha(HERE/'walk_traces.py'),timebase='approved' if key=='6.1' else 'simulated 10 seconds per scene'))
    print('checked',key,len(audit),flush=True)
if __name__=='__main__':
    rootcheck();HOME.mkdir(exist_ok=True,parents=True)
    for k in (sys.argv[1:] or ALL):test(k)
