import unittest
from unittest.mock import patch, Mock

import lab_studies as labs


class LabSchedule(unittest.TestCase):
    def test_checked_episodes(self):
        jobs = labs.jobs()
        expected = [(i,op) for i in range(119,125)
                    for op in (['clip','pilot'] if 121<=i<=123 else ['pilot'])]
        self.assertEqual([(job['n'],job['kind']) for job in jobs],expected)
        self.assertEqual(len({j['key'] for j in jobs}),9)
        self.assertEqual(sum(j['count'] for j in jobs if j['kind']=='clip'),12)

    def test_batch_tamper(self):
        with patch.object(labs,'PIN','unknown'), self.assertRaises(ValueError):
            labs.jobs()

    def test_script_change(self):
        doc = labs.read(labs.PROGRAMS)
        doc['code']['pilot123.py'] = ''
        with patch.object(labs,'read',return_value=doc), self.assertRaises(ValueError):
            labs.jobs()

    def test_skip_and_resume_order(self):
        jobs = labs.jobs()
        work = Mock()
        with patch.object(labs,'guard',return_value=work), \
             patch.object(labs.prior.earlier.assembly,'permitted',return_value=True), \
             patch.object(labs,'idle',return_value=True), \
             patch.object(labs,'seen',side_effect=lambda j:j in (jobs[2], jobs[3])), \
             patch.object(labs,'run_one') as run:
            run.side_effect=['retry']+[None]*7
            with patch.object(labs.time,'sleep') as sleep:
                labs.follow()
        self.assertEqual([c.args[0] for c in run.call_args_list], [jobs[0]]+jobs[:2]+jobs[4:])
        sleep.assert_called_once()
        work.SingleWorker.return_value.close.assert_called_once()

    def test_marker_stops_duplicates(self):
        with patch.object(labs,'marker') as fm:
            fm.return_value.exists.return_value=True
            self.assertTrue(all(labs.seen(j) for j in labs.jobs()))

    def test_stop_precludes_start(self):
        with patch.object(labs,'guard'), \
             patch.object(labs.prior.earlier.assembly,'permitted',return_value=False), \
             patch.object(labs,'run_one') as job:
            labs.follow()
        job.assert_not_called()

    def test_not_automatically_selected(self):
        job = next(j for j in labs.jobs() if j['kind']=='clip')
        report = dict(sourceRehashed=True, decoded=True, selected=False, shots=[{}]*4, humanApproved=False)
        labs.validate(job,None,report)
        for change in [dict(decoded=False),dict(sourceRehashed=False),dict(selected=True),
                       dict(humanApproved=True),dict(shots=[{}]*3)]:
            with self.assertRaises(AssertionError):
                labs.validate(job,None,dict(report,**change))

    def test_reject_visual_or_physics_warnings(self):
        job=labs.jobs()[0]
        for changes in [dict(flags=['margin']),dict(flags=[],observed=dict(flags=['joint']))]:
            with self.assertRaises(AssertionError):
                labs.validate(job,None,changes)

    def test_prior_queue_active(self):
        with patch.object(labs.prior,'WAIT') as ticket,patch.object(labs.prior.earlier,'ready') as ready:
            ticket.exists.return_value=True
            self.assertFalse(labs.idle(Mock()))
            ready.assert_not_called()
