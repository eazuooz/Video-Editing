"""Compare the measured front graph, shell depths and RGB stroke runs to edge159."""
from collections import Counter
from functools import lru_cache
import edge159 as model
import score159 as score


TAGS=('', 'fog','trunk','pine','tip','coat','head','helmet','brim','visor','leftBoot',
      'rightBoot','leftSleeve','rightSleeve','scope','crate','post')
BLACK=0x0f1e2c
expected=score.expected


@lru_cache(None)
def reference():
    return model.report()


@lru_cache(maxsize=128)
def coverage(clock,blocked):
    # Every prism has a constant section between its upper and lower caps.
    # Integrate at their breakpoints. The imported prop occupies only the fog.
    solids=model.scene(clock,blocked)
    ys=sorted({obj[y] for obj in solids for y in ('top','bottom')})
    areas=Counter()
    for a,b in zip(ys,ys[1:]):
        line=Counter(h.name for h in model.scan(solids,row=a))
        for name,n in line.items():
            areas[name]+=n*(b-a)
    return tuple(areas[name] for name in TAGS)


def assess(row,i,trace,report_model):
    assert report_model==reference()
    assert row==trace['pose'] and i==trace['frame'] and trace['orientation'] in (-1,1)
    target=expected(row)
    issues=[]
    def fail(label,*details):
        issues.append([i,label,*details])
    pixels,safe=trace['pixels'],trace['safe']
    assert len(pixels)==len(safe)==len(TAGS)
    assert sum(pixels)==1080**2 and sum(safe)==1024*780
    assert all(0<=a<=b for a,b in zip(safe,pixels))
    blocked=row['mode']==6
    counts=list(coverage(row['clock'],blocked))
    counts[1]-=pixels[15]
    counts[15]=pixels[15]
    if pixels!=counts:
        fail('Visible prism areas',pixels,counts)
    for k,qty in enumerate(pixels):
        if k<=1 or not qty:
            continue
        if not (safe[k]==qty and 28<=trace['left'][k]<=trace['right'][k]<1052
                and 150<=trace['top'][k]<=trace['bottom'][k]<930):
            fail('Guide or frame overlap',TAGS[k])
    if pixels[15]<4500 or trace['top'][15]<620 or trace['left'][15]<800:
        fail('Shared crate or its placement',pixels[15])
    tags=[1,2,1,5,5,5,5,5]+([16,16] if blocked else [5,1])
    if trace['surface']!=tags:
        fail('Front surface identifiers',trace['surface'])
    for key in ('samples','copy'):
        values=trace[key]
        if len(values)!=len(target[key]) or any(abs(a-b)>1 for a,b in zip(values,target[key])):
            fail('Depth or face normal',key,values,target[key])
    for key in ('depth','normal'):
        if trace[key]!=target[key]:
            fail('Adjacent edge',key,trace[key])
    wanted=[x for pair in target['marks'] for x in pair]
    if trace['marks']!=wanted:
        fail('Final RGB runs',trace['marks'],wanted)
    if trace['unsafeInk'] or (trace['marked']>0)!=bool(wanted or row['select']):
        fail('Ink missing or unsafe',trace['marked'],trace['unsafeInk'])
    if row['select'] and trace['crates']<500:
        fail('Missing crate highlight')
    if row['width'] and trace['crates']:
        fail('Expanded an unselected prop')
    ink=any(a<=row['centre']<b for a,b in target['marks'])
    if trace['frontColor']==BLACK or (trace['foldColor']==BLACK)!=ink:
        fail('Wrong fold visibility')
    if not ink and not row['depthMap'] and trace['frontColor']!=trace['foldColor']:
        fail('Changed the face paint')
    if row['depthMap'] and trace['foldColor']!=0xafafaf:
        fail('Wrong depth display',trace['foldColor'])
    return dict(frame=i,id=row['id'],tick=row['tick'],view=row['view'],
                depth=trace['depth'],normal=trace['normal'],marks=trace['marks'],
                samples=trace['samples'],copy=trace['copy'],marked=trace['marked'],
                coatArea=pixels[5],crateArea=pixels[15]),issues


def comparisons(ids,trace,hashes,flags):
    def take(i,t=60):
        return trace[ids[i,t]]
    def photo(i,t=60):
        return hashes[f'{ids[i,t]:05}.png']
    if len({t['orientation'] for t in trace})!=1:
        flags.append('Camera sign changed')
    for i in score.SWITCHES:
        if photo(i,29)==photo(i,30):
            flags.append([i,'No visual switch'])
    for group in ((4,6,9,15,21,36),(5,29,35,55,56),(40,41,42,47,53,54)):
        if len({photo(i) for i in group})!=1:
            flags.append(['Same setup gave different pictures',list(group)])
    for i in (16,25,28,38,40,42,55):
        a,b=take(i,0),take(i)
        if any(a[k]!=b[k] for k in ('pixels','samples','surface','frontColor')):
            flags.append([i,'Comparison moved the original'])
    if len({photo(i) for i in (51,52,53)})!=3:
        flags.append('No motion')
    return dict(rawDepth=take(17)['depth'],rawNormals=take(26)['normal'],
                screenRGB=take(29)['marks'],frontRGB=take(39)['marks'],
                backRGB=take(41)['marks'],blockedRGB=take(50)['marks'],
                shellGrowth=[take(42,t)['marks'] for t in (0,30,60)],
                hiddenByPost=[take(50)['samples'][-8],take(50)['copy'][-4]])
