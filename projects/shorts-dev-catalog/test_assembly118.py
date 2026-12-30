"""Read-only CPU tests on the selected WAVs, word timing, and existing text receipts."""
from copy import deepcopy
from unittest import TestCase, main
from unittest.mock import Mock, patch

import assembly118 as a


class DeskEdition(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job,cls.rows,cls.pcm = a.clock.build(a.voice_cut118.selection())
        cls.assembly = a.Assembly()

    def test_actual_selection_and_text_proofs(self):
        a._sources()
        a._selection(self.job,self.rows,self.pcm)
        self.assertEqual(len(a.PROGRAMS),len(set(a.PROGRAMS)))
        self.assertTrue(all((a.P/k).is_file() for k in a.PROGRAMS))
        self.assertEqual([self.job[k] for k in ('samples48','frames','gameFrames','engineFrames')],
                         [6011520,7515,520,6995])
        with patch.object(a.view.Image,'open',side_effect=AssertionError('No image reads')):
            plan = a.view._validate(self.job)
            a.view.layout(plan)
            routes,bank = a.view.resolve()
            self.assertEqual((len(routes),len(bank)),(3721,906))
            log = a.game._records(plan)
            rows = a.game.index(self.job,plan,log)
            self.assertEqual(len(rows),520)
            self.assertNotIn(('G1',a.game.cover_row(plan,log)['pts']),rows)
        for change in (dict(frames=7516),dict(sourceAudio=True),dict(audit='other')):
            self.assertRaises(ValueError,a._selection,dict(self.job,**change),self.rows,self.pcm)
        v,report,edits = self.rows
        self.assertRaises(ValueError,a._selection,self.job,(v,report,dict(edits,s18=b'other')),self.pcm)

    def test_measured_caption_limits(self):
        sub,en = a.captions(self.job)
        self.assertEqual(len(sub),67)
        self.assertFalse(en['holds'])
        for s,c in zip(sub,self.job['cues'],strict=True):
            self.assertEqual((s['start'],s['end'],s['ko']),(c['captionStart'],c['captionEnd'],c['ko']))
            self.assertLessEqual(len(s['en']),min(36,(s['end']-s['start'])*18//60))
        self.assertEqual(sub[-1]['end'],7511)
        self.assertLess(sub[2]['end'],sub[3]['start'])
        for i,phrase in ((4,'new dots'),(20,'3-cell'),(37,'120 bytes'),(47,'Two cells'),
                         (54,'right'),(55,'13'),(61,'Eight new'),(67,'New dots')):
            self.assertIn(phrase,sub[i-1]['en'])
        for bad in (dict(ko='세 점'),dict(captionStart=270),dict(captionEnd=355)):
            job = deepcopy(self.job)
            job['cues'][3].update(bad)
            self.assertRaises(ValueError,a.captions,job)
        with patch.dict(a.SHORT,{67:'a'*36}):
            self.assertRaisesRegex(ValueError,'English',a.captions,self.job)

    def test_gloss_only_on_word_without_overwriting_flashback(self):
        composer = object.__new__(a.Composer)
        composer._cues = self.job['cues']
        stack = Mock()
        with patch.object(a.view.Composer,'pair',return_value=stack),patch.object(a.ImageDraw,'Draw'), \
             patch.object(a.edit,'text',return_value=41) as draw:
            for i,hit in ((4,274),(67,7437)):
                c = self.job['cues'][i-1]
                self.assertEqual(c['anchorFrame'],hit)
                self.assertEqual(a.clarification(c,hit-1),())
                composer._current = i
                draw.reset_mock()
                stack.reset_mock()
                self.assertIs(composer.pair(hit),stack)
                self.assertEqual(draw.call_args.args[3],a.NOTE)
                self.assertEqual(draw.call_args.args[2],365 if i==4 else 1430)
                if i==4:
                    stack.paste.assert_called_once_with('black',a.HEAD)
                    self.assertEqual(draw.call_args_list[0].args[3],a.view.PROMPTS[4])
                else:
                    stack.paste.assert_not_called()
                    self.assertEqual(draw.call_count,1)
                    self.assertTrue(a.view.PANEL[-1]+23<1430<1480-23)
                self.assertTrue(a.clarification(c,c['start']+c['count']-1))
                self.assertRaises(ValueError,a.clarification,dict(c,spokenKo='세 점만'),hit)
        for c in self.job['cues']:
            if c['id'] not in (4,67):
                self.assertFalse(a.clarification(c,c['anchorFrame']))

    def test_preview_includes_predicates_and_d12_overlap(self):
        frames = self.assembly.samples(self.job)
        self.assertEqual(frames,sorted(set(frames)))
        self.assertEqual((frames[0],frames[-1]),(0,7514))
        for c in self.job['cues']:
            self.assertIn(c['anchorFrame'],frames)
            if c['id'] in (32,35):
                self.assertTrue({c['resultFrame']-1,c['resultFrame']}<=set(frames))
            if c['id'] in (31,34,38):
                reveal = c['start']+c['clockFrames'].index(60)
                self.assertTrue({reveal-1,reveal}<=set(frames))
            if c['id']==50:
                seen = [c['clockFrames'][f-c['start']] for f in frames if c['start']<=f<c['start']+c['count']]
                self.assertTrue({11,17,43,56}<=set(seen))
        self.assertTrue({29,273,274,7436,7437}<=set(frames))

    def test_evidence_and_guarded_editor(self):
        owner = a.Assembly()
        with patch.object(a,'disk'),patch.object(a.voice,'scope'),patch.object(a.sound,'_policy'), \
             patch.object(a,'sha',side_effect=lambda p:a.sound.MUSIC if p==a.sound.M else original(p)), \
             patch.object(a.voice_cut118,'selection') as selection, \
             patch.object(a.clock,'build',return_value=(self.job,self.rows,self.pcm)), \
             patch.object(a.shared.Assembly,'resource') as reserve,patch.object(a.game,'prepare') as prepare, \
             patch.object(a.game,'Reader') as reader,patch.object(a.sound,'mix') as mix:
            bundle = owner.inputs()
            pin,meta,job,rows,_,qa,media,dest = bundle
            self.assertEqual(pin,a.digest(a.encode(meta)))
            self.assertEqual((qa,media,dest),a._paths(pin))
            self.assertEqual(meta['pointGloss']['frames'],[274,7437])
            self.assertEqual(meta['clock'],a.CLOCK)
            evidence = dict(owner.evidence(bundle))
            self.assertEqual(a.digest(evidence[qa/'inputs.json']),pin)
            self.assertEqual(a.digest(evidence[qa/'english.json']),meta['english'])
            self.assertEqual(evidence[qa/'s18-words.json'],rows[2]['s18'])
            selection.assert_called_once_with()
            with self.assertRaises(ValueError),owner.editor(job,rows):
                self.fail()
            prepare.assert_not_called()
            self.assertRaises(ValueError,owner.mix,(*bundle[:-1],media))
            mix.assert_not_called()
            reserve.assert_not_called()
            owner._phase = 'preview-118'
            with patch.object(owner,'owned') as owned,patch.object(a,'Composer',side_effect=ValueError('guide')):
                with self.assertRaisesRegex(ValueError,'guide'),owner.editor(job,rows):
                    self.fail()
                owned.assert_called_with('preview-118')
                reader.return_value.close.assert_called_once_with()

    def test_no_wrong_episode_or_resource(self):
        self.assertRaises(ValueError,a.Assembly,117)
        self.assertRaises(ValueError,a._paths,'a'*20)
        self.assertRaises(ValueError,a._paths,'../'+'a'*61)
        with patch.object(a.voice,'scope',side_effect=ValueError('scope')), \
             patch.object(a.shared.Assembly,'resource') as reserve:
            with self.assertRaisesRegex(ValueError,'scope'),self.assembly.resource('mix-118'):
                self.fail()
            reserve.assert_not_called()


original = a.sha

if __name__=='__main__':
    main()
