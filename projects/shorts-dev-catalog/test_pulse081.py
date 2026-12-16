import unittest

import numpy as np

import pulse081 as pulse
from sound081 import events
from score081 import LIVE


def simulated():
    records=[]
    for i in range(1,99):
        cue=dict(id=i,start=(i-1)*100)
        if i in LIVE:
            a,b=LIVE[i]
            cue['clockFrames']=[a]*5+list(range(a,b+1))+[b]*(94-b+a)
            assert len(cue['clockFrames'])==100
        records.append(cue)
    return dict(cues=records,frames=9800,soundEvents=list(map(list,events(records))))


class Sync(unittest.TestCase):
    def test_live_contacts_and_beats(self):
        data=simulated()
        fx,expr=pulse.sync(data)
        positions={}
        for sample,sound,i,f in data['soundEvents']:
            self.assertEqual((100*(i-1)+5+f-LIVE[i][0])*800,sample)
            positions.setdefault(i,[]).append((sound,f))
            self.assertGreater(np.max(abs(fx[sample:sample+1600])),.02)
        self.assertEqual(positions[29],[('tick',0),('tick',30),('tick',60)])
        self.assertEqual(positions[70],[('clap',90)])
        self.assertEqual(positions[86],[('tick',90),('clap',120)])
        self.assertEqual(positions[95],[('tick',60),('tick',90)])
        self.assertEqual(positions[98],[('tick',60),('clap',90)])
        self.assertEqual(len(positions),len(LIVE))
        self.assertEqual(expr.count('min('),len(LIVE))

    def test_changed_event_or_hold_in_run(self):
        for changed in (True,False):
            v=simulated()
            if changed:v['soundEvents'][0][0]+=1
            else:v['cues'][5]['clockFrames'][12]-=1
            with self.assertRaises(AssertionError):pulse.sync(v)
