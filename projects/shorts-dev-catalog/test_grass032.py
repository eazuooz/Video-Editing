"""Exercise camera limits, actual speech onsets and legibility mistakes found in 032."""
import unittest
from copy import deepcopy
import cue032 as timing
import grid032 as grid
from series import P, Q, read, sha

class GrassReview(unittest.TestCase):
    def setUp(self):
        self.plan=read(P/'plans/032.json')
        f=Q/'032/windows-524690c2320556f6.json'
        self.assertEqual(sha(f),read(P/'trials/032.json')['events'])
        self.scan=read(f)

    def test_native_frame_limit(self):
        for label,take in self.plan['gameShots'].items():
            with self.subTest(label=label):
                pts=take['cuts'][0]['pts']
                limit=len(pts)*1001//500
                out=timing.timeline_clips(label,take,self.scan,limit)
                self.assertEqual(list(dict.fromkeys(out)),pts)
                self.assertTrue(all(0<=i*500-(p-pts[0])<1001 for i,p in enumerate(out)))
                with self.assertRaises(AssertionError):
                    timing.timeline_clips(label,take,self.scan,limit+1)
                broken=deepcopy(take)
                del broken['cuts'][0]['pts'][3]
                with self.assertRaises(AssertionError):
                    timing.timeline_clips(label,broken,self.scan,limit-3)

    def test_real_edges(self):
        edit=read(P/'trials/032-voice-edit-1.json')
        base=Q/'032'/('blind-'+edit['voice'][:20])
        self.assertEqual(sha(base/'audit.json'),edit['audit'])
        audit=read(base/'audit.json')
        for i in sorted(timing.motion):
            with self.subTest(line=i):
                # Pickups need their own new blind edges. Here we test the already observed audio.
                item=audit['items'][i-1]
                self.assertEqual(item['id'],i)
                key='asr/c%03d.json'%i
                self.assertEqual(sha(base/key),audit['files'][key])
                raw=read(base/key)
                edges={}
                for name,text in timing.marks.get(i,{}).items():
                    self.assertNotIn(str(i),edit['lines'])
                    word,=[w for w in raw['words'] if w['text'].strip()==text]
                    a,b=word['timestamp']
                    self.assertTrue(0<=a<b<=item['seconds']+.0001)
                    edges[name]=round(60*a)
                n=timing.math.ceil(item['seconds']*60)+12
                rows=[timing.pose(i,v,n,edges) for v in range(n)]
                self.assertEqual((rows[0]['t'],rows[-1]['t']),(0.,1.))
                if i in timing.steps:
                    j=edges['change']
                    field='group' if i==33 else 'count'
                    self.assertEqual([r[field] for r in rows[j-1:j+2]],
                                     {5:[48,40,40],6:[40,32,32],7:[32,20,20],33:[0,1,1]}[i])
                if i==28:
                    self.assertGreaterEqual(sum(r['angle']==90 and r['cards']==3 for r in rows),33)

    def test_side_views(self):
        self.assertEqual(timing.shot(26,1)['angle'],timing.shot(28,.5)['angle'])
        self.assertEqual([timing.shot(i,.5)['cards'] for i in (26,28)],[1,3])

    def test_tracking_marker(self):
        for t,x in [(0,451),(.25,667),(.5,451),(.75,235),(1,451)]:
            self.assertEqual(grid.marker(t),x)

if __name__=='__main__':unittest.main()
