"""Geometric invariants for the original 60 Hz striping experiment."""
import json
import unittest

import paint145 as p


class FloorMarker(unittest.TestCase):
    def test_heading_is_only_an_outline_cue(self):
        block=p.frame('plain',0)
        retracted=p.frame('nozzle',0)
        open_head=p.frame('nozzle',30)
        self.assertEqual(block['boxes'],retracted['boxes'])
        self.assertEqual(block['coverage']['oppositeXorM2'],0)
        self.assertEqual(open_head['coverage']['footprintM2'],1.02)
        self.assertEqual(open_head['coverage']['oppositeOverlapM2'],.96)
        self.assertEqual(open_head['coverage']['oppositeXorM2'],.12)
        self.assertEqual(open_head['nozzleXYZ'],[.9,.5,0])
        self.assertEqual(p.frame('nozzle',15)['extension'],.15)
        self.assertEqual(open_head['views']['top']['changedM2'],1.02)
        self.assertFalse(open_head['spray'])

    def test_entering_the_same_colour(self):
        rows=[p.frame('cover',t) for t in range(121)]
        self.assertEqual([r['x'] for r in rows[::60]],[-1.8,-.9,0.])
        self.assertEqual([r['coverage']['underM2'] for r in rows[::60]],[0.,.54,1.02])
        self.assertEqual([r['views']['top']['changedM2'] for r in rows[::60]],[1.02,.48,0.])
        self.assertEqual(next(r['tick'] for r in rows if r['coverage']['fullyOverPaint']),90)
        self.assertEqual(next(r['tick'] for r in rows if r['views']['top']['unchanged']),90)
        self.assertEqual(rows[89]['views']['top']['changedM2'],.016)
        for r in rows:
            self.assertEqual(r['coverage']['paintedM2'],2.16)
            self.assertAlmostEqual(r['coverage']['underM2']+r['views']['top']['changedM2'],1.02)
            self.assertFalse(r['views']['angle']['unchanged'])
        # Geometry stays asymmetrical even when its image matches the background.
        self.assertEqual(rows[-1]['coverage']['oppositeXorM2'],.12)

    def test_height_is_not_colour(self):
        low,high=[p.frame('height',t) for t in (0,60)]
        self.assertEqual((low['height'],high['height']),(.1,.9))
        self.assertEqual(low['coverage'],high['coverage'])
        self.assertEqual(low['views']['top'],high['views']['top'])
        self.assertTrue(high['views']['top']['unchanged'])
        self.assertEqual(low['views']['angle']['topContrastM2'],0)
        self.assertEqual(low['views']['angle']['sideContrastM2'],.072)
        oblique=high['views']['angle']
        # The rear edge of the raised lid projects to 0.8*0.4+0.6*0.9.
        # The painted floor ends at projected 0.8*0.6.
        self.assertAlmostEqual(oblique['topContrastM2'],1.2*(.8*.4+.6*.9-.8*.6))
        self.assertEqual(oblique['sideContrastM2'],.648)
        self.assertEqual(oblique['changedM2'],1.104)
        self.assertEqual(oblique['matchingM2'],.312)
        bright=p.frame('bright',60)
        self.assertEqual(bright['coverage'],high['coverage'])
        self.assertEqual(bright['views']['top']['changedM2'],.96)
        self.assertEqual(bright['views']['angle']['sideContrastM2'],.648)
        self.assertEqual(bright['views']['angle']['changedM2'],1.416)

    def test_shadow_is_not_part_of_the_footprint(self):
        low,high=[p.frame('shadow',t) for t in (0,60)]
        self.assertEqual(low['shadowRects'],[[-.6,-.5,.6,.4]])
        self.assertEqual(low['views']['top']['robotContrastM2'],0)
        self.assertEqual(low['views']['top']['exposedShadowM2'],.12)
        self.assertEqual(low['views']['angle']['exposedShadowM2'],.096)
        self.assertEqual(high['views']['top']['changedM2'],1.08)
        self.assertEqual(high['views']['top']['shadedPaintM2'],.24)
        self.assertEqual(low['coverage'],p.frame('height',0)['coverage'])
        self.assertFalse(low['views']['top']['unchanged'])

    def test_order_and_motion(self):
        rows=[p.frame('work',t) for t in range(p.END+1)]
        starts=[(r['tick'],r['phase']) for i,r in enumerate(rows)
                if not i or rows[i-1]['phase']!=r['phase']]
        self.assertEqual(starts,[(0,'raising'),(30,'extending'),(60,'painting'),
                                 (240,'retracting'),(270,'folding'),(300,'parked')])
        self.assertEqual([rows[t]['vx'] for t in (60,90,150,210,240)],[0.,1.2,1.2,1.2,0.])
        self.assertEqual([rows[t]['x'] for t in (60,90,150,210,240)],[-1.5,-1.2,0.,1.2,1.5])
        for a,b in zip(rows,rows[1:]):
            # Linear ramp or constant speed. The integral is the trapezoid area.
            self.assertAlmostEqual(b['x']-a['x'],(a['vx']+b['vx'])/(2*p.HZ))
            self.assertAlmostEqual(b['coverage']['paintedM2']-a['coverage']['paintedM2'],
                                   1.2*(b['x']-a['x']) if a['spray'] else 0)
            if a['nozzleXYZ']:
                self.assertEqual(a['height'],.9)
            if a['spray']:
                self.assertEqual(a['extension'],.3)
                self.assertEqual(a['applicatorXZ'][0],a['nozzleXYZ'][0])
                self.assertEqual(a['applicatorXZ'][1::2],[-.6,.6])
                self.assertEqual(b['patch'][2],b['nozzleXYZ'][0])
            else:
                self.assertIsNone(a['applicatorXZ'])
        self.assertEqual(next(r['tick'] for r in rows if r['coverage']['fullyOverPaint']),150)
        self.assertIsNone(rows[60]['patch'])
        self.assertEqual(rows[150]['coverage']['paintedM2'],1.8)
        self.assertEqual(rows[240]['patch'],[-.6,-.6,2.4,.6])
        self.assertEqual(rows[240]['coverage']['paintedM2'],3.6)
        self.assertEqual(rows[-1]['patch'],rows[240]['patch'])

    def test_two_modes_and_remaining_cues(self):
        extended,retracted,flat=[p.frame('work',t) for t in (240,270,300)]
        self.assertEqual(extended['views']['top']['changedM2'],.06)
        self.assertEqual(extended['boxes'][1]['top'],'bright')
        self.assertTrue(retracted['views']['top']['unchanged'])
        self.assertTrue(flat['views']['top']['unchanged'])
        self.assertEqual(retracted['views']['angle']['changedM2'],1.104)
        self.assertEqual(flat['views']['angle']['changedM2'],.072)
        lit=p.frame('work-shadow',300)
        self.assertEqual(lit['patch'],flat['patch'])
        self.assertEqual(lit['boxes'],flat['boxes'])
        self.assertEqual(lit['views']['top']['changedM2'],.12)
        self.assertEqual(lit['views']['top']['litPaintM2'],2.52)

    def test_area_conservation(self):
        for case in p.CASES:
            for tick in range(0,p.END+1,3):
                s=p.frame(case,tick)
                for camera,m in s['views'].items():
                    self.assertTrue(all(v>=0 for v in m.values()))
                    self.assertAlmostEqual(m['matchingM2']+m['robotContrastM2'],m['projectedRobotM2'])
                    self.assertAlmostEqual(m['robotContrastM2']+m['exposedShadowM2'],m['changedM2'])
                    self.assertAlmostEqual(m['projectedPaintM2'],m['blockedPaintM2']+
                                           m['litPaintM2']+m['shadedPaintM2'])
                    self.assertAlmostEqual(m['projectedPaintM2'],s['coverage']['paintedM2']*
                                           float(p.VIEWS[camera][0]))
                    if camera=='top':
                        self.assertEqual(m['blockedPaintM2'],s['coverage']['underM2'])

    def test_validation_and_json(self):
        for case,tick in (('other',0),('work',-1),('height',True),('cover',.5),
                          ('nozzle',331),(None,0)):
            with self.assertRaises(ValueError):
                p.frame(case,tick)
        r=p.report()
        self.assertEqual(json.loads(json.dumps(r,allow_nan=False)),p.report())
        self.assertFalse(r['gameInternals'] or r['rendered'] or r['observerTested'])
        for case in p.CASES:
            f=p.frame(case,150)
            self.assertEqual(json.loads(json.dumps(f,allow_nan=False)),f)
            f['boxes'].clear()
            self.assertTrue(p.frame(case,150)['boxes'])


if __name__=='__main__':
    unittest.main()
