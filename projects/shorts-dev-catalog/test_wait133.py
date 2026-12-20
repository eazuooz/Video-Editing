"""Independent tick-by-tick checks for the 133 robot and finite input table."""
from itertools import product
import json
from math import radians
import unittest

import wait133 as w


def literal(taps,keep,start,slots):
    """Simple per-tick comparison for the event-driven scheduler."""
    pending,starts,outcomes = [],[],{}
    free = 32
    for k in range(max([32,*taps])+16*len(taps)+1):
        for i in list(pending):
            if k-taps[i]>keep:
                outcomes[i] = ('expired',k)
                pending.remove(i)
        edge = False
        for i,p in enumerate(taps):
            if p!=k:
                continue
            reason = ('duplicate' if edge else 'early' if p<start else
                      'busy' if k<free and not keep else 'full' if len(pending)>=slots else None)
            edge = True
            if reason:
                outcomes[i] = (reason,k)
            else:
                pending.append(i)
        if k>=free and pending:
            index = pending.pop(0)
            starts.append((index,k))
            outcomes[index] = ('used',k)
            free = k+16
    return starts,[outcomes[i] for i in range(len(taps))]


class Robot(unittest.TestCase):
    def test_release_31_32_33(self):
        for tick in range(34):
            plan = w.schedule((tick,),keep=0)
            self.assertEqual(w.summary(plan)['launches'],[tick] if tick>=32 else [])
            state = w.frame(plan,tick)
            self.assertEqual(state['pressed'],[0])
            self.assertEqual(state['ready'],tick>=32)
            self.assertEqual(state['started'],[0] if tick>=32 else [])
            self.assertEqual(state['queue'],[])
            self.assertEqual(state['rejected'],[] if tick>=32 else [dict(id=0,reason='busy')])
        self.assertEqual(w.frame('retry',29)['rejected'][0]['reason'],'busy')
        self.assertEqual(w.frame('retry',32)['started'],[1])
        self.assertEqual(w.summary('retry')['launches'],[32])

    def test_inclusive_expiration(self):
        for keep in range(33):
            for p in range(33):
                cmd, = w.schedule([p],keep=keep)['commands']
                self.assertEqual((cmd['last'],cmd['expires']),(p+keep,p+keep+1))
                if 32-p<=keep:
                    self.assertEqual((cmd['status'],cmd['at']),('used',32))
                elif keep:
                    self.assertEqual((cmd['status'],cmd['at']),('expired',p+keep+1))
                else:
                    self.assertEqual((cmd['status'],cmd['at']),('busy',p))
        self.assertEqual(w.frame('expired',31)['queue'],[dict(id=0,press=27,age=4,left=0)])
        self.assertEqual(w.frame('expired',32)['expired'],[0])
        self.assertEqual(w.frame('edge',32)['started'],[0])
        self.assertEqual(w.frame('early',32)['started'],[0])
        self.assertEqual(w.frame('early',33)['expired'],[])

    def test_gate_does_not_retime(self):
        self.assertEqual(w.summary('gate')['outcomes'],['early'])
        self.assertFalse(w.frame('gate',27)['gateOpen'])
        self.assertTrue(w.frame('gate',28)['gateOpen'])
        self.assertFalse(w.frame('gate',28)['ready'])
        self.assertEqual(w.summary('justBefore')['launches'],[])
        self.assertEqual(w.summary('justIn')['launches'],[32])
        self.assertEqual(w.summary('lateGate')['outcomes'],['early'])
        for start in (0,27,28,30,32):
            for keep in (0,4,32):
                for p in range(33):
                    result = w.schedule([p],start=start,keep=keep)
                    self.assertEqual(bool(result['rolls']),p>=max(start,32-keep))

    def test_expire_then_admit_then_dispatch(self):
        p = w.schedule([27,32],keep=4)
        r = w.frame(p,32)
        self.assertEqual((r['expired'],r['pressed'],r['started']),([0],[1],[1]))
        # At capacity a new press cannot overwrite a waiting command on its last valid tick.
        self.assertEqual(w.summary(w.schedule([28,32],keep=4))['outcomes'],['used','full'])
        self.assertEqual(w.summary('duplicate')['outcomes'],['used','duplicate'])
        self.assertEqual(w.summary('duplicate')['launches'],[32])
        self.assertEqual(w.summary('oneSlot')['outcomes'],['used','full'])
        self.assertEqual(w.summary('oneSlot')['launches'],[32])
        self.assertEqual(w.summary('twoSlots')['launches'],[32,48])
        self.assertEqual([r['wait'] for r in w.trial('twoSlots')['rolls']],[4,17])
        self.assertEqual(w.frame('twoSlots',48)['arrived'],[0])
        self.assertEqual(w.frame('twoSlots',48)['started'],[1])
        self.assertEqual(w.frame('twoSlots',48)['queue'],[])
        self.assertEqual(w.frame('twoSlots',64)['lane'],2)
        self.assertEqual(w.frame('shortQueue',36)['expired'],[1])
        self.assertEqual(w.summary('shortQueue')['launches'],[32])

    def test_roll_lock_and_slot_reuse(self):
        for keep in (16,17):
            p = w.schedule([28,31],slots=2,keep=keep)
            self.assertFalse(w.frame(p,47)['ready'])
            self.assertEqual(w.frame(p,48)['started'],[1] if keep==17 else [])
            self.assertEqual(w.frame(p,48)['expired'],[1] if keep==16 else [])
        # One pending slot cannot prevent another deliberate press after a launch.
        p = w.schedule([28,33],slots=1,keep=32)
        self.assertEqual(w.summary(p)['launches'],[32,48])
        self.assertEqual(w.frame(p,33)['queue'][0]['id'],1)
        self.assertEqual(w.summary(w.schedule([32,47,48],keep=0))['outcomes'],['used','busy','used'])

    def test_finite_table(self):
        self.assertEqual(w.TABLE,tuple(range(25,33)))
        for keep,repeat,success,exact,extra in (
                (0,False,1,1,0),(0,True,4,2,0),
                (4,False,5,5,0),(4,True,5,5,0),
                (32,False,8,8,0),(32,True,8,8,3)):
            table = w.count(keep=keep,repeat=repeat)
            self.assertEqual(table['rows'],8)
            self.assertEqual((table['anyRoll'],table['onTime'],table['extraRoll']),(success,exact,extra))
            for p,launches in zip(w.TABLE,table['launches'],strict=True):
                taps = (p,p+3) if repeat else (p,)
                self.assertEqual(launches,[k for _,k in literal(taps,keep,0,1)[0]])
        # At 25+28, a 4-tick one-slot queue still holds the first input
        # when the retry arrives. The newer input is rejected before expiry.
        self.assertEqual(w.summary(w.schedule([25,28],keep=4))['outcomes'],['expired','full'])
        self.assertEqual(w.count(keep=4,repeat=True,slots=2)['anyRoll'],8)
        self.assertEqual(w.count(keep=32,repeat=True,slots=2)['extraRoll'],8)
        self.assertEqual(w.count(keep=32,start=28)['anyRoll'],5)
        self.assertEqual(w.count(keep=4,start=30)['anyRoll'],3)
        self.assertEqual(w.count(keep=0,repeat=True)['launches'],[[],[],[],[],[32],[33],[34],[32]])
        report = w.report()
        self.assertEqual(report['startAt28']['anyRoll'],5)
        self.assertEqual([(row['anyRoll'],row['onTime'],row['extraRoll']) for row in report['twoSlotRepeats']],
                         [(8,8,0),(8,8,8)])

    def test_geometry_and_no_slip(self):
        for name in w.CASES:
            plan = w.trial(name)
            states = [w.frame(plan,t) for t in range(plan['end']+1)]
            self.assertEqual([s['tick'] for s in states if s['released']],[24])
            self.assertEqual(states[23]['phase'],'lower')
            self.assertEqual(states[24]['phase'],'open')
            self.assertEqual(states[28]['phase'],'stow')
            self.assertEqual(states[31]['phase'],'stow')
            for k,s in enumerate(states):
                x,y,z = s['body']
                self.assertAlmostEqual(y-w.RADIUS,0)
                self.assertAlmostEqual(-radians(s['wheelDegrees'])*w.RADIUS,x)
                self.assertEqual(s['stowed'],k>=32)
                self.assertEqual(s['onBelt'],k>=24)
                self.assertEqual(s['box'][0],0)
                if k<24:
                    self.assertGreater(s['box'][1]-w.BOX[1]/2,w.BELT_Y)
                else:
                    self.assertAlmostEqual(s['box'][1]-w.BOX[1]/2,w.BELT_Y)
                    self.assertAlmostEqual(s['box'][2]-w.BOX_Z,(k-24)*w.BELT_STEP)
                if k<=32:
                    self.assertEqual(x,0)
                else:
                    self.assertGreaterEqual(x,states[k-1]['body'][0])
                left,right = s['grips']
                self.assertAlmostEqual((left[0]+right[0])/2,x)
                self.assertGreaterEqual(right[0]-left[0]+1e-10,w.BOX[0]+.05)
                if k>=32:
                    self.assertAlmostEqual(left[2],z)
                self.assertLessEqual(len(s['queue']),plan['slots'])
            self.assertAlmostEqual(states[-1]['body'][0],len(plan['rolls'])*w.PITCH)
            self.assertFalse(states[-1]['queue'])
        for t,x in ((32,0),(40,.6),(48,1.2),(56,1.8),(64,2.4)):
            self.assertAlmostEqual(w.frame('twoSlots',t)['body'][0],x)

    def test_event_schedule_against_literal_clock(self):
        for keep,start,slots in product((0,1,4,16,17,32),(0,28,30,32),(1,2)):
            for edges in ((),(0,),(27,28,29),(28,31),(28,28,31,32,33),(31,32,48),
                          (27,32,32,35,38,49,64),(29,30,31,35,50,70,71)):
                p = w.schedule(edges,keep=keep,start=start,slots=slots)
                a,b = literal(edges,keep,start,slots)
                self.assertEqual([(r['id'],r['start']) for r in p['rolls']],a)
                self.assertEqual([(r['status'],r['at']) for r in p['commands']],b)
                self.assertEqual(p['end'],max([32,*edges,*[k+16 for _,k in a]]))
                self.assertTrue(all(r['wait']<=keep for r in p['rolls']))

    def test_seekable_no_future_or_mutation(self):
        for t in range(31):
            self.assertEqual(w.frame('oneSlot',t),w.frame('twoSlots',t))
        p = w.trial('twoSlots')
        a = w.frame(p,31)
        self.assertEqual(a,w.frame('twoSlots',31))
        a['queue'][0]['age'] = -1
        a['body'][0] = -1
        self.assertEqual(w.frame(p,31),w.frame('twoSlots',31))
        self.assertEqual(w.report(),json.loads(json.dumps(w.report(),allow_nan=False)))
        self.assertFalse(w.report()['measuredPlayers'])
        self.assertFalse(w.report()['gameInternals'])

    def test_validation(self):
        for args in ([False],[1.2],[-1],[3,1]):
            self.assertRaises(ValueError,w.schedule,args)
        for args in (dict(slots=0),dict(slots=3),dict(slots=True),dict(keep=-1),
                     dict(keep=1.1),dict(start=False),dict(start=-2)):
            self.assertRaises(ValueError,w.schedule,[32],**args)
        for t in (True,-1,2.5):
            self.assertRaises(ValueError,w.frame,'now',t)
        self.assertRaises(ValueError,w.trial,'other')
        self.assertRaises(ValueError,w.count,keep=4,repeat=1)


if __name__=='__main__':
    unittest.main()
