"""Regression cases for the two hand lesson and reuse of earlier capture."""
from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch
import json

import film111 as film
import verify111 as verify

score=film.score


class Film(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job=film.prepare()
        cls.rows,cls.fresh,cls.links=score.split()
        cls.plan=film.read(film.lock111.PLAN)
        cls.cues=score.validate(cls.rows,cls.plan)

    def test_reuse(self):
        pilot=list(film.pilot.pilot())
        self.assertEqual(len(self.rows),944)
        self.assertEqual(len(self.fresh),877)
        self.assertEqual(self.job[0],verify.KEY)
        self.assertEqual(self.job[2],json.loads(json.dumps(self.job[2])))
        new=[]
        for shot,(kind,index) in zip(self.rows,self.links,strict=True):
            if kind=='take':
                new.append(index)
            self.assertEqual(shot,(pilot if kind=='pilot' else self.fresh)[index])
        self.assertEqual(new,list(range(len(self.fresh))))

    def test_independent_hand_return(self):
        for cue in (2,3,34,43,44):
            self.assertTrue(all(t['wristGap']<1e-5 for t in self.cues[cue]))
            self.assertGreater(len({r['detail'] for r in self.cues[cue]}),50)
        self.assertGreater(self.cues[7][0]['wristGap'],15.99)
        self.assertTrue(all(t['rail']==18 for t in self.cues[38]))
        self.assertEqual(self.cues[38][0]['group'],'slide')
        self.assertLess(self.cues[40][-1]['wristGap'],1e-5)

    def test_reject_swapped_takes(self):
        data=deepcopy(self.rows)
        end=next(t for t in data if t['id']==38)
        end['group']='play'
        with self.assertRaises(AssertionError):
            score.validate(data,self.plan)

    def test_reject_hidden_hand(self):
        data=deepcopy(self.rows)
        data[0]['detail']=(500.,-18.,33.,25.,32.,56.)
        with self.assertRaises(AssertionError):
            score.validate(data,self.plan)

    def test_reject_translated_wrist(self):
        data=deepcopy(self.rows)
        data[0]['leftWrist']=(10.,11.,12.)
        with self.assertRaises(AssertionError):
            score.validate(data,self.plan)

    def test_every_cue_at_small_scale(self):
        chosen=verify.select(self.rows)
        self.assertEqual(len(chosen),80)
        self.assertEqual({self.rows[i]['id'] for i in chosen},set(range(1,45))-set(score.GAME))
        for t in self.cues.values():
            self.assertTrue(all(self.rows.index(x) in chosen for x in (t[0],t[-1])))

    def test_existing_job(self):
        with patch.object(film,'prepare',return_value=self.job),patch.object(film,'vacant',return_value=False):
            with self.assertRaises(ValueError):
                film.once(self.job[0])

    def test_wrong_identity(self):
        with patch.object(film,'prepare',return_value=self.job):
            with self.assertRaises(ValueError):
                film.once('0'*16)

    def test_excluded(self):
        with patch.object(film.queue,'sibling_exists',return_value=True):
            with self.assertRaises(ValueError):
                film.scope()
