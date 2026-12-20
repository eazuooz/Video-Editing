"""Reviewed 106 game image only. No decoder, scheduling, audio or file outputs.

rush106 should pin evidence() together with the final plan, voice gate, timing
and its own source. Recheck select106.prepare()/verify(), the silent recording
and acquisition SHA before seeking. Use select106.checked_frames, compare each
frame.pts with shot['pts'][index], then pass frame.to_image() and the complete
frames.json shot. The index continues across dialogue cuts, including G1 79/80.
JPEG cells locate features only. They never supply pixels to the video.
"""
from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageDraw

import flight106 as flight
import guide106 as guide
from series import P, sha


SIZE, INSET, WIDTH = 984, 60, 864
HEADER = '아크 레이더스'
LABEL = {'G1':'왼쪽 다리', 'G3':'오른쪽 다리'}
# Approximate bends in the legs, in the 112 x 112 review cells before the
# label strip. The 432 x 432 detailed cells fix the scale and which limb.
# Do not follow a foot, the HUD, the gun or a plume. Separate runs never
# interpolate across a flash, an obscured body or a limb crossing.
TRACKS = {
    'G1': (
        ((0,50,47),(6,49,48),(12,46,48),(16,43,46),(20,41,47),
         (24,41,47),(28,42,48),(32,43,49),(36,44,50),(40,46,52),(47,46,54)),
        ((84,28,61),(90,29,61),(96,32,61),(100,34,60),(106,35,61),
         (110,36,60),(114,37,54),(118,35,48),(122,33,42),(126,32,36),
         (130,34,29),(134,35,25),(139,35,24)),
    ),
    # No added marker during the combat question. The red circle is in
    # the recording and cannot establish a hit or a physical response.
    'G2': (),
    'G3': (
        ((72,72,42),(78,73,43),(88,72,43),(96,70,43),(104,68,42),
         (112,66,42),(117,65,42),(124,63,42),(132,62,43),(144,62,43),(155,62,44)),
    ),
}


def evidence():
    """Small pre/postflight pins for the rush, with no access to the movie."""
    methods = {
        'survey106.py':'89fc05c3df31874cb9e27355cca0f6a41208956ebf49b726ad39465704d8f3b2',
        'select106.py':'470b24e09964e3a192d54d40f1e1fbcc2a766c826d3cd4ee03eafbdb00b15d6d',
        'flight106.py':'f03e4356216c92a37a25d0582b389d7b95ef88bc370c521753c9ae32312c46a8',
        'guide106.py':'61340cec4798e4b5f8e5d43d424bff8e36d0c882254d86e0c6d1eb00d539c6e2',
        'trials/106-contact-study.json':'f8ae68d5bfdfdfa4a90edd6dc6b8e5a8e599295240f8b6fda81ae6ed24340e00',
    }
    study, log = flight._evidence()
    sheets = study['frameReview']['sheets']
    face = sha(guide.FONT)
    if (any(sha(P/k)!=h for k,h in methods.items())
            or face!='e8cbc0b2afcc14fb45dfb6086d5102c0b23a96e7b6e708f3122acde1b86c9082'
            or log['study']!=methods['trials/106-contact-study.json']
            or log['method']!=methods['select106.py']
            or not study['localReviewOnly'] or study['publicUseConfirmed']
            or set(sheets)!={f'{k}-{v}.jpg' for k in TRACKS for v in ('review','detail','wide')}
            or any(sha(flight.LOG.parent/k)!=h for k,h in sheets.items())):
        raise ValueError('Check the reviewed footage, contact images and typography')
    return dict(method=sha(Path(__file__)),sources=methods,font=face,
                study=flight.STUDY_SHA,fullFrameLog=flight.LOG_SHA,source=log['source'],
                acquisition=log['evidence'],sheets=sheets,originalAudio=False)


def focus(name,shot,index):
    """Centre indicated by the two margin arrows, in panel pixels, or None."""
    if (type(name)!=str or name not in TRACKS or type(shot)!=dict or type(index)!=int
            or not 0<=index<flight.TOTALS[name]):
        raise ValueError('Expected a complete reviewed shot and local index')
    # Compare the WHOLE shot to both immutable records, including the viewport,
    # PTS, guard frames and hashes. Never trust a supplied replacement hash.
    if flight.indices(name,shot)[index]!=index:
        raise ValueError('Unexpected source mapping')
    pts = shot['pts']
    for run in TRACKS[name]:
        for (i,x,y),(j,u,v) in zip(run,run[1:]):
            if i<=index<=j:
                t = (pts[index]-pts[i])/(pts[j]-pts[i])
                def centre(a,b):
                    return round(INSET+(a+(b-a)*t+.5)*WIDTH/112-.5)
                return centre(x,u),centre(y,v)
    return None


def active(name,shot,index):
    """True iff the two gold arrows are on this exposure."""
    return focus(name,shot,index) is not None


def _text(draw,xy,text,colour,size,limit):
    x,y = xy
    l,t,r,b = guide.metrics(text,size)
    if r-l>limit or b-t>50:
        raise ValueError('Game label outside margin')
    draw.text((round(x-(r+l)/2),round(y-(t+b)/2)),text,
              font=guide.font(size),fill=colour)


def _arrow(draw,tip,dx,dy):
    # Filled short stem and broad head. Entirely within a 60 px margin.
    x,y = tip
    shape = ((0,0),(25,24),(25,8),(45,8),(45,-8),(25,-8),(25,-24))
    draw.polygon([(x-dx*a-dy*b,y-dy*a+dx*b) for a,b in shape],fill=guide.GOLD)


def _compose(crop,name,point):
    panel = Image.new('RGB',(SIZE,SIZE),guide.INK)
    pen = ImageDraw.Draw(panel)
    _text(pen,(492,30),HEADER,guide.MINT,36,864)
    if point is not None:
        x,y = point
        left = name=='G1'
        if not (100<y<884 and (100<x<540 if left else 445<x<884)):
            raise ValueError('Arrow would touch a label or leave the shot')
        _arrow(pen,(54 if left else 929,y),1 if left else -1,0)
        _arrow(pen,(x,929),0,-1)
        _text(pen,(725 if left else 259,954),LABEL[name],guide.WHITE,36,290)
    # Paste last, so every image pixel including the HUD and original reticle
    # is exactly the Lanczos resize of the reviewed crop even at coincidence.
    panel.paste(crop.resize((WIDTH,WIDTH),Image.Resampling.LANCZOS),(INSET,INSET))
    return panel


def panel(image,name,shot,index):
    """Prove both RGB24 buffers before adding an off-picture cue. Return 984² RGB."""
    if not isinstance(image,Image.Image) or image.size!=(1920,1080) or image.mode!='RGB':
        raise ValueError('Expected an original FHD RGB frame')
    point = focus(name,shot,index)
    if sha256(image.tobytes()).hexdigest()!=shot['fullFrameHashes'][index]:
        raise ValueError((name,index,'Full frame differs from review'))
    x,y,w,h = shot['viewport']
    crop = image.crop((x,y,x+w,y+h))
    if sha256(crop.tobytes()).hexdigest()!=shot['pixels'][index]:
        raise ValueError((name,index,'Crop differs from review'))
    return _compose(crop,name,point)
