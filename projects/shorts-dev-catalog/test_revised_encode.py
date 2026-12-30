"""Synthetic encoder checks. No job launch, media reads, writes or images."""
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import Mock, patch, call

import revised_encode as e


@contextmanager
def fixture(n):
    pin, review = '1'*64, '2'*64
    key = pin[:20]
    qa, media, dest = e.Q/str(n)/('edition-'+key), e.A/str(n)/key, e.W/(f'edition{n}-'+key)
    cues = [
        dict(id=1, ko='먼저', shot='G1', start=0, count=2, captionStart=0, captionEnd=2),
        dict(id=2, ko='실험', shot='D1', start=2, count=7, captionStart=3, captionEnd=8,
             anchorFrame=4, valueFrame=5, clockFrames=[0,0,0,0,0,1,1]),
        dict(id=3, ko='이어서', shot='G2', start=9, count=1, captionStart=9, captionEnd=10),
        dict(id=4, ko='마지막', shot='G3', start=10, count=1, captionStart=10, captionEnd=11),
    ]
    job = dict(n=n, plan=e.PINS[n], fps=60, frames=11, samples48=8790, cues=cues, gameFrames=4,
               sourceAudio=False, localReviewOnly=True)
    meta = dict(plan=job['plan'], clock='3'*64, subtitles='4'*64)
    subs = [dict(id=c['id'], ko=c['ko'], en='Example', start=c['captionStart'], end=c['captionEnd'])
            for c in cues]
    en = dict(holds=[])
    samples = [dict(n=c['captionStart'], id=c['id'], shot=c['shot'], rgb='6'*64) for c in cues]
    study = dict(n=n, edition=pin, levels='5'*64, preview='7'*64, holds=[], localReviewOnly=True,
                 humanApproved=False)
    notes = e.P/f'trials/{n}-preview-review-v1.json'
    proof = dict(pin=pin, frames=samples, levels=study['levels'], sheets={'000.png':'8'*64})
    files = {qa/'inputs.json':meta, qa/'timeline.json':job, qa/'subtitles.json':subs,
             qa/'english.json':en, notes:study, qa/'preview/proof.json':proof, qa/'levels.json':dict(aac='9'*64)}
    hashes = {qa/'inputs.json':pin, qa/'timeline.json':meta['clock'], qa/'subtitles.json':meta['subtitles'],
              qa/'levels.json':study['levels'], notes:review, qa/'preview/proof.json':study['preview'],
              qa/'preview/000.png':'8'*64, media/'master.m4a':'9'*64}
    a = Mock()
    a.inputs.return_value = (pin,meta,job,None,b'',qa,media,dest)
    a.samples.return_value = [0,3,9,10]
    a.captions.return_value = (subs,en)
    with patch.object(e, 'read', side_effect=files.__getitem__), patch.object(e, 'sha', side_effect=hashes.__getitem__):
        yield a, job, study, proof, review


