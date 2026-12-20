"""Boundary and counterexample checks for the toy stool."""
import json
import unittest

import seat175 as m


class TestActivities(unittest.TestCase):
    def test_toggle_counts_are_not_pairs_of_intentions(self):
        r=m.report()
        s=r['single']
        self.assertEqual((s['threeToggles'],s['twentyToggles']),(8,1_048_576))
        self.assertEqual([o['mask'] for o in s['options']],list(range(8)))
        self.assertEqual(s['options'][0]['active'],[])
        self.assertTrue(all(o['allowed'] for o in s['options']))
        self.assertEqual([o['mask'] for o in s['options'] if not o['blocksReading']],[0,1])
        self.assertEqual(r['orderedPairs'],9)
        self.assertEqual(m.toggle_count(0),1)
        for n in (-1,True,1.5):
            self.assertRaises(ValueError,m.toggle_count,n)

    def test_independent_channel_constraints(self):
        self.assertFalse(m.conflicts(m.TOGGLES))
        self.assertEqual(m.conflicts(('read','drink')),['right'])
        self.assertEqual(m.conflicts(('read','watch')),['gaze'])
        self.assertFalse(m.conflicts(('read','sit')))
        self.assertEqual(m.conflicts((*m.TOGGLES,'read')),['right','gaze'])
        self.assertEqual(m.intersection(('sit','read')),
                         dict(posture=['sit'],left=['book'],right=['book'],gaze=['book']))
        self.assertRaises(ValueError,m.intersection,('jump',))

    def test_direct_addition_fails_without_changing_grips(self):
        self.assertFalse(m.frame('blocked',59)['rejected'])
        for t in (60,120,150,m.END):
            f=m.frame('blocked',t)
            self.assertTrue(f['rejected'])
            self.assertEqual(f['active'],list(m.TOGGLES))
            self.assertEqual(f['held'],['free','cup'])
            self.assertEqual(f['conflictIfAdded'],['right','gaze'])
            self.assertEqual(f['gazeCm'],list(m.TV))

    def test_stopping_an_action_precedes_freeing_the_hand(self):
        def at(t):
            return m.frame('switch',t)
        self.assertEqual(at(59)['active'],['sit','drink','watch'])
        self.assertEqual(at(60)['drop'],['drink','watch'])
        self.assertEqual(at(60)['active'],['sit'])
        self.assertEqual(at(60)['conflictIfAdded'],[])
        self.assertEqual(at(89)['held'],['free','cup'])
        self.assertEqual(at(90)['cupCm'],list(m.CUP_DOWN))
        self.assertEqual(at(90)['held'],['free','free'])
        self.assertEqual(at(119)['held'],['free','free'])
        self.assertEqual(at(120)['held'],['book','book'])
        self.assertEqual(at(120)['bookCm'],list(m.BOOK_DOWN))
        self.assertEqual(at(149)['active'],['sit'])
        self.assertEqual(at(150)['active'],['sit','read'])
        self.assertEqual(m.report()['single']['phaseStart'],
                         dict(watch=0,put=60,reach=90,lift=120,read=150))

    def test_continuous_grip_targets(self):
        prev=None
        for t in range(m.END+1):
            f=m.frame('switch',t)
            self.assertTrue(f['seatUsed'])
            self.assertFalse(m.conflicts(f['active']))
            if 'cup' in f['held']:
                self.assertEqual(f['handsCm'][1],f['cupCm'])
            if t>=90:
                self.assertEqual(f['cupCm'],list(m.CUP_DOWN))
            if t>=120:
                for i,dx in enumerate((-14,14)):
                    self.assertEqual(f['handsCm'][i],[f['bookCm'][0]+dx,*f['bookCm'][1:]])
            if t>=150:
                self.assertEqual(f['bookCm'],f['gazeCm'])
            if prev:
                for a,b in zip(prev['handsCm'],f['handsCm']):
                    self.assertLess(max(abs(u-v) for u,v in zip(a,b)),2.1)
            prev=f


