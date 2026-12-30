"""Text-only B80 regression tests. No driver imports or rendering."""
from copy import deepcopy
import unittest

import prep126 as p


class Festival(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lesson,cls.base,cls.lead,cls.pilot = p.documents()
        cls.summary = p.plan()

    def test_draft_and_phrases(self):
        s = self.summary
        self.assertFalse(s['mediaRead'] or s['approved'] or s['selected'] or s['voiceTimed'])
        self.assertEqual(len(s['wordRanges']),63)
        self.assertEqual([r['words'] for r in s['wordRanges'][32]],['세 박자','알아채요'])
        for field,wrong in [('spokenKo','세 박'),('shot','D8'),('en','')]:
            d = deepcopy(self.lesson)
            d['lines'][31][field] = wrong
            with self.assertRaises(ValueError):
                p.lesson(d,self.base)

    def test_game_slots_remain_candidates(self):
        windows = self.summary['game']
        self.assertEqual([b-a for a,b in (r['nativeFrames'] for r in windows.values())],[318,378,396,372])
        for key,value in [('pts',[4281,4599]),('crop',[0,0,1080,1080]),('cueIds',[1])]:
            d = deepcopy(self.lesson)
            d['gameSource']['sourceWindows']['G1a'][key] = value
            with self.assertRaises(ValueError):
                p.game(d,self.lead)

    def test_camera_and_timing(self):
        self.assertEqual(self.summary['mediansMs'],dict(both=5.85,hidden=2.61,paused=5.85))
        d = deepcopy(self.lesson)
        d['pilot']['cameras']['D15'].reverse()
        with self.assertRaises(ValueError):
            p.lesson(d,self.base)
        pilot = deepcopy(self.pilot)
        pilot['measurements']['medianMs']['paused'] = 0
        with self.assertRaises(ValueError):
            p.native(d,self.base,self.lead,pilot)

    def test_different_search_and_traversal_clocks(self):
        events = self.summary['events']
        self.assertEqual([p.score.pose(*events[k])['clock'] for k in ('enter','seen')],[1,4])
        self.assertEqual(events['firstColumn'],[0,4,8,12])
        self.assertEqual([p.score.pose(*pair)['step'] for pair in events['returns']],[1025,2049,3073])
        cases = self.pilot['model']['passes']
        self.assertEqual([cases[k]['fills'] for k in ('scattered','packed','strided')],[4096,1024,4096])
        self.assertEqual(cases['strided']['refills'],3072)
        self.assertEqual(len({v['stateSha256'] for v in cases.values()}),1)

    def test_every_bound_camera_state(self):
        s = self.summary
        self.assertEqual((s['fullTicks'],s['pilotTicks'],s['pilotStates'],s['missingStates']),(3477,2346,132,931))
        self.assertEqual(len(s['toFilm']),len(set(map(tuple,s['toFilm']))))
        recorded = list(p.score.pilot())
        for cue,refs in s['bindings'].items():
            self.assertEqual(len(refs),61)
            for tick,(source,index) in enumerate(refs):
                r = recorded[index] if source=='pilot' else p.score.pose(*s['toFilm'][index])
                self.assertEqual(dict(r,tick=tick),p.score.pose(cue,tick))

    def test_equal_tick_state_must_match_image_hash(self):
        ids = {(r['id'],r['tick']):j for j,r in enumerate(p.score.pilot())}
        frames = self.pilot['frames'].copy()
        frames[f'{ids[54,60]:05}.png'] = '0'*64
        with self.assertRaises(ValueError):
            p.coverage(ids,frames)


if __name__=='__main__':
    unittest.main()
