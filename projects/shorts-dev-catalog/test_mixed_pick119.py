"""TABS pickup tests with synthetic clocks. No real media, model, lease or subprocess."""
from copy import deepcopy
from itertools import combinations
from unittest import TestCase, main
from unittest.mock import MagicMock

import mixed_pick119 as m
from test_mixed119 import fixture


def pin(text):
    return m.digest(text.encode())


def records(picked=('s02','s11')):
    job = fixture()
    book, rows = {}, []
    marks = {k:pin('words '+k) for k in m.TAKES}
    first = {k:pin('first '+k) for k in m.TAKES}
    used = dict(first,**{k:pin('second '+k) for k in picked})
    note = dict(selected=list(picked),voice=pin('book'),pickup=pin('pickup'),firstSourceSHA=first,
                selectedSourceSHA=used,heard={},joins=[dict(before=i) for i in range(17)],
                pcmSha=job['pcmSha'],samples48=job['samples48'])
    origins = {}
    for shot in job['shots']:
        key = shot['id']
        origins[key] = note['pickup'] if key in picked else note['voice']
        shot.update(file=f'native/{key}.wav',sha256=pin(origins[key]+key))
        item = {k:shot[k] for k in ('id','shot','file','sha256')}
        item['samples'] = shot['end48']-shot['start48']
        book[key] = item
        rows.append(dict(id=key,shot=shot['shot'],samples48=item['samples'],asrSha=marks[key],
                         blindAsrSha=used[key]))
    chosen = dict(n=119,items=deepcopy(list(book.values())),origins=origins)
    audit = dict(n=119,items=rows,plan=job['plan'],wordChanges={},joins=deepcopy(note['joins']),
                 mapped=list(range(1,68)),listen=pin('listen'))
    job['gate'] = dict(n=119,plan=job['plan'],listen=audit['listen'],reviewed=list(range(1,68)),
                       acceptedRaw=True,listened=True,humanApproved=False,holds=[])
    for name,doc in [('voice',chosen),('audit',audit)]:
        job[name] = job['gate'][name] = m.digest(m.encode(doc))
    return job,chosen,audit,book,note,marks,pin('listen')


