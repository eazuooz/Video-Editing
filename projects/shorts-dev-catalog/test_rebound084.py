import unittest
from rebound084 import HZ, UNITS, LAST, SENSOR, sparks, gate, trajectory, audit
from rewind084 import History, pack


class Rebound(unittest.TestCase):
    def test_input_and_sampling(self):
        report = audit()
        self.assertEqual(report['checkpoints'], [0, 120])
        self.assertEqual(report['hit'],57)
        self.assertEqual(report['height']-report['chordHeight'],.75)
        self.assertEqual(report['lowerLaunchHit'],-1)
        self.assertLess(report['packed'],report['full'])
        self.assertEqual(report['full'],181*5*4)

    def test_rewind_contact_and_restore(self):
        log = History(pack(list(trajectory())))
        self.assertEqual(log.at(HZ)[:2], SENSOR)
        self.assertEqual(log.at(HZ)[3], 0)
        self.assertEqual(log.at(0)[3], 6*UNITS)
        self.assertEqual(log.at(2*HZ)[2:4], (0,0))
        self.assertEqual(log.at(2*HZ),log.at(LAST))
        self.assertEqual(gate(98,log.at(98)[4]), 1.)
        self.assertEqual(gate(56,log.at(56)[4]), 0.)
        self.assertEqual(log.at(56)[4],-1)
        self.assertEqual(log.at(57)[4],57)
        self.assertEqual(log.at(30)[3],-log.at(90)[3])

    def test_decoration_has_no_saved_position(self):
        original = list(trajectory())
        self.assertEqual(sparks(56,-1),())
        self.assertEqual(sparks(85,57),())
        scene = sparks(64,57)
        self.assertEqual(len(scene),12)
        self.assertNotEqual(scene,sparks(64,57,seed=9))
        for i,row in enumerate(original):
            sparks(i,row[-1])
        self.assertEqual(sparks(64,57),scene)
        self.assertEqual(list(trajectory()),original)
