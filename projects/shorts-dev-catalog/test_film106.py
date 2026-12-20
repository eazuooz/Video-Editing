"""Read-only tests. No workers, new stills, recordings, or Unity processes."""
import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import film106 as f


def timeline():
    cues, rows = [], []
    cursor = 0
    clips = f.flight106.packets()
    offsets = dict.fromkeys(clips,0)
    for i in range(1,63):
        if i in f.INSERTS:
            name = f.INSERTS[i]
            n = len(clips[name])//len(f.flight106.INSERTS[name])
            offset = offsets[name]
            item = dict(shot=name,sourcePts=clips[name][offset:offset+n],
                        sourceOffset=offset,scale='1/1000')
            offsets[name] += n
        else:
            name = 'D'+str(f.score.VIEWS[i])
            n = 65+i%7
            item = dict(shot=name,clockFrames=list(range(n)),
                        views=[[name,j,len(rows)+j] for j in range(n)])
            rows.extend(f.score.pose(i,j,n-1) for j in range(n))
        cues.append(dict(item,id=i,start=cursor,lead=1,count=n,
                         silence=510,samples=n*f.SAMPLES-510))
        cursor += n
    return dict(frames=cursor,engineFrames=len(rows),nativeImages=len(rows),gameFrames=762,
                uniqueGameFrames=762,cues=cues,shortages=[],voice='voice',audit='audit',
                plan='plan',scoreSha='score'),rows


