"""110. Point to the airborne stripe above the water, then the solar disc.

Study sheets are location references only. panel() requires the FHD source
frame and original presentation time, including for unmarked exposures.
"""
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import flight110 as flight
from gameview106 import _arrow, _text, guide
from series import P, read, sha


# Detail contact sheet coordinates (420 square, origin at upper left).
TRACKS = {
    'G1': ((90,195,157),(108,195,156),(127,195,155),(146,195,152),(165,195,148)),
    'G2': ((52,198,151),(90,198,152),(127,198,153),(165,200,155),(202,204,156)),
}
LABEL = {'G1':'절벽 틈의 가로 빛줄기','G2':'산 옆의 해'}
SOURCES = {
    'flight110.py':'d2ed44734d34a94043181ec1b96fcd98858120be58b69d96a2fa0d082740e3b5',
    'select110.py':'ccac53581f35edb76917dcc832717e8b2c3f08907e8fb3c775a3453c62b4983e',
    'gameview106.py':'589afb5e9c878f5e897ef02b68644b0b7be3992b18a2217c9ac288060da897b9',
    'guide106.py':'61340cec4798e4b5f8e5d43d424bff8e36d0c882254d86e0c6d1eb00d539c6e2',
}


def centre(name,index,width):
    if name not in TRACKS or type(index)!=int or not 0<=index<flight.TOTALS[name]:
        raise ValueError('Unknown shot or exposure')
    marks = TRACKS[name]
    for (a,x,y),(b,u,v) in zip(marks,marks[1:]):
        if a<=index<=b:
            def scale(start,end):
                p = start+(end-start)*(index-a)/(b-a)
                return round((p+.5)*width/420-.5)
            return scale(x,u),scale(y,v)
    return None


def focus(name,index):
    point = centre(name,index,864)
    return None if point is None else (60+point[0],60+point[1])


def contrast(rgb,name,index):
    """Reject a target in a dark leaf, the river, sky or a nearly invisible beam."""
    side = rgb.shape[0]
    if rgb.shape!=(side,side,3) or side not in (110,864,1080):
        raise ValueError('Unexpected square')
    point = centre(name,index,side)
    if point is None:
        return None
    x,y = point
    radius = max(1,round(side/140))
    patch = rgb[y-radius:y+radius+1,x-radius:x+radius+1]
    if name=='G2':
        low = float(patch.min())
        if low<220:
            raise ValueError((name,index,'Off disc',low))
        return low
    rows = rgb[:,x-radius:x+radius+1].mean(1)
    above,below = (rows[y+d*round(4*side/110),0] for d in (-1,1))
    value = float(rows[y,0]-max(above,below))
    if value<12 or rows[y,0]-rows[y,2]<40:
        raise ValueError((name,index,'Off orange stripe',value))
    return value


def study():
    if (not __debug__ or any(sha(P/k)!=h for k,h in SOURCES.items())
            or sha(guide.FONT)!='e8cbc0b2afcc14fb45dfb6086d5102c0b23a96e7b6e708f3122acde1b86c9082'):
        raise ValueError('Changed pilot compositor or source')
    packets = flight.packets()
    frame_review = read(flight.STUDY)['frameReview']
    if any(sha(flight.LOG.parent/k)!=h for k,h in frame_review['sheets'].items()):
        raise ValueError('Changed contact page')
    results = {}
    for name,pts in packets.items():
        marked = []
        with Image.open(flight.LOG.parent/(name+'-review.jpg')) as im:
            if im.size!=(18*110,128*((len(pts)+17)//18)):
                raise ValueError('Unexpected contact grid')
            cells = np.asarray(im.convert('RGB'))
            for j,t in enumerate(pts):
                y,x = j//18*128,j%18*110
                score = contrast(cells[y:y+110,x:x+110],name,j)
                if score is not None:
                    marked.append((score,j,t))
        worst,idx,t = min(marked)
        results[name] = dict(count=len(pts),marked=len(marked),first=marked[0][1],
                            last=marked[-1][1],weakestIndex=idx,pts=t,minimum=round(worst,3))
    return dict(n=110,method=sha(Path(__file__)),sources=SOURCES,study=flight.STUDY_SHA,
                fullFrameLog=flight.LOG_SHA,sheets=frame_review['sheets'],measurements=results,
                scale='1/15360',originalAudio=False,localReviewOnly=True,selected=False,
                nativeOverlayReviewed=False,publicUseConfirmed=False,humanApproved=False)


def _compose(crop,name,index):
    target = focus(name,index)
    out = Image.new('RGB',(984,984),guide.INK)
    draw = ImageDraw.Draw(out)
    _text(draw,(492,30),'마인크래프트',guide.MINT,36,864)
    if target is not None:
        # Emphasize the horizontal beam from the sides only. A cue below the
        # picture would accidentally point through the reflection as well.
        _,y = target
        _arrow(draw,(54,y),1,0)
        _arrow(draw,(929,y),-1,0)
        _text(draw,(492,954),LABEL[name],guide.WHITE,36,800)
    area = crop.resize((864,864),Image.Resampling.LANCZOS)
    if target is not None:
        contrast(np.asarray(area),name,index)
    out.paste(area,(60,60))
    return out


def panel(image,name,index,pts):
    if not isinstance(image,Image.Image) or image.size!=(1920,1080) or image.mode!='RGB':
        raise ValueError('Expected native 1920 x 1080 RGB')
    focus(name,index)
    _,log = flight._records()
    shot = log['shots'][name]
    if (type(pts)!=int or pts!=shot['pts'][index] or
            sha256(image.tobytes()).hexdigest()!=shot['fullFrameHashes'][index]):
        raise ValueError((name,index,'Changed exposure'))
    x,y,w,h = shot['viewport']
    crop = image.crop((x,y,x+w,y+h))
    if sha256(crop.tobytes()).hexdigest()!=shot['pixels'][index]:
        raise ValueError((name,index,'Different crop'))
    return _compose(crop,name,index)


if __name__=='__main__':
    print(study()['measurements'])
