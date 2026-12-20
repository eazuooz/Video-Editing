"""CPU-only checks for the illustrative motion, local queries and line model."""
import itertools
import json
import unittest

import crowd126 as c


class Crowd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = c.report()

    def test_inventory(self):
        rows = c.fleet()
        self.assertEqual(len(rows),4096)
        self.assertEqual(c.STATE.size,16)
        self.assertEqual(len(set(p[:2] for p in rows)),4096)
        self.assertEqual(c.advance((3,-2,-4,5),5),(-17,23,-4,5))
        self.assertEqual(self.r,json.loads(json.dumps(self.r,allow_nan=False)))
        self.assertFalse(self.r['measuredHardwareCounters'])
        self.assertFalse(self.r['measuredFrameTime'])

    def test_neighbour_counts(self):
        info = self.r['search']
        # 32 columns of cells, 2 agents per axis in each cell. In one
        # dimension an edge cell sees two columns and an interior sees three.
        axis = (2*2+30*3)*2**2
        self.assertEqual(info['occupiedCells'],32**2)
        self.assertEqual(info['allDirected'],4096*4095)
        self.assertEqual(info['localDirected'],axis**2-4096)
        # At 1.5 m sight, the square lattice has eight nearby agents inside,
        # five on a side and three at a corner.
        self.assertEqual(info['withinRadius'],62**2*8+4*62*5+4*3)
        self.assertEqual(len(self.r['focus']['candidates']),35)
        self.assertEqual(len(self.r['focus']['neighbours']),8)
        phases = info['frozenSnapshotByPhase']
        self.assertEqual(phases['queries'],[1024]*4)
        self.assertEqual(sum(phases['candidates']),info['localDirected'])
        self.assertEqual(sum(phases['withinRadius']),info['withinRadius'])

    def test_grid_matches_direct_search(self):
        edge = tuple((x,z,0,0) for x,z in itertools.product(
            (-2001,-2000,-1501,-1500,-1,0,499,1500,1501,1999,2000),(-2000,-1,0,1,2001)))
        for agents in (edge,c.fleet(7),tuple(c.advance(p,24) for p in c.fleet(10))):
            buckets = c.index_by_cell(agents)
            for i in range(len(agents)):
                all_others,want = c.neighbours(agents,i)
                candidates,got = c.neighbours(agents,i,buckets)
                self.assertEqual(got,want)
                self.assertEqual(len(set(candidates)),len(candidates))
                self.assertTrue(set(got)<=set(candidates)<=set(all_others))
                self.assertNotIn(i,candidates)
        rows = c.fleet()
        for i in (0,63,210,1176,2080,4095):
            self.assertEqual(c.neighbours(rows,i)[1],c.neighbours(rows,i,c.index_by_cell(rows))[1])

    def test_schedule_is_not_identical_decision_timing(self):
        d = c.delayed()
        self.assertEqual([a['current'] for a in d],[0,1,1,1,1])
        self.assertEqual([a['remembered'] for a in d],[0,0,0,0,1])
        self.assertEqual(d[1]['distance'],1498)
        self.assertEqual(self.r['search']['maxDecisionAgeTicks'],3)
        self.assertEqual(self.r['search']['positionsUpdatedPerTick'],4096)

    def test_same_input_and_output(self):
        rows = c.fleet(9)
        for _ in range(6):
            want = tuple((x+dx,z+dz,dx,dz) for x,z,dx,dz in rows)
            for layout,order in itertools.product(('scattered','wide','packed'),('id','phase')):
                results,trace = c.run(rows,layout,order,keep=len(rows))
                self.assertEqual(results,want)
                ids = [r['id'] for r in trace['trace']]
                self.assertEqual(sorted(ids),list(range(len(rows))))
                for event in trace['trace']:
                    self.assertEqual(tuple(event['before']),rows[event['id']])
                    self.assertEqual(tuple(event['after']),want[event['id']])
            rows=want

    def test_cold_reads_and_writes(self):
        cases = self.r['passes']
        self.assertEqual(len({d['stateSha256'] for d in cases.values()}),1)
        for name,fills,unique in [('scattered',4096,4096),('wide',4096,4096),
                                  ('packed',1024,1024),('strided',4096,1024),
                                  ('fits',1024,1024),('shifted',1025,1025)]:
            s = cases[name]
            self.assertEqual(s['fills'],fills)
            self.assertEqual(s['uniqueLines'],unique)
            self.assertEqual(s['refills'],fills-unique)
            self.assertEqual(s['usefulReadBytes'],65536)
            self.assertEqual(s['usefulWriteBytes'],32768)
            self.assertEqual(s['lineRequests'],8192)
            self.assertEqual(s['fetchBytes'],64*fills)
            self.assertEqual(s['writebackBytesIfDrained'],64*fills)
        self.assertEqual([e['fills'] for e in cases['packed']['trace']],[1,1,1,1,2,2,2,2])
        self.assertEqual([e['id'] for e in cases['strided']['trace']],list(range(0,32,4)))
        self.assertEqual([e['fills'] for e in cases['strided']['trace']],list(range(1,9)))

    def test_cache_boundary(self):
        self.assertEqual(c.lines(48),(0,))
        self.assertEqual(c.lines(49),(0,1))
        self.assertEqual(c.lines(64),(1,))
        _,s = c.run(c.fleet(1),offset=60,capacity=1)
        self.assertEqual(s['trace'][0]['writeAllocate'],[0,1])
        self.assertEqual((s['fills'],s['uniqueLines'],s['dirtyEvictions'],s['dirtyAtEnd']),(4,2,1,1))
        for capacity,want in [(3,16),(4,4)]:
            _,s = c.run(c.fleet(4),order='phase',capacity=capacity)
            self.assertEqual(s['fills'],want)
        cache = c.Cache(2)
        self.assertEqual([cache.access(k,False) for k in [0,1,0,2,0,1]],
                         [False,False,True,False,True,False])
        self.assertEqual(cache.dirty_evictions,0)

    def test_input_errors(self):
        for opts in [dict(order='unknown'),dict(layout='tight'),dict(capacity=0),
                     dict(width=0),dict(keep=-1),dict(offset=-1)]:
            with self.assertRaises(ValueError):
                c.run(c.fleet(2),**opts)
        with self.assertRaises(ValueError):
            c.run(())


if __name__=='__main__':
    unittest.main()
