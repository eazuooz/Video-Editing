"""Tetris Effect pickup tests with synthetic clocks. No real media, model, lease or subprocess."""
from copy import deepcopy
from itertools import combinations, groupby
from unittest import TestCase, main
from unittest.mock import MagicMock, patch

import mixed_pick120 as m


def fixture():
    n = 120
    plan = m.read(m.P/f'plans/{n}.json')
    job = dict(n=n, plan=m.PLAN, voice='v', audit='a', shots=[], cues=[], fps=60, rate=48000,
               paddingSamples=0, sourceAudio=False, humanApproved=False, localReviewOnly=True, pcmSha='samples')
    size = 38402
    for i, (name, block) in enumerate(groupby(plan['lines'], key=lambda x:x['shot'])):
        key = f's{i+1:02}'
        start, stop, ids = i*size, (i+1)*size, []
        for j, line in enumerate(block):
            k = line['id']
            ids.append(k)
            pos = start+4800*j
            job['cues'].append(dict(id=k, ko='가나다라마바사'[j], take=key, shot=name,
                                    start48=pos, end48=pos+2400))
        job['shots'].append(dict(id=key, shot=name, start48=start, end48=stop, cues=ids,
                                 start=m.frame(start), count=m.frame(stop)-m.frame(start)))
    job.update(samples48=stop, frames=m.frame(stop))
    return job


def pin(text):
    return m.digest(text.encode())


