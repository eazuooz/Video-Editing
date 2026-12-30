"""Synthetic receipts and fake streams only. No files written and no encoder or decoder."""
from contextlib import contextmanager, nullcontext
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import MagicMock, Mock, patch, sentinel

import revised_finish as f
from revised_sound import MUSIC, CREDITS


def setup(n=116):
    plan = f.read(f.P/f'plans/{n}.json')
    first = [plan['gameShots'][s]['cuts'][0]['pts'][0] for s in ('G1','G2','G3')]
    if n == 116:
        first[0] = 200577*f.STEP
    cues = [
        dict(id=1, shot='G1', start=0, count=2, sourcePts=[first[0],first[0]+f.STEP],
             captionStart=1, captionEnd=2),
        dict(id=2, shot='D1', start=2, count=3, captionStart=2, captionEnd=4),
        dict(id=3, shot='G2', start=5, count=1, sourcePts=[first[1]],captionStart=5,captionEnd=6),
        dict(id=4, shot='G3', start=6, count=1, sourcePts=[first[2]],captionStart=6,captionEnd=7),
    ]
    job = dict(n=n, plan=f.PINS[n], cues=cues, samples48=5432, frames=7, gameFrames=4)
    doc = dict(n=n, plan=job['plan'], approved=False, uploaded=False, music=MUSIC,
               localReviewOnly=True, publicUseConfirmed=False, coverSourceFrame=first[0]//f.STEP+1)
    text = 'VoxCPM2 CC BY '+plan['reference']['url']+'\n'
    for slot in plan['gameShots'].values():
        text += slot['credit']['author']+' '+slot['credit']['url']+'\n'
    for lang, key in (('ko','title'),('en','titleEn')):
        doc[lang] = dict(title=plan[key], description=text+'\n'+CREDITS[lang])
    return plan, job, doc


def stats(at):
    return {k: (1-at/1000 if k=='correlation' else at/10) for k in f.METRICS}


@contextmanager
def stream_fixture(n=116, length=7, seen=None):
    plan, job, doc = setup(n)
    cover, _ = f._window(job, plan, doc['coverSourceFrame'])
    b = ('1'*64, {}, job, {}, b'', Path('qa'), Path('media'), Path('dest'))
    a = Mock()
    video = Mock(seen=seen if seen is not None else {0,1,5,6})
    a.editor.return_value = nullcontext((sentinel.reel,video))
    stacks = [(c['start']+i,c,0) for c in job['cues'] for i in range(c['count'])]
    def frames(media, count):
        for at in range(length):
            frame = Mock(pts=at)
            pixels = MagicMock()
            pixels.at = at
            frame.reformat.return_value.to_ndarray.return_value = pixels
            yield frame
    def sample(qa, at, full):
        return {f'decoded-{s}-{at:04}.jpg':'a'*64 for s in ('full','phone')}
    preview = dict.fromkeys((1,3,5,6))
    with patch.object(f.av,'open',side_effect=lambda k:nullcontext(k)), \
            patch.object(f.check,'stream_frames',side_effect=frames), \
            patch.object(f.encoder,'stacks',return_value=stacks), \
            patch.object(f,'_compare',side_effect=lambda full,*_:stats(full.at)) as compare, \
            patch.object(f,'_sample',side_effect=sample), patch.object(f,'check_clock') as clock, \
            patch.object(f.Image,'fromarray',return_value=sentinel.panel):
        yield (a,b,preview,cover), compare, clock


class Finish(TestCase):
    def test_actual_plan_and_paired_tool_pins(self):
        self.assertTrue(all(f.sha(f.P/name)==digest for name,digest in f.TOOLS.items()))
        for n in (115,116):
            with self.subTest(n=n):
                plan,job,doc = setup(n)
                self.assertEqual(f.sha(f.P/f'plans/{n}.json'), f.PINS[n])
                self.assertEqual(f.LAYOUT[n].PLAN, f.PINS[n])
                with patch.object(f,'sha',side_effect=[f.PINS[n],'2'*64]), \
                        patch.object(f,'read',side_effect=[plan,doc]):
                    _,cover,edits = f.metadata(job,'2'*64)
                self.assertEqual((cover['frame'],cover['shot'],len(edits)),(1,'G1',3))
                if n == 116:
                    self.assertEqual(cover['pts'], 51347968)
                self.assertEqual(edits[0]['endPts'],cover['pts']+f.STEP)

    def test_copy_rejects_claims_missing_sources_credits_and_title(self):
        plan,job,doc = setup(115)
        for field in ('approval','music','plan','credit','source','title'):
            bad = deepcopy(doc)
            if field=='approval':
                bad['approved'] = True
            elif field in ('music','plan'):
                bad[field] = '0'*64
            elif field=='credit':
                bad['en']['description'] += 'trailer'
            elif field=='source':
                bad['ko']['description'] = bad['ko']['description'].replace('thouchives','')
            else:
                bad['ko']['title'] = 'Other'
            with self.subTest(field=field), patch.object(f,'sha',side_effect=[f.PINS[115],'2'*64]), \
                    patch.object(f,'read',side_effect=[plan,bad]), self.assertRaises(ValueError):
                f.metadata(job,'2'*64)

    def test_wrong_game_frame_and_gap(self):
        plan,job,doc = setup()
        with self.assertRaisesRegex(ValueError,'cover'):
            f._window(job,plan,200579)
        job['cues'][0]['sourcePts'][0] -= f.STEP
        with self.assertRaisesRegex(ValueError,'window'):
            f._window(job,plan,200578)

    def test_track_byte_and_clock_match(self):
        master = b'12345678', 1024
        with patch.object(f.mixed130,'decode',return_value=master) as decode:
            result = f._sound(Path('media'), Path('dest'), 8)
            self.assertEqual(result['mono24'],sha256(master[0]).hexdigest())
            self.assertEqual(decode.call_count,3)
        for bad in [(master[0],1032), (master[0],1023), (b'87654321',1024)]:
            with self.subTest(bad=bad), patch.object(f.mixed130,'decode',side_effect=[master,master,bad]), \
                    self.assertRaises(ValueError):
                f._sound(Path('media'), Path('dest'), 8)

    def test_two_variants_cover_visibility_and_extrema(self):
        for n in (115,116):
            with self.subTest(n=n), stream_fixture(n) as (args,compare,clock):
                records,images,panel = f._decode(*args)
                self.assertIs(panel,sentinel.panel)
                self.assertEqual(len(images),8)
                self.assertEqual(clock.call_count,14)
                self.assertEqual([row.args[3] for row in compare.call_args_list],
                                 [v for k in range(7) for v in (False,k not in (0,4))])
                self.assertEqual(records['2']['visible'],2)
                self.assertEqual(records['2']['captioned']['correlation'],[.996,4])
                self.assertEqual(records['2']['clean']['error'],[.4,4])
                args[0].owned.assert_called_once_with(f'decode-{n}')

    def test_short_extra_or_wrong_seen_set(self):
        for kw in (dict(length=6),dict(length=8),dict(seen={0,1,4,6})):
            with self.subTest(kw=kw), stream_fixture(**kw) as (args,_,_), self.assertRaises(ValueError):
                f._decode(*args)

    def test_missing_camera_annotation_checks(self):
        _,job,_ = setup()
        with patch.object(f.check,'check_frame',return_value={}), patch.object(f,'check_ink') as ink:
            for cue in job['cues']:
                f._compare(MagicMock(), MagicMock(), cue, False, {})
            self.assertEqual(ink.call_count,2)

    def test_evidence_covers_every_cue_and_file(self):
        with stream_fixture() as (args,_,_):
            records,images,_ = f._decode(*args)
        _,b,preview,_ = args
        job,qa,dest = b[2],b[5],b[7]
        _,_,doc = setup()
        rec = dict(files=dict.fromkeys(f.encoder.FILES,'b'*64))
        files = {**rec['files'], 'cover.jpg':'c'*64}
        files.update({k:sha256(v).hexdigest() for k,v in f._texts(doc).items()})
        hashes = {qa/k:v for k,v in images.items()} | {dest/k:v for k,v in files.items()}
        result = dict(checks=records, images=images, files=files,
                      audio=dict(mono24='d'*64, samples48=5432, decodedSamples48=5600))
        with patch.object(Path,'iterdir',return_value=[dest/k for k in files]), \
                patch.object(Path,'resolve',lambda p:p), patch.object(f,'sha',side_effect=hashes.__getitem__):
            f._evidence(job,preview,qa,dest,rec,doc,result)
            for keys in (('checks','2'), ('checks','1','clean','error'), ('images',next(iter(images))),
                         ('files','description.en.txt')):
                bad = deepcopy(result)
                item = bad
                for key in keys[:-1]:
                    item = item[key]
                del item[keys[-1]]
                with self.subTest(keys=keys), self.assertRaises(ValueError):
                    f._evidence(job,preview,qa,dest,rec,doc,bad)
            hashes[dest/'cover.jpg'] = 'f'*64
            with self.assertRaisesRegex(ValueError,'assets'):
                f._evidence(job,preview,qa,dest,rec,doc,result)

    def test_guarded_run_and_source_swap(self):
        for changed in (False,True):
            with self.subTest(changed=changed), stream_fixture(115) as ((a,b,preview,cover),_,_):
                _,job,doc = setup(115)
                qa,dest = b[5],b[7]
                a.inputs.return_value = b
                a.resource.return_value = nullcontext()
                header = dict(n=115,cover=cover,encoded='2'*64, **f.FLAGS)
                rec = dict(files=dict.fromkeys(f.encoder.FILES,'b'*64))
                extras = {name:sha256(data).hexdigest() for name,data in f._texts(doc).items()}
                extras['cover.jpg'] = 'c'*64
                audio = dict(mono24='d'*64, samples48=job['samples48'], decodedSamples48=5600)
                hashes = {qa/'encoded.json':header['encoded'],qa/'decoded.json':'e'*64}
                hashes.update({dest/k:v for k,v in {**rec['files'], **extras}.items()})
                hashes.update({qa/f'decoded-{size}-{at:04}.jpg':'a'*64
                               for at in preview for size in ('full','phone')})
                after = dict(header,encoded='0'*64) if changed else header
                inputs = [(b,preview,rec,doc,h) for h in (header,after)]
                with patch.object(f,'_inputs',side_effect=inputs), patch.object(f,'_fresh'), \
                        patch.object(f,'sha',side_effect=hashes.__getitem__), \
                        patch.object(f,'read',return_value=header), patch.object(f,'_sound',return_value=audio), \
                        patch.object(f.encoder,'_proof',return_value=preview), \
                        patch.object(f,'metadata',return_value=(doc,cover,[])), \
                        patch.object(Path,'iterdir',return_value=[dest/k for k in rec['files']|extras]), \
                        patch.object(Path,'resolve',lambda p:p), patch.object(f.encoder,'_write') as write, \
                        patch.object(f,'_extras',return_value=extras):
                    args = (a,'1'*64,'2'*64,'3'*64)
                    if changed:
                        with self.assertRaisesRegex(ValueError,'Source changed'):
                            f.run(*args)
                        write.assert_called_once_with(qa/'decode-start.json',header)
                    else:
                        result = f.run(*args)
                        self.assertEqual(len(result['files']),9)
                        self.assertEqual(result['images']['decoded-phone-0003.jpg'],'a'*64)
                        self.assertIs(result['humanApproved'],False)
                        self.assertIs(result['registered'],False)
                        self.assertEqual(write.call_count,2)
                        write.assert_called_with(qa/'decoded.json',result)
                    a.resource.assert_called_once_with('decode-115')

    def test_do_not_restart_or_read_media_on_changed_ticket(self):
        with stream_fixture() as ((a,b,preview,cover),_,_):
            header = dict(cover=cover, **f.FLAGS)
            with patch.object(f,'_inputs',return_value=(b,preview,{}, {},header)), \
                    patch.object(Path,'exists',return_value=True), patch.object(f,'_sound') as sound, \
                    patch.object(f.encoder,'_write') as write:
                with self.assertRaisesRegex(ValueError,'prior decode'):
                    f.run(a,'1'*64,'2'*64,'3'*64)
                with patch.object(f,'read',return_value=header), \
                        patch.object(Path,'read_bytes',return_value=json.dumps(header).encode()), \
                        self.assertRaisesRegex(ValueError,'decode proof'):
                    f.checked(a,'1'*64,'2'*64,'3'*64,decoded_sha='0'*64)
                a.resource.assert_not_called()
                sound.assert_not_called()
                write.assert_not_called()


if __name__=='__main__':
    main()
