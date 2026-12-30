"""CPU checks using pilot text receipts and mock frames. No image I/O or jobs."""
from copy import deepcopy
from io import StringIO
import json
from unittest.mock import Mock, patch
import unittest

import inspect_pairs as qa


def pilot(n):
    name = qa.cap.PILOT[n]
    doc,pin = qa._proof(qa.Q/str(n)/(name+'-check.json'))
    if pin!=qa.cap.PROOF[n]:
        raise ValueError('Unexpected pilot')
    return qa.W/name,doc


def text_rows(n):
    folder,doc = pilot(n)
    cfg = doc['inputs']
    path = folder.with_suffix('.jsonl')
    trace = folder/'trace.jsonl'
    if qa.sha(path)!=cfg['score'] or qa.sha(trace)!=doc['trace']:
        raise ValueError('Trace drift')
    with path.open(encoding='utf-8-sig') as a,trace.open(encoding='utf-8-sig') as b:
        yield from qa._groups(a,b,cfg['count'],qa.cap.ENTRY[n][3])


class TestProof(unittest.TestCase):
    def test_receipt_chain(self):
        folder = qa.W/'desk118-v2-1234567890abcdef'
        spec = dict(n=118,count=699,entry=list(qa.cap.ENTRY[118]))
        proc = dict(launch='a',pid=123,created=72.1)
        end = dict(exitCode=0,count=699,newStates=698,child='b',pilotImagesVerified=208,
                   trace='t',nativeAuditPending=True)
        def verify(attempt=spec,child=proc,exit_doc=end,pin='c',living=False):
            docs = [(attempt,'a'),(child,'b'),(exit_doc,'c')]
            with patch.object(qa,'_proof',side_effect=docs),patch.object(qa,'_file'), \
                    patch.object(qa,'sha',return_value='t'):
                return qa._receipt(folder,spec,pin,208,lambda identity:living)
        self.assertEqual(verify(),dict(attempt='a',child='b',exit='c',trace='t'))
        self.assertRaises(ValueError,verify,attempt=dict(spec,n=120))
        self.assertRaises(ValueError,verify,pin='wrong')
        self.assertRaises(ValueError,verify,living=True)
        for change in (dict(launch='wrong'),dict(created=-1),dict(pid=True)):
            self.assertRaises(ValueError,verify,child=dict(proc,**change))
        for change in (dict(exitCode=False),dict(exitCode=1),dict(child='wrong'),dict(count=698),
                       dict(newStates=699),dict(pilotImagesVerified=209),dict(trace='changed'),
                       dict(nativeAuditPending=False)):
            self.assertRaises(ValueError,verify,exit_doc=dict(end,**change))

    def test_scope_and_shared_inventory(self):
        key,pin = '1'*16,'2'*64
        for n in (117,118,119,120):
            entry = list(qa.cap.ENTRY[n])
            spec = dict(n=n,pilot=qa.cap.PROOF[n],entry=entry,checks={},settings={},
                        count=entry[2]+int(n==118),missingOffset=int(n==118))
            doc = dict(flags=[],frames={})
            with patch.object(qa,'_proof',return_value=(doc,spec['pilot'])),patch.object(qa,'_file'), \
                    patch.object(qa.cap,'prepare',return_value=(key,spec,None,doc['frames'])), \
                    patch.object(qa,'_receipt',return_value={'exit':pin}),patch.object(qa.cap,'guard'), \
                    patch.object(qa.cap,'inventory') as inventory:
                folder,actual,pilot_doc,proof = qa.opened(n,key,pin)
                self.assertEqual(folder.name,qa.cap.PILOT[n][:-16]+key)
                self.assertEqual((actual,pilot_doc,proof['exit']),(spec,doc,pin))
                inventory.assert_called_once_with(folder,spec)
                self.assertRaises(ValueError,qa.opened,n,'3'*16,pin)
                self.assertRaises(ValueError,qa.opened,n,qa.cap.PILOT[n][-16:],pin)
                spec['missingOffset'] ^= 1
                self.assertRaises(ValueError,qa.opened,n,key,pin)
        for n,k,s in [(121,key,pin),(118,'..',pin),(120,key,'')]:
            self.assertRaises(ValueError,qa.opened,n,k,s)

    def test_disallow_surplus_or_malformed_records(self):
        for a,b in ((2,1),(1,2),(3,2),(2,3)):
            with self.assertRaises(ValueError):
                list(qa._groups(iter(['{}']*a),iter(['{}']*b),1,2))
        for raw in ('{"id":1,"id":1}','[1e9999]','[NaN]'):
            self.assertRaises(ValueError,qa._json,raw)
        self.assertRaises(ValueError,qa.read_frame,qa.Q/'unrelated',2)
        self.assertRaises(ValueError,qa.read_frame,qa.W/qa.cap.PILOT[120],-1)
        with patch.object(qa,'_file') as path:
            self.assertRaises(ValueError,qa.read_frame,qa.W/(qa.cap.PILOT[118]+'0'),1)
            path.assert_not_called()
        self.assertRaises(ValueError,qa._hashes,qa.W,{'00001.png':'x'},Mock())
        with patch.object(qa,'_file'),patch.object(qa,'sha',return_value='changed'):
            self.assertRaises(ValueError,qa._hashes,qa.W,{'00000.png':'x'},Mock())


