"""Synthetic clocks, arrays and recognition metadata only. No files created."""
from copy import deepcopy
import hashlib
from pathlib import Path
from types import SimpleNamespace
import unittest

import numpy as np

import continuity103 as continuity
import listen103 as listen
import mix103 as mix
from series import P, read, sha


def clock():
    cues = []
    for i in range(1,56):
        count = 114 if i < 55 else 171
        cues.append(dict(id=i,start=(i-1)*114,count=count,lead=i%5,
                         samples=24000,silence=count*400-24000))
    return cues


def takes():
    """Build isolated argument values from the script, without copying any recordings."""
    plan = read(P/'plans/103.json')
    revision = read(P/'trials/103-voice-edit-1.json')
    cues = clock()
    voice, old, entries, files, kept = [], [], [], {}, {}
    for line,c in zip(plan['lines'],cues,strict=True):
        i = c['id']
        key = f'c{i:03}'
        c.update(file=key+'.wav',sha256='raw-'+key,shot=line['shot'])
        item = dict(c,sampleRate=24000,textSha=hashlib.sha256(line['ko'].encode()).hexdigest())
        voice.append(item)
        if i in listen.PICKUPS:
            old.append(dict(item,sha256='earlier-'+key,textSha='earlier'))
        else:
            old.append(dict(item))
            kept[key] = files['asr/'+key+'.json'] = 'recognition-'+key
        entries.append(dict(id=i,sha256=c['sha256'],expected=line['ko']))
    return (plan,cues,dict(items=voice),dict(items=old),dict(items=entries,files=files),
            dict(unchanged=kept,newIds=list(listen.PICKUPS)),revision)


