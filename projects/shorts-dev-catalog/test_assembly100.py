"""Preview checks may advance only on exact results from this timeline."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch, Mock
import assembly100 as driver


class Intermediate(TestCase):
    def setUp(self):
        folder = TemporaryDirectory(dir=driver.W.parent/'temp')
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        gate = self.root/'gate.json'
        driver.store(gate, {'nativeImages': 3, 'gameFrames': 4, 'plan': 'checked'})
        redirect = patch.multiple(driver, ROOT=self.root, GATE=gate, P=self.root, W=self.root)
        redirect.start()
        self.addCleanup(redirect.stop)

    def test_preview_only(self):
        self.assertEqual([(s[0],s[1]) for s in driver.STEPS],
                         [('film100.py',''), ('rush100.py','--render'), ('review100.py',''),
                          ('edit100.py','mix'), ('edit100.py','preview')])
        self.assertTrue(all(driver.result(i) is None for i in range(5)))

    def test_image_count_and_gate_are_both_required(self):
        path = self.root/'capture-film100-foo-4a39bc1552e6.json'
        driver.store(path, {'inputs':{'voiceGate':driver.sha(driver.GATE)}, 'hashes':[1,2]})
        with self.assertRaises(AssertionError):
            driver.result(0)
        path.unlink()
        driver.store(path, {'inputs':{'voiceGate':'previous'}, 'hashes':[1,2,3]})
        with self.assertRaises(AssertionError):
            driver.result(0)

    def test_ambiguous_review(self):
        for version in ('a','b'):
            parent = self.root/('edition-'+version)
            parent.mkdir()
            driver.store(parent/'levels.json', {'plan':'checked','items':list(range(70))})
        with self.assertRaises(ValueError):
            driver.result(3)

    def test_reject_truncated_preview(self):
        parent = self.root/'edition-test'
        parent.mkdir()
        src = parent/'inputs.json'
        driver.store(src, {'plan':'checked'})
        driver.store(parent/'preview.json',{'inputs':driver.sha(src),'images':list(range(139))})
        with self.assertRaises(AssertionError):
            driver.result(4)

    def test_stop_before_worker(self):
        session = self.root/'session.json'
        stop = self.root/'stop'
        g = Mock()
        g.alive.return_value = True
        with patch.multiple(driver.queue, session=session, stop=stop):
            self.assertFalse(driver.permitted(g))
            driver.store(session,{'pid':1})
            self.assertTrue(driver.permitted(g))
            stop.touch()
            self.assertFalse(driver.permitted(g))

    def test_no_duplicate_on_missing_result(self):
        g = Mock()
        stamp = self.root/f'assembly-{driver.sha(driver.GATE)[:16]}-0-launch.json'
        stamp.touch()
        with patch.object(driver,'check_scope'), patch.object(driver,'permitted',return_value=True), \
             patch.object(driver.studies,'WAIT',self.root/'a'), patch.object(driver.pilots,'WAIT',self.root/'b'), \
             patch.object(driver.subprocess,'Popen') as create:
            with self.assertRaises(FileExistsError):
                driver.launch(0,g)
            create.assert_not_called()
            g.SingleWorker.return_value.close.assert_called_once()
