"""Metadata, exact clock and synthetic frame checks. No source or image decoding."""
from fractions import Fraction
from types import SimpleNamespace
from unittest import TestCase,main
from unittest.mock import patch

import scene_windows as w


class FieldWindows(TestCase):
    def setUp(self):
        # Three distinct durations and a non-zero stream start. B-frame packet
        # order deliberately differs from the final presentation order.
        self.base = Fraction(1,1000)
        self.pts = [1000+100*k+d for k in range(20) for d in (0,34,67)]
        packet = self.pts.copy()
        packet[12],packet[13] = packet[13],packet[12]
        self.timing = w.clock(packet,self.base,1000)
        self.item = dict(shot='G1',start=1.4,end=2.1,viewport=[0,0,1080,1080],note='test')
        self.cut = w.window(self.item,self.timing,[])
        self.frames = [SimpleNamespace(pts=p,time_base=self.base) for p in self.pts]

    def test_metadata_only_and_13_candidates(self):
        real_sha,real_read = w.sha,w.read
        def safe(path):
            self.assertIn(path.suffix,('.py','.json'))
            return real_sha(path)
        def metadata(path):
            self.assertEqual(path.suffix,'.json')
            return real_read(path)
        with patch.object(w,'sha',safe),patch.object(w,'read',metadata),patch.object(w,'reserve') as guard:
            names = {}
            for n in w.CLIPS:
                info,cuts = w.prepare(n)
                names[n]=list(cuts)
                self.assertFalse(info['confirmed'])
                self.assertTrue(all(c['cues'] for c in cuts.values()))
                self.assertEqual(info['clip']!=info['priorClip'],n==116)
            self.assertEqual(names,{114:['G1','G2'],116:['G1a','G1b','G2a','G2b'],
                                    117:['G1','G2a','G2b'],119:['G1a','G1b','G2a','G2b']})
            self.assertEqual(sum(map(len,names.values())),13)
            guard.assert_not_called()

    def test_manifest_pin_rejected(self):
        with patch.object(w,'PIN','0'*64),self.assertRaises(ValueError):
            w.prepare(114)

    def test_exact_bounds_and_packet_reordering(self):
        self.assertEqual(self.timing['packetPts'],self.pts)
        self.assertNotEqual(self.timing['demuxOrderSha'],w.digest(self.pts))
        self.assertEqual(self.cut['pts'],self.pts[12:33])
        self.assertEqual(self.cut['startPts'],1400)
        self.assertEqual(self.cut['stopPts'],2100)
        self.assertEqual(self.cut['before'],self.pts[6:12])
        self.assertEqual(self.cut['after'],self.pts[33:39])
        self.assertEqual(len(self.cut['edgeIndices']),24)
        self.assertEqual(len(set(self.cut['detailIndices'])),12)
        v=w.window(dict(self.item,start=1.400001,end=2.100001),self.timing,[])
        self.assertEqual(v['pts'],self.pts[13:34])
        self.assertEqual(v['seconds'][0],1.434)

    def test_rational_non_unit_clock(self):
        clock=w.clock(list(range(100)),Fraction(1001,30000),0)
        cut=w.window(dict(self.item,start=1.001,end=2.002),clock,[])
        self.assertEqual(cut['pts'],list(range(30,60)))
        self.assertEqual(clock['timeBase'],[1001,30000])

    def test_bad_pts_and_missing_handles(self):
        with self.assertRaises(ValueError):
            w.clock([1,None],self.base,1)
        repeat=w.clock(self.pts+[1540,1500],self.base,1000)
        self.assertEqual(repeat['repeatedPts'],[[1500,2]])
        with self.assertRaises(ValueError):
            w.window(self.item,repeat,[])
        for a,b in [(1.01,1.8),(1.5,2.95),(1.5,1.5),(1.5,1.8),(1.8,1.5)]:
            with self.assertRaises(ValueError):
                w.window(dict(self.item,start=a,end=b),self.timing,[])

    def test_decode_checked_in_presentation_order(self):
        frames=list(w.checked_frames(self.frames,self.cut,self.base))
        self.assertEqual([j for j,_ in frames],list(range(-6,27)))
        self.assertEqual([p.pts for _,p in frames],self.pts[6:39])
        for bad in (self.frames[:38],self.frames[7:],self.frames[:14]+self.frames[15:],
                    self.frames[:15]+self.frames[14:],self.frames[:12]+self.frames[13:14]+self.frames[12:]):
            with self.assertRaises(ValueError):
                list(w.checked_frames(bad,self.cut,self.base))
        with self.assertRaises(ValueError):
            list(w.checked_frames(self.frames,self.cut,Fraction(1,90000)))

    def test_context_and_old_cuts(self):
        for a,b in [(1.27,1.29),(1.55,1.7),(2.18,2.29),(2.267,2.5)]:
            with self.assertRaises(ValueError):
                w.window(self.item,self.timing,[dict(start=a,end=b)])
        w.window(self.item,self.timing,[dict(start=1,end=1.2)])

    def test_same_rgb_across_both_edges(self):
        context=[dict(full=k,crop=k) for k in range(12)]
        flags=w.duplicates([5,2,2,6],[0,0,1,2],context)
        self.assertEqual(flags['adjacentEqualFrames'],[2])
        self.assertEqual(flags['withContextEqualFrames'],[0,2,4])
        self.assertEqual(flags['adjacentEqualCrops'],[1])
        self.assertEqual(flags['withContextEqualCrops'],[1])

    def test_invalid_viewport_and_overlap(self):
        script=dict(lines=[dict(id=i,shot=s) for i,s in enumerate(('G1','G2'))],
                    gameCandidates={k:dict(confirmed=False) for k in ('G1','G2')})
        second=dict(self.item,shot='G2',start=2.1,end=2.9)
        self.assertEqual(list(w.candidates([self.item,second],[],script)),['G1','G2'])
        for bad in (dict(second,start=1.7),dict(second,viewport=[862,0,1080,1080]),
                    dict(second,viewport=[1,0,1080,1080]),dict(second,viewport=[0,0,720,0])):
            with self.assertRaises(ValueError):
                w.candidates([self.item,bad],[],script)


if __name__=='__main__':
    main()