class Readback(unittest.TestCase):
    def test_reviewed_counts_and_blind_manifest(self):
        gate = P/'trials/103-voice-gate.json'
        self.assertEqual(sha(gate),listen.GATE_SHA)
        doc = read(gate)
        self.assertEqual(doc['retakes'],list(listen.PICKUPS))
        self.assertEqual((len(doc['reviewed']),doc['reused'],len(doc['mixRecheck'])),(55,45,35))
        self.assertEqual(doc['frames']*listen.STEP,2530800)
        self.assertEqual(doc['samples'],2378880)
        self.assertNotEqual(doc['listeningCopies']['samples'],2530800)
        for name in ('edition-old','edition-new'):
            e = SimpleNamespace(qa=Path('review/103')/name)
            root,manifest = mix.paths(e)
            self.assertEqual(root,e.qa/'mix-readback')
            self.assertEqual(manifest.name,'103-final-'+name.split('-')[1]+'.json')
            script,cfg = mix.blind(root,range(1,56))
            self.assertEqual(script['scenes'],[dict(id=f'm{i:03}',lines=['']) for i in range(1,56)])
            self.assertEqual(cfg['tts']['tailRatioThreshold'],.07)
            self.assertEqual(cfg['tts']['tailDecayMsThreshold'],70)

    def test_pickup_and_carried_take_identity(self):
        args = takes()
        listen.lineage(*args)
        for j in (0,28,54):
            changed = deepcopy(args)
            changed[3]['items'][j]['sha256'] = changed[2]['items'][j]['sha256']
            with self.assertRaises(ValueError):
                listen.lineage(*changed)
        changed = deepcopy(args)
        changed[5]['unchanged']['c003'] = 'unrelated'
        with self.assertRaises(ValueError):
            listen.lineage(*changed)
        changed = deepcopy(args)
        changed[1][23]['file'] = '../outside.wav'
        with self.assertRaises(ValueError):
            listen.lineage(*changed)
        changed = deepcopy(args)
        changed[4]['items'].pop()
        with self.assertRaises(ValueError):
            listen.lineage(*changed)

    def test_sample_coverage_and_invalid_edges(self):
        cues = clock()
        spans = listen.spans(cues,6327)
        self.assertEqual(spans[0],(0,45600))
        self.assertEqual(spans[-1][1],2530800)
        self.assertTrue(all(a[1] == b[0] for a,b in zip(spans,spans[1:])))
        for key,value in [('start',112),('id',1),('count',0),('lead',55),('samples',24001),
                          ('silence',-1),('lead',True)]:
            bad = deepcopy(cues)
            bad[1][key] = value
            with self.assertRaises(ValueError):
                listen.spans(bad,6327)
        with self.assertRaises(ValueError):
            listen.spans(cues[:-1],6156)

    def test_activity_mask_residual_and_join(self):
        # Three blocks. Exclude the silent one from active level and SNR.
        voiced = np.r_[np.full(480,.25),np.zeros(480),np.full(480,.25)]
        added = np.tile([.01,-.01],720)
        mixed = 2*voiced+added
        measured = mix.levels(voiced,mixed,0,len(mixed))
        self.assertIsNone(measured['joinMaxStep'])
        self.assertEqual(measured['peak'],.51)
        self.assertAlmostEqual(measured['voiceOverResidual'],33.979,places=3)
        self.assertAlmostEqual(measured['activeDb'],-6.019,places=3)
        joined = mix.levels(voiced,mixed,960,len(mixed))
        self.assertEqual(joined['joinMaxStep'],.52)
        for damaged in (np.zeros_like(voiced),-voiced,np.full_like(voiced,np.nan)):
            with self.assertRaises(ValueError):
                mix.levels(voiced,damaged,0,len(mixed))
        with self.assertRaises(ValueError):
            mix.levels(np.zeros_like(voiced),mixed,0,len(mixed))

    def test_asr_mismatches_survive_and_prompted_results_fail(self):
        record = dict(scene='m029',audio='chunk',frames=[3227,3295])
        line = dict(id=29,ko='하나씩 더해 볼게요.')
        item = dict(scene='m029',audio_sha256='chunk',text='하나씩 더해볼게요',words=[])
        acoustic = dict(sampleRate=24000,duration=68/60,endingHeuristicPassed=False)
        summary = dict(scene='m029',audio_sha256='chunk',expected='',recognized=item['text'],
                       acousticChecks=acoustic)
        self.assertTrue(mix.recognition(record,line,summary,item)['same'])
        self.assertFalse(mix.recognition(record,dict(line,ko='하나 더'),summary,item)['same'])
        for change in (dict(scene='m030'),dict(expected='hint'),dict(audio_sha256='other'),
                       dict(recognized='replaced'),dict(acousticChecks=dict(acoustic,duration=2))):
            with self.assertRaises(ValueError):
                mix.recognition(record,line,dict(summary,**change),item)

    def test_400ms_window_and_100ms_hop_at_real_origin(self):
        x = np.full(24000,.125)
        origin = 2000
        full = np.r_[np.zeros(origin),x*2,np.zeros(9600)]
        rows, issues = continuity.windows(1,x,full,full,origin)
        self.assertEqual([r['sample'] for r in rows],list(range(2000,16401,2400)))
        self.assertTrue(all(r['edit']==r['mix'] and r['difference']==0 for r in rows))
        self.assertEqual(issues,[])
        damaged = full.copy()
        damaged[origin:origin+9600] *= .99
        with self.assertRaisesRegex(ValueError,'Gain changes'):
            continuity.windows(1,x,damaged,full,origin)
        with self.assertRaises(ValueError):
            continuity.windows(1,x[:9600],full,full,origin)

    def test_sustained_quiet_run_is_retained_for_review(self):
        x = np.full(96000,.1)
        x[36000:60000] *= .05
        _, issues = continuity.windows(29,x,x,x,0)
        self.assertEqual(issues[0],[29,1.5,2.3])
        self.assertEqual(issues[-1],[29,1.7,2.5])

    def test_all_54_joins_on_speech_onset_and_inclusive_threshold(self):
        cues = clock()
        db = [0.,-3.,0.,-2.999]+[-2.999]*51
        records = [dict(scene=f"m{c['id']:03}",frames=[c['start'],c['start']+c['count']],activeDb=x)
                   for c,x in zip(cues,db,strict=True)]
        joins = continuity.join_rows(cues,records)
        self.assertEqual(len(joins),54)
        self.assertEqual([j['cue'] for j in joins if j['flag']],[2,3])
        self.assertEqual(joins[0]['sec'],round(116/60,4))
        records[1],records[2] = records[2],records[1]
        with self.assertRaises(ValueError):
            continuity.join_rows(cues,records)


if __name__ == '__main__':
    unittest.main()
