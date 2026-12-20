import unittest
from unittest.mock import patch, Mock

import catalog_voice as v
from voice112 import recording as job


class VoiceTest(unittest.TestCase):
    def test_target(self):
        self.assertEqual(job.n,112)
        self.assertEqual(job.source,v.P/'trials/112-voice-source-v1.json')
        self.assertEqual(job.lock.PLAN,v.P/'plans/112.json')
        self.assertTrue({'assembly106','paired103','paired106'}.issubset(job.priority))

    def test_bad_key(self):
        with patch.object(v,'sha',return_value='a'*64):
            with self.assertRaises(ValueError):
                job.sources('b'*64)

    def test_excluded(self):
        for sibling,numbers in [(True,[112]),(False,[111])]:
            with patch.object(v.queue,'sibling_exists',return_value=sibling), \
                 patch.object(v.queue,'scope_check',return_value=numbers),patch.object(v,'read',return_value={}):
                with self.assertRaises(ValueError):
                    job.scope()

    def test_changed_trial(self):
        with patch.object(job,'sources',return_value={'count':1,'observation':'a','plan':'p','trial':'z','bridge':'b'}), \
             patch.object(job,'clean'),patch.object(job.lock,'digest',side_effect=['p','t']), \
             patch.object(job.lock,'documents',return_value={job.lock.PLAN:dict(
                 n=112,status='locked',visualStudy='a',lines=[{}]),job.lock.TRIAL:{}}):
            with self.assertRaisesRegex(ValueError,'pilot evidence'):
                job.check('key')

    def test_old_session(self):
        with patch.object(v.base,'session',return_value='next'):
            with self.assertRaises(RuntimeError):
                job.clear(Mock(),'old')

    def test_early_session_or_busy(self):
        with patch.object(job,'clear',return_value=True):
            for mode in ('running','waiting-for-current-worker'):
                with patch.object(v,'read',return_value={'mode':mode}):
                    self.assertEqual(job.acknowledged(Mock(),1,v.time.monotonic()+20),
                                     mode=='waiting-for-current-worker')
        with patch.object(job,'clear',return_value=False):
            self.assertFalse(job.acknowledged(Mock(),1,v.time.monotonic()+20))

    def test_duplicate_ticket(self):
        wait=Mock()
        wait.exists.return_value=True
        with patch.object(job,'check',return_value=({},{})), patch.object(v,'disk'), \
             patch.object(v,'guard'),patch.object(v.base,'session'),patch.object(job,'wait',wait):
            with self.assertRaisesRegex(FileExistsError,'current narration'):
                job.once('key')

    def test_interruption_before_lock(self):
        with patch.object(v.base,'ARCHIVE') as copy,patch.object(v.base,'digest',return_value=v.base.ENGINE), \
             patch.object(v.restore103,'bind'),patch.object(job,'clean'),patch.object(job,'sources',return_value={}), \
             patch.object(v,'read',return_value={'mode':'waiting-for-current-worker'}), \
             patch.object(job,'clear',return_value=True),patch.object(v.base,'create') as create, \
             patch.object(v.narrate,'run') as render:
            g=Mock()
            g.busy_reason.return_value='External renderer'
            with self.assertRaisesRegex(RuntimeError,'Resource status changed'):
                job.start('key',{},{},g,1)
            create.assert_not_called()
            render.assert_not_called()
