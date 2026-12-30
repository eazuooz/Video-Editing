"""CPU only. Read pinned text records, no PNG access or assembly."""
from hashlib import sha256
import json
from math import dist
from pathlib import Path
import unittest
from unittest.mock import patch

from guide119 import font
import support119 as guide
import state_map119 as states

PLAN = '55b0d3519adb60ebac2c56adc7e6147d0b4d4c30c75fef621ba1d5ab839cec43'
NOTE = '11c2599e5167ad128d2486ccaf5aa5c070bce15d386795a5c27c1cedd22d81a7'


def checked(path,pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=pin:
        raise ValueError(f'Stale evidence at {path.name}')
    return raw


def lines(path,pin):
    return [json.loads(b) for b in checked(path,pin).splitlines()]


def fixture(line):
    # Synthetic timings, not an assertion that this speech was recorded.
    phrase = guide.PHRASES[line['id']]
    seq = phrase.split()
    marker = dict(phrase=phrase,words=seq,firstWord=6,afterWord=6+len(seq),
                  frame=128,start48=127*800+4,end48=146*800-16)
    return dict(line,start=98,count=90,captionStart=100,captionEnd=181,
                start48=79998,end48=144798,anchorFrame=128,
                firstWord=5,afterWord=10,changes=marker)


class Support(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        plan = json.loads(checked(states.P/'plans/119.json',PLAN))
        note = json.loads(checked(states.P/'trials/119-model-check-f45665188fb99102.json',NOTE))
        cls.lines = {c['id']:c for c in plan['lines']}
        cls.proof = plan['guideEvidence']
        pins = plan['inputsSha256']
        cls.archive = {}
        for trial in guide.FIRST:
            path = states.BASE/(trial+'.jsonl')
            meta,*records = lines(path,pins[path.as_posix()])
            if abs(meta['step']-1/120)>1e-7 or meta['name']!=trial:
                raise ValueError('Physics clock changed')
            cls.archive[trial] = {r['tick']:r for r in records}
        pilot = states.PILOT/'trace.jsonl'
        cls.traces = dict(pilot=lines(pilot,pins[pilot.as_posix()]),
                          new=lines(Path(note['capture'])/'trace.jsonl',note['trace']))
        starts = dict(guide.STARTS,carry=5)
        poses = [dict(pose=r,physicsTick=states.score.resolve(r,starts)) for r in states.score.pilot()]
        cls.bank = states.cover(starts,poses)

    def data(self,i,k):
        row,t = states.prep.scheduled(i,k,guide.STARTS)
        src,serial = self.bank['route'][str(i)][k]
        cams = self.traces[src][4*serial:4*serial+4]
        self.assertEqual(cams[0]['time'],t)
        return row,cams

    def sample(self,i,k,reached=True):
        return guide.describe(*self.data(i,k),self.archive,'ko',reached=reached)

    def test_pinned_bank(self):
        self.assertEqual(self.bank['scoreSha'],self.proof['score'])
        self.assertEqual(self.bank['counts'],self.proof['counts'])
        self.assertEqual([len(s) for s in self.traces.values()],[208*4,1169*4])
        for entry in self.proof['landmarks']:
            i = entry['id']
            if i in guide.PHRASES:
                self.assertEqual(guide.PHRASES[i],entry['phrase'])
                k = entry['positions'][0]
                self.assertEqual(list(self.bank['route'][str(i)][k]),entry['source'])

    def test_all_positions_both_languages(self):
        labels = set()
        for i in guide.PHRASES:
            for k in range(61):
                row,cameras = self.data(i,k)
                reached = k>={34:60,37:13,39:50,40:10,41:19}.get(i,30)
                ko,en = [guide.describe(row,cameras,self.archive,lang,reached=reached)
                         for lang in ('ko','en')]
                self.assertEqual(ko['rings'],en['rings'])
                self.assertEqual(ko['bracket'],en['bracket'])
                labels.update(ko['labels']+en['labels'])
                for markers in ko['rings']:
                    if len(markers)==2:
                        self.assertGreater(dist(*[m['xy'] for m in markers]),50)
                if ko['bracket']:
                    a,b = ko['bracket']
                    self.assertGreater(b[1]-a[1],45)
                    for m in ko['rings'][1]:
                        self.assertGreater(abs(m['xy'][0]-a[0]),38)
        for s in labels:
            self.assertLessEqual(font(35).getlength(s),406,s)

    def test_discrete_landmarks(self):
        for i in guide.PHRASES:
            c = fixture(self.lines[i])
            positions = guide.ticks(c)
            self.assertEqual(positions,sorted(positions))
            self.assertEqual(len(positions),c['count'])
            times = [self.bank['ticks'][str(i)][k] for k in positions]
            a,b = c['anchorFrame']-c['start'],146-c['start']
            if i in (34,39,40):
                self.assertEqual(times[a-1:a+1],{34:[32,33],39:[34,35],40:[35,36]}[i])
            if i in (37,41):
                self.assertEqual([times[a],times[b]],{37:[40,41],41:[48,55]}[i])
                self.assertLess(times[a-1],times[a])
                self.assertLess(times[b-1],times[b])
                c['changes']['end48']+=800*4
                moved = guide.ticks(c)
                self.assertEqual(positions[:a+1],moved[:a+1])
                self.assertEqual(positions[b],moved[b+4])

    def test_reject_bad_edges(self):
        for change in (dict(start48=128*800+2),dict(end48=127*800+6),
                       dict(words=['정강이를','보세요'],afterWord=8),
                       dict(words=['발을']),dict(firstWord=4),dict(phrase='정강이')):
            c = fixture(self.lines[41])
            c['changes'].update(change)
            with self.assertRaises(ValueError):
                guide.ticks(c)
        c = fixture(self.lines[39])
        c['changes'].update(start48=c['start48'],frame=100)
        c['anchorFrame'] = 100
        with self.assertRaises(ValueError):
            guide.ticks(c)

    def test_proximity_is_not_support(self):
        self.assertEqual(self.sample(34,59,False)['rings'],[[],[]])
        self.assertEqual(list(map(len,self.sample(34,60)['rings'])),[2,1])
        self.assertIsNone(self.sample(36,30,False)['bracket'])
        self.assertIsNotNone(self.sample(36,30)['bracket'])
        self.assertEqual(list(map(len,self.sample(37,15)['rings'])),[2,1])
        self.assertEqual(list(map(len,self.sample(37,16)['rings'])),[2,2])
        self.assertEqual(self.sample(39,49,False)['rings'],[[],[]])
        for i,k,item in [(39,50,9),(40,10,12),(42,60,0)]:
            self.assertEqual([z[0]['item'] for z in self.sample(i,k)['rings']],[item,item])

    def test_shin_on_lower_tread_only(self):
        self.assertEqual(self.sample(41,19)['rings'][1],[])
        row,cams = self.data(41,33)
        hits = self.archive['stairs'][55]['hits']
        self.assertEqual([(h['tread'],h['impulse']['y']>0) for h in hits if h['item']==11],
                         [(0,False),(1,True)])
        left,right = self.sample(41,33)['rings']
        self.assertEqual((left[0]['tick'],right[0]['tick']),(48,55))
        self.assertLess(dist(right[0]['xy'],cams[3]['contacts'][4:6]),.08)
        with patch.dict(hits[2]['impulse'],y=0):
            with self.assertRaises(ValueError):
                self.sample(41,33)
        with patch.dict(hits[1]['impulse'],y=1):
            with self.assertRaises(ValueError):
                self.sample(41,33)

    def test_mixed_or_stale_inputs(self):
        row,cams = self.data(34,60)
        for invalid in [dict(cams[3],time=32),dict(cams[3],trial='flat'),
                        dict(cams[3],contacts=[10,10])]:
            with self.assertRaises(ValueError):
                guide.describe(row,cams[:3]+[invalid],self.archive,'en',reached=True)
        with self.assertRaises(ValueError):
            self.sample(34,60,False)
        with self.assertRaises(ValueError):
            guide.describe(states.score.pose(34,60),cams,self.archive,'ko',reached=True)


if __name__=='__main__':
    unittest.main()
