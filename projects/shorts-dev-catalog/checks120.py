"""Independent checks of the token inventory, 3D bounds and phone-sized evidence."""
from collections import Counter
import math

import numpy as np

import score120 as score
import tokens120 as model


def check(ok,what):
    if not ok:
        raise ValueError(what)


def vec(p):
    return p['x'],p['y'],p['z']


def near(a,b,eps=.00003):
    return all(abs(x-y)<=eps for x,y in zip(a,b,strict=True))


def project(panel,p):
    x,y,z = p
    a = math.radians(48 if panel==0 else 87)
    return (540+x*1080/8.8,270-((y-.217)*math.cos(a)+z*math.sin(a))*1080/8.8)


def ratios(items,area):
    out = []
    for side in (0,1):
        matrix = sum(area(p) for p in items if p['kind']=='matrix' and p['group']==side)
        filled = sum(area(p) for p in items if p['kind'] in ('area','cell') and p['group']==side)
        out.append(100*filled/matrix if matrix else 0.)
    return out


def describe(s):
    i,t,v = (s[k] for k in ('id','tick','view'))
    items = s['items']
    check(score.VIEWS[i]==v,'Wrong cue')
    parts = lambda kind:[o for o in items if o['kind']==kind]
    tokens = parts('token')
    nums = [o['n'] for o in tokens]
    state = dict(models=dict(Counter(p['kind'] for p in items)))
    if v in (1,2,3,7,8):
        check(sorted(nums)==list(range(1,8)) and len(parts('socket'))==14,'Lost or duplicated token')
        for o in tokens:
            g = o['group']
            check((g==2 and -.85<=o['z']<=.85) or (g==0 and o['z']==.85) or (g==1 and o['z']==-.85),
                  'Inventory mismatch')
        stock = [k['n'] for k in tokens if not k['group']]
        out = [k['n'] for k in tokens if k['group']==1]
        check([q['n'] for q in parts('ledger')]==[len(stock)],'Wrong inventory pegs')
        if t==60 and i in (5,6,8,9,11,12,34):
            check(sorted(stock)==list(range(1,8)),'Incomplete refill')
        if t==60 and i in (7,10,28,29,30,31):
            check(out==[3] and 3 not in stock,'Wrong draw')
        if t==60 and i==32:
            check(stock==[1],'Last token')
        if (t==60 and i==33) or (t==0 and i==34):
            check(len(out)==7,'Refill before empty')
        state.update(inside=stock,outside=out)
    elif v==4:
        check(all(sorted(p['n'] for p in tokens if p['group']==j)==list(range(1,8)) for j in range(2)),
              'Replacement changed the deck')
        check(all(p['n']!=1 for p in parts('miss')),'A miss was numbered 1')
        failures = [sum(p['group']==j for p in parts('miss')) for j in range(2)]
        if i>=15:
            check(failures==[1,10],'Unequal history required')
        state['misses']=failures
    elif v in (5,6):
        beads = parts('bead')
        start = score.start(i,t/60)
        ids = [p['index'] for p in beads]
        expected = range(1000) if s['panel'] else range(max(0,start-1),min(1000,start+32))
        check(ids==list(expected) and all(score.example()[p['index']]==p['n'] for p in beads),
              'Detail and overview disagree')
        selected = [p for p in beads if p['group']]
        check([p['index'] for p in selected]==list(range(start,start+31)),'Wrong ruler position')
        if i<25:
            check(all(p['n']!=1 for p in selected) and score.example()[start-1]==score.example()[start+31]==1,
                  'The 31 misses exclude the two successes')
        if s['panel']:
            span = [k for p in parts('ruler') for k in range(p['index'],p['index']+p['n'])]
            check(span==list(range(start,start+31)),'Wrap across a row')
        elif 20<=i<=24:
            check([p['n'] for p in parts('bar')]==[10,10,10,1],'Wrong group sizes')
        state.update(first=start+1,last=start+31,ones=sum(o['n']==1 for o in selected))
    elif v in (9,10,11,17):
        if i<=41:
            check(nums==list(score.PRIOR[:len(nums)]),'Order across refill')
        if len(nums)==14:
            gap = model.between(nums[:7],nums[7:])
            if i<42 or i==42 and t<30:
                check(gap==0 and nums[8]!=1,'Third adjacent 1')
            else:
                check(gap==12,'Not the extreme order')
            state['gap']=gap
        check(all(p['group']==(j>=7) and abs(p['x']-score.slot(j if j<7 else 13-j))<.0001
                  for j,p in enumerate(tokens)),'Reading direction')
        counted = [p['n'] for p in parts('bar')]
        check(counted==list(range(1,len(counted)+1)) and all(nums[j]!=1 for j in counted),
              'Count excluded endpoints')
        state.update(order=nums,counted=len(counted))
    elif v==12:
        state['misses']=len(parts('miss'))
        check(not parts('success') and state['misses']+len(parts('socket'))==8,'Miss example')
    else:
        r = ratios(items,lambda p:p['w']*p['d'])
        if v in (13,14):
            n = 28 if i==53 and t>=30 or i==54 and t<24 else 19 if i==52 and t>=30 or i==53 else 10
            wanted = [n,model.rising()['meanPercent'] if i>=55 else 0]
            if i==54 and t>=24:
                check(len(parts('success'))==1 and n==10,'Reset')
        else:
            wanted = [model.rising()['independentPairPct'] if i>60 or i==60 and t>=24 else 0,1 if i>=63 else 0]
            if i>=60:
                check(len(parts('success'))==2 and len(parts('query'))==4,'Previous success conditional')
        check(near(r,wanted,.0001),('Critical area',i,t,r,wanted))
        state['percent']=wanted
    return state


