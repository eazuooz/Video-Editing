"""Unpinned D8/D9 guide proposal for 118. Coordinates and byte checks only.

All rectangles are half-open XYXY in a 1080-square Unity frame, origin top left.
Source rectangles are integer edges in the 128x128 ink texture (not the tilted
board or an older marked screenshot). Map source edges through /128 to Unity UV.
Use the same side's texture with point sampling. The probe tests the old paper
readback only. A replacement guide pass and 375 px check are still required.
"""
import json
from hashlib import sha256

import prep118 as prep
import table118 as desk
from prep118 import need


TIP = (32,42)
FOCUS = (25,35,49,49)  # cells x=25..48, y=35..48, inclusive
FULL = (0,0,128,128)
MOBILE = (984/1080)*(375/1080)


def sample(rate):
    points = [p[:2] for p in desk.ink.PEN.iter_unpack(desk.ink.kite(rate))]
    distances = [(x-TIP[0])**2+(y-TIP[1])**2 for x,y in points]
    index = distances.index(min(distances))
    need(distances.count(distances[index])==1,'Need a unique nearest recorded point')
    return index+1,points[index]


def rgba(data,x,y):
    need(len(data)==65536 and 0<=x<128 and 0<=y<128,'Outside the ink sheet')
    offset = 4*(128*y+x)
    return data[offset:offset+4]


