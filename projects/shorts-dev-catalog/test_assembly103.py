"""CPU-only checks. No engine, job launch, approval, or filesystem writes."""
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import assembly103 as driver


class Review(unittest.TestCase):
    def test_source_excludes_publishing_and_encoding(self):
        self.assertEqual(driver.STEPS,(('film103.py',''),('rush103.py','--render'),
                         ('edit103.py','preview'),('edit103.py','mix'),('assembly103.py','inspection')))
        self.assertTrue(all(name in driver.PROGRAMS for name,_ in driver.STEPS))
        self.assertEqual(len(set(driver.PROGRAMS)),len(driver.PROGRAMS))

    def test_require_original_timeline_and_every_driver(self):
        pins = dict.fromkeys(driver.PROGRAMS,'digest')
        record = dict(driver.PINS,n=103,voiceGate='gate',programs=pins)
        with patch.object(driver,'sha',return_value='digest'):
            driver.check_record(record,'gate')
            for field in (*driver.PINS,'voiceGate','n'):
                with self.assertRaises(ValueError):
                    driver.check_record(dict(record,**{field:'other'}),'gate')
            for bad in (dict(pins,**{'film103.py':'old'}),
                        {k:v for k,v in pins.items() if k!='edit103.py'},
                        dict(pins,**{'../outside':'digest'})):
                with self.assertRaises(ValueError):
                    driver.check_record(dict(record,programs=bad),'gate')

    def test_partial_or_unrelated_capture(self):
        job = dict(plan='plan',scoreSha='score',engineFrames=5,nativeImages=2)
        meta = dict(plan='plan',voiceGate='gate',runner='film',timing=driver.PINS['timing'])
        data = dict(inputs=meta,config=dict(count=2,score='score'),shown=5,pixelChecks=4,
                    hashes={'00000.png':'a','00001.png':'b'},maxError=2,visualReview=False,final=False)
        with patch.object(driver,'sha',return_value='film'):
            driver.check_capture(data,'gate',job)
            for fields in (dict(hashes={'00000.png':'a'}),dict(pixelChecks=0),dict(maxError=3),
                           dict(inputs=dict(meta,voiceGate='prior')),dict(config=dict(count=2,score='old'))):
                with self.assertRaises(ValueError):
                    driver.check_capture(dict(data,**fields),'gate',job)
        with self.assertRaises(ValueError):
            driver.single(['one','two'])
        self.assertIsNone(driver.single([]))

    def test_clamped_edges_and_motion_samples(self):
        cues = [dict(id=1,count=6,start=0,edges=dict(start=0,end=4,release=6),
                     sourcePts=[1,1,2,2,3,3]),
                dict(id=27,count=61,start=6,clockFrames=list(range(61)),
                     edges=dict(start=1,end=54,release=59))]
        points = driver.samples(cues)
        self.assertEqual(points,sorted(points))
        self.assertTrue(all([1,i] in points for i in (0,2,4,5)))
        self.assertTrue(all([27,6+i] in points for i in (0,1,7,8,22,23,30,52,53,58,59,60)))
        self.assertEqual(len(points),len({tuple(v) for v in points}))
        self.assertNotIn([1,6],points)

    @unittest.skipUnless(driver.TIMING.is_file(),'Needs the reviewed 103 clock')
    def test_original_flight_and_each_voice_boundary(self):
        self.assertEqual(driver.sha(driver.TIMING),driver.PINS['timing'])
        job = driver.read(driver.TIMING)
        rows = driver.samples(job['cues'])
        self.assertEqual(len(rows),862)
        self.assertEqual({i for i,_ in rows},set(range(1,56)))
        pts = set()
        for i,f in rows:
            c = job['cues'][i-1]
            j = f-c['start']
            self.assertTrue(0<=j<c['count'])
            if 'sourcePts' in c:
                pts.add(c['sourcePts'][j])
        self.assertEqual(len(pts),315)
        for c in job['cues']:
            for j in (0,c['count']-1):
                self.assertIn([c['id'],c['start']+j],rows)


class WaitProtocol(unittest.TestCase):
    def test_post_claim_interlocks(self):
        g = Mock()
        g.alive.return_value = True
        g.LEASE = Path('lease')
        g.busy_reason.return_value = None
        present = {driver.ACTIVE,driver.queue.session}
        status = dict(mode='waiting-for-verified-inputs',job=None)
        def files(root,pattern):
            return [p for p in present if p.parent==root and p.match(pattern)]
        with patch.object(Path,'exists',lambda p:p in present), \
             patch.object(Path,'is_file',lambda p:p in present),patch.object(Path,'glob',files), \
             patch.object(driver,'read',return_value=status):
            self.assertTrue(driver.clear(g,True))
            for blocker in (driver.W/'recut100-load-wait.json',driver.W/'paired100-wait.json',
                            driver.W/'paired100-worker.json',driver.W/'sky103-worker.json',
                            driver.W/'foreign-session.json',driver.W/'worker.json',g.LEASE,
                            driver.studies.WAIT,driver.studies.earlier.WAIT,driver.queue.stop,
                            driver.R/'unity/VideoEditing/Temp/UnityLockfile'):
                present.add(blocker)
                self.assertFalse(driver.clear(g,True),blocker)
                present.remove(blocker)
            status['mode'] = 'running'
            self.assertFalse(driver.clear(g,True))
            status['mode'] = 'waiting-for-current-worker'
            status['job'] = ['still active']
            self.assertFalse(driver.clear(g,True))
            status['job'] = None
            self.assertTrue(driver.clear(g,True))
            g.busy_reason.return_value = 'other task'
            self.assertFalse(driver.clear(g,True))
            g.busy_reason.return_value = None
            g.alive.return_value = False
            self.assertFalse(driver.permitted(g))

    def test_no_second_launch_after_a_partial_step(self):
        with patch.object(driver,'check_scope'),patch.object(driver,'sha',return_value='a'), \
             patch.object(Path,'exists',lambda p:p.name.endswith('-launch.json')), \
             patch.object(driver,'write_once') as create,patch.object(driver.subprocess,'Popen') as popen:
            with self.assertRaises(FileExistsError):
                driver.launch(0,Mock(),Mock(),'manifest')
            create.assert_not_called()
            popen.assert_not_called()

    def test_competing_worker_before_launch(self):
        with patch.object(driver,'check_scope'),patch.object(driver,'sha',return_value='a'), \
             patch.object(Path,'exists',return_value=False),patch.object(driver,'result',return_value=None), \
             patch.object(driver,'clear',return_value=False),patch.object(driver,'write_once') as create, \
             patch.object(driver.subprocess,'Popen') as popen:
            self.assertFalse(driver.launch(0,Mock(),Mock(),'manifest'))
            create.assert_not_called()
            popen.assert_not_called()

    def test_cleanup_on_child_failure(self):
        g = Mock()
        wait,task = Mock(),Mock()
        g.SingleWorker.side_effect = [wait,task]
        with patch.object(driver,'guard',return_value=g),patch.object(driver,'check_scope'), \
             patch.object(driver,'permitted',return_value=True),patch.object(driver,'clear',return_value=True), \
             patch.object(driver,'launch',side_effect=RuntimeError('failed')):
            with self.assertRaises(RuntimeError):
                driver.once('fingerprint')
        task.close.assert_called_once()
        wait.close.assert_called_once()


if __name__=='__main__':
    unittest.main()
