"""Mock inputs only. No media, worker, lease or output file is opened."""
from contextlib import contextmanager
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch

import focus114 as fx


def digest(data):
    return sha256(data).hexdigest()


def inputs():
    common = dict(n=114,clip=fx.CLIP,source=fx.SOURCE_SHA,draft='draft',evidence='evidence',
                  credit={'author':'example'},dimensions=[1920,1080],sourceAudio=False,shots={})
    record = dict(deepcopy(common),clock={'timeBase':[1,90000]},method=fx.METHOD,
                  decoded=True,sourceRehashed=True)
    review = dict(deepcopy(common),clock=[1,90000],framesSha=fx.REPORT_SHA,
                  candidate=fx.REPORT.relative_to(fx.Q).as_posix(),localReviewOnly=True,
                  selected=False,publicUseConfirmed=False,humanApproved=False,scriptLocked=False,
                  finalVideo=False,sheets={})
    for key,(n,start,stop) in fx.RANGES.items():
        common = dict(cues=fx.CUES[key],viewport=[0,0,1080,1080],detailIndices=list(fx.SEEDS[key]))
        pts = list(range(start,stop,3003))
        row = dict(common,confirmed=False,pts=pts,startPts=start,lastPts=pts[-1],stopPts=stop,
                   adjacentEqualFrames=[],pixels=['dummy']*n,
                   fullFrameHashes=[digest(f'{key}:{j}'.encode()) for j in range(n)])
        for name,hashed in fx.field.SHEETS:
            row[name] = key+'-'+name
            row[hashed] = digest(row[name].encode())
            review['sheets'][row[name]]=row[hashed]
        record['shots'][key]=row
        review['shots'][key]=dict(deepcopy(common),frames=n,rangePts=[start,stop],hold=True,duplicateFrames=[])
    return record,review


def artificial_video():
    frames,pts,context,full,crop = [],[],[],[],[]
    for j in range(-6,9):
        raw = ('original'+str(j)).encode()
        inside = ('previous'+str(j)).encode()
        pic = Mock(mode='RGB',size=(1920,1080))
        pic.tobytes.return_value = raw
        pic.crop.return_value.tobytes.return_value = inside
        p = (30+j)*3003
        frame = SimpleNamespace(pts=p,time_base=Fraction(1,90000),to_image=Mock(return_value=pic))
        frames.append(frame)
        pts.append(p)
        if 0<=j<3:
            full.append(digest(raw))
            crop.append(digest(inside))
        else:
            context.append(dict(local=j,full=digest(raw),crop=digest(inside)))
    return frames,dict(pts=pts[6:9],before=pts[:6],after=pts[9:],context=context,
                       viewport=[654,160,902,902],fullFrameHashes=full,pixels=crop)


def swatch(points,line=True,white=True):
    def rgb(i,j):
        for x,y in points:
            if abs(i-x)<=1 and abs(j-y)<=1:
                return (201,38,35)
            if white and j==y-3 and abs(i-x)<=1:
                return (210,218,211)
            if line and i==x+2 and y+4<=j<=y+15:
                return (20,26,35)
        return (24,83,164)
    return rgb