class RevisedEncode(TestCase):
    def test_preflight_and_review_pins(self):
        for n in (115,116):
            with self.subTest(n=n), fixture(n) as (a,job,study,proof,review):
                self.assertEqual(list(e.inspect(a,review)), [0,3,9,10])
                a.verify.assert_called_once_with(a.inputs.return_value)
                with self.assertRaisesRegex(ValueError, 'exact screen'):
                    e.inspect(a, '0'*64)
                proof['frames'][1]['n'] = 4
                with self.assertRaisesRegex(ValueError, 'Incomplete'):
                    e.inspect(a, review)
                a.resource.assert_not_called()

    def test_held_review_and_mixed_readback_never_acquire(self):
        with fixture(115) as (a,job,study,proof,review):
            study['holds'].append('review landmark')
            with self.assertRaisesRegex(ValueError, 'Unresolved'):
                e.make(a, review)
            study['holds'].clear()
            a.verify.side_effect = ValueError('Mixed hold')
            with self.assertRaisesRegex(ValueError, 'Mixed hold'):
                e.make(a, review)
            a.resource.assert_not_called()

    def test_canonical_paths_and_prior_evidence(self):
        with fixture(116) as (a,job,study,proof,review):
            *head,qa,media,dest = a.inputs.return_value
            a.inputs.return_value = (*head,qa.resolve(),media.resolve(),dest.resolve())
            self.assertEqual(e._local(dest.resolve(),dest),dest.resolve())
            a.inputs.return_value = (*head,qa,media,dest.with_name('edition115-'+'1'*20))
            with self.assertRaisesRegex(ValueError,'edition path'):
                e.inspect(a,review)
            with patch.object(Path,'exists',autospec=True,side_effect=lambda p: p == qa/'encode-start.json'), \
                    patch.object(Path, 'is_symlink', return_value=False):
                with self.assertRaisesRegex(ValueError,'prior encoder'):
                    e._fresh(qa,dest,None)
            a.resource.assert_not_called()

    def test_game_pts_and_held_demo_states(self):
        with fixture(115) as (a,job,study,proof,review):
            reel = Mock()
            reel.pair.side_effect = lambda n: Mock(mode='RGB',size=(1080,2160))
            with patch.object(e.edit,'captioned') as captioned:
                captioned.return_value.tobytes.return_value = b'mocked'
                all_frames = list(e.stacks(job,reel,{6:sha256(b'mocked').hexdigest()}))
                captioned.assert_called_once_with(all_frames[6][2])
                self.assertEqual(len(all_frames), 11)
                self.assertEqual(reel.pair.call_args_list, [call(n) for n in range(11) if n != 6])
                self.assertIs(all_frames[5][2], all_frames[6][2])
                with self.assertRaisesRegex(ValueError, 'Different reviewed frame'):
                    list(e.stacks(job,reel,{0:'f'*64}))
            job['cues'][1]['start'] = 3
            with self.assertRaisesRegex(ValueError,'Shifted'):
                list(e.stacks(job,reel,{}))

    def test_worker_marks_child_and_closes_pipe_on_short_write(self):
        a, ticket, guard = Mock(), Mock(), Mock()
        frame = Mock()
        frame.tobytes.return_value = b'ab'
        frames = [(0, dict(id=1, shot='G1'), frame)]
        out = Mock(pid=912)
        out.stdin.write.return_value = 1
        with patch.object(e,'PIXELS',2), patch.object(e,'stacks',return_value=frames), \
                patch.object(e.subprocess,'Popen') as spawn, patch('builtins.print'):
            spawn.return_value.__enter__.return_value = out
            with self.assertRaisesRegex(ValueError,'Short frame'):
                e._stream(a,'encode-116',{},Mock(),['test-only'],{},ticket,guard)
        out.stdin.close.assert_called_once()
        guard.identity.assert_called_once_with(out.pid)
        ticket.update.assert_called_once_with(child=guard.identity.return_value)
        a.owned.assert_called_once_with('encode-116')

    def test_checked_rehashes_paired_masters_and_sidecars_without_launch(self):
        with fixture(116) as (a,job,study,proof,review):
            *head,qa,media,dest = a.inputs.return_value
            actual_sha, actual_read = e.sha, e.read
            heard = dict(input_i=-16.0, input_tp=-1.9)
            packets = 'SHA256='+'9'*64
            levels = dict(aac='9'*64, masterPackets=packets, final=heard)
            pins = {e.SOURCE:'a'*64,qa/'encode-start.json':'b'*64}
            pins.update({dest/f:'c'*64 for f in e.FILES})
            with patch.object(e,'sha',side_effect=lambda p:pins[p] if p in pins else actual_sha(p)):
                ticket = e._ticket(a.inputs.return_value,review)
                self.assertIn('-n',ticket['args'])
                self.assertEqual(ticket['args'].count('-bsf:v'),2)
                rec = {k:v for k,v in ticket.items() if k != 'args'}
                rec.update(start='b'*64,files={k:'c'*64 for k in e.FILES},dest=dest.as_posix(),
                           frames=11,samples48=8790,gameFrames=4,runs=10,localReviewOnly=True,
                           humanApproved=False,masterPackets=packets,
                           audio={k:dict(packets=packets,levels=heard) for k in e.edit.VARIANTS})
                records = {qa/'encode-start.json':ticket,qa/'encoded.json':rec,qa/'levels.json':levels}
                srts = {dest/(lang+'.srt'):e.edit.sidecar(a.captions.return_value[0],lang).encode()
                        for lang in ('ko','en')}
                with patch.object(e,'read',side_effect=lambda p:records[p] if p in records else actual_read(p)), \
                     patch.object(Path,'read_bytes',autospec=True,side_effect=srts.__getitem__), \
                     patch.object(e.subprocess,'Popen',side_effect=AssertionError('No launch')):
                    self.assertEqual(e.checked(a,review),rec)
                    srts[dest/'ko.srt'] = b'wrong'
                    with self.assertRaisesRegex(ValueError,'Changed sidecar'):
                        e.checked(a,review)
                    pins[dest/'clean.mp4'] = 'd'*64
                    with self.assertRaisesRegex(ValueError,'Changed paired masters'):
                        e.checked(a,review)


if __name__ == '__main__':
    main()
