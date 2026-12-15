from fractions import Fraction
from itertools import groupby

def boundary(j):
    return round(Fraction(j*60000,29937))

def expand(pts):
    if not pts or any(b-a!=1000 for a,b in zip(pts,pts[1:])):
        raise ValueError('Expected consecutive cHKJCAOHFuo source timestamps')
    output=[]
    for j,stamp in enumerate(pts):
        output.extend([stamp]*(boundary(j+1)-boundary(j)))
    return output

def validate(pts,output):
    if len(output)!=boundary(len(pts)) or not pts:
        raise ValueError('duration or empty take')
    pos=0
    for j,(stamp,group) in enumerate(groupby(output)):
        if j>=len(pts) or stamp!=pts[j] or (j and stamp-pts[j-1]!=1000):
            raise ValueError('source order')
        count=len(list(group))
        if count not in (2,3) or abs(pos*29937-j*60000)*2>29937:
            raise ValueError('source boundary')
        pos+=count
    if j+1!=len(pts):raise ValueError('unshown source frames')
