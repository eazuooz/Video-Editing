"""CPU regression checks for the six-layer canal and its deliberately stale reader."""
import json
import unittest

import blocks135 as b


class Canal(unittest.TestCase):
    def test_native_report_and_replay(self):
        r=b.report()
        self.assertEqual(r,json.loads(json.dumps(r,allow_nan=False)))
        self.assertEqual(r,b.report())
        self.assertEqual((r['hz'],r['width'],r['height']),(60,7,7))
        self.assertFalse(r['measuredTime'] or r['gameInternals'])
        for case in b.CASES:
            row=b.frame(case,b.END)
            self.assertEqual(row,json.loads(json.dumps(row,allow_nan=False)))
            self.assertEqual(r['cases'][case]['route'],row['route'])
            self.assertEqual(r['cases'][case]['mapGate'],row['mini'][b.GATE])

    def test_wall_emission_owns_only_one_footprint(self):
        row=b.frame('closed',0)
        self.assertEqual(list(row['layers']),list(b.LAYERS))
        self.assertEqual(len(b.LAYERS),6)
        self.assertEqual(list(b.emit(b.CLOSED,16)),[
            ('bed',16,1),('top',16,1),('rim',16,12),('face',23,2),('inlay',16,2)])
        self.assertTrue(row['solid'][16])
        self.assertFalse(row['solid'][23])
        self.assertEqual([row['layers'][key][23] for key in b.LAYERS],[2,0,0,2,0,1])
        self.assertIn(23,b.route(b.OPENED))
        self.assertEqual(row['layers']['top'][24],2)
        self.assertEqual(row['layers']['face'][24],0)
        self.assertEqual(b.frame('open',b.RELEASE)['layers']['face'][24],2)

    def test_face_uses_real_south_edge_and_projects_down_four_units(self):
        r=b.section(b.CLOSED)
        self.assertEqual(r['vertices'],[[20,0,30],[30,0,30],[30,4,30],[20,4,30]])
        self.assertEqual({z for x,y,z in r['vertices']},{30})
        self.assertEqual(r['projected'],[[20,34],[30,34],[30,30],[20,30]])
        self.assertLess(max(y for x,y in r['projected']),b.frame('open',b.END)['boatZ'])
        self.assertFalse(r['floorSolid'])

    def test_backing_is_invisible_in_the_nearest_nine_cells(self):
        thin,deep=map(b.section,(b.THIN,b.CLOSED))
        self.assertEqual([j for j in range(49) if b.THIN[j]!=b.CLOSED[j]],[9])
        self.assertEqual(thin['window'],deep['window'])
        self.assertEqual(len(thin['window']),9)
        self.assertEqual((thin['topMask'],deep['topMask']),(2,3))
        self.assertEqual([r['oneRow'] for r in (thin,deep)],[1,1])
        self.assertEqual([r['twoRows'] for r in (thin,deep)],[1,2])
        self.assertEqual([b.layers(g,[])['face'][23] for g in (b.THIN,b.CLOSED)],[1,2])

    def test_no_edge_wrap_or_floating_faces(self):
        self.assertEqual(list(b.neighbours(0)),[(1,b.EAST),(7,b.SOUTH)])
        self.assertEqual(list(b.neighbours(48)),[(41,b.NORTH),(47,b.WEST)])
        self.assertNotIn(7,[i for i,k in b.neighbours(6)])
        for grid in (b.CLOSED,b.THIN,b.OPENED):
            layers=b.layers(grid,[])
            self.assertTrue(all(len(row)==49 for row in layers.values()))
            for i,tile in enumerate(layers['face']):
                self.assertEqual(tile,b.front(grid,i))
                self.assertEqual(bool(tile),i>=7 and not b.solid(grid[i]) and b.solid(grid[i-7]))
        self.assertEqual(b.front(b.replace(b.CLOSED,b.GATE+7,b.WATER),b.GATE+7),3)

    def test_order_and_chunk_boundaries_do_not_reseed_the_pins(self):
        a=b.inlays(b.CLOSED,range(49))
        other=b.inlays(b.CLOSED,reversed(range(49)))
        chunks=b.inlays(b.CLOSED,range(1,49,2)) | b.inlays(b.CLOSED,range(0,49,2))
        self.assertEqual(a,other)
        self.assertEqual(a,chunks)
        self.assertEqual(len(a),32)
        self.assertEqual([a[i] for i in (9,16,18)],[1,2,3])
        self.assertEqual(set(a.values()),{1,2,3})
        self.assertNotIn(17,a)  # fully surrounded until the gate opens
        self.assertIn(17,b.inlays(b.OPENED,[17]))

    def test_stack_moves_one_sheet_per_step_and_does_not_cross(self):
        self.assertEqual(b.stack(0),[0]*6)
        self.assertEqual(b.stack(20),[0]*5+[42])
        self.assertEqual(b.stack(120),[7,14,21,28,35,42])
        self.assertEqual(b.stack(240),[0]*6)
        for t in range(240):
            now,later=b.stack(t),b.stack(t+1)
            self.assertEqual(now,sorted(now))
            self.assertEqual(sum(x!=y for x,y in zip(now,later)),1)
            self.assertEqual(now,b.stack(240-t))
            self.assertEqual(b.frame('open',t)['cells'],list(b.CLOSED))

    def test_shared_gate_reads_one_source_on_the_release_tick(self):
        for case in ('closed','open'):
            self.assertEqual(len(set(map(id,b.readers(case).values()))),1)
        before=b.frame('open',269)
        after=b.frame('open',270)
        self.assertEqual((before['handle'],after['handle']),(87,90))
        self.assertEqual([i for i in range(49) if before['cells'][i]!=after['cells'][i]],[24])
        self.assertEqual((before['gate'],after['gate']),(2,3))
        self.assertEqual((before['mini'][24],after['mini'][24]),(2,3))
        self.assertTrue(before['solid'][24])
        self.assertFalse(after['solid'][24])
        self.assertEqual((before['ray']['endX'],after['ray']['endX']),(30,55))
        self.assertEqual(before['route'],[])
        self.assertEqual(after['route'],[22,23,24,25,26])
        self.assertEqual(after['mismatch'],{})
        self.assertEqual(before['boatX'],after['boatX'])

    def test_light_and_hull_contact_same_boundary(self):
        for case in ('closed','leak','stale'):
            self.assertIsNone(b.frame(case,308)['contact'])
            self.assertLess(b.frame(case,308)['boatX'],28)
            for t in (309,310,390):
                row=b.frame(case,t)
                self.assertEqual(row['contact'],24)
                self.assertEqual(row['boatX']+b.RADIUS,30)
                self.assertFalse(row['arrived'])
        row=b.frame('closed',390)
        self.assertEqual(row['ray'],dict(blocker=24,endX=30,lit=[22,23],shadow=[25,26]))
        self.assertFalse(row['leaking'])

    def test_open_crossing_reaches_exit_once_at_last_tick(self):
        for t in range(270,391):
            row=b.frame('open',t)
            self.assertIsNone(row['contact'])
            self.assertEqual(row['arrived'],t==390)
            self.assertAlmostEqual(row['boatX'],15+(t-270)/3)
            self.assertEqual(row['ray']['lit'],row['route'])
            self.assertFalse(row['leaking'])
            self.assertFalse(any(row['solid'][i] for i in row['route']))
        self.assertEqual(b.frame('open',330)['boatX'],35)
        self.assertEqual(b.frame('open',390)['boatX'],55)

    def test_one_bad_reader_at_a_time(self):
        for case in ('leak','stale'):
            self.assertEqual(b.frame(case,269)['mismatch'],{})
        closed,leak,stale,fixed=[b.frame(case,b.END) for case in b.CASES]
        self.assertEqual(leak['mismatch'],{'lamp':[24]})
        self.assertEqual(stale['mismatch'],{'collision':[24]})
        self.assertTrue(leak['leaking'] and stale['leaking'])
        self.assertFalse(fixed['leaking'] or closed['leaking'])
        for name in b.LAYERS[:-1]:
            self.assertEqual(closed['layers'][name],leak['layers'][name])
        for key in ('route','cells','mini','layers','ray'):
            self.assertEqual(stale[key],fixed[key])
        self.assertEqual([i for i in range(49) if stale['solid'][i]!=fixed['solid'][i]],[24])
        self.assertEqual([r['arrived'] for r in (stale,fixed)],[False,True])

    def test_invalid_indices(self):
        for t in (-1,True,1.,391):
            with self.assertRaises(ValueError):
                b.frame('open',t)
        with self.assertRaises(ValueError):
            b.frame('wrong',0)
        with self.assertRaises(ValueError):
            b.front(b.CLOSED,b.FOCUS,3)
        for xy in ((-1,0),(1.2,2),(True,3)):
            with self.assertRaises(ValueError):
                b.motif(*xy)


if __name__=='__main__':
    unittest.main()
