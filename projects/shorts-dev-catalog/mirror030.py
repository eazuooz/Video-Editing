"""Framing tests for the mirror experiment, before selecting any camera implementation.

Horizontal section in metres. Mirror z=0 spans -2..2. Eye looks down -z.
The reflected view retains world right: a regular second camera also needs
the correct winding or flipped projection, which the actual pilot must test.
"""
from math import atan2, tan, radians

half_field=tan(radians(30.))
eye_depth=4.
object_depth=2.
mirror_half_width=2.

def picture(x,eye_x=0.):
    # An ordinary room point and its virtual image at negative depth.
    direct=(x-eye_x)/((eye_depth-object_depth)*half_field)
    virtual=(x-eye_x)/((eye_depth+object_depth)*half_field)
    # Independently intersect the ray from the other camera with the mirror plane.
    slope=(eye_x-x)/(-eye_depth-object_depth)
    contact=x-object_depth*slope
    sample=(contact-eye_x)/(eye_depth*half_field)
    left=atan2(contact-eye_x,eye_depth)
    right=atan2(x-contact,object_depth)
    assert abs(sample-virtual)<1.e-10 and abs(left-right)<1.e-10
    return dict(x=x,eye=eye_x,screen=direct,image=virtual,contact=contact,
                inFrame=abs(direct)<=1.,reflected=abs(contact)<=mirror_half_width and abs(virtual)<=1.)

def test():
    start=picture(.75)
    end=picture(2.5)
    assert start['inFrame'] and start['reflected']
    assert not end['inFrame'] and end['reflected']
    assert abs(end['contact']-5/3)<1.e-10
    # At x=3.3 the virtual image remains in the view but falls outside the glass.
    miss=picture(3.3)
    assert abs(miss['image'])<1. and not miss['reflected']
    assert picture(3.)['reflected'] and not picture(3.001)['reflected']
    for offset in [-.5,0.,.5]:
        for i in range(121):
            x=.75+i*1.75/120
            a,b=picture(x,offset),picture(-x,-offset)
            assert a['reflected']==b['reflected'] and a['inFrame']==b['inFrame']
            assert abs(a['contact']+b['contact'])<1.e-10
    # Left and right boundaries, plus the difference between the two events.
    path=[picture(.75+1.75*i/120) for i in range(121)]
    firstOff=next(i for i,row in enumerate(path) if not row['inFrame'])
    assert firstOff==28 and all(row['reflected'] for row in path)
    # Count render-target pixels, with no overdraw or AA assumptions. No performance estimate.
    full=512*512
    half=256*256
    assert half*4==full
    delay=[i-(i//2)*2 for i in range(60)]
    assert max(delay)==1 and sum(delay)==30
    return dict(start=start,end=end,miss=miss,probes=726,firstOff=firstOff,steps=120,
                fullPixels=full,smallPixels=half,updatedEveryOtherFrame=sum(t==0 for t in delay),
                staleFrames=sum(t>0 for t in delay),maxStaleAt60HzMs=1000/60)
if __name__=='__main__':
    print(test())
