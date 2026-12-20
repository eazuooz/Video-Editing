"""CPU-only command and provenance checks. No file writes, encoders or workers."""
from pathlib import Path
from unittest.mock import Mock, mock_open, patch
import sys
import unittest

import paired103_bt709 as b


class PairTags(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder=Path('example edition')
        cls.master=cls.folder/'unchanged audio.m4a'
        cls.runner=b.sha(b.DRIVER)
        cls.preview='a'*64
        cls.pins=b.read(b.STUDY)['programs']

    def test_original_study_and_six_steps_preserved(self):
        self.assertEqual(b.sha(b.STUDY),b.TEACHING)
        self.assertEqual(b.STEPS,b.paired103.STEPS)
        self.assertEqual(len(b.STEPS),6)
        self.assertEqual(b.STEPS[0],('edit103_terms.py','encoded.json'))
        self.assertTrue(all(b.sha(b.P/name)==sha for name,sha in self.pins.items()))
        self.assertIs(b.checked,b.paired103.checked)
        self.assertIs(b.check_result,b.paired103.check_result)
        self.assertIs(b.allowed,b.paired103.allowed)
        with patch.object(b.paired103,'sources',return_value=self.pins) as check:
            self.assertIs(b.sources(self.runner),self.pins)
            with self.assertRaises(ValueError):
                b.sources('changed')
            with patch.object(b,'TEACHING','changed'),self.assertRaises(ValueError):
                b.sources(self.runner)
            check.assert_called_once()

    def test_only_metadata_differs_from_reviewed_command(self):
        args=b.encode_args(self.folder,self.master)
        self.assertEqual(args.count('-bsf:v'),2)
        self.assertEqual(args.count(b.VUI),2)
        self.assertEqual(b.VUI,'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1')
        self.assertEqual(b.FRAME,'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
        k=args.index('-filter_complex')+1
        self.assertEqual(args[k].count(b.FRAME),1)
        self.assertIn('format=yuv420p,setsar=1,'+b.FRAME+',split=2',args[k])
        args[k]=args[k].replace(b.FRAME+',','')
        for name in ('clean','captioned'):
            j=args.index(str(self.folder/(name+'.mp4')))
            self.assertEqual(args[j-2:j],['-bsf:v',b.VUI])
            del args[j-2:j]
        self.assertEqual(args,b.original_args(self.folder,self.master))

    def test_rejects_double_tagging_missing_output_and_filter_drift(self):
        args=b.original_args(self.folder,self.master)
        graph=args.index('-filter_complex')+1
        for index,value in ((graph,args[graph].replace('setsar=1','setsar=2')),
                            (-1,'different.mp4'),(args.index('copy'),'aac'),
                            (args.index('bt709'),'unknown'),(args.index('libx264'),'hevc')):
            changed=args.copy()
            changed[index]=value
            with patch.object(b,'original_args',return_value=changed),self.assertRaises(ValueError):
                b.encode_args(self.folder,self.master)
        tagged=b.encode_args(self.folder,self.master)
        with patch.object(b,'original_args',return_value=tagged),self.assertRaises(ValueError):
            b.encode_args(self.folder,self.master)

    def test_policy_binds_both_programs_and_review(self):
        doc=b.policy(self.runner,self.preview,self.pins)
        self.assertEqual(doc['runner'],b.sha(b.P/'paired103_bt709.py'))
        self.assertEqual(doc['test'],b.sha(b.TEST))
        self.assertEqual(doc['review'],self.preview)
        self.assertEqual(doc['teachingSource'],b.sha(b.STUDY))
        self.assertEqual(doc['editor'],b.sha(b.P/'edit103_terms.py'))
        self.assertEqual(doc['outputs'],['clean','captioned'])
        self.assertEqual((doc['bitstreamFilter'],doc['frameFilter']),(b.VUI,b.FRAME))

    def test_clean_start_checks_old_and_new_receipts(self):
        qa=Mock()
        with patch.object(b.paired103,'clean_start') as old:
            for receipt,logs in ((True,[]),(False,['prior.bt709.log'])):
                qa.__truediv__=Mock(return_value=Mock(exists=lambda:receipt))
                qa.glob.return_value=logs
                with self.assertRaises(FileExistsError):
                    b.clean_start(qa,self.folder)
            self.assertEqual(old.call_count,2)

    def test_driver_child_keeps_original_cli_and_restores_imports(self):
        argv=sys.argv
        qa=Path('example review')
        policy=b.policy(self.runner,self.preview,self.pins)
        stage=dict(step=0,source=self.pins['edit103_terms.py'],runner=self.runner,
                   review=self.preview,policy='policy')
        def digest(p):
            return {b.DRIVER:self.runner,b.TEST:policy['test'],qa/b.START:'policy'}[p] if p.name!='edit103_terms.py.start.json' else 'first'
        def cli(path,run_name):
            from edit103 import encode_args
            self.assertIs(encode_args,b.encode_args)
            self.assertEqual(sys.argv,[str(b.P/'edit103_terms.py'),'encode'])
            self.assertEqual(path,sys.argv[0])
            self.assertEqual(run_name,'__main__')
            raise RuntimeError('test child exit')
        with (patch.object(b,'sources',return_value=self.pins),
              patch.object(b,'checked') as checked,patch.object(Path,'glob',return_value=[qa]),
              patch.object(Path,'is_file',return_value=True),patch.object(Path,'exists',return_value=False),
              patch.object(b,'read',side_effect=lambda p:policy if p.name==b.START else stage),
              patch.object(b,'sha',side_effect=digest),patch.object(b.runpy,'run_path',side_effect=cli) as entry):
            with self.assertRaises(AssertionError):
                b.encode_child(self.preview,'wrong')
            with patch.dict(stage,runner='wrong'),self.assertRaises(AssertionError):
                b.encode_child(self.preview,'first')
            entry.assert_not_called()
            with self.assertRaisesRegex(RuntimeError,'test child exit'):
                b.encode_child(self.preview,'first')
            checked.assert_called_with(qa,self.preview)
            entry.assert_called_once()
        self.assertIs(b.edit103.encode_args,b.original_args)
        self.assertIs(sys.argv,argv)

    def exercise_launch(self,index,fail=False):
        qa=Path('example review')
        name,proof=b.STEPS[index]
        opened=mock_open()
        worker,g=Mock(),Mock()
        doc=b.policy(self.runner,self.preview,self.pins)
        with (patch.object(b,'policy',return_value=doc),patch.object(b,'clean_start') as clean,
              patch.object(b,'record') as record,patch.object(b,'read',return_value=doc),
              patch.object(b,'sha',return_value='digest'),patch.object(b,'check_result') as result,
              patch.object(Path,'open',opened),patch.object(Path,'exists',return_value=False),
              patch.object(b.subprocess,'Popen') as popen,patch('builtins.print')):
            popen.return_value.wait.return_value=1 if fail else 0
            def launch():
                b.launch(qa,self.folder,index,self.runner,self.preview,self.pins,g,worker)
            if fail:
                with self.assertRaises(RuntimeError):
                    launch()
                result.assert_not_called()
                self.assertIn(b'RuntimeError',opened().write.call_args.args[0])
            else:
                launch()
                result.assert_called_once_with(qa,self.folder,index)
            opened.assert_any_call('xb',buffering=0)
            workers=popen.call_args
            self.assertIs(workers.kwargs['stdout'],opened())
            self.assertEqual(workers.kwargs['stderr'],b.subprocess.STDOUT)
            worker.update.assert_called_with(child=None)
            stage,fields=record.call_args.args
            self.assertEqual(stage,qa/(name+'.start.json'))
            self.assertEqual(fields['source'],self.pins[name])
            self.assertEqual(fields['log'],name+'.bt709.log')
            self.assertEqual(fields['runner'],self.runner)
            self.assertEqual(fields['review'],self.preview)
            if index==0:
                clean.assert_called_once()
                self.assertEqual(record.call_args_list[0].args,(qa/b.START,doc))
                self.assertEqual(workers.args[0][-4:],[b.DRIVER,'--encode-child',self.preview,'digest'])
            else:
                clean.assert_not_called()
                self.assertEqual(workers.args[0][-1],b.P/name)

    def test_each_child_gets_its_own_exclusive_log(self):
        for index in range(len(b.STEPS)):
            with self.subTest(stage=index):
                self.exercise_launch(index)

    def test_nonzero_exit_retained_in_corresponding_log(self):
        self.exercise_launch(0,True)


if __name__=='__main__':
    unittest.main()