class Film106(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pilot = f.native.frames('pilot')
        cls.review = f.read(f.guide.REVIEW)
        cls.hashes = cls.review['images']
        cls.trace,cls.margin,cls.table = f.trace_rows(f.PILOT,cls.pilot)
        cls.job, cls.rows = timeline()

    def test_pinned_inputs_and_both_native_projections(self):
        self.assertEqual(f.sha(f.guide.REVIEW),f.guide.CHECK_SHA)
        self.assertEqual(self.pilot,[r['pose'] for r in f.guide.checked_pilot()])
        self.assertEqual(len(self.table),576)
        self.assertEqual(self.margin,self.review['minEdge'])
        self.assertEqual(self.trace,self.review['trace'])
        self.assertEqual(f.sha(f.PILOT/'mesh.csv'),self.review['assetReport'])
        inputs = self.review['config']
        self.assertEqual(f.sha(f.PILOT.with_suffix('.txt')),inputs['settings'])
        self.assertEqual(f.sha(f.PILOT.with_suffix('.jsonl')),inputs['score'])
        asset = f.read(f.native.receipt)['asset']
        f.check_editor(dict(inputs,assets={asset['path']:asset['sha256'],asset['path']+'.meta':asset['meta']}))
        for name,h in self.hashes.items():
            self.assertEqual(f.sha(f.PILOT/name),h)

    def test_exact_pilot_preferred_and_conflicting_evidence_rejected(self):
        missing,sources = f.partition(self.pilot,self.pilot,self.hashes)
        self.assertFalse(missing)
        self.assertEqual(sources,[('pilot',i) for i in range(288)])
        self.assertEqual(len({f.signature(row) for row in self.pilot}),213)
        corrupt = dict(self.hashes)
        corrupt['00001.png'] = 'changed'
        self.assertRaises(ValueError,f.partition,self.pilot,self.pilot,corrupt)

    def test_tick_at_different_durations_does_not_alias(self):
        rows = [f.score.pose(6,t,120) for t in (30,60,120)]
        missing,sources = f.partition(rows,self.pilot,self.hashes)
        self.assertEqual(missing,[rows[0]])
        self.assertEqual(sources[0],('batch',0))
        self.assertEqual([self.pilot[j]['tick'] for origin,j in sources[1:]],[30,60])
        self.assertNotEqual(f.signature(rows[0]),f.signature(f.score.pose(6,30)))
        self.assertRaises(ValueError,f.signature,dict(rows[0],ortho=1.))

    def test_cameras_scans_bars_drop_and_gait_follow_real_clock(self):
        for i in (4,6,7,12,20,22,36,37,46,47,49,52,54,61):
            a,b = (f.score.pose(i,t,120) for t in (24,60))
            self.assertNotEqual(f.signature(a),f.signature(b),i)
        self.assertEqual(f.signature(f.score.pose(3,0)),f.signature(f.score.pose(3,57)))
        self.assertEqual(f.signature(f.score.pose(7,1,120)),f.signature(f.score.pose(7,2,120)))
        self.assertNotEqual(f.signature(f.score.pose(7,0)),f.signature(f.score.pose(7,1)))
        self.assertNotEqual(f.signature(f.score.pose(52,0)),f.signature(f.score.pose(52,1)))

    def test_full_clock_with_actual_game_pts(self):
        f.check_clock(self.job,self.rows)
        for k,v in [('start',1),('samples',-1),('lead',2),('silence',0),('shot','D2')]:
            job = copy.deepcopy(self.job)
            job['cues'][2][k] = v
            self.assertRaises(ValueError,f.check_clock,job,self.rows)
        for field in ('views','clockFrames'):
            job = copy.deepcopy(self.job)
            job['cues'][2][field].reverse()
            self.assertRaises(ValueError,f.check_clock,job,self.rows)
        job = copy.deepcopy(self.job)
        job['cues'][0]['sourcePts'][0] += 1
        self.assertRaises(ValueError,f.check_clock,job,self.rows)
        self.assertRaises(ValueError,f.check_clock,self.job,[f.score.pose(3,0)]+self.rows[1:])
        self.assertRaises(ValueError,f.check_clock,dict(self.job,shortages=[1]),self.rows)

    def test_gate_binds_review_audio_plan_and_score(self):
        path = Path('timing.json')
        samples = sum(c['samples'] for c in self.job['cues'])
        gate = dict(n=106,reviewed=list(range(1,63)),holds=[],listened=True,acceptedRaw=True,
                    timingPath=path.name,timing='timing',rate=24000,samples=samples,
                    voice='voice',plan='plan',audit='audit',scoreSha='score')
        args = self.job,path,'timing',samples
        f.check_gate(gate,*args)
        for key,value in [('reviewed',list(range(1,62))),('n',103),('holds',[36]),
                          ('samples',samples-1),('voice','other'),('scoreSha','other'),
                          ('timing','other'),('listened',False),('acceptedRaw',False),('frames',1)]:
            self.assertRaises(ValueError,f.check_gate,dict(gate,**{key:value}),*args)

    def test_only_unique_missing_poses_with_both_camera_packets(self):
        missing,sources = f.partition(self.rows,self.pilot,self.hashes)
        self.assertGreater(len(missing),0)
        self.assertLess(len(missing),len(self.rows))
        self.assertEqual(len(missing),len(set(map(f.signature,missing))))
        self.assertFalse(set(map(f.signature,missing)).intersection(map(f.signature,self.pilot)))
        for row,(origin,j) in zip(self.rows,sources,strict=True):
            src = (self.pilot if origin=='pilot' else missing)[j]
            self.assertEqual(f.signature(row),f.signature(src))
        record = dict(inputs=self.review['config'])
        folder,cfg,body = f.batch_spec(record,missing)
        self.assertRegex(folder.name,r'^recovery106-[a-f0-9]{16}$')
        self.assertEqual(f.digest(body),cfg['score'])
        self.assertEqual(cfg['count'],len(missing))
        self.assertNotEqual(folder,f.batch_spec(record,missing[:2])[0])
        for row,line in zip(missing,body.splitlines(),strict=True):
            self.assertEqual(json.loads(line),f.native.scene(row))

    def test_reassigned_trace_keeps_original_measurements(self):
        rows = [f.score.pose(r['id'],2*r['tick'],120) for r in self.pilot]
        sources = [('pilot',j) for j in range(288)]
        origins = {'pilot':(self.pilot,self.table)}
        body,edge = f.timeline_trace(rows,sources,origins)
        self.assertEqual(self.margin,edge)
        lines = body.decode().splitlines()[1:]
        for j,line in enumerate(lines):
            self.assertEqual(line.split(',')[5:],self.table[j][5:])
            self.assertEqual(int(line.split(',')[3]),rows[j//2]['tick'])
        self.assertRaises(ValueError,f.timeline_trace,[f.score.pose(6,30,120)],sources[:1],origins)
        table = copy.deepcopy(self.table)
        table[1][5] = '5'
        self.assertRaises(ValueError,f.timeline_trace,rows[:1],sources[:1],
                          {'pilot':(self.pilot,table)})

    def test_missing_gate_and_partial_output_never_launch(self):
        with patch.object(f,'GATE',Path('absent-gate-for-test')), \
             patch.object(f,'guard',side_effect=AssertionError):
            self.assertRaises(FileNotFoundError,f.run)
        folder,cfg,body = f.batch_spec(dict(inputs=self.review['config']),self.rows[:1])
        with patch.object(f,'check_editor'), patch.object(f,'sha',return_value='gate'), \
             patch.object(Path,'exists',lambda path:path.name.endswith('-attempt.json')), \
             patch.object(f.subprocess,'Popen',side_effect=AssertionError), \
             patch.object(f,'put',side_effect=AssertionError):
            self.assertRaises(FileExistsError,f.capture,folder,cfg,body,dict(voiceGate='gate'),None,None)

    def test_completed_read_only_batch_is_not_recaptured(self):
        # Supply the actual original settings, receipt, score and completion
        # marker. Stand in for the separate listening and live editor gates.
        body = f.PILOT.with_suffix('.jsonl').read_bytes()
        with patch.object(f,'GATE',f.guide.REVIEW), patch.object(f,'check_editor'), \
             patch.object(f,'put',side_effect=AssertionError), \
             patch.object(f.subprocess,'Popen',side_effect=AssertionError):
            f.capture(f.PILOT,self.review['config'],body,dict(voiceGate=f.guide.CHECK_SHA),None,None)


if __name__ == '__main__':
    unittest.main()
