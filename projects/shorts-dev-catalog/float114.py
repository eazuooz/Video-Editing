"""Measure each fishing float directly on the native frame. No temporal fill."""
from io import BytesIO
from pathlib import Path
import sys
import time

import numpy as np
from PIL import Image,ImageDraw
import assembly106 as slot
import focus114 as focus
import pilot114_v3 as pilot
from focus114 import require
from series import P,Q,O,W,disk,guard,read,reserve,sha

ROOT=Q/'114'
WAIT=W/'float114-wait.json'
FOCUS=ROOT/'focus114-9664266fc4ba652d/focus.json'
PILOT=ROOT/'upright-55a50aeaa9869f61/check.json'
PINS={
    P/'pilot114_v3.py':'55a50aeaa9869f617c304489217c6927e45d464abc9173c7fe6c85d9dcb7042c',
    P/'focus114.py':'d2a6b65dad62dd24551c60fec8bfb5bc638aa72b4128f9001bd83d1bfdb09d02',
    P/'guide114.py':'a2049390db0b3b653f4b1d75b4b6f2ce00c3e565c57bffd92e86567a754eba20',
    P/'checks114.py':'d226290736f2373225315e8f0b528ce85595d93bae14998358c1f3eef8483ec0',
    P/'score114.py':'236c829166768f311bea08870d1a6ad88492427759e83c53e7ae6b4b0a4cb45e',
    P/'drafts/114-story-v1.json':'a7752f84af8648590cd27e5fe91cfa8103dcda7cf4234261edfa0baf47c68167',
    FOCUS:'32b5a3e18feede5fbaa5291e2ab3467c4b2969276235cd6a0da2e492cf76a0d9',
}
# Keep the centre reticle in the inset, but never use it as a tracking point.
VIEWS={'G1':(716,491,1016,611),'G2':(810,437,1110,557)}


def locate(patch):
    """Find the red stripe, pale tip and dark line in one instant."""
    a=np.asarray(patch,dtype=np.int16)
    require(a.shape==(120,300,3),'Unexpected detail scale')
    r,g,b=a.transpose(2,0,1)
    ys,xs=np.nonzero((r>=88)&(r-g>=22)&(r-b>=16))
    if not 2<=len(xs)<=128 or np.ptp(xs)>17 or np.ptp(ys)>9:
        return None
    x=round((int(min(xs))+int(max(xs)))/2)
    y=round((int(min(ys))+int(max(ys)))/2)
    if not (12<=x<288 and 10<=y<108):
        return None
    nearby=a[y-8:y+9,x-9:x+10]
    highlights=np.count_nonzero(nearby.min(axis=2)>126)
    wire=a[y+4:y+19,x-6:x+13]
    black=np.count_nonzero((wire.max(axis=2)<90).any(axis=1))
    if not (4<=highlights<=148 and black>=5):
        return None
    return (x,y)


def measure(frame,key):
    box=VIEWS[key]
    detail=frame.crop(box)
    point=locate(detail)
    coord=None
    reason='no-unique-tip'
    if point:
        coord=[point[0]+box[0],point[1]+box[1]]
        reason=focus.clearance(box,coord)
    return detail,coord,reason


def page(key,cells,dest):
    sheet=Image.new('RGB',(6*156,((len(cells)+5)//6)*99),'#152336')
    d=ImageDraw.Draw(sheet)
    for n,(j,cell,xy,why) in enumerate(cells):
        left,top=156*(n%6),99*(n//6)
        if xy:
            x,y=xy[0]-VIEWS[key][0],xy[1]-VIEWS[key][1]
            mini=cell.crop((x-39,y-16,x+39,y+24)).resize((156,80),Image.Resampling.NEAREST)
        else:
            mini=cell.resize((156,62))
        sheet.paste(mini,(left,top))
        d.text((left+2,top+81),str(j)+' '+(why or 'check'),fill='#ffad7c' if why else '#99f3e0')
    b=BytesIO()
    sheet.save(b,format='PNG')
    focus.write_new(dest,b.getvalue())
    return sha(dest)


def inputs():
    require(__debug__ and all(sha(p)==v for p,v in PINS.items()),'Changed 114 inputs')
    require(114 in slot.base.queue.scope_check(read(O/'status.json'))
            and not slot.base.queue.sibling_exists(114)
            and not any(p.exists() for p in [O/'114',P/'plans/114.json',P/'delivery/114.json']),
            'Out of scope')
    key,spec,record=focus.prepare()
    require(spec==read(FOCUS)['inputs'] and key==read(FOCUS)['inputSha'],'Focus changed')
    return record


def survey(key,dest):
    import av
    report=inputs()
    require(sha(focus.SOURCE)==focus.SOURCE_SHA and not dest.exists(),'Source or destination changed')
    dest.mkdir()
    out=dict(n=114,driver=key,focus=sha(FOCUS),source=focus.SOURCE_SHA,report=focus.REPORT_SHA,
             sourceAudio=False,views=VIEWS,shots={},sheets={},selected=False,confirmed=False,
             localReviewOnly=True,humanApproved=False,publicUseConfirmed=False)
    with av.open(str(focus.SOURCE)) as media:
        video=focus.field.stream(media)
        require(video.time_base==focus.BASE and video.start_time==report['clock']['streamStartPts'],
                'Source clock changed')
        video.thread_count=1
        for name,box in VIEWS.items():
            cut=report['shots'][name]
            media.seek(max(0,cut['before'][0]-int(1/focus.BASE)),stream=video,backward=True)
            rows=[]
            cells=[]
            for j,pts,image in focus.rgb_images(media.decode(video),cut):
                crop,point,reason=measure(image,name)
                rows.append(dict(index=j,pts=pts,point=point,hold=reason,crop=focus.digest_rgb(crop)))
                cells.append((j,crop,point,reason))
            require(len(rows)==focus.RANGES[name][0],'Wrong frame count')
            out['shots'][name]=rows
            for i in range(0,len(cells),60):
                path=dest/f'{name}-{i:03}.png'
                out['sheets'][path.name]=page(name,cells[i:i+60],path)
    require(sha(focus.SOURCE)==focus.SOURCE_SHA and inputs()==report,'Postflight changed')
    focus.write_new(dest/'tips.json',focus.json_bytes(out))
    print('Inspect tip projections',dest,sha(dest/'tips.json'),flush=True)


def run(key):
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        for step in ('screen','float'):
            while slot.base.permitted(g):
                if (not slot.clear(g) or (W/'finish111-wait.json').exists()
                        or (W/'second113-wait.json').exists()):
                    time.sleep(15)
                    continue
                disk()
                inputs()
                require(sha(Path(__file__))==key,'Driver changed')
                if not slot.clear(g):
                    continue
                if step=='screen':
                    require(not PILOT.parent.exists(),'Inspect existing pilot evidence')
                    with reserve('tank114-screen-verify'):
                        require(pilot.verify()==PILOT,'Changed pilot')
                else:
                    with reserve('float114-points'):
                        survey(key,ROOT/('tips-'+key[:16]))
                break
            else:
                return
    finally:
        ticket.close()


if __name__=='__main__':
    key=sha(Path(__file__))
    inputs()
    if not sys.argv[1:]:
        print(key,PILOT.parent.exists())
    elif sys.argv[1:]==['--once',key]:
        run(key)
    else:
        raise SystemExit('Inspect or --once with reviewed digest')
