"""CPU geometry and typesetting only. No PNG access or rendering."""
from hashlib import sha256
import json
from pathlib import Path
import unittest

import guide_body119 as guide
from guide119 import font
import state_map119 as states
import ticks119


def lines(path,pin):
    data = path.read_bytes()
    if sha256(data).hexdigest()!=pin:
        raise ValueError(path.name)
    return [json.loads(s) for s in data.splitlines()]


class BodyGuide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = states.P
        sources = ticks119.SOURCES
        for name in ('plans/119.json','trials/119-model-check-f45665188fb99102.json',
                     'trials/119-arm-review-v1.json','arm119.py','prep119.py','state_map119.py'):
            if sha256((p/name).read_bytes()).hexdigest()!=sources[name]:
                raise ValueError(name)
        plan = json.loads((p/'plans/119.json').read_bytes())
        pins = plan['inputsSha256']
        cls.lines = {r['id']:r for r in plan['lines']}
        note = json.loads((p/'trials/119-model-check-f45665188fb99102.json').read_bytes())
        pilot = states.PILOT/'trace.jsonl'
        cls.cams = dict(pilot=lines(pilot,pins[pilot.as_posix()]),
                        new=lines(Path(note['capture'])/'trace.jsonl',note['trace']))
        cls.archive = {}
        for trial in states.score.TRIALS:
            path = states.BASE/(trial+'.jsonl')
            meta,*replay = lines(path,pins[path.as_posix()])
            if meta['name']!=trial or abs(meta['step']-1/120)>1e-7:
                raise ValueError('Unexpected replay')
            cls.archive[trial] = {r['tick']:r for r in replay}
        poses = [dict(pose=r,physicsTick=states.score.resolve(r,guide.STARTS)) for r in states.score.pilot()]
        cls.bank = states.cover(guide.STARTS,poses)
        if cls.bank['scoreSha']!=plan['guideEvidence']['score']:
            raise ValueError('Schedule changed')

    def inputs(self,i,k):
        source,j = self.bank['route'][str(i)][k]
        return states.prep.scheduled(i,k,guide.STARTS)[0],self.cams[source][4*j:4*j+4]

    def view(self,i,k=None,reached=True):
        if k is None:
            k = ticks119.HIT.get(i,0)
        return guide.describe(*self.inputs(i,k),self.archive,'ko',reached=reached)

    def test_all_native_positions_and_type_fit(self):
        labels = set()
        self.assertEqual(len(guide.PHRASES),49)
        for i,word in guide.PHRASES.items():
            self.assertIn(word,self.lines[i]['ko'])
            for k in range(61):
                hit = ticks119.HIT.get(i,0)
                for reached in ((False,True) if k==hit==0 else (k>=hit,)):
                    row,cams = self.inputs(i,k)
                    ko,en = [guide.describe(row,cams,self.archive,lang,reached=reached)
                             for lang in ('ko','en')]
                    self.assertEqual(ko['time'],self.bank['ticks'][str(i)][k])
                    self.assertEqual(ko['marks'],en['marks'])
                    labels.update(ko['labels']+en['labels'])
                    for side in ko['marks']:
                        for kind,*args in side:
                            if kind=='travel':
                                self.assertTrue(all(10<x<530 for x in args))
                            elif kind=='push':
                                self.assertGreater(args[0][0],125)
                            elif kind=='spin':
                                self.assertTrue(all(75<x<465 for x in args[0]))
        for s in labels:
            sizes = [font(size).getbbox(s) for size in range(41,34,-1)]
            a,b,c,d = next(box for box in sizes if box[2]-box[0]<=406)
            self.assertTrue(s and 0<d-b<55,s)

    def test_feet_impact_and_switch(self):
        self.assertEqual(self.view(7,29,False)['labels'][1],'달리기 재생')
        self.assertEqual(self.view(7)['labels'][1],'물리 계산')
        self.assertEqual(self.view(9)['labels'][3],'왼발이 겹침')
        self.assertEqual(self.view(9,14)['labels'][3],'첫 충격')
        self.assertEqual(self.view(10)['labels'][2:],['골반 높이 75.3 cm','골반 높이 12.2 cm'])
        self.assertEqual(self.view(12,29,False)['labels'][1],'겉모습')
        self.assertEqual(self.view(12)['labels'][1],'충돌 모양')
        self.assertEqual(self.view(15)['time'],5)
        self.assertFalse(self.view(18,59,False)['arm'])
        self.assertIn('39.0 cm',self.view(18)['labels'][2])
        self.assertIn('105.8 cm',self.view(19)['labels'][2])
        self.assertIn('30.0 cm',self.view(19)['labels'][3])

    def test_hinge_and_measured_section(self):
        self.assertEqual(self.view(22,60)['labels'][2:],['0.0°','-30.0°'])
        self.assertEqual(self.view(26)['labels'][3],'0°에서 멈춤')
        self.assertEqual(self.view(27,60)['labels'][3],'75.0°')
        left,right = [s[0][1] for s in self.view(30)['marks']]
        self.assertTrue(left['floor'])
        self.assertFalse(right['floor'])
        self.assertEqual(left['feet'],right['feet'])
        for x,y,w,h in left['feet']:
            self.assertEqual(342-y-h,180)
        self.assertEqual(self.view(31)['marks'][1][0][1]['drop'],90)
        for c in self.inputs(31,60)[1]:
            self.assertGreater(guide.project(c,(.15,0,0))[1],540)

    def test_push_and_shoulder(self):
        self.assertEqual(self.view(46)['labels'][2:],['0.0 m/s','0.5 m/s'])
        self.assertEqual(self.view(50,60)['labels'][2:],['46 cm  시계 방향','46 cm  반시계 방향'])
        self.assertEqual(self.view(52)['time'],1)
        self.assertEqual(self.inputs(52,2)[1][0]['frame'],157)
        self.assertIn('0.55 m/s',self.view(52)['labels'][3])
        self.assertIn('0.09 m/s',self.view(52,30)['labels'][3])

    def test_travel_and_tread(self):
        self.assertEqual(self.view(55)['time'],0)
        self.assertEqual(self.view(60)['labels'][0],'다시 보기')
        self.assertEqual(self.view(62)['labels'][2:],['뒤로 23 cm','앞으로 154 cm'])
        self.assertEqual(self.inputs(64,11)[1][0]['view'],9)
        self.assertEqual(self.view(64)['labels'][3],'아래 단에 닿음')
        self.assertEqual(self.view(65)['labels'][2:],['골반 높이 +40.1 cm','골반 높이 -43.3 cm'])

    def test_wrong_pose_and_premature_result(self):
        for i,k,reached in [(7,29,True),(9,9,False),(36,30,True),(65,59,True)]:
            with self.assertRaises(ValueError):
                self.view(i,k,reached)
        row,cams = self.inputs(10,60)
        for bad in [dict(cams[-1],trial='zero'),dict(cams[-1],time=90),dict(cams[-1],centres=[1,2])]:
            with self.assertRaises(ValueError):
                guide.describe(row,cams[:-1]+[bad],self.archive,'ko',reached=True)


if __name__=='__main__':
    unittest.main()
