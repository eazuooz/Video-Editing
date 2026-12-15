import unittest
from dataclasses import replace
from puddle064 import Pipeline, budget, compare, height, frame_state


class Warmup(unittest.TestCase):
    def test_identical_effect(self):
        cases=compare()
        self.assertEqual(cases['first_use'].frame_ms,28)
        self.assertEqual(cases['preloaded'].frame_ms,10)
        self.assertEqual(cases['first_use'].missed,1)
        self.assertEqual(cases['repeat'].missed,0)
        self.assertEqual(cases['first_use'].preparation_ms,18)
        self.assertEqual(cases['after_invalidation'].missed,1)
        self.assertEqual(cases['prebuilt_for_new_driver'].missed,0)

    def test_each_part_matters_in_this_model(self):
        key=Pipeline('A','one','water','blend')
        for k in ('device','driver','variant','render_state'):
            self.assertEqual(budget(replace(key,**{k:'new'}),{key}).preparation_ms,18)
        self.assertEqual(budget(key,{key}).preparation_ms,0)

    def test_deadline(self):
        key=Pipeline('A','one','water','blend')
        self.assertEqual(budget(key,(),setup_ms=10,hz=50).missed,0)
        self.assertEqual(budget(key,(),setup_ms=10.1,hz=50).missed,1)
        self.assertEqual(budget(key,(),setup_ms=30.1,hz=50).missed,2)
        self.assertRaises(ValueError,budget,key,(),hz=0)
        self.assertRaises(ValueError,budget,key,(),draw_ms=float('nan'))

    def test_same_pictures_different_deadlines(self):
        for i in range(60):
            self.assertEqual(frame_state(i,0),frame_state(i,1))
        self.assertTrue(frame_state(60,1)['waiting'])
        self.assertEqual(frame_state(60,1)['visible'],59)
        self.assertEqual(frame_state(60,1)['dropletY'],frame_state(59,0)['dropletY'])
        for i in range(60,180):
            self.assertEqual(frame_state(i,0)['radius'],frame_state(i+1,1)['radius'])
        self.assertFalse(frame_state(61,1)['falling'])
        self.assertAlmostEqual(frame_state(60,0)['dropletY'],0)

    def test_ripple_symmetry(self):
        self.assertEqual(height(.1,0,-1),0)
        self.assertEqual(height(.1,0,0),0)
        self.assertNotEqual(height(.1,.2,.25),0)
        self.assertAlmostEqual(height(.1,.2,.25),height(-.2,.1,.25))
