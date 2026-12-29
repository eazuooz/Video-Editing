"""Approved English delivery edits. Preserve the spoken cue timeline and assembly."""
from course_scope import *
import copy
EDITS=read(HERE/'review_english.json')
def final_lines(key,rows):
    target=copy.deepcopy(rows)
    if key not in EDITS:return target
    index={i:c for i,c in enumerate([c for r in target for c in r['cues']],1)}
    for n,orig,sub in EDITS[key]:
        assert index[n][2]==orig,(key,n,'Translation changed since review, check the wording again.')
        assert sub and sub.strip()==sub
        index[n][2]=sub
    return target

def parse(s):
    def ms(t):
        hh,mm,ss,u=map(int,re.split('[:,]',t))
        return ((hh*60+mm)*60+ss)*1000+u
    blocks=[]
    for i,b in enumerate(s.strip().split('\n\n'),1):
        n,t,text=b.split('\n',2)
        a,z=map(ms,t.split(' --> '))
        assert int(n)==i and text.strip() and z>a and (not blocks or blocks[-1][1]==a)
        blocks.append((a,z,text))
    return blocks

def revised(key):
    import second_pass as sp
    rows=read(dest(key)/'timeline.json')
    old=sp.shifted_srt(rows,2)
    new=sp.shifted_srt(final_lines(key,rows),2)
    before,after=parse(old),parse(new)
    assert [t[:2] for t in before]==[t[:2] for t in after]
    assert sum(a!=b for a,b in zip(before,after))==len(EDITS.get(key,[]))
    return old,new
def refresh(key,apply):
    import second_pass as sp
    p=sp.DELIVERY/key
    name=key+'.en.srt'
    record=read(p/'delivery.json')
    old,new=revised(key)
    text=(p/name).read_text(encoding='utf8')
    assert text in (old,new) and sha(p/name)==record['files'][name]['sha256']
    assert record['lessonSource'][key+'.captioned.mp4']==sha(dest(key)/(key+'.captioned.mp4'))
    if apply and old!=new and text==old:
        archive=WORK/'second-pass'/key/'before-review-20261229'/'english'
        archive.mkdir(exist_ok=True,parents=True)
        for f in [name,'delivery.json']:
            if not (archive/f).exists():shutil.copy2(p/f,archive/f)
            assert sha(archive/f)==sha(p/f)
        save(p/name,new)
        record['files'][name]['sha256']=sha(p/name)
        record['englishReview']=dict(at=now(),cues=[e[0] for e in EDITS[key]],original=sha(archive/name),timing='unchanged')
        save(p/'delivery.json',record)
    def cps(x):return max(len(t)*1000/(b-a) for a,b,t in parse(x))
    print(key,len(EDITS.get(key,[])),round(cps(old),2),round(cps(new),2))
if __name__=='__main__':
    with hold('english-ue5-3'):
        for k in (sys.argv[2:] or sorted(ALL)):
            assert k in ALL
            if sys.argv[1]=='check':
                before,after=revised(k)
                for a,b,t in parse(after):
                    if len(t)*1000/(b-a)>25.01:print('short',k,t,len(t)*1000/(b-a))
            elif sys.argv[1]=='apply':
                with hold('second-'+k):refresh(k,True)
            else:raise ValueError('check | apply')
