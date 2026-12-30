"""Text evidence and synthetic packets only. Never open audio, footage or an encoder."""
from copy import deepcopy
from hashlib import sha256
import unittest
from unittest.mock import Mock, patch

import game120 as g
from revision_clock import marker


def clock(plan,counts=None):
    durations = {1:35,2:109,3:135,26:111,27:110}
    durations.update(counts or {})
    cues = []
    start = game = 0
    for line in plan['lines']:
        i = line['id']
        count = durations.get(i,60)
        c = dict(line,start=start,count=count)
        if line['shot'] in g.WINDOWS:
            tokens = line['ko'].replace('일곱 조각을','일곱조각을').split()
            step = 1600 if count<=11 else 4800
            words = [(g.clean(t),j*step,j*step+3*step//4) for j,t in enumerate(tokens)]
            c.update(firstWord=0,afterWord=len(words),captionStart=start,captionEnd=start+count-1,
                     start48=start*800,end48=(start+count-1)*800)
            m = marker(c,words,c['spokenKo'],start*800)
            c.update(changes=m,anchorFrame=m['frame'])
            game += count
        cues.append(c)
        start += count
    for name,s in plan['gameShots'].items():
        g.attach_game([c for c in cues if c['shot']==name],s)
    gate = dict(n=120,plan=g.PLAN,acceptedRaw=True,listened=True,reviewed=list(range(1,69)),holds=[])
    return dict(n=120,plan=g.PLAN,sourceAudio=False,localReviewOnly=True,fps=60,
                samples48=start*800,frames=start,gameFrames=game,engineFrames=start-game,cues=cues,gate=gate)


class TetrisEffect(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = g._read(g.binding.PLAN,g.PLAN)
        cls.log = g._records(cls.plan)
        cls.job = clock(cls.plan)
        cls.rows = g.index(cls.job,cls.plan,cls.log)

    def test_all_native_packets_without_step_assumption(self):
        job = clock(self.plan,{1:80,2:154,3:210,26:218,27:184})
        rows = g.index(job,self.plan,self.log)
        self.assertEqual(len(rows),846)
        self.assertEqual(len(g.samples(job)),14)
        for shot,(lo,hi) in g.BOUNDS.items():
            seq = [r for (name,_),r in rows.items() if name==shot]
            cut, = self.plan['gameShots'][shot]['cuts']
            self.assertEqual([r['sourceFrame'] for r in seq],list(range(lo,hi)))
            self.assertEqual([r['pts'] for r in seq],cut['pts'])
            self.assertEqual([r['endPts'] for r in seq],cut['pts'][1:]+[self.log['shots'][shot]['stopPts']])
            self.assertEqual({r['endPts']-r['pts'] for r in seq},{16,17})

    def test_cut_uses_only_two_locked_anchors_and_retained_observations(self):
        self.assertEqual(len(self.rows),279+221)
        for shot,i,pts,src in [('G1',2,159684,9581),('G2',27,442333,26540)]:
            row = self.rows[shot,pts]
            c = self.job['cues'][i-1]
            self.assertEqual((row['frame'],row['sourceFrame'],row['id']),(c['anchorFrame'],src,i))
            self.assertEqual(row['viewport'],(420,0,1500,1080))
        a,b = self.job['cues'][0],self.job['cues'][25]
        self.assertEqual((a['sourceFrame'],b['sourceFrame']),(9501+45,26322+107+12))
        self.assertEqual(b['changes']['words'],['일곱조각을'])
        self.assertEqual(g.samples(self.job),[24,35,48,75,196,236]+[b['start']+j for j in [2,111,184]])

    def test_independent_cover_and_credit(self):
        still = g.cover_row(self.plan,self.log)
        self.assertEqual((still['frame'],still['id'],still['window'],still['pts']),(None,None,'G1a',159684))
        self.assertEqual(still['crop'],'ac89b23c28f812632cf9f83cfe7c725ef5753829196884e9fecdd89cbf81963a')
        self.assertEqual(still['crop'],self.rows['G1',159684]['crop'])
        self.assertEqual(self.log['credit']['author'],'Lazy 4k')
        self.assertFalse(self.plan['publicUseConfirmed'])
        for key in ('credit','evidence','source'):
            changed = dict(self.log,**{key:{}})
            self.assertRaises(ValueError,g.cover_row,self.plan,changed)
            self.assertRaises(ValueError,g.index,self.job,self.plan,changed)
        for shot in g.WINDOWS:
            log = deepcopy(self.log)
            log['shots'][shot]['fullFrameHashes'][0] = 'altered'
            self.assertRaises(ValueError,g.index,self.job,self.plan,log)
        self.assertRaises(ValueError,g._records,dict(self.plan,sourceAudio=True))

    def test_observed_exposure_and_no_overwriting(self):
        for durations in ({1:81},{26:219},{27:185},{2:245,3:120}):
            self.assertRaisesRegex(ValueError,'exposure',clock,self.plan,durations)
        self.assertRaisesRegex(ValueError,'gap before rotation',clock,self.plan,{1:11})
        self.assertRaises(ValueError,g.attach_game,self.job['cues'][:3],self.plan['gameShots']['G1'])

    def test_reject_changed_timing_and_unheard_input(self):
        for i,change in [(2,dict(changes=None)),(27,dict(sourceAudio=True)),(26,dict(sourceFrame=26443)),
                         (2,dict(viewport=[419,0,1080,1080])),(3,dict(window='G1b')),(4,dict(sourcePts=[]))]:
            job = deepcopy(self.job)
            job['cues'][i-1].update(change)
            self.assertRaises(ValueError,g.index,job,self.plan,self.log)
        for change in (dict(phrase='막대'),dict(words=['긴','막대']),dict(afterWord=1),dict(frame=36)):
            job = deepcopy(self.job)
            job['cues'][1]['changes'].update(change)
            self.assertRaises(ValueError,g.index,job,self.plan,self.log)
        job = deepcopy(self.job)
        job['cues'][26]['sourcePts'][1] += 1
        self.assertRaises(ValueError,g.index,job,self.plan,self.log)
        for change in (dict(listened=False),dict(holds=[26]),dict(reviewed=list(range(1,68)))):
            altered = dict(self.job,gate=dict(self.job['gate'],**change))
            self.assertRaises(ValueError,g.index,altered,self.plan,self.log)

    def test_only_hash_local_movie_after_scope_check(self):
        seen = []
        real = g.sha
        def fake(path):
            if path.suffix=='.mp4':
                seen.append(path)
                return self.log['source'] if len(seen)==1 else 'drift'
            return real(path)
        with patch.object(g,'sha',fake),patch.object(g,'frames',side_effect=AssertionError):
            self.assertRaises(ValueError,g.prepare,dict(self.job,gameFrames=0))
            self.assertFalse(seen)
            self.assertEqual(g.prepare(self.job),self.rows)
            self.assertRaisesRegex(ValueError,'Changed game source',g.prepare,self.job)
        self.assertEqual(seen,[g.SOURCE,g.SOURCE])

    def test_reader_preserves_native_crop_and_reuses_only_exact_pair(self):
        def synth(r):
            return dict(r,full=sha256(str(r['pts']).encode()).hexdigest(),crop=sha256(b'square').hexdigest())
        rows = {key:synth(row) for key,row in self.rows.items() if 35<=row['frame']<41}
        still = synth(g.cover_row(self.plan,self.log))
        rgb = Mock(mode='RGB',size=(1920,1080))
        view = rgb.crop.return_value
        view.size = (1080,1080)
        view.tobytes.return_value = b'square'
        def packets(first):
            for _,pts in rows:
                if pts>=first:
                    rgb.tobytes.return_value = str(pts).encode()
                    yield Mock(pts=pts,to_image=Mock(return_value=rgb))
        with patch.object(g,'frames',side_effect=packets) as opener:
            reader = g.Reader(rows)
            for key in rows:
                reader(*key)
                reader(*key)
            opener.assert_called_once_with(still['pts'])
            self.assertEqual(reader.seen,set(range(35,41)))
            reader.close()
            key = 'G1',still['pts']
            cover = g.Reader({key:still})
            cover(*key)
            self.assertFalse(cover.seen)
            cover.close()
            self.assertEqual(rgb.crop.call_count,7)
            rgb.crop.assert_called_with((420,0,1500,1080))
            view.resize.assert_not_called()
            for field in ('full','crop','viewport'):
                wrong = g.Reader({key:dict(still,**{field:'drift'})})
                self.assertRaises(ValueError,wrong,*key)
                self.assertIsNone(wrong.cursor)
            wrong = g.Reader(rows)
            opener.side_effect = lambda first: packets(first+1)
            self.assertRaisesRegex(ValueError,'Shifted',wrong,*key)
            self.assertFalse(wrong.seen)
            self.assertIsNone(wrong.cursor)


if __name__=='__main__':
    unittest.main()
