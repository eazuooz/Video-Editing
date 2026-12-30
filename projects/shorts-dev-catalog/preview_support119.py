"""119 D8/D9 guide study. Default reads text only. --verify KEY makes four grids.

Each sample is (line, requested position, simulated phrase reached). The serial
under the tile is the actual camera source. See proof.json for its bank and hash.
These are model ticks, never times inferred from the narration.
"""
from hashlib import sha256
import json
import sys

from bind115 import data, local
import guide119
import inspect_pairs as native
from scene_windows import digest, require
from series import D, P, W, guard, read, reserve, sha
import state_map119 as states
import support119 as support

Q = states.Q
KEY = 'f45665188fb99102'
NEW = W/('impact119v3-'+KEY)
PLAN = '55b0d3519adb60ebac2c56adc7e6147d0b4d4c30c75fef621ba1d5ab839cec43'
NOTE = '11c2599e5167ad128d2486ccaf5aa5c070bce15d386795a5c27c1cedd22d81a7'
FONT = 'e8cbc0b2afcc14fb45dfb6086d5102c0b23a96e7b6e708f3122acde1b86c9082'
SAMPLES = (
    (32,0,False), (33,60,True), (34,59,False), (34,60,True),
    (35,30,True), (36,30,False), (36,30,True), (37,12,False),
    (37,13,True), (37,15,True), (37,16,True), (37,60,True),
    (38,30,True), (39,49,False), (39,50,True), (40,9,False),
    (40,10,True), (41,18,False), (41,19,True), (41,32,True),
    (41,33,True), (42,0,False), (42,30,True), (42,60,True),
)


def checked(path,pin):
    raw = (native._file(path) if path.is_relative_to(D) else local(path,P)).read_bytes()
    require(sha256(raw).hexdigest()==pin,'Changed '+path.name)
    return raw


def proposal():
    """Return the exact text proof, measured camera rows and physical replay for panel()."""
    plan = json.loads(checked(P/'plans/119.json',PLAN))
    note = json.loads(checked(P/f'trials/119-model-check-{KEY}.json',NOTE))
    pins = plan['inputsSha256']
    pilot = json.loads(checked(Q/(states.PILOT.name+'-check.json'),note['inputs']['pilot']))
    audit = json.loads(checked(Q/(NEW.name+'-native-audit.json'),note['auditSha']))
    require(audit['capture']==note['capture']==NEW.as_posix() and audit['ok'] and not audit['flags']
            and not pilot['flags'] and note['inputs']==audit['inputs']
            and note['physicsFlags']==audit['physicsFlags'] and not audit['solverRerun'],'Capture changed')
    evidence = plan['guideEvidence']
    starts = dict(support.STARTS,carry=5)
    bank = states.cover(starts,[dict(pose=r,physicsTick=states.score.resolve(r,starts))
                               for r in states.score.pilot()])
    require(bank['counts']==evidence['counts'] and bank['scoreSha']==evidence['score']
            and digest(bank['route'])==audit['inputs']['route'],'Wrong schedule')
    sources = {name:sha(P/name) for name in ('preview_support119.py','support119.py','guide119.py',
               'checks119.py','inspect_pairs.py','pilot118.py','bind115.py','scene_windows.py')}
    require(all(sha(P/name)==pin for name,pin in note['inputs']['source'].items())
            and all(sources[n]==pins['projects/shorts-dev-catalog/'+n] for n in ('checks119.py','guide119.py')),
            'Changed replay or framing')
    def rows(path,pin):
        return [json.loads(s) for s in checked(path,pin).splitlines()]
    cameras = dict(pilot=rows(states.PILOT/'trace.jsonl',pilot['native']['trace.jsonl']),
                   new=rows(NEW/'trace.jsonl',audit['trace']))
    archive = {}
    for trial in support.FIRST:
        path = states.BASE/(trial+'.jsonl')
        meta,*frames = rows(path,pins[path.as_posix()])
        require(meta['name']==trial and abs(meta['step']-1/120)<1e-7,'Solver clock')
        archive[trial] = {f['tick']:f for f in frames}
    records,panels = [],[]
    for cue,k,reached in SAMPLES:
        row,t = states.prep.scheduled(cue,k,starts)
        src,index = bank['route'][str(cue)][k]
        doc = pilot if src=='pilot' else audit
        cams = cameras[src][4*index:4*index+4]
        old = doc['checks'][index]
        phrase = support.PHRASES[cue]
        require(old['time']==t and old['frame']==index and old['exposures']==[t]*4
                and phrase in plan['lines'][cue-1]['ko'],'Wrong camera or phrase')
        guides = {lang:support.describe(row,cams,archive,lang,reached=reached) for lang in ('ko','en')}
        records.append(dict(cue=cue,position=k,physicsTick=t,phrase=phrase,reached=reached,
                            bank=src,frame=index,sha=doc['frames'][f'{index:05}.png'],
                            shot='D'+str(row['view']),slot=len(records)%12,guides=guides))
        panels.append((row,cams))
    info = dict(n=119,plan=PLAN,note=NOTE,font=FONT,sources=sources,samples=records,
                simulatedWords=True,voiceTimed=False,visualReview=False,humanApproved=False,
                localReviewOnly=True,physicsFlags=audit['physicsFlags'],phoneWidth=375)
    return info,panels,archive,note


def verify(key):
    info,panels,archive,note = proposal()
    require(__debug__ and digest(info)==key,'Check the 119 study key')
    root = local(Q/('support119-'+key[:16]),D)
    require(not root.exists() and not root.is_symlink(),'Preserve previous study')
    native.cap.scope(119)
    g = guard()
    require(not g.LEASE.exists() and not any(W.glob('*worker.json')) and not g.busy_reason(),'Busy')
    with reserve('119-support-guides'):
        worker = read(W/'worker.json')
        def pulse():
            native.cap.ready(g,worker)
            native.cap.scope(119)
        pulse()
        folder,spec,_,proof = native.opened(119,KEY,note['exit'])
        require(folder==NEW and spec==note['inputs'] and all(note[k]==v for k,v in proof.items())
                and sha(guide119.FONT)==FONT and digest(proposal()[0])==key,'Native source changed')
        pulse()
        local(root,D).mkdir()
        sheets = {}
        for start in (0,12):
            grid = {'ko':[], 'en':[]}
            for j in range(start,start+12):
                if j%6==0:
                    pulse()
                rec = info['samples'][j]
                row,cams = panels[j]
                source = states.PILOT if rec['bank']=='pilot' else NEW
                rgb,pin = native.read_frame(source,rec['frame'])
                require(pin==rec['sha'],'Changed frame')
                for lang,items in grid.items():
                    tile = support.panel(rgb,row,cams,archive,lang,reached=rec['reached'])
                    items.append((rec['frame'],row,tile))
            for lang,items in grid.items():
                name = f"{info['samples'][start]['shot']}-{lang}.png"
                sheets[name] = native.desk.save_sheet(guide119.sheet(items),local(root/name,D))
        pulse()
        require(digest(proposal()[0])==key and all(sha(local(root/f,D))==v for f,v in sheets.items()),
                'Changed study')
        path = local(root/'proof.json',D)
        native.desk.write_once(path,data(dict(inputs=info,key=key,sheets=sheets)))
        return path,sha(path)


if __name__=='__main__':
    if len(sys.argv)==1:
        print(digest(proposal()[0]))
    elif len(sys.argv)==3 and sys.argv[1]=='--verify':
        print(*verify(sys.argv[2]))
    else:
        raise SystemExit('Preview the key, then --verify KEY')
