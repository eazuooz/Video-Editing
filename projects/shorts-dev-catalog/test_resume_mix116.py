"""Inspect pinned inputs read-only. Simulate all workers, recognizers and writes."""
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import MagicMock, patch
import unittest

import resume_mix116 as r


class Resume(unittest.TestCase):
    def test_original_files_are_inspected_without_lease_or_decode(self):
        with patch.object(r, 'Wind') as wind, patch.object(r.mix, 'decode') as decode, \
                patch.object(r.subprocess, 'run') as process, patch.object(r.mix, 'save') as save:
            result = r.run()
            self.assertIn(result['status'], ('no-asr', 'needs-audit', 'sealed'))
            self.assertEqual((result['job'],result['decoded'],result['chunks']), (r.JOB,r.DECODED,16))
            for f in (wind,decode,process,save):
                f.assert_not_called()

    def test_stale_chunk_and_changed_job(self):
        original = r.sha
        for file in ('job.json', 'm015-scene.wav', 'decoded.json', r.MANIFEST.name):
            with patch.object(r,'sha',lambda p:'bad' if p.name == file else original(p)), \
                    self.assertRaises(ValueError):
                r.inspect()

    def test_strict_inventory(self):
        prepared = {'chunks','job.json','input.json'}
        result = {'asr','mix.asr-review.json','mix.asr-review.txt'}
        names = {'chunks':{s+'-scene.wav' for s in r.IDS}, 'asr':{s+'.json' for s in r.IDS}}
        with patch.object(r, '_names', lambda p:names[p.name]):
            for extra in ({'asr'}, {'mix.asr-review.json'}, {'audit.json'}, result|{'unexpected.txt'}):
                names[r.ROOT.name] = prepared | extra
                with self.assertRaises(ValueError):
                    r.state()
            for extra, status in [(set(),'no-asr'), (result,'needs-audit'), (result|{'audit.json'},'sealed')]:
                names[r.ROOT.name] = prepared | extra
                self.assertEqual(r.state(),status)
            names['asr'].remove('m008.json')
            with self.assertRaises(ValueError):
                r.state()
            names[r.ROOT.name] = prepared
            names['chunks'].add('m017-scene.wav')
            with self.assertRaises(ValueError):
                r.state()

    def test_sibling_and_orphan(self):
        proc = MagicMock(pid=-1, info={'name':'python.exe'})
        with patch.object(r, 'other_render', return_value=False) as sibling, \
                patch.object(r.psutil,'process_iter',return_value=[proc]):
            for arg in ('D:/Github/VideoEditing/projects/shorts-dev-claude/kit/mix.py',
                        'projects/shorts-dev-claude/build.sh',r.blind.RUNNER.name,'render_revisions.py'):
                proc.cmdline.return_value = [arg]
                with self.assertRaises(ValueError):
                    r.quiet()
            proc.cmdline.return_value = ['unrelated.py']
            r.quiet()
            proc.cmdline.side_effect = r.psutil.AccessDenied()
            with self.assertRaises(ValueError):
                r.quiet()
            sibling.return_value = True
            with self.assertRaises(ValueError):
                r.quiet()

    def test_verify_without_staging_any_wav(self):
        b = r.EDITION, {}, {'n':116,'samples48':4}, [], b'raw'
        audio = dict(samples48=4,decodedSamples48=4,mono24=r.mix.digest(b'abcd'))
        pins = dict(audio=audio,aac='aac',files={'captioned.mp4':'video'},driver='driver')
        monitor = dict(aac='aac',file='video',decoded=r.DECODED,pcm='pcm',pcmBytes=audio['mono24'],
                       source='driver',decodedSamples48=4,samples48=4,rate=24000)
        meta = dict(pins,manifest='pin',script='pin',monitor=monitor,chunks={'m001':'pcm'})
        rows = [dict(startSample=0,endSample=2,scene='m001')]
        with patch.object(r.mix,'paths',return_value=r.FILES), patch.object(r.mix,'inputs',return_value=pins), \
                patch.object(r.mix,'decode',return_value=(b'abcd',4)), patch.object(r.mix,'wav',return_value='pcm') as wav, \
                patch.object(r.mix,'measure',return_value=(rows,{})), patch.object(r,'sha',return_value='pin'), \
                patch.object(r,'read',return_value=monitor):
            self.assertEqual(r.validate(None,b,meta),(pins,rows,{}))
            self.assertEqual(wav.call_count,2)
            for call in wav.call_args_list:
                self.assertEqual(call.args[1:], (b'abcd',False))
            with self.assertRaises(ValueError):
                r.validate(None,b,dict(meta,chunks={'m001':'wrong'}))
            with self.assertRaises(ValueError):
                r.validate(None,('other',*b[1:]),meta)

    def harness(self, state):
        stack = ExitStack()
        self.addCleanup(stack.close)
        def mock(obj, name, value=None):
            return stack.enter_context(patch.object(obj,name,return_value=value))
        self.a = MagicMock()
        self.a.inputs.return_value = [r.EDITION,{},dict(n=116)]
        self.a.owned.return_value = None,{'token':'held'}
        mock(r,'Wind',self.a)
        mock(r.mix.voice,'scope')
        mock(r,'quiet')
        self.owner = mock(r.mix,'ownership')
        self.inspect = mock(r,'inspect',state)
        self.inventory = mock(r,'state','no-asr')
        self.process = mock(r.subprocess,'run')
        self.save = mock(r.mix,'save')
        self.proof = dict(preview='preview',copy='copy',verifier='hash')
        self.notes = dict(listenAgain=[25], files={})
        mock(r.finish,'checked',self.proof)
        mock(r,'validate',({'id':1},[],{}))
        self.after = mock(r.mix,'inputs',{'id':1})
        self.report = mock(r.mix,'report',self.notes)
        self.recheck = mock(r.mix,'run',self.notes)
        mock(r,'sha','hash')
        mock(Path,'read_text','[m001] tested\n')
        docs = {'job.json':dict(encoded='pair',monitor={}), 'decoded.json':self.proof,
                'mix.asr-review.json':dict(scenes=[dict(scene='m001',recognized='tested')])}
        mock(r,'read').side_effect = lambda p:docs[p.name]
        if state == 'no-asr':
            self.inspect.side_effect = [state]*3 + ['needs-audit']*2

    def test_exact_original_runner_then_immutable_audit(self):
        self.harness('no-asr')
        self.assertEqual(r.run(True)['listenAgain'],[25])
        self.a.resource.assert_called_once_with('asr')
        self.process.assert_called_once()
        cmd, opts = self.process.call_args
        self.assertEqual(cmd[0], [r.blind.PYTHON,'-B','-u','-X','utf8',r.blind.RUNNER,'--project',r.P.name,
                                  '--manifest',r.MANIFEST.relative_to(r.R),'--device','cuda','--model',r.blind.speech.model])
        self.assertEqual((opts['cwd'],opts['check']), (r.R,True))
        for k in ('HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE'):
            self.assertEqual(opts['env'][k],'1')
        self.save.assert_called_once_with(r.ROOT/'audit.json', self.notes)
        self.recheck.assert_called_once_with(self.a,r.DECODED,start=False)

    def test_complete_result_seals_without_inference(self):
        self.harness('needs-audit')
        r.run(True)
        self.process.assert_not_called()
        self.save.assert_called_once_with(r.ROOT/'audit.json',self.notes)
        self.recheck.assert_called_once_with(self.a,r.DECODED,start=False)

    def test_already_sealed_is_read_only(self):
        self.harness('sealed')
        r.run(True)
        self.recheck.assert_called_once_with(self.a,r.DECODED,start=False)
        self.process.assert_not_called()
        self.save.assert_not_called()

    def test_race_before_launch(self):
        self.harness('no-asr')
        self.inventory.return_value = 'needs-audit'
        with self.assertRaises(ValueError):
            r.run(True)
        self.process.assert_not_called()
        self.save.assert_not_called()

    def test_lost_lease(self):
        self.harness('no-asr')
        self.owner.side_effect = [None,ValueError('lost')]
        with self.assertRaises(ValueError):
            r.run(True)
        self.process.assert_not_called()
        self.save.assert_not_called()

    def test_changed_inputs_after_launch(self):
        self.harness('no-asr')
        self.after.return_value = {'id':2}
        with self.assertRaises(ValueError):
            r.run(True)
        self.process.assert_called_once()
        self.save.assert_not_called()

    def test_partial_output_held(self):
        self.harness('no-asr')
        self.inspect.side_effect = ['no-asr']*3 + [ValueError('partial')]
        with self.assertRaises(ValueError):
            r.run(True)
        self.process.assert_called_once()
        self.save.assert_not_called()
        self.report.assert_not_called()


if __name__ == '__main__':
    unittest.main()
