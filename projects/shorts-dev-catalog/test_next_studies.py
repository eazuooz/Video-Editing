from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch
import next_studies as jobs


class Collection(TestCase):
    def test_targets(self):
        self.assertEqual(len(jobs.TASKS), 8)
        self.assertEqual(len({jobs.receipt(k) for k in jobs.TASKS}),8)
        self.assertEqual(len(set(jobs.MEDIA.values())), 4)
        self.assertFalse(set(jobs.MEDIA).intersection(jobs.queue.external))
        self.assertFalse(set(jobs.PILOTS).intersection(jobs.queue.external))
        for n, clip in jobs.MEDIA.items():
            self.assertEqual(jobs.candidate(n)['id'],clip)
        self.assertTrue(jobs.read(jobs.SCOUT)['newSources']['115']['alternateGame'])

    def test_previous_work_has_priority(self):
        with patch.object(jobs.assembly,'WAIT') as before, patch.object(jobs.studies,'WAIT') as active, \
             patch.object(jobs.studies,'idle',return_value=True) as free:
            before.exists.return_value = True
            active.exists.return_value = False
            self.assertFalse(jobs.ready(Mock()))
            before.exists.return_value = False
            active.exists.return_value = True
            self.assertFalse(jobs.ready(Mock()))
            active.exists.return_value = False
            self.assertTrue(jobs.ready(Mock()))
            free.return_value=False
            self.assertFalse(jobs.ready(Mock()))

    def test_partial_never_means_restart(self):
        with TemporaryDirectory(dir=jobs.D/'temp') as folder:
            root=Path(folder)
            with patch.multiple(jobs, Q=root/'review', W=root/'work'):
                for task in jobs.TASKS:
                    marker=jobs.receipt(task)
                    marker.parent.mkdir(parents=True,exist_ok=True)
                    self.assertFalse(jobs.started(task))
                    marker.touch()
                    self.assertTrue(jobs.started(task))

    def test_dont_refetch_earlier_media(self):
        with TemporaryDirectory(dir=jobs.D/'temp') as folder:
            root=Path(folder)
            with patch.object(jobs,'D',root),patch.object(jobs,'reserve') as reserve:
                (root/'game'/'test').mkdir(parents=True)
                for n,k in [(111,'test'),(118,'missing')]:
                    with self.assertRaises(ValueError):
                        jobs.original(n,{'id':k})
                reserve.assert_not_called()

    def test_new_source_cannot_replace_other_title(self):
        with TemporaryDirectory(dir=jobs.D/'temp') as folder:
            root=Path(folder)
            path=root/'game'/'test'
            path.mkdir(parents=True)
            data={'id':'test','title':'unrelated'}
            jobs.store(path/'evidence.json', data)
            with patch.object(jobs,'D',root):
                with self.assertRaises(AssertionError):
                    jobs.original(111,dict(data,title='expected'))

    def test_silent_video_required(self):
        with TemporaryDirectory(dir=jobs.D/'temp') as folder:
            root=Path(folder)
            path=root/'game'/'test'
            path.mkdir(parents=True)
            data=dict(id='test',url='local',license='test',author='example',title='sample',
                      probe={'streams':[{'codec_type':'video','width':1920,'height':1080},
                                        {'codec_type':'audio'}]})
            jobs.store(path/'evidence.json', data)
            with patch.object(jobs,'D',root):
                with self.assertRaises(ValueError):
                    jobs.original(111,data)
