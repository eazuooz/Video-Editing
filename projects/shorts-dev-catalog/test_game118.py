"""Use saved JSON, synthetic cues and mock RGB. No media, codecs or guard activity."""
from copy import deepcopy
from hashlib import sha256
from unittest.mock import Mock, patch
import unittest

import game118 as g
from test_compose118 import fixture


def timeline(plan):
    job = fixture(plan)
    game = 0
    for c in job['cues']:
        if 'sourcePts' not in c:
            continue
        source = plan['gameShots'][c['shot']]
        cut, = source['cuts']
        hit = c['anchorFrame']-c['start']
        c.update(sourceAudio=False,sourceSha=source['sha256'],viewport=cut['viewport'].copy(),
                 window=cut['window'],sourceFrame=c['sourcePts'][hit]//g.STEP)
        game += c['count']
    return dict(job,gameFrames=game,engineFrames=job['frames']-game)


class Metadata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = g._read(g.binding.PLAN,g.PLAN)
        cls.log = g._records(cls.plan)
        cls.job = timeline(cls.plan)

    def test_anchored_tight_crops_keep_every_native_repeat(self):
        rows = g.index(self.job,self.plan,self.log)
        self.assertEqual(len(rows),480)
        self.assertIn(('G1',12801*1001),rows)
        for key,word,frame,x in [('G1',1,12772,500),('G2',29,3753,480),('G3',66,12402,500)]:
            raw = self.log['shots'][key+'b']
            r = rows[key,frame*1001]
            self.assertEqual(r['frame'],self.job['cues'][word-1]['anchorFrame'])
            self.assertEqual(r['id'],word)
            self.assertEqual(r['viewport'],(x,232,x+778,1010))
            self.assertEqual(r['crop'],raw['pixels'][frame-raw['firstFrame']])
            track = [v for (name,pts),v in rows.items() if name==key]
            self.assertTrue(any(a['crop']==b['crop'] and a['pts']+1001==b['pts']
                                for a,b in zip(track,track[1:])))

    def test_cover_outside_trim_is_independent_and_never_exposes_wide_answer(self):
        rows = g.index(self.job,self.plan,self.log)
        row = g.cover_row(self.plan,self.log)
        self.assertNotIn(('G1',row['pts']),rows)
        self.assertEqual((row['pts'],row['frame'],row['window']),(12996984,None,'G1b'))
        self.assertEqual(row['crop'],self.plan['coverCandidate']['rgbSha'])
        self.assertNotEqual(row['crop'],self.log['shots']['G1']['pixels'][row['sourceIndex']])
        for change in (dict(shot='G1'),dict(frame=12983),dict(useWideCover=True)):
            plan = deepcopy(self.plan)
            plan['coverCandidate'].update(change)
            self.assertRaises(ValueError,g.cover_row,plan,self.log)
        log = deepcopy(self.log)
        log['shots']['G1b']['pixels'][row['sourceIndex']] = 'wrong'
        log['shotsSha'] = g.digest(log['shots'])
        self.assertRaises(ValueError,g.cover_row,self.plan,log)
        self.assertRaises(ValueError,g.index,self.job,self.plan,log)

    def test_shifted_event_even_on_a_continuous_cut(self):
        for name in g.TARGETS:
            job = deepcopy(self.job)
            for c in job['cues']:
                if c['shot']==name:
                    c['sourceFrame'] += 1
                    c['sourcePts'] = [p+1001 for p in c['sourcePts']]
            self.assertRaisesRegex(ValueError,'Missed game event',g.index,job,self.plan,self.log)

    def test_bad_word_crop_or_pts(self):
        for i,change in [(1,dict(viewport=[500,232,1080,1080])),(1,dict(window='G1')),
                         (2,dict(sourceAudio=True)),(2,dict(sourceFrame=None)),(29,dict(sourceSha='x')),
                         (30,dict(changes=None)),(30,dict(clip='other')),(66,dict(sourceAudio=None)),
                         (67,dict(anchorFrame=1)),(3,dict(sourceFrame=12772))]:
            job = deepcopy(self.job)
            job['cues'][i-1].update(change)
            with self.subTest(i=i,change=change):
                self.assertRaises(ValueError,g.index,job,self.plan,self.log)
        for dt in (-1001,1001,1):
            job = deepcopy(self.job)
            job['cues'][1]['sourcePts'][0] += dt
            self.assertRaises(ValueError,g.index,job,self.plan,self.log)

    def test_ring_is_required_even_when_first_anchor_is_present(self):
        job = deepcopy(self.job)
        # Last G1 index 12800, one frame before the studied closed ring.
        a,b = job['cues'][:2]
        pts = a['sourcePts'][:45]
        for c,t in [(a,pts[:22]),(b,pts[22:])]:
            c.update(sourcePts=t,count=len(t),sourceFrame=t[16]//1001)
        g.layout._game(a,self.plan['gameShots']['G1'],None)
        b['start'] = 22
        b['anchorFrame'] = 38
        self.assertRaisesRegex(ValueError,'closed ring',g.layout._game,b,self.plan['gameShots']['G1'],pts[21])

    def test_prepare_checks_one_catalog_movie_only_after_validation(self):
        calls = []
        original = g.sha
        def fake(path):
            if path.suffix=='.mp4':
                calls.append(path)
                return self.log['source'] if len(calls)==1 else 'wrong'
            return original(path)
        with patch.object(g,'sha',fake), patch.object(g,'frames',side_effect=AssertionError):
            for change in [dict(n=117),dict(plan='x'),dict(gameFrames=0),dict(localReviewOnly=False)]:
                self.assertRaises(ValueError,g.prepare,dict(self.job,**change))
            self.assertEqual(calls,[])
            self.assertEqual(len(g.prepare(self.job)),480)
            self.assertRaisesRegex(ValueError,'Changed local game source',g.prepare,self.job)
        self.assertEqual(calls,[g.SOURCE,g.SOURCE])


class Reader(unittest.TestCase):
    def setUp(self):
        self.full = Mock(mode='RGB',size=(1920,1080))
        self.full.tobytes.return_value = b'native'
        self.crop = Mock(mode='RGB',size=(778,778))
        self.crop.tobytes.return_value = b'tight'
        self.full.crop.return_value = self.crop
        self.rows = {('G1',k):dict(pts=k,clip=g.CLIP,window='G1b',frame=i,viewport=(500,232,1278,1010),
                                    full=sha256(b'native').hexdigest(),crop=sha256(b'tight').hexdigest())
                     for i,k in enumerate([1001,2002])}

    def sample(self,t):
        return Mock(pts=t,to_image=Mock(return_value=self.full))

    def test_reuse_pair_without_dropping_equal_game_frames(self):
        reader = g.Reader(self.rows)
        with patch.object(g,'frames',return_value=(self.sample(t) for t in [1001,2002])) as decoder:
            reader('G1',1001)
            reader('G1',1001)
            reader('G1',2002)
            decoder.assert_called_once_with(1001)
            self.assertEqual(self.full.crop.call_count,2)
            self.full.crop.assert_called_with((500,232,1278,1010))
            self.crop.resize.assert_called_with((1080,1080),g.Image.Resampling.LANCZOS)
            self.assertEqual(reader.seen,{0,1})
            reader.close()

    def test_wrong_hash_or_frame_fails_before_scaling(self):
        for bad,t in [({'full':'bad'},1001),({'crop':'bad'},1001),({},2002),({'viewport':(0,0,778,778)},1001)]:
            rows = deepcopy(self.rows)
            rows['G1',1001].update(bad)
            reader = g.Reader(rows)
            with patch.object(g,'frames',return_value=(self.sample(j) for j in [t])):
                self.assertRaises(ValueError,reader,'G1',1001)
                self.crop.resize.assert_not_called()
                self.assertIsNone(reader.cursor)
                self.assertEqual(reader.seen,set())


if __name__=='__main__':
    unittest.main()
