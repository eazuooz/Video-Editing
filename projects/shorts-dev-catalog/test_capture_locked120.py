"""Read-only checks and mocked failures. Never reserve or start Unity."""
from contextlib import nullcontext
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import capture_studies as original
import capture_locked120 as locked


class LockedTokens(unittest.TestCase):
    def test_private_driver_and_actual_bindings(self):
        other = locked._driver
        self.assertIsNot(original,other)
        self.assertIsNot(original.fresh,other.fresh)
        self.assertIs(locked.binding.studies,original)
        for fn in ('prepare','capture','ready','inventory'):
            self.assertEqual(getattr(original,fn).__code__,getattr(other,fn).__code__)
        with self.assertRaisesRegex(ValueError,'token120-lesson-v3.json'):
            original.fresh(120)
        # Skip the approved speaker WAV. The capture score and lesson use only
        # text metadata, file hashes, engine installation and asset checks.
        with (patch.object(locked.binding,'voice_profile',return_value={}),
              patch.object(other,'reserve') as reserve,patch.object(other,'guard') as guard):
            key,spec = locked.inspect()
            self.assertEqual(key,'517564e5f9f8e124')
            self.assertEqual(spec['source']['capture_studies.py'],locked.PINS[locked.SOURCE])
            self.assertEqual(spec['settings']['.jsonl'],
                             'c2f6a6cb03d334fc924d7161df3f7b05c51e2efa4d6953bbe2288a3d52da051c')
            self.assertEqual((spec['count'],spec['entry'][3]),(746,2))
            reserve.assert_not_called()
            guard.assert_not_called()

    def test_no_pilot_or_other_episode_capture(self):
        with patch.object(locked._driver,'capture') as run:
            for n,key in ((118,locked.KEY),(True,locked.KEY),(120.0,locked.KEY),
                          (120,locked.PILOT[-16:]),(120,locked.KEY.upper()),(120,'stale')):
                with self.assertRaises(ValueError):
                    locked.capture(n,key)
            run.assert_not_called()

    def test_other_token_names_always_stop(self):
        record = dict(n=120,planSha=locked.LOCK[0],pilotSha=locked.LOCK[1],
                      trial=locked.LOCK[2],story=locked.binding.tokens.DRAFT)
        entries = {p:[q for q in p.iterdir() if q.name.startswith('token120-')]
                   for p in (locked.W,locked.ROOT)}
        for root in (locked.W,locked.ROOT):
            for name in ['token120-worker.json','token120-child.json','token120-lesson-v3.json.bak',
                         'Token120-lesson-v3.json',locked.PILOT+'-retry.json',locked.PILOT+'-worker.json',
                         'token120-'+locked.KEY,'token120-'+locked.KEY+'-attempt.json',
                         'token120-'+locked.KEY+'-exit.json','token120-'+locked.KEY+'.log']:
                def listed(path):
                    return iter(entries[path]+([path/name] if path==root else []))
                with (self.subTest(root=root,name=name),patch.object(Path,'iterdir',listed),
                      patch.object(locked.binding,'inspect_locked',return_value=record),
                      self.assertRaisesRegex(ValueError,'existing launch')):
                    locked.fresh(120)

    def test_changed_reuse_or_late_attempt_never_writes(self):
        driver = locked._driver
        g = SimpleNamespace(LEASE=SimpleNamespace(exists=lambda:False),busy_reason=lambda:None)
        proposal = (locked.KEY,{},None,{'00000.png':'original'})
        cache = json.dumps(dict(unityGiCache=str(locked.D/'cache')))
        for changed in (True,False):
            with (patch.object(driver,'prepare',return_value=proposal),patch.object(driver,'guard',return_value=g),
                  patch.object(driver,'fresh',side_effect=[None,ValueError('late attempt')]) as fresh,
                  patch.object(Path,'glob',return_value=[]),patch.object(Path,'exists',return_value=False),
                  patch.object(driver,'reserve',return_value=nullcontext()),patch.object(driver,'ready'),
                  patch.object(driver,'read',return_value={}),patch.object(driver,'save_new') as save,
                  patch.object(driver,'sha',return_value='changed' if changed else 'original'),
                  patch.object(driver.subprocess,'check_output',return_value=cache),
                  patch.object(driver.subprocess,'Popen') as launch):
                with self.assertRaisesRegex(ValueError,'Changed reuse' if changed else 'late attempt'):
                    locked.capture(120,locked.KEY)
                self.assertEqual(fresh.call_count,1 if changed else 2)
                save.assert_not_called()
                launch.assert_not_called()

    def test_link_requires_regular_unshared_file_and_exact_sha(self):
        info = locked.LINK.lstat()
        for mode,attr,links in [(0o040755,0,1),(info.st_mode,1024,1),(info.st_mode,0,2)]:
            altered = SimpleNamespace(st_mode=mode,st_file_attributes=attr,st_nlink=links)
            with (patch.object(Path,'lstat',return_value=altered),
                  self.assertRaisesRegex(ValueError,'shared entry')):
                locked.exact(locked.LINK)
        with (patch.object(locked,'LINK_SHA','0'*64),patch.object(locked.binding,'inspect_locked') as verify,
              self.assertRaisesRegex(ValueError,'lock receipt')):
            locked.fresh(120)
        verify.assert_not_called()
        with (patch.object(locked.binding,'inspect_locked',return_value=dict(n=120,planSha='x',pilotSha='y',trial='z')),
              self.assertRaisesRegex(ValueError,'Changed 120 binding')):
            locked.fresh(120)
        with (patch.object(locked.binding,'inspect_locked',side_effect=ValueError('bad lock')),
              self.assertRaisesRegex(ValueError,'bad lock')):
            locked.fresh(120)

    def test_shared_worker_or_wait_stops_before_lease(self):
        driver = locked._driver
        g = SimpleNamespace(LEASE=SimpleNamespace(exists=lambda:False),busy_reason=lambda:None)
        for pattern in ('*worker.json','*-wait.json'):
            with (patch.object(driver,'prepare',return_value=(locked.KEY,{},None,{})),
                  patch.object(driver,'fresh') as check,patch.object(driver,'guard',return_value=g),
                  patch.object(Path,'glob',lambda path,mask:[path/'conflict'] if mask==pattern else []),
                  patch.object(driver,'reserve') as reserve,patch.object(driver.subprocess,'Popen') as launch):
                with self.assertRaisesRegex(ValueError,'Busy'):
                    locked.capture(120,locked.KEY)
                check.assert_called_once_with(120)
                reserve.assert_not_called()
                launch.assert_not_called()


if __name__=='__main__':
    unittest.main()
