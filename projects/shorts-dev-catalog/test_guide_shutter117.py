"""Only metadata, static label bounds and CPU exposure calculations for #117."""
from pathlib import Path
import re
import unittest
from unittest.mock import patch

import guide_shutter117 as guide


class ShutterGuides(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = guide.states.plan()
        cls.draft = guide.read(guide.states.DRAFT)
        cls.items = guide.sequence(cls.model,cls.draft)

    def test_metadata_proposal(self):
        original = Path.open
        def text_only(path,mode='r',*args,**kwargs):
            self.assertIn(mode,('r','rb'))
            self.assertIn(path.suffix,('.py','.json','.jsonl','.cs','.meta','.txt','.uproject'))
            return original(path,mode,*args,**kwargs)
        with patch.object(Path,'open',text_only),patch.object(guide,'reserve') as acquire:
            p = guide.proposal()
        acquire.assert_not_called()
        self.assertEqual((144,960),(p['samplesPerLanguage'],p['pendingPoses']))
        self.assertEqual(p['sequence'],guide.digest(self.items))
        self.assertTrue(p['simulatedWordGates'] and not p['actualWordTiming'])
        self.assertFalse(p['visualApproval'] or p['fullPlayback'])

    def test_every_cue_and_extra_word(self):
        for i in guide.score.VIEWS:
            gates = [x['arrived'] for x in self.items if x['cue']==i][:3 if i in guide.base.FIRST else 2]
            word = self.draft['wordCandidates'][i-1]['phrase']
            rate = guide.base.FIRST.get(i)
            self.assertEqual(gates,[[],[rate],[rate,word]] if rate else [[],[word]])
        for i in (49,61,62):
            with self.assertRaises(ValueError):
                guide.resolve(self.model,i,30,True,first=False)

    def test_reveal_and_speed(self):
        for t in range(61):
            early = guide.resolve(self.model,51,t,False)
            self.assertEqual((early['row']['tick'],early['primary']),(0,('pilot',94)))
            actual = guide.resolve(self.model,51,t,True)
            self.assertEqual(actual['row']['tick'],t)
            lanes = guide.score.validate(actual['row'])
            self.assertEqual([l['step'] for l in lanes],[6,12])
        self.assertNotIn('두 바퀴',guide.labels(51,False)[0])
        self.assertIn('두 바퀴',guide.labels(51,True)[0])
        self.assertNotIn('12°',guide.labels(52,False)[1])
        self.assertIn('12°',guide.labels(52,True)[1])
        for i in range(51,55):
            for spoken in (False,True):
                self.assertIn('60장',' '.join(guide.labels(i,spoken)))
        self.assertNotIn('셔터',guide.labels(5,True)[1])
        self.assertNotIn('원으로',guide.labels(56,False)[0])
        self.assertIn('원으로',guide.labels(56,True)[0])
        self.assertIn('실패',guide.labels(38,False)[0])
        self.assertNotIn('16픽셀',guide.labels(43,False)[1])
        self.assertIn('16픽셀',guide.labels(43,True)[1])

    def test_unchanged_reference_pairs(self):
        for i in (45,46):
            r = guide.resolve(self.model,i,30,True)
            self.assertEqual((r['primary'],r['prior']),(('pilot',78),('pilot',72)))
        self.assertEqual([guide.resolve(self.model,64,30,k)['primary'][1] for k in (False,True)],[116,121])
        self.assertEqual(sum(self.model['missingByCue'].values()),960)
        self.assertEqual(self.model['traceRows'],1818)
        self.assertEqual(len(self.model['pilotUsed']),72)

    def test_bilingual_fit(self):
        # Font metrics only. Never open a pilot PNG or allocate a canvas.
        for item in self.items:
            i = item['cue']
            opts = dict(first=item['first'],spoken=item['spoken'])
            ko,en = (guide.labels(i,lang=lang,**opts) for lang in ('ko','en'))
            for j,(a,b) in enumerate(zip(ko,en,strict=True)):
                self.assertEqual(re.findall(r'\d+',a),re.findall(r'\d+',b))
                self.assertNotRegex(b,'[가-힣]')
                for heading in (a,b):
                    room = 410 if '|' in heading else 850
                    for x,s in zip((276,708) if '|' in heading else (492,),heading.split('|'),strict=True):
                        left,top,right,bottom = guide.base._bbox(x,28,s,36)
                        self.assertTrue(right-left<=room and 60<=left<right<=924 and
                                        6<=top<bottom<=54,(i,j,s,left,top,right,bottom))

    def test_no_missing_substitution(self):
        bad = dict(self.model,bindings={4:[('missing',0)]*61})
        with self.assertRaises(ValueError):
            guide.sequence(bad,self.draft)
        with self.assertRaises(ValueError):
            guide.panel(None,guide.score.pose(51,1),False)
        with self.assertRaises(ValueError):
            guide.resolve(self.model,51,-1,False)


if __name__=='__main__':
    unittest.main()