class TestPairs(unittest.TestCase):
    def test_lost_ownership_aborts_before_access(self):
        pulse = Mock(side_effect=RuntimeError('lost lease'))
        with patch.object(qa,'opened') as load:
            self.assertRaises(RuntimeError,qa.verify,120,'key','pin',pulse=pulse)
            load.assert_not_called()

    def test_original_calibrations_and_sources(self):
        for n in (118,120):
            folder,proof = pilot(n)
            self.assertTrue(qa._sources(n,proof))
            values = qa._calibration(n,folder,proof)
            self.assertEqual(values,{k:proof[k] for k in values})
            broken = deepcopy(proof)
            broken['inputs']['driver'] = 'wrong'
            self.assertRaises(ValueError,qa._sources,n,broken)
            broken['axis' if n==118 else 'sourceGeometry'] = {}
            self.assertRaises(ValueError,qa._calibration,n,folder,broken)

    def test_desk_trace_and_first_calibration(self):
        _,doc = pilot(118)
        seen = []
        for j,rows,logs in text_rows(118):
            info = qa.measure(118,j,rows,logs)
            self.assertEqual(info['calibration'],j==0)
            for k in ('diff','readback','boards','projectionErrorPx','areas'):
                self.assertEqual(info[k],doc['checks'][j][k])
            seen.append(j)
        self.assertEqual(len(seen),208)
        j,rows,logs = next(text_rows(118))
        for key,value in (('serial',False),('readback',[]),('pins',[]),('diff',99)):
            self.assertRaises(ValueError,qa.measure,118,j,rows,[dict(logs[0],**{key:value})])
        self.assertRaises(ValueError,qa.measure,118,j,[dict(rows[0],stack=2)],logs)

    def test_both_token_panels(self):
        _,doc = pilot(120)
        seen = set()
        for j,rows,logs in text_rows(120):
            if rows[0]['view'] in seen:
                continue
            info = qa.measure(120,j,rows,logs)
            for side,panel in enumerate(info['panels']):
                expected = dict(doc['checks'][j]['panels'][side])
                expected.pop('pixels')
                self.assertEqual(panel,expected)
            seen.add(rows[0]['view'])
        self.assertEqual(seen,set(range(1,18)))
        j,rows,logs = next(text_rows(120))
        for bad in (logs[:1],logs[::-1],[dict(logs[0],panel=False),logs[1]]):
            self.assertRaises(ValueError,qa.measure,120,j,rows,bad)
        self.assertRaises(ValueError,qa.measure,120,j,rows[::-1],logs)
        logs[1]['draws'][0]['px'] += 1
        self.assertRaises(ValueError,qa.measure,120,j,rows,logs)

    def test_pixel_objections_are_preserved(self):
        j,rows,logs = next(text_rows(118))
        info,rgb = qa.measure(118,j,rows,logs),Mock()
        with patch.object(qa.desk,'pixels375',side_effect=ValueError('ink')) as checked:
            self.assertEqual(qa.visible(118,info,rows,logs,rgb),[[0,'ink']])
            checked.assert_called_once_with(rows[0],rgb.resize.return_value)
        j,rows,logs = next(text_rows(120))
        info = qa.measure(120,j,rows,logs)
        tile = Mock(shape=(375,375,3))
        bad = dict(sampled=1,inspect=[['token',0,3]])
        with patch.object(qa.guide120,'panel'),patch.object(qa.np,'asarray',return_value=tile), \
                patch.object(qa.tokens,'pixels',side_effect=[bad,ValueError('flat')]) as checked:
            self.assertEqual(qa.visible(120,info,rows,logs,rgb),[[0,0,bad['inspect']],[0,1,'flat']])
            self.assertEqual([c.args[1] for c in checked.call_args_list],logs)

    def test_mock_success_and_changed_inputs(self):
        _,rows,logs = next(text_rows(118))
        score,trace = [json.dumps(data[0])+'\n' for data in (rows,logs)]
        spec = dict(count=1,entry=['env','method',0,1],missingOffset=1)
        raw = dict(frames={'00000.png':'cal'},checks=[dict(cells375=[])])
        opened = (qa.W/'desk118-v2-1234567890abcdef',spec,raw,dict(exit='test'))
        pulse = Mock()
        with patch.object(qa,'opened',return_value=opened) as load,patch.object(qa,'_sources',return_value={}), \
                patch.object(qa,'_calibration',return_value={}),patch.object(qa,'recheck_pilot'), \
                patch.object(qa,'sha',return_value='hash'),patch.object(qa,'_hashes'), \
                patch.object(qa,'read_frame',return_value=(Mock(),'cal')),patch.object(qa.desk,'pixels375',return_value=[]), \
                patch.object(qa.Path,'open',side_effect=[StringIO(s) for s in (score,trace)*2]):
            report = qa.verify(118,'key','test',pulse=pulse)
            self.assertTrue(report['ok'] and report['checks'][0]['calibration'])
            self.assertFalse(report['visualReview'] or report['humanApproved'] or report['finalCapture'])
            json.dumps(report,allow_nan=False)
            self.assertGreaterEqual(pulse.call_count,3)
            load.side_effect = [opened,(*opened[:3],dict(exit='changed'))]
            self.assertRaises(ValueError,qa.verify,118,'key','test',pulse=pulse)


if __name__=='__main__':
    unittest.main()
