"""CPU only. Compare pilot JSON and numeric marks, never open or render images."""
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
import json
from math import dist
from pathlib import Path
import unittest

from fontTools.ttLib import TTFont
import numpy as np

import check_field116_v2 as verify
import checks116 as base
import field116_v2 as model
import guide116_v2 as guide
import score116 as score


P = Path(__file__).resolve().parent
ROOT = Path('D:/YamyamProduction/shorts-dev-catalog/v1/review/116')


def pinned(file,pin):
    raw = file.read_bytes()
    if sha256(raw).hexdigest()!=pin:
        raise ValueError('Unexpected input '+file.name)
    return json.loads(raw)


@lru_cache(None)
def bounds(label,size):
    x,y,u,v = guide.font(size).getbbox(label)
    return u-x,v-y


def predicted(row,panel):
    if row['shot'] in ('D11','D12') and not panel:
        data = [[x,y,z,row['rootLight'][j]] for j in range(72)
                for x,y,z in score.ribbon(model.centreline(row,j))['vertices']]
    else:
        data = base.reference(row,panel)
    return verify.compare(row,panel,np.asarray(data,dtype='<f4'))


class Guide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(guide.RECORD.read_bytes())
        old = cls.record['v1']
        cls.proof = pinned(ROOT/(old['trial']+'-check.json'),old['reportSha'])
        cls.draft = pinned(P/cls.record['draft'],cls.record['draftSha'])
        cls.inputs = pinned(P/'trials/115-116-revision-inputs-v1.json',cls.record['inputsSha'])
        with TTFont(str(guide.old.FONT),lazy=True) as face:
            cls.glyphs = set(face.getBestCmap())

    def test_scope_and_unapplied_cues(self):
        for key in ('applied','selected','scriptLocked','voiceTimed','finalCapture','humanApproved','uploaded'):
            self.assertIs(self.record[key],False)
        self.assertEqual(sha256((P/'field116_v2.py').read_bytes()).hexdigest(),self.record['modelSha'])
        self.assertEqual(sha256(guide.old.FONT.read_bytes()).hexdigest(),self.proof['inputs']['font'])
        a,b = self.record['alternatives']
        self.assertEqual([a['id'],b['id']],[22,41])
        for item in (a,b):
            self.assertEqual(self.draft['lines'][item['id']-1],
                             dict(id=item['id'],shot=item['shot'],**item['before']))
        self.assertIn('가장 깊이',a['after']['ko'])
        self.assertIn('peaks',a['after']['en'])
        self.assertIn('경계',b['after']['ko'])
        self.assertIn('bounds overlap',b['after']['en'])

    def test_reuse_only_equal_poses(self):
        legacy = score.pilot_rows()
        self.assertEqual(self.proof['flags'],[])
        cases = self.record['v1']['keys']
        self.assertEqual(set(cases),set(model.CUES)-set(model.CHANGES))
        self.assertEqual(sum(map(len,cases.values())),15)
        for shot,pairs in cases.items():
            for tick,i in pairs:
                self.assertEqual(guide.resolve(shot,tick)['frame'],i)
                row = model.packet(shot,tick)
                self.assertEqual(guide.resolve(shot,tick)['source'],'v1')
                guide.match(row,self.proof['checks'][i]['panels'])
                for name in ('top','bottom','segments','submit','modes','shift','modeStage','fixed','amount'):
                    self.assertEqual(row.get(name),legacy[i].get(name))
                for panel in (0,1):
                    np.testing.assert_array_equal(base.reference(row,panel),base.reference(legacy[i],panel))
        turn = model.packet('D13',60)
        self.assertEqual(guide.resolve('D13',60)['frame'],209)
        guide.match(turn,self.proof['checks'][213]['panels'])
        self.assertIsNone(guide.resolve('D13',61))
        self.assertRaises(ValueError,guide.match,model.packet('D13',61),self.proof['checks'][213]['panels'])
        self.assertRaises(ValueError,guide.resolve,'D1',True)
        self.assertRaises(ValueError,guide.resolve,'D3',363)
        self.assertRaises(ValueError,guide.resolve,'G1',0)

    def test_revision_frames_and_reject_stale_poses(self):
        cfg = self.inputs['proposals']['116']
        rows = verify.packets()
        self.assertEqual(cfg['samples'],len(rows))
        self.assertEqual(cfg['draftScenes'],list(model.CHANGES))
        for i,r in enumerate(rows):
            match = guide.resolve(r['shot'],r['tick'])
            self.assertEqual((match['frame'],match['source'],match['trial']),
                             (i,'v2','field116-v2-'+cfg['key']))
            panels = [predicted(r,j) for j in (0,1)]
            guide.match(r,panels)
            bad = deepcopy(panels)
            if r['field']:
                bad[0]['sight'][1][0] += 2
            else:
                bad[0]['marks'][0]['pixels'][2][1] += 2
            self.assertRaises(ValueError,guide.match,r,bad)
            self.assertRaises(ValueError,guide.match,dict(r,tick=r['tick']+1),panels)

    def test_words_change_when_action_changes(self):
        def ko(name,t):
            return ' '.join(guide.captions(model.packet(name,t)))
        self.assertIn('한꺼번에',ko('D3',120))
        self.assertIn('제각각',ko('D3',121))
        self.assertIn('차례로',ko('D3',242))
        for shot,t in (('D4',60),('D5',30)):
            self.assertNotIn('시차',ko(shot,t-1))
            self.assertIn('시차',ko(shot,t))
        self.assertIn('0.5초',ko('D5',60))
        self.assertIn('720개',ko('D6',90))
        self.assertIn('위치  0개',ko('D7',90))
        self.assertIn('64포기',ko('D8',29))
        self.assertIn('256포기',ko('D8',30))
        self.assertIn('2,048',ko('D9',29))
        self.assertIn('1,280',ko('D9',30))
        for t,word in ((24,'일부'),(25,'시야 밖'),(51,'시야 밖'),(52,'카메라 뒤')):
            self.assertIn(word,ko('D10',t))
        self.assertIn('큰 물결만',ko('D11',30))
        self.assertIn('작은 무늬',ko('D11',31))
        self.assertIn('오른쪽',ko('D12',30))
        self.assertIn('돌리는 중',ko('D12',31))
        self.assertIn('위쪽',ko('D12',90))
        self.assertIn('왼쪽에서',ko('D13',59))
        self.assertIn('바꾸면',ko('D13',60))
        self.assertIn('오른쪽에서',ko('D13',61))
        self.assertRaises(ValueError,guide.captions,model.packet('D1',0),'jp')

    def test_labels_and_positions_over_the_whole_clock(self):
        n = 0
        for shot,last in model.LAST_TICK.items():
            for tick in range(last+1):
                row = model.packet(shot,tick)
                for lang in ('ko','en'):
                    for label,size,width in zip(guide.captions(row,lang),(35,36),(650,864),strict=True):
                        self.assertTrue(label)
                        self.assertFalse(set(map(ord,label))-self.glyphs)
                        w,h = bounds(label,size)
                        self.assertLessEqual(w,width,label)
                        self.assertLessEqual(h,56,label)
                        if lang=='en':
                            self.assertNotRegex(label,'[가-힣]')
                for j,cam in enumerate((row['top'],row['bottom'])):
                    for x in row['rings']:
                        u,v = score.project(cam,[x,0,0],j)
                        self.assertTrue(25<=u<1055 and 25<=v-540*j<515)
                if shot in ('D6','D7'):
                    v = guide.points(model.centreline(row,0))
                    self.assertEqual(len(set(v)),10)
                    self.assertTrue(all(904<=x<=1040 and 670<=y<=960 for x,y in v))
                    self.assertTrue(all(dist(a,b)>16 for a,b in zip(v[::2],v[1::2])))
                if shot=='D12':
                    a,b = guide.wind_arrow(row)
                    self.assertAlmostEqual(dist(a,b),94)
                    self.assertTrue(48<=b[0]<150 and 780<=b[1]<=880)
                    x,y = score.project(row['top'],row['flagXYZ'][-3:])
                    self.assertTrue(20<x<1060 and 20<y<520)
                n += 1
        self.assertEqual(n,1515)


if __name__=='__main__':
    unittest.main()
