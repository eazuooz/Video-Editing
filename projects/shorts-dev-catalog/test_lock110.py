"""Read existing metadata and reject invalid inputs. No approvals, media jobs or writes."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import lock110 as lock


class BeforeVoice(unittest.TestCase):
    def test_inventory_is_only_metadata(self):
        real = Path.open
        def metadata(path,mode='r',*args,**kwargs):
            self.assertIn(mode, ('r','rb'))
            self.assertNotIn(path.suffix.lower(), {'.wav','.mp4','.jpg','.png','.fbx'})
            return real(path,mode,*args,**kwargs)
        with patch.object(Path,'open',metadata), \
             patch.object(lock.pilot,'prepare',side_effect=AssertionError), \
             patch.object(lock.pilot,'capture',side_effect=AssertionError), \
             patch.object(lock.pilot,'verify',side_effect=AssertionError), \
             patch.object(lock.select,'prepare',side_effect=AssertionError), \
             patch.object(lock,'documents',side_effect=AssertionError):
            state = lock.inventory()
        self.assertTrue(state['metadataOnly'])
        self.assertEqual(state['priorFlags'],108)
        self.assertEqual(state['lines'],59)
        self.assertEqual(state['gameFrames'],{'G1':204,'G2':360})
        self.assertEqual(state['stem'],'attic110-v2-553a5689e4706ac9')
        for path in (lock.ATTEMPT,lock.PROOF,lock.REVIEW):
            self.assertEqual(path.name in state['pending'],not path.is_file())

    def test_pinned_samples_cover_all_twelve_views(self):
        specs = list(lock.pilot.pilot())
        guide = list(lock.pilot.guide.KEYS)
        self.assertEqual(len(specs),108)
        self.assertEqual(len(guide),32)
        self.assertEqual({f"D{specs[i]['view']}" for i in guide},lock.DEMO)
        self.assertTrue({57,92,98,101,105} <= set(guide))
        job, = [j for j in lock.read(lock.P/'trials/correction-inputs-v1.json')['jobs'] if j['n']==110]
        self.assertEqual((job['key'],job['count'],job['proof']),(lock.STEM,len(specs),lock.PROOF.name))
        self.assertEqual(len(lock.SHEETS),9)
        self.assertEqual(len(lock.GUIDES),3)

    def test_v1_receipt_never_promoted(self):
        study,draft = lock._base()
        before = study['pilotReview']
        record = lock._pinned(lock.ROOT/before['path'],before['sha256'])
        self.assertEqual(len(record['flags']),108)
        with self.assertRaises(ValueError):
            lock._technical(record)
        with patch.object(lock,'REVIEW',lock.STUDY):
            with self.assertRaisesRegex(ValueError,'Incomplete V2 review'):
                lock._review(lock.STUDY_SHA,study,draft)
        with patch.object(lock,'REVIEW',lock.STORY):
            with self.assertRaisesRegex(ValueError,'Incomplete V2 review'):
                lock._review(lock.STORY_SHA,study,draft)

    def test_missing_review_fails_before_media(self):
        with patch.object(lock.select,'active'), \
             patch.object(lock,'REVIEW',lock.P/'trials/110-not-a-review-for-tests.json'), \
             patch.object(lock.pilot,'prepare',side_effect=AssertionError), \
             patch.object(lock,'source_cuts',side_effect=AssertionError):
            with self.assertRaises(FileNotFoundError):
                lock.proposal(lock.STUDY_SHA)
        with self.assertRaisesRegex(ValueError,'full review SHA'):
            lock._pinned(lock.STORY,lock.STORY_SHA[:16])
        with self.assertRaisesRegex(ValueError,'Changed'):
            lock._pinned(lock.STORY,lock.STUDY_SHA)

    def test_bilingual_mapping_and_numbering(self):
        rows = lock.read(lock.DRAFT)['lines']
        lock._lines(rows,True)
        for i,change in ((0,dict(id=True)),(1,dict(shot='G2')),(12,dict(shot='D4')),
                         (29,dict(en=' ')),(31,dict(ko=' ')),(58,dict(id=58))):
            edited = deepcopy(rows)
            edited[i].update(change)
            with self.assertRaises(ValueError):
                lock._lines(edited,True)
        with self.assertRaises(ValueError):
            lock._lines(rows[:-1],True)

    def test_draft_ranges_are_not_selections(self):
        study,draft = lock._base()
        for name,pts in lock.flight.packets().items():
            candidate = draft['gameCandidates'][name]
            self.assertFalse(candidate['confirmed'])
            scope = study['frameReview']['shots'][name]
            self.assertEqual(pts,list(range(scope['beginPts'],scope['endPts'],256)))
            self.assertTrue(all(pts[a['index']]==a['pts'] for a in scope['anchors']))
        self.assertFalse(study['selected'])
        self.assertFalse(study['continuousPlayback'])

    def test_title_can_preserve_game_tag_at_end(self):
        text = '허공에 빛줄기가 보이는 이유는 뭘까?'
        game = lock.read(lock.DRAFT)['game']
        suffix = ' #게임개발 #인디게임 #빛 #셰이더 #'+game
        lock._title(text+suffix,game)
        for invalid in (text, text+suffix+' #빛', text+suffix.replace('셰이더','빛'),
                        text*8+suffix,text+suffix+' 추가'):
            with self.assertRaises(ValueError):
                lock._title(invalid,game)

    def test_wrong_reservation_stops_before_publication(self):
        with patch.object(lock,'read',return_value={'n':106}):
            with self.assertRaisesRegex(ValueError,'isolated'):
                lock._reserved(lock.STUDY_SHA)
        with patch.object(lock,'read',side_effect=FileNotFoundError):
            with self.assertRaises(FileNotFoundError):
                lock._reserved(lock.STUDY_SHA)

    def test_dashboard_digest_and_archive(self):
        raw = lock.DRAFT.read_bytes()
        self.assertEqual(lock.serialized(json.loads(raw)),raw)
        self.assertEqual(lock.digest(lock.read(lock.DRAFT)),lock.read(lock.STUDY)['draft'])
        self.assertNotEqual(lock.ARCHIVE,lock.DRAFT)
        self.assertNotEqual(lock.PROOF.name,lock.read(lock.STUDY)['pilotReview']['path'])


if __name__=='__main__':
    unittest.main()