def records(picked=('s03','s16')):
    job = fixture()
    book, rows = {}, []
    marks = {k:pin('words '+k) for k in m.TAKES}
    first = {k:pin('first '+k) for k in m.TAKES}
    used = dict(first,**{k:pin('second '+k) for k in picked})
    note = dict(selected=list(picked),voice=m.sound.clock.ORIGINAL,pickup=pin('pickup'),firstSourceSHA=first,
                selectedSourceSHA=used,heard={},joins=[dict(before=i) for i in range(18)],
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
    chosen = dict(n=120,items=deepcopy(list(book.values())),origins=origins)
    audit = dict(n=120,items=rows,plan=job['plan'],wordChanges={},joins=deepcopy(note['joins']),
                 mapped=list(range(1,69)),listen=pin('listen'))
    job['gate'] = dict(n=120,plan=job['plan'],listen=audit['listen'],reviewed=list(range(1,69)),
                       acceptedRaw=True,listened=True,humanApproved=False,holds=[])
    for name,doc in [('voice',chosen),('audit',audit)]:
        job[name] = job['gate'][name] = m.digest(m.encode(doc))
    return job,chosen,audit,book,note,marks,pin('listen')


class PickupMix(TestCase):
    def test_checked_in_sources(self):
        self.assertEqual(m.sound.PICKS,list(m.CANDIDATES))
        self.assertEqual(m.voice.LOCKS[120],('bind120',68,19))
        self.assertTrue({'finish120.py','sound_pick120.py','game120.py','clock120.py',
                         'voice_cut120.py','assembly120.py'}<=set(m.PROGRAMS))
        self.assertEqual([k for k,v in m.SOURCE.items() if m.sha(m.P/k)!=v],[])
        self.assertNotIn(120,m.prior.PINS)
        self.assertEqual(m._engine.PINS,{120:m.PLAN})
        self.assertIs(m._engine.inputs,m.inputs)
        self.assertIs(m._engine.ownership,m.ownership)

    def test_all_nonempty_pickup_choices(self):
        for size in range(1,7):
            for picked in combinations(m.CANDIDATES,size):
                with self.subTest(selected=picked):
                    args = records(picked)
                    m._selected(*args)
                    self.assertEqual(m._origins(args[4]),args[1]['origins'])
                    self.assertEqual(len(m.spans(args[0])),19)

    def test_reordered_unknown_duplicate_and_wrong_origin(self):
        for order in ([],['s04','s03'],['s02'],['s05','s05']):
            args = records()
            args[4]['selected'] = order
            self.assertRaises(ValueError,m._selected,*args)
        for key in ('s03','s16','s09','s19'):
            job,chosen,audit,book,note,words,listen = records()
            chosen['origins'][key] = note['voice'] if key in note['selected'] else note['pickup']
            job['voice'] = job['gate']['voice'] = m.digest(m.encode(chosen))
            self.assertRaises(ValueError,m._selected,job,chosen,audit,book,note,words,listen)

    def test_reject_unselected_or_stale_blind_word_evidence(self):
        for key in ('s03','s04','s05','s16','s19'):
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
                        ('holds',['channelReadback']),('reviewed',list(range(1,68)))]:
            args = records()
            args[0]['gate'][key] = bad
            self.assertRaises(ValueError,m._selected,*args)
        args = records()
        args[3]['s03']['sha256'] = pin('old')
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
        meta = dict(programs=programs,plan=m.PLAN,n=120,voice=job['voice'],audit=job['audit'],
                    pcm=job['pcmSha'],frameCount=job['frames'],clock=m.digest(m.encode(job)),
                    localReviewOnly=True,humanApproved=False)
        edition = m.digest(m.encode(meta))
        sources = m._programs(meta,job,edition)
        proof = dict(n=120,plan=m.PLAN,inputs=edition,frames=job['frames'],samples48=job['samples48'],
                     localReviewOnly=True,humanApproved=False,registered=False,publicUseConfirmed=False,
                     encoded='encoded',files={'clean.mp4':'a','captioned.mp4':'b'},
                     coverage=dict(game=450,unity=job['frames']-450,sourceAudio=False),
                     verifier=programs['finish120.py'],copy=programs['trials/120-copy-v1.json'])
        m._decoded(proof,job,'encoded',edition,sources)
        for k,v in [('verifier',pin('wrong decoder')),('copy',pin('wrong')),
                    ('registered',True),('coverage',dict(proof['coverage'],sourceAudio=True))]:
            self.assertRaises(ValueError,m._decoded,dict(proof,**{k:v}),job,'encoded',edition,sources)
        for name in m.PROGRAMS:
            changed = deepcopy(meta)
            del changed['programs'][name]
            self.assertRaises(ValueError,m._programs,changed,job,m.digest(m.encode(changed)))
        for name in ('sound_pick120.py','plans/120.json',m.sound.RECEIPT):
            changed = deepcopy(meta)
            changed['programs'][name] = pin('wrong')
            self.assertRaises(ValueError,m._programs,changed,job,m.digest(m.encode(changed)))

    def test_fixed_19_blank_inputs_no_source_prompts(self):
        rows = m.spans(fixture())
        script,_ = m.mix103.blind(m.Path('example'),range(1,len(rows)+1))
        self.assertEqual(script['scenes'],[dict(id=r['scene'],lines=['']) for r in rows])
        self.assertEqual([c for s in rows for c in s['cues']],list(range(1,69)))
        self.assertEqual(len(rows)-1,18)
        self.assertTrue(all(a['endSample']==b['startSample'] for a,b in zip(rows,rows[1:])))

    def test_bad_request_never_loads_assembly(self):
        for n,key,start in [(119,pin('x'),True),(120,'short',False),(120,pin('x'),1)]:
            a = MagicMock(n=n)
            self.assertRaises(ValueError,m.run,a,key,start=start)
            a.inputs.assert_not_called()
            a.resource.assert_not_called()
        a = MagicMock()
        a.owned.return_value = MagicMock(),dict(phase='asr',token='foreign')
        self.assertRaises(ValueError,m.ownership,a,'ours')


    def test_refuse_wrong_coverage(self):
        job = fixture()
        for k,v in [('n',119),('n',120.),('plan',pin('wrong')),('sourceAudio',True),('humanApproved',True),
                    ('frames',job['frames']+1),('rate',24000),('fps',30),('paddingSamples',1)]:
            with self.subTest(field=k):
                self.assertRaises(ValueError,m.spans,dict(job,**{k:v}))
        job['cues'][1]['start48'] = job['cues'][0]['end48']-1
        self.assertRaises(ValueError,m.spans,job)

    def test_preserve_missing_words_and_join_flags(self):
        job = fixture()
        rows = [dict(r,audio='h',voiceOverResidual=7.) for r in m.spans(job)]
        summaries,files = [],{}
        for r in rows:
            words = [dict(text=job['cues'][k-1]['ko'],timestamp=[j/10,(2*j+1)/20]) for j,k in enumerate(r['cues'])]
            text = ' '.join(w['text'] for w in words)
            files[r['scene']+'.json'] = dict(scene=r['scene'],text=text,words=words,audio_sha256='h')
            summaries.append(dict(scene=r['scene'],expected='',recognized=text,audio_sha256='h',
                                  acousticChecks=dict(sampleRate=24000,duration=r['samples']/24000,
                                                      endingHeuristicPassed=True)))
        files['mix.asr-review.json'] = dict(scenes=summaries,complete=True,sceneCount=len(rows))
        joins = [dict(before=a['take'],after=b['take'],flag=False) for a,b in zip(rows,rows[1:])]
        stats = dict(joins=joins,review=[])
        meta = dict(manifest='m',runner='r',model='k',decoded='d')
        args = m.Path('mock'),job,meta,{},rows,stats
        with (patch.object(m._engine,'canonical',lambda p:p),patch.object(m._engine,'sha',return_value='h'),
              patch.object(m._engine,'read',lambda p:files[p.name])):
            clean = m.report(*args)
            self.assertEqual(clean['mapped'],list(range(1,69)))
            self.assertFalse(clean['accepted'] or clean['humanListening'] or clean['listenAgain'])
            files['m003.json']['words'][0]['timestamp'] = [0,0]
            joins[-1]['flag'] = True
            result = m.report(*args)
            self.assertFalse(result['allBoundaries'])
            self.assertEqual(result['listenAgain'],rows[2]['cues']+rows[-2]['cues']+rows[-1]['cues'])
            joins[-1] = joins[0]
            self.assertRaises(ValueError,m.report,*args)

    def test_previous_and_partial_jobs_never_restart(self):
        a = MagicMock(n=120)
        files = [MagicMock() for _ in range(5)]
        target = MagicMock()
        with (patch.object(m,'paths',return_value=files),patch.object(m,'canonical',return_value=target),
              patch.object(m,'sha',return_value='a'*64),patch.object(m,'process',return_value={}) as proc):
            target.is_file.return_value = False
            self.assertRaises(ValueError,m.run,a,'a'*64)
            files[3].exists.return_value = True
            self.assertRaises(ValueError,m.run,a,'a'*64,True)
            target.is_file.return_value = True
            self.assertEqual(m.run(a,'a'*64,True),{})
            proc.assert_called_once_with(a,a.inputs(),'a'*64,files)
            a.resource.assert_not_called()


if __name__=='__main__':
    main()
