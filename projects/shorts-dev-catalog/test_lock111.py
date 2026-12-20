"""Keep local game observations separate from model measurements."""
from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch

import lock111 as m
import voice111 as voice


class Study(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs=m.documents(m.PIN)
        cls.plan=cls.docs[m.PLAN]
        cls.source=m.read(m.P/cls.plan['candidateFile'])
        cls.log=m.read(m.D/cls.source['file'])

    def test_camera_link(self):
        bridge=self.docs[m.BRIDGE]
        self.assertEqual(m.digest(self.plan),bridge['planSha'])
        self.assertEqual(m.digest(bridge),self.docs[m.TRIAL]['pilotSha'])
        self.assertEqual(self.docs[m.TRIAL]['plan'],m.sha(m.DRAFT))
        self.assertEqual(len(bridge['experiments']),8)
        self.assertEqual(self.plan['endpoint'],dict(cue=38,view=7,group='slide',index=60,frame=91))
        self.assertEqual(self.plan['lines'][37]['shot'],'D7')
        self.assertEqual([x['id'] for x in self.plan['lines'] if x['shot']=='D6'],[2,3,29,30,31,32,34])

    def test_game_windows(self):
        self.assertEqual(len(self.plan['lines']),44)
        game=[x['id'] for x in self.plan['lines'] if x['shot'].startswith('G')]
        self.assertEqual(game,[1,33,42])
        shots=list(self.plan['gameShots'].values())
        self.assertEqual([s['frames'] for s in shots],[48,57,57])
        self.assertTrue(all(s['clip']=='_DrEjvHZS7k' and not s['sourceAudio'] for s in shots))
        self.assertTrue(all(a['end']<b['start'] for a,b in zip(shots,shots[1:])))
        self.assertEqual(self.plan['title'].count('#'),5)
        self.assertIn('이름표',shots[1]['limits'])

    def test_moved_cut(self):
        edited=deepcopy(self.log)
        edited['shots']['open']['pts'][33]+=1
        with self.assertRaises(AssertionError):
            m.cuts(self.plan,self.source,edited)

    def test_unreviewed_repeat(self):
        edited=deepcopy(self.log)
        edited['shots']['fold']['adjacentEqualCrops']=[57]
        with self.assertRaises(AssertionError):
            m.cuts(self.plan,self.source,edited)

    def test_substitution(self):
        revised=deepcopy(self.plan)
        revised['lines'][32]['shot']='D6'
        with self.assertRaises(AssertionError):
            m.cuts(revised,self.source,self.log)
        with self.assertRaises(ValueError):
            m.documents('0'*64)

    def test_no_replacing_sibling(self):
        with patch('catalog_voice.queue.sibling_exists',return_value=True):
            with self.assertRaises(ValueError):
                voice.recording.scope()

    def test_existing_recording(self):
        with patch.object(voice.recording,'scope'),patch.object(m.Path,'exists',autospec=True,side_effect=lambda path: path==m.START):
            with self.assertRaises(FileExistsError):
                voice.recording.clean()
