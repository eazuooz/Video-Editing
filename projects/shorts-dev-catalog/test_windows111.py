from fractions import Fraction
import unittest
from unittest.mock import patch
import windows111 as c


class TestSurvey(unittest.TestCase):
    def test_candidate(self):
        x,src,folder=c.prepare(111)
        self.assertEqual(x['clip'],'_DrEjvHZS7k')
        self.assertEqual(c.sha(src),x['source'])
        self.assertFalse(x['selected'] or x['sourceAudio'])
        self.assertEqual(len(x['requests']),4)
        base=Fraction(1,30000)
        clock=c.field.clock([i*1001 for i in range(1302)],base,0)
        previous=[]
        for item in x['requests'].values():
            win=c.field.window(item,clock,previous)
            self.assertLess(win['before'][-1]*base,item['start'])
            self.assertGreaterEqual(win['pts'][0]*base,item['start'])
            self.assertLess(win['pts'][-1]*base,item['end'])
            self.assertGreaterEqual(win['after'][0]*base,item['end'])
            previous.append(item)

    def test_reject_changed_review(self):
        def changed(p):
            value=read(p)
            if p.name=='111-silent-survey-v1.json':
                value['windows']['open']['viewport'][0]=841
            return value
        read=c.read
        with patch.object(c,'read',changed):
            with self.assertRaises(ValueError):
                c.prepare(111)

    def test_scope(self):
        with self.assertRaises(ValueError):
            c.prepare(101)
