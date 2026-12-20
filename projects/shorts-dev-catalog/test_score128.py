"""CPU checks of sampled and continuous paths. No media or engine work."""
from copy import deepcopy
from functools import lru_cache
import json
from math import dist, hypot, sqrt
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import aisle128 as m
import guide128 as g
import score128 as s


def positions(row):
    return list(zip(row['xs'],row['zs'],strict=True))


class Walkers(unittest.TestCase):
    def test_sequence(self):
        draft = json.loads((Path(__file__).parent/'drafts/128-pilot.json').read_bytes())
        self.assertEqual(s.VIEWS,{r['id']:int(r['shot'][1:]) for r in draft['lines']
                                  if r['shot'].startswith('D')})
        self.assertEqual(s.CUES,tuple((e['cues'][0],e['cues'][-1]) for e in draft['experiments']))
        rows = s.poses()
        self.assertEqual(len(rows),217)
        self.assertEqual(rows,json.loads(json.dumps(rows,allow_nan=False)))
        keys = [(r['id'],r['tick']) for r in rows]
        self.assertEqual(keys,sorted(set(keys)))
        self.assertTrue({(i,t) for i in s.VIEWS for t in (0,30,60)}<=set(keys))
        self.assertEqual(len(s.KEYS),44)
        self.assertEqual(s.KEYS,tuple(sorted(set(s.KEYS))))
        self.assertTrue(set(s.KEYS)<=set(keys))
        self.assertEqual({s.VIEWS[i] for i,t in s.KEYS},set(range(1,22)))
        for r in rows:
            ids = {'id','view','tick','clock'}
            self.assertEqual(set(r),ids|{'xs','zs','travel','dx','dz','vx','vz'})
            self.assertTrue(all(type(r[k])==int for k in ids))
            n = 48 if 13<=r['view']<=16 else 4 if r['view']==19 else 2
            for k in set(r)-ids:
                self.assertEqual(len(r[k]),n)
                self.assertTrue(all(type(x)==float for x in r[k]))
            self.assertTrue(all(hypot(x,z)==1 for x,z in zip(r['dx'],r['dz'])))

    def test_forecast_and_rewind(self):
        for tick in range(61):
            p = s.pose(10,tick)
            a,b = m.forecast_frame(tick)
            for got,want in zip(positions(p),(a,b)):
                self.assertLess(dist(got,want),1e-10)
            fixed = s.pose(16,tick)
            self.assertEqual(positions(fixed)[0],(0.,0.))
            self.assertAlmostEqual(fixed['zs'][1],b[1]-a[1])
            self.assertAlmostEqual(fixed['travel'][1],4*tick/60)
            self.assertEqual(fixed['vz'][1],-4 if tick<60 else 0)
        for i in (13,17):
            self.assertEqual([s.pose(i,t)['clock'] for t in (0,30,60)],[60,45,30])
            self.assertEqual(positions(s.pose(i,60)),[(0.,0.),(0.,0.)])
        self.assertIn('예측',g.titles(s.pose(14,30))[0])
        self.assertEqual(s.pose(10,60)['travel'],[2.,2.])

    def test_stop_split_and_distance(self):
        for i in (5,8,18,21,22,29,49):
            r = s.pose(i,30)
            self.assertEqual(positions(r),list(m.forecast_frame(0)))
            self.assertEqual(r['vx']+r['vz']+r['travel'],[0.]*6)
        self.assertEqual(s.pose(23,0)['vz'],[2.,-2.])
        self.assertEqual(s.pose(23,60)['vz'],[0.,0.])
        stop = s.pose(25,60)
        self.assertAlmostEqual(dist(*positions(stop)),2/3)
        self.assertAlmostEqual(stop['travel'][0],2/3)
        r = s.pose(33,20)
        self.assertEqual(r['clock'],30)
        self.assertEqual(r['xs'],[.5,-.5])
        self.assertEqual(r['vz'],[2.,-2.])
        self.assertAlmostEqual(r['travel'][0],sqrt(.5)+.5)
        frozen = s.pose(36,30)
        self.assertEqual(positions(r),positions(frozen))
        self.assertEqual(frozen['vz'],[0.,0.])
        self.assertIn('40 cm',g.titles(frozen)[1])
        self.assertAlmostEqual(s.pose(33,60)['travel'][0],1+sqrt(2))

    def test_screen_does_not_slide_through(self):
        for t in range(61):
            r = s.pose(56,t)
            k = r['clock']
            for point,ref in zip(positions(r),m.pair_frame(k,'screen')+m.pair_frame(k),strict=True):
                self.assertLess(dist(point,ref),1e-10)
        r = s.pose(56,60)
        self.assertEqual(r['dx'],[0.,0.,0.,0.])
        self.assertEqual(r['dz'],[1.,-1.,1.,-1.])
        self.assertEqual(r['vx'],[2.,2.,0.,0.])
        self.assertEqual(r['vz'],[0.,0.,0.,0.])
        # First 20 ticks move diagonally, then 40 ticks only sideways.
        self.assertAlmostEqual(r['travel'][0],(20*sqrt(2)+40)/30)
        self.assertGreater(r['travel'][0],dist((0.,-1.),positions(r)[0]))
        self.assertIn('0명',g.titles(r)[0])
        self.assertIn('2명',g.titles(r)[1])
        self.assertIn('40 cm',g.titles(s.pose(59,60))[1])

    def test_crossing_time_and_segment_lengths(self):
        for mode,delay in [('cross',0),('late',6)]:
            path = s._track(mode)
            self.assertEqual(len(path),781+delay)
            for t,(points,travel) in enumerate(path):
                self.assertEqual(points,m.crossing_frame(t,delay=delay))
                for j in (0,12,24,36):
                    k = max(0,min(780,t-(delay if j>=24 else 0)))
                    diagonal = min(15,k)+max(0,k-765)
                    expected = ((k-diagonal)+sqrt(2)*diagonal)/30
                    self.assertAlmostEqual(travel[j],expected)
        self.assertEqual(s.pose(40,15)['clock'],60)
        self.assertEqual(s.pose(41,60)['clock'],780)
        self.assertEqual(s.pose(48,0)['clock'],786)
        early = s.pose(43,30)
        self.assertEqual(early['travel'][36],0.)
        self.assertEqual(early['vx'][36],0.)
        self.assertEqual(early['vz'][36],0.)
        self.assertEqual(s.pose(43,60)['vx'][36],-2.)
        self.assertIn('48명',g.titles(s.pose(41,60))[1])

    def test_distinct_contacts_by_first_interval(self):
        self.assertFalse(s.contacts(0))
        contacts = s.contacts(6)
        self.assertEqual(len({(i,j) for k,i,j in contacts}),46)
        self.assertEqual(contacts[:2],((59,0,36),(59,12,24)))
        self.assertEqual([k for k,i,j in contacts],[59+30*(r//2) for r in range(46)])
        for k,i,j in contacts:
            earlier = m.crossing_frame(k-1,delay=6)
            later = m.crossing_frame(k,delay=6)
            self.assertGreater(dist(earlier[i],earlier[j]),.6)
            self.assertLessEqual(dist(later[i],later[j]),.6)
        nearest = s.pose(46,30)
        self.assertEqual(nearest['clock'],63)
        self.assertIn('0.566 m',g.titles(nearest)[1])
        self.assertIn('2쌍',g.titles(s.pose(47,0))[1])
        self.assertIn('46쌍',g.titles(s.pose(48,60))[1])

    def test_pocket_and_walls(self):
        evidence = s.pocket_check()
        self.assertEqual(evidence['segments'],144)
        self.assertAlmostEqual(evidence['wallGap'],.1)
        self.assertAlmostEqual(evidence['edgeGap'],.2)
        self.assertEqual(evidence['clearPasses'],2)
        self.assertLess(evidence['channelSegments'][1][1],evidence['channelSegments'][0][0])
        self.assertLess(s._wall_clearance((.8,-1.),(.8,1.)),0)
        self.assertAlmostEqual(s._wall_clearance((0.,-.6),(0.,.6)),.2)
        self.assertAlmostEqual(s._wall_clearance((0.,-1.),(0.,1.)),.1)
        with self.assertRaises(ValueError):
            s._wall_clearance((0.,0.),(.5,.5))
        for t in range(61):
            self.assertEqual(s.pocket_frame(t)[0],(.8,-1.))
        for t in range(84,145):
            self.assertEqual(s.pocket_frame(t)[1],(-.8,-1.))
        shift = s.pose(61,0)
        self.assertEqual(shift['vx'],[-2.,-2.])
        self.assertEqual(shift['travel'],[0.,2.])
        self.assertEqual(s.pose(61,20)['clock'],84)
        self.assertEqual(s.pose(61,20)['vz'],[2.,0.])
        end = s.pose(61,60)
        self.assertEqual(end['travel'],[2.8,2.8])
        self.assertEqual(end['vz'],[0.,0.])
        self.assertIn('2명',g.titles(end)[1])

    def test_every_phone_caption(self):
        @lru_cache(None)
        def bbox(face,s):
            return face.getbbox(s)
        for lang in ('ko','en'):
            for i in s.VIEWS:
                for tick in range(61):
                    for j,(text,x,y,face,color) in enumerate(g.layout(s.pose(i,tick),lang)):
                        left,top,right,bottom = bbox(face,text)
                        self.assertGreaterEqual(face.size*375/1080,13)
                        self.assertGreaterEqual(x+left,50)
                        self.assertLessEqual(x+right,1030)
                        self.assertGreaterEqual(y+top,954 if j else 24)
                        self.assertLessEqual(y+bottom,1056 if j else 126)
        src = Mock(size=(1080,1080),mode='RGB')
        with patch.object(g.ImageDraw,'Draw') as draw,patch.object(g.Image,'new') as new:
            self.assertIs(g.panel(src,s.pose(61,60)),src.copy.return_value)
            self.assertEqual([r.args[0] for r in draw.return_value.rectangle.call_args_list],
                             [(0,0,1079,149),(0,930,1079,1079)])
            g.contact_sheet([src]*44)
            new.assert_called_once_with('RGB',(1500,4125),g.INK)
            self.assertEqual(src.resize.call_args.args[0],(375,375))

    def test_bad_inputs(self):
        for i,t in [(2,0),(26,30),(27,30),(62,60),(3,-1),(3,61),(3,False)]:
            with self.assertRaises(ValueError):
                s.pose(i,t)
        row = s.pose(14,30)
        altered = deepcopy(row)
        altered['zs'][0] += .1
        with self.assertRaises(ValueError):
            g.titles(altered)
        self.assertEqual(s.pose(14,30),row)
        with self.assertRaises(ValueError):
            g.titles(row,'de')
        with self.assertRaises(ValueError):
            s.pocket_frame(145)
        with self.assertRaises(ValueError):
            g._text(chr(0x10ffff))
        with self.assertRaises(ValueError):
            g.contact_sheet([])


if __name__=='__main__':
    unittest.main()