class TestSeat(unittest.TestCase):
    def test_intentions_and_capacity(self):
        combos=m.pairs()
        self.assertEqual(len({(v['a'],v['b']) for v in combos}),9)
        self.assertEqual([sum(p['seats']==k for p in combos) for k in range(3)],[4,4,1])
        self.assertEqual([v for v in combos if v['seats']>1],[dict(a='sit',b='sit',seats=2)])
        for i in m.PEOPLE:
            self.assertEqual(m.choose(m.NEEDS[i]),'sit')
            self.assertEqual(m.choose(m.NEEDS[i],False),'drink')
        self.assertEqual(m.choose([5,5,5]),'sit')
        self.assertEqual(m.choose([9,0,7],False),'stretch')
        self.assertEqual(m.choose([9,0,0],False),'wait')

    def test_unsafe_overlap_is_a_failure(self):
        hits=[t for t in range(m.END+1) if m.frame('unsafe',t)['conflict']]
        self.assertEqual(hits,list(range(120,180)))
        f=m.frame('unsafe',120)
        self.assertEqual(f['positionCm'],[[0,0,0],[0,0,0]])
        self.assertEqual(f['occupants'],[0,1])
        self.assertEqual(f['owners'],[-1,-1])
        self.assertIsNone(m.report()['trials']['unsafe']['completed'])

    def test_reservation_is_not_occupancy(self):
        a=m.frame('reserve',0)
        self.assertEqual(a['xCm'],[-120,240])
        self.assertEqual(a['request'],[0,0])
        self.assertEqual(a['owners'],[0,-1])
        self.assertEqual(a['denied'],[False,True])
        self.assertEqual(a['waitingFor'],[-1,0])
        self.assertEqual(m.frame('reserve',59)['occupants'],[])
        for t in (60,179):
            self.assertEqual(m.frame('reserve',t)['occupants'],[0])
        b=m.frame('reserve',180)
        self.assertEqual(b['actions'],['leave','walk'])
        self.assertEqual(b['owners'],[1,-1])
        self.assertEqual(b['occupants'],[])
        self.assertEqual(m.frame('reserve',300)['occupants'],[1])
        self.assertEqual(m.frame('reserve',420)['owners'],[-1,-1])

    def test_retry_satisfies_other_needs(self):
        for t,mode,needs in [(0,'drink',[9,5,3]),(59,'drink',[9,5,3]),(60,'stretch',[9,0,3]),
                             (119,'stretch',[9,0,3]),(120,'wait',[9,0,0]),(179,'wait',[9,0,0]),
                             (180,'walk',[9,0,0]),(300,'sit',[9,0,0]),(420,'leave',[0,0,0])]:
            f=m.frame('retry',t)
            self.assertEqual(f['actions'][1],mode)
            self.assertEqual(f['needs'][1],needs)
        self.assertEqual(m.frame('reserve',420)['needs'][1],[0,5,3])
        self.assertEqual(m.frame('retry',0)['waitingFor'],[-1,-1])

    def test_the_rule_changes_who_gets_to_sit_first(self):
        r=m.report()['trials']
        self.assertEqual(r['retry']['initialCm'],r['urgent']['initialCm'])
        self.assertEqual(r['retry']['sit'],[60,300])
        self.assertEqual(r['urgent']['sit'],[300,120])
        self.assertEqual(m.frame('urgent',240)['actions'],['walk','leave'])
        tie=m.frame('tie',0)
        self.assertEqual(abs(tie['xCm'][0]),abs(tie['xCm'][1]))
        self.assertEqual(tie['owners'][0],0)

    def test_cancel_releases_on_the_turn(self):
        for case in ('cancel','leak'):
            self.assertEqual(m.frame(case,29)['velocityCmPerTick'][0],2)
            self.assertEqual(m.frame(case,30)['velocityCmPerTick'][0],-2)
            self.assertEqual(m.frame(case,30)['xCm'][0],-60)
        self.assertEqual(m.frame('cancel',30)['owners'],[-1,-1])
        self.assertEqual(m.frame('cancel',59)['owners'],[-1,-1])
        self.assertEqual(m.frame('cancel',60)['owners'],[1,-1])
        self.assertEqual(m.frame('cancel',180)['occupants'],[1])
        bad=m.frame('leak',m.END)
        self.assertTrue(bad['stale'])
        self.assertFalse(bad['deadlock'])
        self.assertEqual(bad['waitingFor'],[-1,0])
        self.assertEqual(bad['occupants'],[])

    def test_two_resources_and_lock_order(self):
        f=m.frame('deadlock',29)
        self.assertEqual(f['owners'],[0,1])
        self.assertFalse(f['deadlock'])
        for t in (30,60,m.END):
            f=m.frame('deadlock',t)
            self.assertTrue(f['deadlock'])
            self.assertEqual(f['waitingFor'],[1,0])
            self.assertEqual(f['owners'],[0,1])
            self.assertEqual(f['xCm'],list(m.HOME))
        for t,owners in [(0,[0,-1]),(30,[0,0]),(209,[0,0]),(210,[1,-1]),
                         (240,[1,1]),(479,[1,1]),(480,[-1,-1])]:
            self.assertEqual(m.frame('ordered',t)['owners'],owners)
        self.assertEqual(m.report()['trials']['ordered']['sit'],[90,360])

    def test_every_physical_tick(self):
        for case in m.PAIR_CASES:
            prev=None
            for t in range(m.END+1):
                f=m.frame(case,t)
                self.assertEqual(f['tick'],t)
                if prev:
                    self.assertEqual(f['xCm'],[a+b for a,b in zip(prev['xCm'],prev['velocityCmPerTick'])])
                self.assertTrue(all(abs(v)<=2 for v in f['velocityCmPerTick']))
                for i in f['occupants']:
                    self.assertEqual(f['xCm'][i],0)
                if case!='unsafe':
                    self.assertLessEqual(len(f['occupants']),1)
                    self.assertGreaterEqual(f['xCm'][1]-f['xCm'][0],120)
                    for i,mode in enumerate(f['actions']):
                        if mode in ('walk','sit'):
                            self.assertEqual(f['owners'][0],i)
                            if f['bookRequired']:
                                self.assertEqual(f['owners'][1],i)
                if not f['bookRequired']:
                    self.assertEqual(f['owners'][1],-1)
                self.assertEqual(f['deadlock'],case=='deadlock' and t>=30)
                self.assertEqual(f['stale'],case=='leak' and t>=30)
                prev=f

    def test_report_and_snapshot_isolation(self):
        r=m.report()
        self.assertEqual(json.loads(json.dumps(r)),r)
        f=m.frame('reserve',0)
        f['needs'][0][0]=0
        f['owners'][0]=1
        self.assertEqual(m.frame('reserve',0)['needs'][0][0],8)
        self.assertEqual(m.report(),r)
        r['trials']['retry']['finalOwners'][0]=1
        self.assertEqual(m.report()['trials']['retry']['finalOwners'],[-1,-1])
        for args in [('retry',True),('retry',.5),('retry',-1),('retry',601),('other',0)]:
            self.assertRaises(ValueError,m.frame,*args)


if __name__=='__main__':
    unittest.main()
