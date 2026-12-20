"""112 inspection dry tests. No movie access, image encoding or output directories."""
import contextlib
import copy
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import inspect112 as f


def sample_clock(items):
    # Test packet reordering at the exact survey PTS. Do not infer the
    # actual stream length, rate or packet table from these synthetic values.
    pts = sorted(t['anchorPts'] + 1001*j for t in items.values() for j in range(-150,151))
    pts[148],pts[149] = pts[149],pts[148]
    return f.field.clock(pts,f.TIME_BASE,0)


class Inspect112(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.identity,cls.items = f.prepare()
        cls.obs = f.read(f.OBSERVATION)
        cls.survey = f.read(f.ROOT/cls.obs['frameReview']['path'])
        cls.draft = f.read(f.P/'drafts/112-pilot.json')
        cls.clock = sample_clock(cls.items)

    def test_dry_uses_metadata_only(self):
        original = f.sha
        def guard_hash(path):
            self.assertNotEqual(path,f.VIDEO)
            return original(path)
        with patch.object(f,'sha',side_effect=guard_hash), patch.object(f,'store',side_effect=AssertionError), \
             patch.object(f,'previous',return_value=False), \
             patch.object(f,'reserve',side_effect=AssertionError), contextlib.redirect_stdout(StringIO()):
            self.assertEqual(f.run(),f.output(self.identity))
            self.assertRaises(ValueError,f.run,f.PIN[:16])
        self.assertFalse(self.identity['selected'])
        self.assertFalse(self.identity['sourceAudio'])
        self.assertFalse(self.identity['publicUseConfirmed'])
        self.assertEqual(list(self.items),['G1','G2a','G2b','G3'])
        self.assertEqual([x['anchorPts'] for x in self.items.values()],
                         [6363357,19481462,19933914,22647625])

    def test_changed_query_never_enters_reservation(self):
        query = next(iter(self.identity['queries']))
        original = f.sha
        with patch.object(f,'reserve',side_effect=AssertionError), \
             patch.object(f,'sha',side_effect=lambda p:'changed' if p.name==query else original(p)):
            self.assertRaisesRegex(ValueError,'query',f.run,f.PIN)

    def test_pending_and_sibling_required(self):
        with patch.object(f.queue,'scope_check',return_value=[]):
            self.assertRaises(ValueError,f.active)
        with patch.object(f.queue,'sibling_exists',return_value=True):
            self.assertRaises(ValueError,f.active)
        with patch.object(f.queue,'stop',f.OBSERVATION):
            self.assertRaises(ValueError,f.active)

    def test_no_duplicate_even_after_interrupted_inspection(self):
        path = f.output(self.identity)
        with patch.object(Path,'glob',return_value=[path.parent]), \
             patch.object(Path,'is_file',return_value=False):
            self.assertRaises(FileExistsError,f.previous,path)
        with patch.object(f,'prepare',return_value=(self.identity,self.items)), \
             patch.object(f,'reserve',side_effect=AssertionError), patch.object(f,'sha',return_value='cached'), \
             patch.object(f,'previous',return_value=True), contextlib.redirect_stdout(StringIO()):
            self.assertEqual(f.run(f.PIN),path)

    def test_metadata_rejects_wrong_author_movie_or_extra_track(self):
        lead = f.read(f.SCOUT)['newSources']['112']
        entry = f.read(f.Q/'leads/112'/(f.CLIP+'.json'))
        evidence = f.read(f.VIDEO.with_name('evidence.json'))
        for key,value in [('author','other'),('sha256','x'),('name','other.mp4'),('publicUseConfirmed',True)]:
            self.assertRaises(ValueError,f.provenance,self.obs,lead,entry,dict(evidence,**{key:value}))
        for stream in (dict(codec_type='video',width=1280,height=720),dict(codec_type='audio')):
            bad = copy.deepcopy(evidence)
            if stream['codec_type']=='audio':
                bad['probe']['streams'].append(stream)
            else:
                bad['probe']['streams'][0] = stream
            self.assertRaises(ValueError,f.provenance,self.obs,lead,entry,bad)

    def test_bad_square_anchor_or_overlap(self):
        for key,value in [('viewport',[1,2,512,512]),('viewport',[12,8,1000,998]),
                          ('viewport',[1300,4,720,720]),('end',211),('end',650),('shot','G2')]:
            obs = copy.deepcopy(self.obs)
            obs['windows'][0][key] = value
            self.assertRaises(ValueError,f.requests,obs,self.survey,self.draft)
        bad = copy.deepcopy(self.survey)
        bad['times'][14]['pts'] += 1001
        self.assertRaises(ValueError,f.requests,self.obs,bad,self.draft)

    def test_half_open_clock_and_anchors(self):
        cuts = f.windows(self.items,self.clock)
        for key,cut in cuts.items():
            lo,hi = f.field.bounds(cut)
            self.assertLess(cut['before'][-1]*f.TIME_BASE,lo)
            self.assertGreaterEqual(cut['startPts']*f.TIME_BASE,lo)
            self.assertLess(cut['lastPts']*f.TIME_BASE,hi)
            self.assertGreaterEqual(cut['stopPts']*f.TIME_BASE,hi)
            self.assertIn(cut['anchorFrame'],cut['detailIndices'])
            self.assertEqual(cut['pts'][cut['anchorFrame']],self.items[key]['anchorPts'])
            self.assertEqual(len(cut['before'])+len(cut['after']),12)
        self.assertRaises(ValueError,f.windows,self.items,dict(self.clock,timeBase=[1,1000]))
        pts = self.clock['packetPts']
        for delta in (-1,1):
            changed = pts.copy()
            where = changed.index(self.items['G2a']['anchorPts'])
            if delta<0:
                changed.pop(where)
            else:
                changed.insert(where,changed[where])
            self.assertRaises(ValueError,f.windows,self.items,f.field.clock(changed,f.TIME_BASE,0))

    def test_decode_missing_reversed_or_shifted_fails(self):
        cut = f.windows(self.items,self.clock)['G1']
        pts = cut['before']+cut['pts']+cut['after']
        for values in (pts[:-1],pts[1:],pts[:8]+pts[9:],pts[:6]+pts[6:8][::-1]+pts[8:]):
            frames = (SimpleNamespace(pts=t,time_base=f.TIME_BASE) for t in values)
            with self.assertRaises(ValueError):
                list(f.field.checked_frames(frames,cut,f.TIME_BASE))

    def test_each_dense_page_reads_each_inside_frame_once_no_real_images(self):
        cut = f.windows(self.items,self.clock)['G2b']
        pts = cut['before']+cut['pts']+cut['after']
        raw = Mock(mode='RGB',size=(1920,1080))
        getter = Mock(return_value=raw)
        media = Mock()
        media.decode.return_value = [SimpleNamespace(pts=t,time_base=f.TIME_BASE,to_image=getter)
                                     for t in pts]
        reader = f.DensePages(media,'G2b',cut,f.ROOT)
        with patch('PIL.Image.new') as canvas, patch('PIL.ImageDraw.Draw') as draw, \
             patch.object(f.field,'save',return_value='a'*64) as save:
            for _,frame in f.field.checked_frames(reader.decode(None),cut,f.TIME_BASE):
                self.assertIs(frame.to_image(),raw)
        n = len(cut['pts'])
        self.assertEqual(getter.call_count,n+12)
        self.assertEqual(canvas.return_value.paste.call_count,n)
        self.assertEqual(save.call_count,(n+15)//16)
        self.assertEqual(sum('SURVEY' in call.args[1] for call in draw.return_value.text.call_args_list),1)
        self.assertEqual([i for item in reader.pages for i in range(item['first'],item['stop'])],list(range(n)))
        self.assertEqual(reader.pages[0]['width'],1500)
        self.assertIsNone(reader.canvas)

    def test_persisted_page_binding_and_unscaled_hashes(self):
        shots = f.windows(self.items,self.clock)
        for key,cut in shots.items():
            n = len(cut['pts'])
            full = [f.digest(['full',j]) for j in range(n)]
            crop = [f.digest(['crop',j]) for j in range(n)]
            context = [dict(local=j,pts=t,seconds=float(t*f.TIME_BASE),full=f.digest(['full',j]),
                            crop=f.digest(['crop',j])) for j,t in
                       zip([*range(-6,0),*range(n,n+6)],cut['before']+cut['after'],strict=True)]
            cut.update(fullFrameHashes=full,pixels=crop,context=context,
                       fullLumaDelta96x54=[[j,0.] for j in range(-5,n+6)],
                       **f.field.duplicates(full,crop,context))
            for name,hashed in f.field.SHEETS:
                cut[name] = f'{key}-{name}.jpg'
                cut[hashed] = 'a'*64
            cut['densePages'] = [dict(f.page(key,n,j),sha256='a'*64) for j in range(0,n,16)]
        report = dict(f.evidence(self.identity,self.clock),shots=shots,shotsSha=f.digest(shots))
        path = f.output(self.identity)
        with patch.object(f.field,'read',return_value=report), patch.object(f,'read',return_value=report), \
             patch.object(f,'sha',return_value='a'*64), patch.object(f.field,'sha',return_value='a'*64):
            self.assertEqual(f.verify(path,self.identity,self.items),
                             sum(len(cut['pts']) for cut in shots.values()))
            shots['G2a']['densePages'][0]['sha256'] = 'b'*64
            report['shotsSha'] = f.digest(shots)
            self.assertRaisesRegex(ValueError,'phone page',f.verify,path,self.identity,self.items)
            shots['G1']['fullFrameHashes'].pop()
            report['shotsSha'] = f.digest(shots)
            self.assertRaisesRegex(ValueError,'Missing pixels',f.verify,path,self.identity,self.items)


if __name__=='__main__':
    unittest.main()
