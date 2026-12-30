"""Recorded text evidence and artificial clocks only. No voice, video or output."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import game121 as g


def fixture(plan,name,second=(2,115,26)):
    start = 0 if name=='G1' else 2800
    layout = {'G1':[(1,110,26),second,(3,110,47)],
              'G2':[(26,115,53),(27,115,107)]}
    group = []
    for i,count,hit in layout[name]:
        line = plan['lines'][i-1]
        target, = line['wordTargets']
        a,b = target['scriptWords']
        words = line['spokenKo'].split()
        length = len(line['ko'].split())
        end = count-2 if b==length else hit+13
        change = dict(phrase=line['spokenKo'],frame=start+hit,words=words,firstWord=a,afterWord=b,
                      start48=(start+hit)*800-1,end48=(start+end)*800)
        group.append(dict(line,start=start,count=count,firstWord=0,afterWord=length,
                          captionStart=start+2,captionEnd=start+count-2,anchorFrame=start+hit,
                          start48=(start+2)*800,end48=(start+count-2)*800,changes=change))
        start += count
    return group


class BalatroStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan,cls.log = g._study()

    def setUp(self):
        cached = patch.object(g,'_study',return_value=(self.plan,self.log))
        cached.start()
        self.addCleanup(cached.stop)

    def test_exact_boundaries_for_real_crops_and_synthetic_clocks(self):
        for name,window,bounds,x in [('G1','G1b',[27657,27682],370),('G2','G2a',[43519,43526],816)]:
            group = fixture(self.plan,name)
            before = deepcopy(group)
            study = g.preview(group)
            self.assertEqual(study['bounds'],bounds)
            self.assertNotIn('rows',study)
            self.assertFalse(any(study[k] for k in ('canBind','mediaRead','voiceTimed','selected','sourceAudio')))
            for first in bounds:
                result = g.preview(group,first=first)
                rows = result['rows']
                self.assertEqual(result['window'],window)
                self.assertEqual(len(rows),sum(c['count'] for c in group))
                self.assertEqual([r['pts'] for r in rows],[(first+j)*256 for j in range(len(rows))])
                self.assertTrue(all(r['viewport']==(x,0,x+1080,1080) for r in rows))
                for c,t in zip(group,self.plan['gameShots'][name]['anchors']):
                    for f,pts in t['framePts']:
                        r = rows[f-first]
                        self.assertEqual((r['id'],r['sourceFrame'],r['pts']),(c['id'],f,pts))
                        self.assertTrue(c['captionStart']<=r['frame']<c['captionEnd'])
            for f in (bounds[0]-1,bounds[1]+1,float(bounds[0])):
                self.assertRaisesRegex(ValueError,'continuous',g.preview,group,first=f)
            self.assertEqual(group,before)

    def test_observations_and_independent_cover(self):
        g1 = fixture(self.plan,'G1')
        case = g.preview(g1,first=27657)
        self.assertEqual(case['sampleMatches'][27657],{1:[27691],2:[27794],3:[27931,27965]})
        self.assertEqual(case['unsampled'],[])
        delayed = g.preview(g1,first=27682)
        self.assertEqual(delayed['unsampled'],[1])
        self.assertEqual(delayed['sampleMatches'][27682][2],[27828])
        self.assertEqual(delayed['phraseFrames'][1],[27708,27721])
        cover = g.cover_row()
        self.assertIsNone(cover['frame'])
        self.assertEqual(cover['sourceFrame'],27691)
        self.assertEqual(cover['crop'],case['rows'][34]['crop'])
        self.assertEqual(cover['crop'],'7ea6f38ed61cda215c77a90782f95cf92be5e181a7d98c076d73b6d5a2755295')
        g2 = g.preview(fixture(self.plan,'G2'),first=43520)
        self.assertEqual(g2['sampleMatches'][43520],{26:[43575],27:[43746]})
        self.assertEqual(g2['rows'][226]['crop'],'05526cd3bd8393488b04bb58bb95669cdef082587f2d8cfcbc4bf4e535560b85')

    def test_fail_closed_on_clock_error_or_unreviewed_shot(self):
        for edits in (dict(shot='G1a'),dict(sourceAudio=True),dict(window='G1a'),dict(id=2),
                      dict(start=1),dict(anchorFrame=25),dict(ko='다른 설명'),dict(changes=None),
                      dict(captionEnd=103,end48=103*800)):
            group = fixture(self.plan,'G1')
            group[0].update(edits)
            with self.subTest(edits=edits), self.assertRaises(ValueError):
                g.preview(group)
        for edits in (dict(words=['육과','사']),dict(afterWord=3),dict(frame=2854),
                      dict(start48=2853*800+1),dict(end48=2853*800-1)):
            group = fixture(self.plan,'G2')
            group[0]['changes'].update(edits)
            self.assertRaises(ValueError,g.preview,group)
        group = fixture(self.plan,'G2')
        group[1].update(captionStart=2926,start48=2926*800)
        self.assertRaisesRegex(ValueError,'visible English',g.preview,group)

    def test_caption_gap_never_drops_an_event(self):
        # An early blank in cue 2 hides the hand sample at offset 137, even
        # though the remaining 110 displayed frames meet the English minimum.
        group = fixture(self.plan,'G1',second=(2,140,34))
        group[1].update(captionStart=138,start48=138*800)
        self.assertRaisesRegex(ValueError,'Mandatory action',g.preview,group)


if __name__=='__main__':
    unittest.main()
