"""Small CPU-only tests for the watershed, no files or graphics."""
from collections import deque
from itertools import combinations
import json
import unittest

import atlas138 as m


def distance_by_relaxation(start,goal,cells,levels):
    # Independent shortest-path check without the production heap or predecessors.
    distances={start:0}
    for _ in cells:
        old=distances.copy()
        for a,cost in old.items():
            for b in cells:
                if m.d2(a,b)==1:
                    via=cost+1+max(levels[a],levels[b])
                    distances[b]=min(via,distances.get(b,via))
        if old==distances:
            break
    return distances[goal]


class Atlas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world=m.build()
        cls.sites=cls.world['sites']
        cls.owner=cls.world['warped']['owner']

    def test_sample_budget_and_closed_distance_threshold(self):
        attempts=self.world['attempts']
        self.assertEqual([a['cell'] for a in attempts if a['accepted']],self.sites)
        self.assertEqual([a['distance2'] for a in attempts if not a['accepted']],[20,10])
        self.assertEqual(len(attempts),7)
        self.assertEqual(min(m.d2(i,j) for i,j in combinations(self.sites,2)),25)
        self.assertFalse(m.accept([0],0)['accepted'])
        self.assertFalse(m.accept([0],4)['accepted'])
        self.assertTrue(m.accept([0],3+4*m.W)['accepted'])
        self.assertEqual(m.accept([0,2],1)['nearest'],0)
        with self.assertRaises(ValueError):
            m.scatter(m.Stream(332),limit=6)

    def test_distance_tie_and_moving_probe(self):
        w=self.world
        self.assertEqual(w['straight']['ties'],[[10,[0,4]]])
        self.assertEqual(w['straight']['owner'][10],0)
        self.assertEqual(m.nearest(self.sites,154,w['phase'],29),(2,[2]))
        self.assertEqual(m.nearest(self.sites,154,w['phase'],30),(0,[0,2]))
        self.assertEqual(m.nearest(self.sites,154,w['phase'],31),(0,[0]))
        self.assertEqual(m.query(154,w['phase']),[8*m.SCALE,7*m.SCALE])
        self.assertEqual(m.nearest(self.sites,92,w['phase'],60),(0,[0,2,4]))
        self.assertEqual(len(w['changed']),29)
        self.assertEqual([len(w[k]['borders']) for k in ('straight','warped')],[52,59])
        self.assertEqual(m.partition(self.sites,w['phase'],0),w['straight'])
        with self.assertRaises(ValueError):
            m.query(1,w['phase'],61)
        with self.assertRaises(ValueError):
            m.partition([1,1])

    def test_edges_exclude_diagonals_and_wrap(self):
        self.assertEqual(set(m.neighbours(0)),{1,m.W})
        self.assertNotIn(m.W,m.neighbours(m.W-1))
        board=[2]*m.COUNT
        board[0]=0
        board[m.W+1]=1
        self.assertEqual(m.adjacency(board),[[0,2],[1,2]])
        board[-1]=0
        self.assertFalse(m.connected([0,m.W+1,2],board))
        with self.assertRaises(ValueError):
            m.plan([0,m.W+1,2],board)
        for k in range(61):
            snap=m.frame(315+k,self.world)
            self.assertEqual(snap['bend'],k)
            self.assertTrue(m.connected(self.sites,snap['owner']))
            self.assertEqual(snap['borders'],m.borders(snap['owner']))
            self.assertTrue(all(m.d2(a,b)==1 for a,b in snap['borders']))

    def test_contradiction_then_backtrack(self):
        z=self.world['zones']
        self.assertEqual([e['action'] for e in z['events'][:4]],['place','blocked','undo','place'])
        self.assertEqual(z['events'][1]['zone'],1)
        self.assertEqual(z['events'][1]['options'],[])
        self.assertEqual(z['events'][2]['zones'],[None]*5)
        self.assertEqual(z['solution'],['meadow','marsh','marsh','pine','pine'])
        self.assertEqual(z['solution'][self.owner[m.SPRING]],'marsh')
        self.assertTrue(all(z['solution'][i]!=z['solution'][j] for i,j in self.world['edges']))
        dead=m.solve(4,list(combinations(range(4),2)),0)
        self.assertIsNone(dead['solution'])
        self.assertEqual(dead['events'][-1]['zones'],[None]*4)

    def test_all_candidates_before_selection(self):
        places=self.world['places']
        self.assertEqual([p['kind'] for p in places],['camp','boss','treasure','travel'])
        self.assertEqual([p['site'] for p in places],[4,0,2,1])
        self.assertEqual([p['candidates'] for p in places],[[4],[0,1,3],[2],[1,3]])
        camp,boss,treasure,travel=[p['cell'] for p in places]
        self.assertEqual(camp,min(self.sites,key=lambda c:m.d2(c,0)))
        self.assertEqual(places[1]['candidates'],[i for i,c in enumerate(self.sites) if m.d2(c,camp)>=100])
        self.assertGreaterEqual(m.d2(boss,treasure),64)
        self.assertNotIn(travel,[camp,boss,treasure])
        with self.assertRaisesRegex(ValueError,'boss'):
            m.markers([0,1,2,3],m.Stream(0))

    def test_trees_portals_and_actual_reachability(self):
        layout=self.world['layout']
        self.assertEqual(len(layout['links']),4)
        self.assertEqual(len(self.world['segments']),8)
        for (a,b),(i,j) in zip(layout['gates'],layout['links'],strict=True):
            self.assertEqual(m.d2(a,b),1)
            self.assertEqual([self.owner[a],self.owner[b]],[i,j])
        for j,zone in enumerate(layout['regions']):
            self.assertEqual(len(zone['links']),len(zone['nodes'])-1)
            self.assertIn(self.sites[j],zone['nodes'])
            self.assertTrue(all(self.owner[c]==j for c in zone['nodes']))
        net=self.world['network']
        self.assertEqual((len(net['edges']),net['cost']),(38,58))
        seen={self.sites[4]}
        todo=deque(seen)
        while todo:
            a=todo.popleft()
            for u,v in net['edges']:
                if a in (u,v) and u+v-a not in seen:
                    seen.add(u+v-a)
                    todo.append(u+v-a)
        self.assertTrue(set(self.sites)<=seen)
        self.assertEqual(net['reached'],list(range(5)))
        self.assertEqual(m.tree([0,1,2],[(1,2,1),(1,1,0),(1,0,2)]),[[0,1],[0,2]])
        with self.assertRaises(ValueError):
            m.tree([0,1,2],[(1,0,1)])

    def test_short_and_cheaper_paths(self):
        w=self.world
        levels=w['levels']
        for s in w['segments']:
            a,b=s['ends']
            cells={j for j,i in enumerate(self.owner) if i==s['zone']}
            for which,costs in [('short',[0]*m.COUNT),('cheap',levels)]:
                walk=s[which]
                path=walk['path']
                self.assertEqual([path[0],path[-1]],[a,b])
                self.assertEqual(walk['steps'],len(path)-1)
                self.assertTrue(set(path)<=cells)
                self.assertEqual(m.price(path[::-1],levels),walk['cost'])
                self.assertEqual(m.price(path,costs),distance_by_relaxation(a,b,cells,costs))
        f=w['segments'][w['focus']]
        self.assertEqual(f['short']['path'],list(range(154,160)))
        self.assertEqual([(f[k]['steps'],f[k]['cost']) for k in ('short','cheap')],[(5,26),(13,24)])

    def test_path_edge_cases(self):
        flat=[0]*m.COUNT
        self.assertEqual(m.route(3,3,[3],flat),dict(path=[3],steps=0,cost=0))
        self.assertEqual(m.route(0,22,[0,1,21,22],flat)['path'],[0,1,22])
        with self.assertRaises(ValueError):
            m.route(0,22,[0,22],flat)
        with self.assertRaises(ValueError):
            m.route(0,1,[0,1],[-1]+flat[1:])
        with self.assertRaises(ValueError):
            m.price([20,21],flat)

    def test_whole_clock_and_display_order(self):
        w=self.world
        spans=m.timeline(w)
        self.assertEqual((m.HZ,spans[0]['first'],spans[-1]['last']),(60,0,1439))
        saved=json.dumps(w,sort_keys=True)
        counts=[]
        for s in spans:
            for k in range(s['first'],s['last']+1):
                r=m.frame(k,w)
                self.assertEqual((r['stage'],r['local']),(s['name'],k-s['first']))
                if s['name']=='nearest':
                    counts.append(sum(j>=0 for j in r['owner']))
                    self.assertTrue(all(min(r['owner'][a],r['owner'][b])>=0 for a,b in r['borders']))
                if r['preview'] is not None:
                    p=r['preview']
                    self.assertEqual(m.price(p['path'],w['levels']),p['cost'])
        self.assertEqual((counts[0],counts[-1]),(5,315))
        self.assertEqual(counts,sorted(counts))
        self.assertEqual(len(m.frame(14,w)['sites']),0)
        self.assertEqual(len(m.frame(15,w)['sites']),1)
        self.assertEqual(m.frame(675,w)['bossCandidates'],[0,1,3])
        self.assertEqual(len(m.frame(734,w)['places']),1)
        self.assertEqual(len(m.frame(735,w)['places']),2)
        self.assertEqual(len(m.frame(1085,w)['roads']),0)
        self.assertEqual(m.frame(1145,w)['preview']['cost'],26)
        self.assertEqual(m.frame(1253,w)['preview']['cost'],24)
        self.assertEqual(len(m.frame(1439,w)['roads']),8)
        self.assertEqual(saved,json.dumps(w,sort_keys=True))
        for k in (-1,1.5,True,1440):
            with self.assertRaises(ValueError):
                m.frame(k,w)

    def test_same_seed_same_version(self):
        self.assertEqual(self.world['seed'],'000000000000014c')
        self.assertEqual(self.world,m.restore(bytes.fromhex(self.world['seed']),m.VERSION))
        self.assertNotEqual(self.sites,m.build(333)['sites'])
        self.assertEqual(m.seed_bytes((1<<64)-1),b'\xff'*8)
        for invalid in (-1,1<<64,1.5,True):
            with self.assertRaises(ValueError):
                m.build(invalid)
        with self.assertRaises(ValueError):
            m.restore(bytes(7),m.VERSION)
        with self.assertRaises(ValueError):
            m.restore(bytes(8),'other')
        report=m.report()
        self.assertTrue(report['reproduced'])
        self.assertFalse(report['gameInternals'])
        self.assertEqual(report['sample']['tieBend'],30)
        self.assertEqual(report,json.loads(json.dumps(report,allow_nan=False)))
        self.assertLess(len(json.dumps(report)),3000)


if __name__=='__main__':
    unittest.main()