def pane(s,j):
    board = s['boards'][j]
    rate,count = board['rate'],board['count']
    number,point = sample(rate)
    image,receipt = desk.raster(**board)
    need(rgba(image,*TIP)==b'\xff'*4,'Corner is painted')
    x0,y0,x1,y1 = FULL if rate==5 else FOCUS
    scale = 2 if rate==5 else 18
    w,h = (x1-x0)*scale,(y1-y0)*scale
    left,top = int(desk.BOARD[j])-w//2,836-h//2
    rect = [left,top,left+w,top+h]
    need(540*j+45<=left and left+w<=540*(j+1)-45 and 705<=top and top+h<=970,
         'Inset escapes the guide lane or hits a label')

    def cell(x,y):
        need(x0<=x<x1 and y0<=y<y1,'Target missing from inset')
        u,v = left+(x-x0)*scale,top+(y-y0)*scale
        return [u,v,u+scale,v+scale]

    def pointer(xy,side,gap):
        # The entire filled arrow lies on white outside its target. Draw the
        # polygon without an outer stroke. No ring or centre dot on the data.
        x,y,r,b = cell(*xy)
        tip = (x-gap) if side<0 else (r+gap)
        cy = (y+b)//2
        points = [[tip+side*a,cy+v] for a,v in
                  ((0,0),(18,-10),(18,-3),(46,-3),(46,3),(18,3),(18,10))]
        low,high = sorted([tip,tip+side*46])
        need(left+2<=low and high<left+w-2 and top+12<=cy<top+h-12,'Arrow clipping')
        # Include one-pixel antialiasing allowance on every side.
        for px in range(x0+(low-left-1)//scale,x0+(high-left+1)//scale+1):
            for py in range(y0+(cy-top-11)//scale,y0+(cy-top+11)//scale+1):
                need((px,py)!=TIP and rgba(image,px,py)==b'\xff'*4,'Arrow hides ink or corner')
        return points

    visible = count>=number
    if visible:
        need(rgba(image,*point)==bytes((*desk.ink.INK,255)),'Wrong recorded point')
    target = dict(cornerXY=list(TIP),cornerCell=cell(*TIP),cornerWhite=True,
                  pointer=pointer(TIP,-1,9 if rate==5 else 6))
    # Never draw a point/arrow before its data is present. The 5-point sample
    # receives a left pointer on the full sheet, not a fabricated zoom position.
    marker = None
    if visible and s['view']==9:
        arrow = pointer(point,-1,9) if rate==5 else pointer(point,1,55)
        marker = dict(ordinal=number,xy=list(point),cell=cell(*point),pointer=arrow,
                      paperXY=list(desk.project(s,j,*point)))
    return dict(board=j,rate=rate,count=count,mode=board['mode'],textureSha256=receipt['image'],
                streamSha256=receipt['stream'],payloadBytesSoFar=receipt['bytes'],
                sourceXYXY=[x0,y0,x1,y1],uv=[x0/128,y0/128,x1/128,y1/128],
                deskXYXY=rect,pxPerCell=scale,screenCellPx375=round(scale*MOBILE,5),
                showWhole=rate==5,target=target,nearest=marker)


def layout(cue,tick):
    """Geometry only. Review which pointers to reveal using the later speech clock."""
    need(type(cue) is int and 31<=cue<=39,'D8 or D9 only')
    pose = desk.pose(cue,tick)
    return dict(cue=cue,tick=tick,panes=[pane(pose,j) for j in range(2)])


def bind(cue,tick,trace):
    """Require a matching native trial or equivalent sampled pose for the same cue."""
    packet = layout(cue,tick)
    s = desk.pose(cue,tick)
    old = desk.pose(trace['id'],trace['tick'])
    boards,diff = desk.result(s)
    need(trace['view']==s['view'] and prep.state(old)==prep.state(s)
         and trace['boards']==boards and trace['diff']==diff
         and trace['readback']==[p['textureSha256'] for p in packet['panes']],
         'Mismatch in pose, pen history, or native paper readback')
    pins = [v for j in (0,1) for xy in ((0,0),(64,12),(127,127)) for v in desk.project(s,j,*xy)]
    need(all(abs(a-b)<0.001 for a,b in zip(trace['pins'],pins,strict=True)),'Projection drift')
    return dict(packet,serial=trace['serial'],sampleTick=trace['tick'])


def verify():
    """Read-only coordinate tests. No rendering, capture, file writes or plan changes."""
    _,base,raw = prep.sources()
    report = json.loads(raw[prep.Path(base['pilot118_v2']['report'])])
    traces = [json.loads(row) for row in raw[prep.WORK/'trace.jsonl'].decode('utf-8-sig').splitlines()]
    score = list(desk.pilot())
    index = prep.pilot_index(report,score,traces)
    nearest = [sample(r) for r in (5,20,60)]
    need(nearest==[(2,(56,71)),(4,(35,46)),(9,(34,40))],'Nearest points changed')
    need(prep.geometry()['previousCentresVisible']==[False,False,True],'Revisit old inset')
    need(rgba(desk.raster(60,60,'line')[0],33,42)==bytes((*desk.ink.INK,255)),'Neighbour changed')
    found = missing = 0
    for cue in range(31,40):
        for tick in range(61):
            s = desk.pose(cue,tick)
            serial = index.get(prep.state(s))
            if serial is None:
                packet = layout(cue,tick)
                missing += 1
            else:
                packet = bind(cue,tick,traces[serial])
                found += 1
            for x in packet['panes']:
                need((x['nearest'] is not None)==(cue>=34 and x['count']>=sample(x['rate'])[0]),
                     'Premature point')
                if not x['showWhole']:
                    need(x['screenCellPx375']>5.6 and x['deskXYXY'][1:4:2]==[710,962],
                         'Check mobile cell size')
    samples = [bind(t['id'],t['tick'],t) for t in traces if t['view'] in (8,9)]
    need([r['serial'] for r in samples]==list(range(90,126)),'Trial coverage')
    for cue,first in ((34,10),(38,9)):
        need(layout(cue,first-1)['panes'][1]['nearest'] is None
             and layout(cue,first)['panes'][1]['nearest'] is not None,'Sample arrival')
    need([x['target']['cornerCell'] for x in samples[-1]['panes']]==[[176,836,194,854],[724,836,742,854]],
         'Pixel-centre convention')
    try:
        bind(39,60,dict(traces[125],readback=traces[125]['readback'][::-1]))
    except ValueError:
        pass
    else:
        raise ValueError('Exchanged paper readback accepted')
    return dict(modelTicks=found+missing,bindingsToPriorPoses=found,unboundTicks=missing,
                unboundDistinct=len({prep.state(desk.pose(c,t)) for c in range(31,40) for t in range(61)
                                    if prep.state(desk.pose(c,t)) not in index}),
                oldPaperRows=len(samples),trace=sha256(raw[prep.WORK/'trace.jsonl']).hexdigest(),
                examples=[samples[i-90] for i in (108,125)],guideRendered=False,clockVerified=False)


if __name__=='__main__':
    print(json.dumps(verify(),ensure_ascii=False,indent=2))
