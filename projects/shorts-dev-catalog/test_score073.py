import math
import unittest
import score073 as s
import pennant073 as p

class ViewTest(unittest.TestCase):
    def test_joint_pose(self):
        for phase in (0,s.PHASE,.5,1.7):
            v,tri,b,m=s.skin(phase,1.)
            for j,z in v.items():
                self.assertLess(math.dist(z,p.pose(phase)[0][j]),1.e-7)
                self.assertEqual(z,s.shifted(b[j],m[j]))
                if j<7:self.assertEqual(z,b[j])
            self.assertEqual(tri,p.pose(phase)[1])
    def test_gap(self):
        ring=s.boundary()
        # The two inner edges are 0.94 apart only in the bind pose.
        v,_,_,_=s.skin(s.PHASE,1.)
        alpha=(.54-p.HEIGHT)/.54
        for k,x in ((2,4),(4,5)):
            actual=p.lerp(v[14+k],v[21+k],alpha)
            self.assertLess(math.dist(ring[x],actual),1.e-9)
        self.assertGreater(ring[5][0]-ring[4][0],.94)
        self.assertTrue(all(abs(v[1]-p.HEIGHT)<1.e-6 for v in ring))
        self.assertTrue(any(abs(v[2])>.01 for v in ring))
    def test_mesh_groups(self):
        g=p.parts(s.PHASE)
        self.assertEqual([len(part['indices'])for part in g],[36,18,18])
        self.assertGreater(min(q[0] for q in g[2]['coords']),0)
        self.assertLess(max(q[0] for q in g[1]['coords']),0)
    def test_frame_costs(self):
        for i,mode in [(19,p.clock(starts=(4,4,4,4))),(66,p.clock()),(71,p.clock(base=11))]:
            t=s.pose(i,30)['stats']
            self.assertEqual(t[:12],mode['cpu'])
            self.assertEqual(t[-1],mode['peak'])
    def test_fall(self):
        y=[s.pose(6,i)['faces'][361]for i in (0,10,20)]
        self.assertGreater(y[0],y[1])
        self.assertAlmostEqual(y[0]-y[2],4*(y[0]-y[1]))
    def test_one_tail(self):
        def diff(i):
            a,b=(s.pose(i,t)['faces']for t in (0,60))
            return [a[k]!=b[k] for k in (0,360,540)]
        self.assertEqual(diff(48),[False,True,True])
        self.assertEqual(diff(57),[False,True,False])
    def test_rigid_not_deformed(self):
        def own_edge(k,t):
            x=s.pose(74,t)['faces'][k:k+360]
            return [round(y-x[2],6) for y in x[2::10]]
        self.assertEqual(own_edge(360,0),own_edge(360,14))
        self.assertNotEqual(own_edge(0,0),own_edge(0,14))
    def test_hull(self):
        coords=p.parts(s.PHASE)[0]['coords']
        edges={(a,b)for f in s.hull()for a,b in s.combinations(f,2)}
        self.assertTrue(any(coords[a][0]*coords[b][0]<0 and max(coords[a][1],coords[b][1])<.186 for a,b in edges))
    def test_probes(self):
        self.assertEqual(set(s.VIEWS),{i for i in range(1,89) if i not in {1,2,11,12,25,26,44,45,58,59,72,73}})
        self.assertEqual(len(list(s.testposes())),630)
        for row in s.testposes():
            for k,step in [('things',9),('lines',8),('faces',10),('marks',3)]:
                self.assertEqual(len(row[k])%step,0)
                self.assertTrue(all(math.isfinite(x) for x in row[k]))
if __name__=='__main__':unittest.main()