class PickupMix(TestCase):
    def test_checked_in_sources(self):
        self.assertEqual(m.sound.PICKS,list(m.CANDIDATES))
        self.assertEqual(m.voice.LOCKS[119],('bind119',67,18))
        self.assertTrue({'finish_pick119.py','sound_pick119.py','game_pick119.py','clock_pick119.py',
                         'voice_cut119.py','assembly119.py'}<=set(m.PROGRAMS))
        self.assertEqual([k for k,v in m.SOURCE.items() if m.sha(m.P/k)!=v],[])
        self.assertIs(m.report,m.original.report)
        self.assertIs(m.measure,m.original.measure)
        self.assertIs(m.paths,m.original.paths)

    def test_all_nonempty_pickup_choices(self):
        for size in range(1,5):
            for picked in combinations(m.CANDIDATES,size):
                with self.subTest(selected=picked):
                    args = records(picked)
                    m._selected(*args)
                    self.assertEqual(m._origins(args[4]),args[1]['origins'])
                    self.assertEqual(len(m.spans(args[0])),18)

    def test_reordered_unknown_duplicate_and_wrong_origin(self):
        for order in ([],['s04','s02'],['s03'],['s06','s06']):
            args = records()
            args[4]['selected'] = order
            self.assertRaises(ValueError,m._selected,*args)
        for key in ('s02','s11','s06','s18'):
            job,chosen,audit,book,note,words,listen = records()
            chosen['origins'][key] = note['voice'] if key in note['selected'] else note['pickup']
            job['voice'] = job['gate']['voice'] = m.digest(m.encode(chosen))
            self.assertRaises(ValueError,m._selected,job,chosen,audit,book,note,words,listen)

    def test_reject_unselected_or_stale_blind_word_evidence(self):
        for key in ('s02','s04','s06','s11','s18'):
            args = records()
            job,_,audit,_,note,words,_ = args
            real = note['selectedSourceSHA'][key]
            wrong = note['firstSourceSHA'][key] if key in note['selected'] else pin('unselected')
            note['selectedSourceSHA'][key] = wrong
            self.assertRaises(ValueError,m._origins,note)
            note['selectedSourceSHA'][key] = real
            words[key] = wrong
            self.assertRaisesRegex(ValueError,'word record',m._selected,*args)
            words[key] = pin('words '+key)
            audit['items'][int(key[1:])-1]['blindAsrSha'] = wrong
            job['audit'] = job['gate']['audit'] = m.digest(m.encode(audit))
            self.assertRaisesRegex(ValueError,'word record',m._selected,*args)

    def test_full_take_join_and_approval_scope(self):
        for key,bad in [('humanApproved',True),('listened',False),('acceptedRaw',False),
                        ('holds',['channelReadback']),('reviewed',list(range(1,67)))]:
            args = records()
            args[0]['gate'][key] = bad
            self.assertRaises(ValueError,m._selected,*args)
        args = records()
        args[3]['s02']['sha256'] = pin('old')
        self.assertRaises(ValueError,m._selected,*args)
        job,chosen,audit,book,note,words,listen = records()
        audit['joins'].pop()
        note['joins'].pop()
        job['audit'] = job['gate']['audit'] = m.digest(m.encode(audit))
        self.assertRaises(ValueError,m._selected,job,chosen,audit,book,note,words,listen)

    def test_edition_and_decoder(self):
        job = records()[0]
        job.update(gameFrames=450,engineFrames=job['frames']-450)
        programs = {k:m.SOURCE.get(k,pin(k)) for k in m.PROGRAMS}
        programs[m.sound.RECEIPT] = job['gate']['listen']
        meta = dict(programs=programs,plan=m.PLAN,n=119,voice=job['voice'],audit=job['audit'],
                    pcm=job['pcmSha'],frameCount=job['frames'],clock=m.digest(m.encode(job)),
                    localReviewOnly=True,humanApproved=False)
        edition = m.digest(m.encode(meta))
        sources = m._programs(meta,job,edition)
        proof = dict(n=119,plan=m.PLAN,inputs=edition,frames=job['frames'],samples48=job['samples48'],
                     localReviewOnly=True,humanApproved=False,registered=False,publicUseConfirmed=False,
                     encoded='encoded',files={'clean.mp4':'a','captioned.mp4':'b'},
                     coverage=dict(game=450,unity=job['frames']-450,sourceAudio=False),
                     verifier=programs['finish_pick119.py'],copy=m.SOURCE['trials/119-copy-v1.json'])
        m._decoded(proof,job,'encoded',edition,sources)
        for k,v in [('verifier',m.SOURCE['finish119.py']),('copy',pin('wrong')),
                    ('registered',True),('coverage',dict(proof['coverage'],sourceAudio=True))]:
            self.assertRaises(ValueError,m._decoded,dict(proof,**{k:v}),job,'encoded',edition,sources)
        for name in m.PROGRAMS:
            changed = deepcopy(meta)
            del changed['programs'][name]
            self.assertRaises(ValueError,m._programs,changed,job,m.digest(m.encode(changed)))
        for name in ('sound_pick119.py','plans/119.json',m.sound.RECEIPT):
            changed = deepcopy(meta)
            changed['programs'][name] = pin('wrong')
            self.assertRaises(ValueError,m._programs,changed,job,m.digest(m.encode(changed)))

    def test_fixed_18_blank_inputs_no_source_prompts(self):
        rows = m.spans(fixture())
        script,_ = m.mix103.blind(m.Path('example'),range(1,len(rows)+1))
        self.assertEqual(script['scenes'],[dict(id=r['scene'],lines=['']) for r in rows])
        self.assertEqual([c for s in rows for c in s['cues']],list(range(1,68)))
        self.assertEqual(len(rows)-1,17)
        self.assertTrue(all(a['endSample']==b['startSample'] for a,b in zip(rows,rows[1:])))

    def test_bad_request_never_loads_assembly(self):
        for n,key,start in [(120,pin('x'),True),(119,'short',False),(119,pin('x'),1)]:
            a = MagicMock(n=n)
            self.assertRaises(ValueError,m.run,a,key,start=start)
            a.inputs.assert_not_called()
            a.resource.assert_not_called()
        a = MagicMock()
        a.owned.return_value = MagicMock(),dict(phase='asr',token='foreign')
        self.assertRaises(ValueError,m.ownership,a,'ours')


if __name__=='__main__':
    main()
