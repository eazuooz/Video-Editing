import unittest
from types import SimpleNamespace
from unittest.mock import patch

import assembly103
import edit103_terms as e
import verify103_terms as v
import listen103
import contrast103
from pathlib import Path
import test_verify103 as original_checks
from series import read, sha


class Revision(unittest.TestCase):
    def test_revision_keeps_decoded_checks(self):
        source = (e.P/'verify103.py').read_text('utf8')
        self.assertEqual((e.P/'verify103_terms.py').read_text('utf8'),
            source.replace('import edit103 as e','import edit103_terms as e')
                  .replace("('source', 'edit103.py')","('source', 'edit103_terms.py')"))
        self.assertIs(listen103.verifier.e,e)
        self.assertIs(v.e.label,e.lesson103.label)
        self.assertEqual(e.source_pins()['lesson103.py'],sha(e.P/'lesson103.py'))

    def test_recorded_voice_and_windows(self):
        timeline = read(e.lesson103.TIMING)
        job = SimpleNamespace(GATE=e.GATE,root=e.root,timeline=timeline,cues=timeline['cues'],
                              plan=read(e.lesson103.PLAN),h=timeline['plan'],
                              pins=dict(voiceGate=sha(e.GATE),voice=timeline['voice'],
                                        timing=sha(e.lesson103.TIMING)))
        gate = listen103.check_voice(job)
        self.assertEqual(len(gate['mixRecheck']),35)
        self.assertEqual(len(assembly103.samples(timeline['cues'])),862)
        self.assertEqual(len(e.lesson103.checked()),14)
        self.assertIs(e.material,e.base.material)
        self.assertIs(e.compose,e.base.compose)
        self.assertIs(e.split,e.base.split)


class TermsChecks(original_checks.Masters):
    @classmethod
    def setUpClass(cls):
        engine = patch.object(original_checks,'v',v)
        engine.start()
        cls.addClassCleanup(engine.stop)
        super().setUpClass()

    def test_only_runtime_pins_can_bind_master_and_review(self):
        # All names, hashes and records here are synthetic, with no disk I/O.
        src = {'edit103_terms.py':'edit','guide103.py':'guide','score103.py':'score'}
        pins = dict(n=103,sources=src,plan='plan',voice='voice',timing='clock',voiceGate='gate')
        doc = dict(plan='plan',source='edit',annotation='guide',simulation='score',dest='local',
                   frames=1,approved=False,aac='aac',masterPackets='packet',audio={},inputs='inputs',
                   files={name:name for name in v.ENCODED})
        review = dict(preview='preview',levels='levels',inputs='inputs',holds=[])
        sub = [dict(id=1,start=0,end=1,ko='하늘',en='Sky')]
        obj = {'encoded.json':doc,'inputs.json':pins,'103-voice-gate.json':dict(timingPath='clock'),
               'preview-check.json':review,'subtitles.json':sub,'english.json':dict(holds=[])}
        sig = {'103-voice-gate.json':'gate','103.json':'plan','inputs.json':'inputs',
               'preview.json':'preview','levels.json':'levels'}
        config = dict(qa=Path('audit'),dest=Path('local'),pins=pins,h='plan',
                      timeline=dict(frames=1,voice='voice'),plan=dict(n=103,status='locked',lines=[]),
                      source_pins=lambda:src,unchanged=lambda:None,preview_check=lambda:None,
                      verify_mix=lambda:dict(final={},aac='aac'),check_pair=lambda *args:None,
                      split=lambda:sub,english_report=lambda *args:dict(holds=[]))
        with (patch.multiple(v.e,create=True,**config),
              patch.object(v,'sha',side_effect=lambda path:sig.get(path.name,path.name)),
              patch.object(v,'read',side_effect=lambda path:obj[path.name]),
              patch.object(Path,'read_text',autospec=True,side_effect=lambda p,*a:v.e.sidecar(sub,p.stem))):
            self.assertIs(v.validate_encoded(),doc)
            for data,key,bad in [(doc,'plan','stale'),(doc,'simulation','old'),(doc,'approved',True),
                                 (doc,'aac','stale'),(doc['files'],'clean.mp4','bad'),
                                 (pins,'voice','old'),(pins,'timing','old'),(pins,'voiceGate','old'),
                                 (review,'holds',[3]),(review,'levels','other')]:
                with self.subTest(key=key),patch.dict(data,{key:bad}),self.assertRaises(ValueError):
                    v.validate_encoded()

