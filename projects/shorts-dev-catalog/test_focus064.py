import unittest
from focus064 import box_for, tracks
from select064 import expected
from series import P, read


class ShotStudy(unittest.TestCase):
    def test_same_frame_view(self):
        for n,shots in tracks.items():
            for g,keys in shots.items():
                self.assertEqual([t for t,x,y in keys],sorted(set(t for t,x,y in keys)))
                self.assertEqual(keys[0][0],0)
                for tick,x,y in keys:
                    self.assertEqual(box_for(n,g,tick),(x-451,y-165,x+451,y+165))
                for tick in range(360):
                    a,b,c,d=box_for(n,g,tick)
                    self.assertTrue(0<=a<c<=1920 and 0<=b<d<=1080)
                    self.assertEqual((c-a,d-b),(902,330))
                for tick in (-1,360):
                    with self.assertRaises(ValueError):
                        box_for(n,g,tick)

    def test_timestamp_units(self):
        for n,scale in [(64,1000),(65,15360)]:
            doc=read(P/f'drafts/{n:03}-shot-study.json')
            used=set()
            for w in doc['windows']:
                start,stop=w['first'],w['stop']
                self.assertEqual(w['scale'],scale)
                self.assertEqual((w['firstPts'],w['lastPts']),(expected(start,scale),expected(stop-1,scale)))
                self.assertTrue(0<=w['sourceOffset']<=360-w['frames'])
                self.assertEqual(w['frames'],stop-start)
                for tick in range(start,stop):
                    pts=expected(tick,scale)
                    self.assertLessEqual(abs(pts*60-tick*scale),20 if scale==1000 else 0)
                    self.assertNotIn(pts,used)
                    used.add(pts)
            self.assertEqual(len(used),1770)

    def test_no_unmatched_cue(self):
        for n in tracks:
            doc=read(P/f'drafts/{n:03}-shot-study.json')
            source=read(P/f'trials/{n:03}-reference-listening.json')
            self.assertEqual(len(doc['referenceRanges']),len(source['timing'][source['refs'][0]]))
            ids={i for parts in doc['referenceRanges'] for a,b in parts for i in range(a,b+1)}
            self.assertEqual(sorted(ids),[row['id'] for row in doc['script']])
            self.assertTrue(all(row['ko'] and row['en'] for row in doc['script']))
            for win in doc['windows']:
                self.assertEqual(win['ids'],[row['id'] for row in doc['script'] if row['shot']==win['shot']])
            self.assertFalse(doc['locked'] or doc['publish'] or doc['pilotComplete'])