class FocusStudy(unittest.TestCase):
    def test_review_contract(self):
        record,review = inputs()
        fx.validate(record,review)
        for mutate in (
            lambda r,v:r.pop('clock'),
            lambda r,v:r['clock'].clear(),
            lambda r,v:r['clock'].update(timeBase=[True,90000]),
            lambda r,v:r['clock'].update(timeBase=[1,1000]),
            lambda r,v:r['shots']['G2']['pts'].__setitem__(51,0),
            lambda r,v:v['shots']['G1'].update(hold=False),
            lambda r,v:r.update(sourceAudio=True),
            lambda r,v:r['shots']['G2']['fullFrameHashes'].__setitem__(1,r['shots']['G1']['fullFrameHashes'][0]),
            lambda r,v:v['sheets'].clear(),
            lambda r,v:v.update(publicUseConfirmed=True),
            lambda r,v:v['shots']['G2'].update(detailIndices=[])):
            with self.subTest(mutate=mutate):
                a,b = deepcopy(record),deepcopy(review)
                mutate(a,b)
                with self.assertRaises(ValueError):
                    fx.validate(a,b)

    def test_prepare_passes_full_clock_to_context_check(self):
        record,review = inputs()
        record['clock'].update(packetPts=[0,3003],streamStartPts=0)
        identity = dict(n=114,source=fx.SOURCE_SHA,excluded=[])
        cuts = {k:dict(pts=r['pts']) for k,r in record['shots'].items()}
        pins = {fx.REVIEW:fx.REVIEW_SHA,fx.REPORT:fx.REPORT_SHA,fx.P/'scene_windows.py':fx.METHOD}
        with patch.object(fx,'sha',side_effect=pins.__getitem__), \
             patch.object(fx,'read',side_effect=[record,review]),patch.object(fx.field,'active'), \
             patch.object(fx.field,'prepare',return_value=(identity,cuts)), \
             patch.object(fx.field,'window',side_effect=lambda v,t,e:v), \
             patch.object(fx.field,'verify',side_effect=ValueError('invalid context')) as verify:
            with self.assertRaisesRegex(ValueError,'invalid context'):
                fx.main(['check'])
        self.assertNotIn('clock',identity)
        verify.assert_called_once_with(fx.REPORT.parent,dict(identity,clock=record['clock']),cuts)

    def test_zero_origin_edges_and_same_clock(self):
        for shot in ('G1','G2'):
            seq = fx.indices(shot)
            n,first,stop = fx.RANGES[shot]
            self.assertEqual(len(seq),16)
            self.assertEqual(seq,sorted(set(seq)))
            self.assertEqual((seq[0],seq[-1]),(0,n-1))
            self.assertEqual(first+3003*n,stop)
            self.assertTrue(set(fx.SEEDS[shot])<=set(seq))
            fixed = set()
            for j in seq:
                spec = fx.framing(shot,j)
                x,y,r,b = spec['region']
                self.assertTrue(0<=x<r<=1920 and 0<=y<b<=1080)
                self.assertEqual((r-x,b-y),fx.CROP)
                self.assertEqual((r-x)*fx.ZOOM[1],(b-y)*fx.ZOOM[0])
                if spec['inspect']:
                    fixed.add(tuple(spec['region']))
                    self.assertIsNotNone(fx.to_zoom(spec['region'],fx.CROSS))
                if spec['seed']:
                    self.assertIsNotNone(fx.to_zoom(spec['region'],spec['seed']))
            self.assertEqual(len(fixed),1)
        for key,j in (('G1',True),('G3',0),('G2',174),('G1',1)):
            with self.assertRaises(ValueError):
                fx.framing(key,j)

    def test_tip_requires_multiple_signals(self):
        spec = fx.framing('G2',47)
        point = (960,495)
        self.assertEqual(fx.find_tip(spec,swatch([point])),point)
        for data in (swatch([]),swatch([point],line=False),swatch([point],white=False),
                     swatch([(952,495),(968,495)]),swatch([(890,495)])):
            self.assertIsNone(fx.find_tip(spec,data))
        extra = fx.framing('G2',54)
        self.assertIsNone(extra['seed'])
        self.assertEqual(fx.find_tip(extra,swatch([point])),point)
        self.assertIsNone(fx.find_tip(fx.framing('G1',0),Mock(side_effect=AssertionError)))
        self.assertIsNone(fx.proposal(fx.framing('G1',0),point)['ring'])

    def test_unmarked_when_close_or_crowded(self):
        for point in ((960,540),(960,508),(960,548),None):
            self.assertIsNone(fx.proposal(fx.framing('G2',47),point)['ring'])
        self.assertEqual(fx.clearance([800,450,1050,550],(960,508)),'near-crosshair')
        self.assertEqual(fx.clearance([800,450,1050,550],(810,480)),'detail-edge')
        self.assertEqual(fx.clearance([1320,480,1570,580],(1400,530)),'player-or-HUD')
        self.assertEqual(fx.clearance([700,850,950,950],(820,900)),'player-or-HUD')
        for key,j in (('G1',32),('G1',64),('G2',47)):
            spec = fx.framing(key,j)
            candidate = fx.proposal(spec,spec['seed'])
            self.assertFalse(candidate['confirmed'])
            ring = candidate['ring']
            self.assertEqual(ring['radius'],24)
            x,y = ring['center']
            self.assertTrue(25<x<350 and 25<y<125)
            self.assertNotEqual([x,y],candidate['crosshairGuide'])
        self.assertIsNone(fx.proposal(fx.framing('G2',125),(960,553))['ring'])

    def test_readback_exact_native_pts(self):
        with patch.object(fx,'STOP',Mock(exists=Mock(return_value=False))):
            frames,cut = artificial_video()
            self.assertEqual([(j,p) for j,p,_ in fx.rgb_images(frames,cut)],list(enumerate(cut['pts'])))
            for frame in frames:
                frame.to_image.return_value.crop.assert_called_once_with((654,160,1556,1062))
            for mutation in (
                    lambda f,c:setattr(f[7],'time_base',Fraction(1,1000)),
                    lambda f,c:setattr(f[7],'pts',f[6].pts),
                    lambda f,c:c['fullFrameHashes'].__setitem__(0,'wrong'),
                    lambda f,c:c['pixels'].__setitem__(0,'wrong'),
                    lambda f,c:c['context'][0].update(full='wrong'),
                    lambda f,c:f.pop()):
                frames,cut = artificial_video()
                mutation(frames,cut)
                with self.assertRaises(ValueError):
                    list(fx.rgb_images(frames,cut))

    def test_clean_wide_and_annotation_are_separate(self):
        from PIL import Image,ImageDraw
        image = Mock()
        region = image.crop.return_value
        region.tobytes.return_value = b'crop'
        image.resize.return_value.tobytes.return_value = b'full'
        region.resize.return_value.tobytes.return_value = b'zoom'
        tile = Mock()
        tile.tobytes.return_value = b'clean'
        tile.copy.return_value.tobytes.return_value = b'candidate'
        spec = fx.framing('G2',47)
        with patch.object(Image,'new',return_value=tile),patch.object(ImageDraw,'Draw') as draw, \
             patch.object(fx,'find_tip',return_value=(960,495)):
            clean,marked,result = fx.make_slot(image,spec)
            self.assertIsNot(clean,marked)
            draw.assert_called_once_with(marked)
            self.assertEqual(draw.return_value.arc.call_count,2)
            for call in draw.return_value.arc.call_args_list:
                l,t,r,b = call.args[0]
                self.assertTrue(0<=l<r<375 and 225<=t<b<375)
            image.resize.assert_called_once_with((375,211),Image.Resampling.LANCZOS)
            image.crop.assert_called_once_with(spec['region'])
            self.assertEqual(result['wideRgb'],digest(b'full'))
            self.assertEqual(result['regionRgb'],digest(b'crop'))
            self.assertEqual([c.args[1] for c in tile.paste.call_args_list],[(0,0),(0,225)])

    def test_cli_has_no_implicit_work(self):
        with patch.object(fx,'check',return_value='metadata'),patch.object(fx,'guard') as lock:
            self.assertEqual(fx.main([]),'metadata')
            self.assertEqual(fx.main(['check']),'metadata')
            with self.assertRaises(SystemExit):
                fx.main(['--extract'])
            with self.assertRaises(ValueError):
                fx.main(['--extract','a'*16])
            with patch.object(fx,'prepare',return_value=('a'*64,{},{})):
                with self.assertRaises(ValueError):
                    fx.main(['--extract','b'*64])
            lock.assert_not_called()

    def test_single_worker_and_reservation_before_source(self):
        key = 'a'*64
        folder = Mock(exists=Mock(return_value=False))
        worker = Mock()
        events = []
        worker.acquire.side_effect = lambda:events.append('acquire')
        worker.close.side_effect = lambda:events.append('release')
        @contextmanager
        def reserve(phase):
            self.assertEqual(phase,'focus114-sheets')
            events.append('reserve')
            try:
                yield
            finally:
                events.append('leave')
        def wrong_source(p):
            self.assertEqual(p,fx.SOURCE)
            events.append('source')
            return 'wrong'
        with patch.object(fx,'prepare',return_value=(key,{},{})) as prep, \
             patch.object(fx,'guard') as guard,patch.object(fx,'reserve',reserve), \
             patch.object(fx,'destination',return_value=folder),patch.object(fx,'decode') as decode, \
             patch.object(fx,'STOP',Mock(exists=Mock(return_value=False))),patch.object(fx,'sha',wrong_source):
            guard.return_value.SingleWorker.return_value = worker
            with self.assertRaises(ValueError):
                fx.main(['--extract',key])
            guard.return_value.SingleWorker.assert_called_once_with(path=fx.WORKER)
            self.assertEqual(events,['acquire','reserve','source','leave','release'])
            self.assertEqual(prep.call_count,2)
            folder.mkdir.assert_not_called()
            decode.assert_not_called()
            folder.exists.return_value = True
            with self.assertRaises(ValueError):
                fx.extract(key)
            self.assertEqual(worker.acquire.call_count,1)


if __name__=='__main__':
    unittest.main()
