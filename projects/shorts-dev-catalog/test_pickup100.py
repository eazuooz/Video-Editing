import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import wave
import pickup100 as p
from series import D,A,read,store,sha

class Pickup(unittest.TestCase):
    def test_selection(self):
        spec=read(p.LISTEN)
        self.assertEqual(p.CHANGES,[14,40,47,54,69])
        self.assertEqual(p.CHANGES,list(map(int,spec['lines'])))
        self.assertFalse(spec['acceptedRaw'])

    def test_heard_bytes(self):
        # Exercise the listener against the exact recording with the same 250 ms gaps.
        # Keep these test files separate from the monitor and production records.
        spec=read(p.LISTEN)
        old=read(p.narrate.proofpath(100,spec['priorPlan']))
        key=spec['voice'][:20]
        with tempfile.TemporaryDirectory(dir=D/'temp') as temp:
            base=Path(temp)
            data=dict(plan=spec['priorPlan'],voice=spec['voice'])
            monitor=base/('monitor-'+key)
            monitor.mkdir()
            path=monitor/'line-monitor.wav'
            with wave.open(str(path),'wb') as f:
                f.setparams((1,2,24000,0,'NONE','not compressed'))
                for item in old['items']:
                    if item['id']>1:f.writeframes(bytes(12000))
                    with wave.open(str(A/'100'/item['file']),'rb') as src:
                        f.writeframes(src.readframes(src.getnframes()))
            self.assertEqual(sha(path),spec['expectedMonitor'])
            inputs=monitor/'inputs.json'
            store(inputs,dict(data,segments=list(range(70)),monitor=sha(path),starts=spec['starts'],betweenTakes=6000))
            audit=base/('blind-'+key)/'audit.json'
            store(audit,dict(data,items=old['items']))
            with patch.object(p,'BASE',base),patch.object(p.narrate,'verify',return_value=old):
                result=p.evidence(spec)
                self.assertEqual(result['monitor'],sha(inputs))
                self.assertEqual(result['audit'],sha(audit))
                self.assertRaises(AssertionError,p.evidence,dict(spec,monitorSlices=spec['monitorSlices'][:-1]))
                self.assertRaises(AssertionError,p.evidence,dict(spec,expectedMonitor='wrong'))
                self.assertRaises(AssertionError,p.evidence,dict(spec,priorPlan='wrong'))

if __name__=='__main__':
    unittest.main()
