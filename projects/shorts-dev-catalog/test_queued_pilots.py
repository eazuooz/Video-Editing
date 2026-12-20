import unittest
from unittest.mock import patch
import tempfile
from pathlib import Path
from types import SimpleNamespace
from series import D,store
import queued_pilots as stage

class PilotQueue(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(list(stage.TASKS),[106,110])
        for i in (101,102,104,105,107,108,109,205):
            with self.assertRaises(ValueError):stage.verify(i)

    def test_stop_at_existing_attempt(self):
        with tempfile.TemporaryDirectory(dir=D/'temp') as temp:
            base=Path(temp)
            (base/'106').mkdir()
            with patch.multiple(stage,W=base,Q=base):
                self.assertFalse(stage.existing(106))
                store(base/'106/recovery106-6bbd60c4cb4633f1-attempt.json',{})
                self.assertTrue(stage.existing(106))
                (base/'attic110-3d38142f48fe6de8').mkdir()
                self.assertTrue(stage.existing(110))

    def test_no_concurrent_jobs(self):
        with tempfile.TemporaryDirectory(dir=D/'temp') as temp:
            base=Path(temp)
            control=SimpleNamespace(state=base/'step.json',session=base/'remaining98-session.json')
            clear=SimpleNamespace(busy_reason=lambda:None)
            with patch.multiple(stage,W=base,R=base,queue=control):
                store(control.session,{})
                store(control.state,dict(mode='running'))
                self.assertFalse(stage.idle(clear))
                store(control.state,dict(mode='waiting-for-verified-inputs'))
                self.assertTrue(stage.idle(clear))
                self.assertFalse(stage.idle(SimpleNamespace(busy_reason=lambda:'occupied')))
                for f in ('pickup2-100-wait.json','pickup100-wait.json','another-worker.json','other-session.json'):
                    with patch.object(stage,'W',base/f.replace('.','_')):
                        stage.W.mkdir()
                        store(stage.W/f,{})
                        self.assertFalse(stage.idle(clear))
if __name__=='__main__':unittest.main()
