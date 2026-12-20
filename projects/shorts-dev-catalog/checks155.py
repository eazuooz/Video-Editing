"""Per-pixel tests and paired views separate geometry from post-processing."""
from math import isclose
import score155 as score


def expected(row):
    return score.expected(row)


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i
    assert report_model==score.model.report()
    state=expected(row)
    assert trace['state']==state and trace['orientation'] in (-1,1) and trace['parcels']==2
    assert [trace[k] for k in ('cx','cz','span')]==[0,1.875,16.875]
    assert isclose(trace['elevation'],53.130102,abs_tol=.0002)
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=1.e-5)
    pixels,safe=trace['pixels'],trace['safe']
    assert len(pixels)==len(safe)==32 and sum(pixels)==1080**2 and sum(safe)==1024*780
    assert all(0<=a<=b for a,b in zip(safe,pixels)) and not any(pixels[16:])
    red,tags=trace['red'],trace['tags']
    assert len(red)==len(tags)==len(score.POINTS) and all(0<=c<=255 for c in red)
    flags=[]
    def fault(reason,*items):
        flags.append([i,reason,*items])
    # Full field scenery (sea, ground, far quay edge) can continue behind the two guide bands.
    for tag,n in {3:4300,4:10000,5:8700,6:441,7:882,8:100,9:7000,10:2950,11:3900,
                  12:540,14:2600,15:2600}.items():
        if (safe[tag]!=pixels[tag] or safe[tag]<n or (tag in (6,7) and pixels[tag]!=n)
            or not (28<=trace['left'][tag]<=trace['right'][tag]<1052
                    and 150<=trace['top'][tag]<=trace['bottom'][tag]<930)):
            fault('Unsafe or occluded',tag,safe[tag],pixels[tag],n)
    if not (row['yaw'] or row['slide']) and pixels[10]!=144*state['dots']:
        fault('Missing keeper pixels',pixels[10])
    static=not (row['yaw'] or row['slide'] or row['lift'])
    probes=score.frame(row)
    def compare(start,values,tolerance,what):
        for k,n in enumerate(values,start):
            if abs(red[k]-n)>tolerance:
                fault(what,k,red[k],n)
    if static:
        if tags[:6]!=[5,5,10,10,4,4] or tags[20:]!=[6,7] or tags[13:20]!=[1]*7:
            fault('Probe surface shifted',tags)
        if not state['vignette']:
            # A horizontal pixel step is exact. Variable depth on the sloped strip can
            # vary its vertical-pass neighbours by one radius as the filter ramps.
            for j,k in enumerate(('near','middle','far')):
                line=probes['stripes'][k]
                if not line['radius'] or line['radius']==12:
                    compare(2*j,line['red'][:2],5 if line['radius'] else 1,'Stripe')
        if state['day'] and abs(state['sunX'])==60:
            compare(16,probes['shadows']['warehouse']['sides']+probes['shadows']['crown']['sides'],
                    1,'Sun direction')
        if not state['day'] and not state['focus'] and not state['vignette']:
            compare(13,probes['road'],2,'Street illumination')
            if state['lit']:
                compare(20,[255,255],1,'Emission core')
    return dict(frame=i,id=row['id'],tick=row['tick'],view=row['view'],state=state,
                red=red,probeTags=tags,keeperArea=pixels[10],
                contrasts=[red[j+1]-red[j] for j in (0,2,4)]),flags


def comparisons(ids,trace,hashes,flags):
    def take(i,t=60):
        return trace[ids[i,t]]
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    def end(i):
        return hashes[f'{ids[i,60]:05}.png']
    for i in (6,8,9,11,12,14,19,22,25,28,36,37,41,43,47,50,56):
        if end(i)==hashes[f'{ids[i,0]:05}.png']:
            flags.append([i,'No change'])
    a=take(3)['pixels'][10]
    if not (0<take(6)['pixels'][10]<.23*a and
            .5*a<take(12)['pixels'][10]<.94*a and take(14)['pixels'][10]==a):
        flags.append('Turn or occlusion missing')
    if take(9)['top'][4]>=take(11)['top'][4]-20:
        flags.append('Roof did not lift')
    if not end(35)==end(39)==end(44)==end(49)==end(55) or end(50)!=end(56):
        flags.append('Reset or final picture changed')
    base=take(35)
    for i in (38,41,47,50,56):
        if take(i)['pixels']!=base['pixels']:
            flags.append([i,'Effects changed scene coverage'])
    def delta(i):
        return [v-b for v,b in zip(take(i)['red'],base['red'])]
    bloom=delta(41)
    if any(abs(x-y)>2 for x,y in zip(bloom[6:10],[31.181,0,31.181,0])) or any(bloom[20:]):
        flags.append(['Glow footprint',bloom])
    for j,ratio in enumerate((1,.925,.7),10):
        if abs(take(47)['red'][j]-base['red'][j]*ratio)>1.5:
            flags.append(['Vignette',j])
    contrasts=[]
    for i in (35,38,50):
        values=take(i)['red']
        contrasts.append([values[j+1]-values[j] for j in (0,2,4)])
    if not (contrasts[0]==[192]*3 and 54<=contrasts[1][0]<=69 and contrasts[1][1]==192
            and 54<=contrasts[1][2]<=69 and contrasts[2][1]>=189 and
            max(contrasts[2][0],contrasts[2][2])<72):
        flags.append(['Depth treatment',contrasts])
    return dict(contrastBeforeFocusCombined=contrasts,bloomOutside=bloom[6:10],
                vignette=[take(j)['red'][10:13] for j in (35,47)],
                nightPath=[take(j)['red'][13:16] for j in (24,26)],
                shadows=[take(j)['red'][16:20] for j in (15,20)],
                keeperPixels=[take(j)['pixels'][10] for j in (3,6,12,14)])