def measure(frame,s,lens):
    state = describe(s)
    panel = s['panel']
    angle = math.radians(48 if panel==0 else 87)
    check(lens['frame']==frame and all(lens[k]==s[k] for k in ('id','view','tick','panel')),'Wrong exposure')
    check(abs(lens['width']-8.8)<1e-5 and near(vec(lens['centre']),(0,.217,0)) and
          near(vec(lens['right']),(1,0,0)) and near(vec(lens['up']),(0,math.cos(angle),math.sin(angle))),
          'Camera moved')
    triangles,letter = 0,[]
    for p,d in zip(s['items'],lens['draws'],strict=True):
        check(all(p[k]==d[k] for k in ('kind','group','index','tint','n')),'Wrong model')
        centre = vec(p)
        check(near(vec(d['centre']),centre) and near(project(panel,centre),(d['px'],d['py']),.035),
              ('Projection',p['kind'],p['index']))
        check(6<d['px']<1074 and 27<d['py']<513 and d['triangles']>0,'Clipped centre')
        triangles += d['triangles']
        low,high = vec(d['low']),vec(d['high'])
        check(all(math.isfinite(a+b) and a<=b for a,b in zip(low,high)), 'Invalid mesh')
        check(-4.4<low[0] and high[0]<4.4,('Clipped model',d['kind']))
        if p['kind']=='token':
            check(abs(high[0]-low[0]-p['w'])<.0001,'Wrong disc size')
            if p['tint']!=score.DIM:
                a,b = vec(d['top']),vec(d['bottom'])
                check(abs(math.dist(a,b)-.498*p['w'])<.0002,'Wrong numeral')
                h = abs(project(panel,a)[1]-project(panel,b)[1])*375/1080
                if p['m']<.001:
                    check(h>=7.3,'Small numeral')
                    letter.append(h)
        if p['kind'] in ('cell','area','matrix'):
            check(abs(d['area']-p['w']*p['d'])<.00001,'Area mismatch')
            if p['kind']!='matrix':
                check(abs((high[0]-low[0])*(high[2]-low[2])-d['area'])<.00001,'Bounds mismatch')
                cx = 2.14 if p['group'] else -2.14
                check(cx-1.391<=low[0]<=high[0]<=cx+1.391 and -1.751<=low[2]<=high[2]<=1.031,
                      'Fill outside probability grid')
    if 'percent' in state:
        actual = ratios(lens['draws'],lambda d:d['area'])
        check(near(actual,state['percent'],.001),'Screen is using a different probability')
        state['measuredPercent']=actual
    state.update(triangles=triangles,glyphHeight375=min(letter) if letter else None)
    return state


def pixels(tile,lens):
    # Only flag strong contradictions. Check each panel separately on the
    # actual downsized contact sheet. This is not a human legibility review.
    panel = lens['panel']
    part = tile[round((540*panel+54)*375/1080):round((540*panel+540)*375/1080)]
    check(float(part.std())>13,'Flat image')
    seen,bad = 0,[]
    for d in lens['draws']:
        kind = d['kind']
        if kind not in ('token','area','bead','success','miss','pouch') or d['tint']==score.DIM:
            continue
        if kind=='bead' and panel==1:
            continue
        x = round(d['px']*375/1080)
        y = round((d['py']+panel*540+27)*375/1080)
        r = dict(token=13,area=4,bead=7,success=9,miss=6,pouch=27)[kind]
        chip = tile[max(0,y-r):y+r+1,max(0,x-r):x+r+1].astype(np.int16)
        red,green,blue = np.moveaxis(chip,-1,0)
        if kind=='pouch':
            ok = np.count_nonzero((red>75)&(red>blue+25))>=18
        elif d['tint']==score.MINT:
            ok = np.count_nonzero((green>100)&(green>red+19))>=4
        elif d['tint']==score.PALE:
            ok = np.count_nonzero((red>116)&(blue>110))>=4
        else:
            ok = np.count_nonzero((red>130)&(red>blue+22))>=4
        seen += 1
        if not ok:
            bad.append([kind,d['group'],d['index']])
    return dict(sampled=seen,inspect=bad)
