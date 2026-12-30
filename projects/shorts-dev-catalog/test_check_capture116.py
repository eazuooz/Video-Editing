"""#116 verifier tests. No capture folder, pilot ledger, image file or process access."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import check_capture116 as audit
import test_check_field116_v2 as synth

model, cap, verify = audit.model, audit.cap, audit.verify


def fake_trace(rows, old=False):
    header = verify.base.header if old else synth.panel
    records = [header(i,row,j) for i,row in enumerate(rows) for j in (0,1)]
    trace = b'\r\n'.join(map(cap.encoded,records))
    data = b''.join(synth.corners(row,j) for row in rows for j in (0,1))
    return trace, data


class CheckCapture116(unittest.TestCase):
    def test_launch_chain(self):
        folder = Path('mock')
        cfg = dict(count=1141)
        one = cap.encoded(cfg)
        two = cap.encoded(dict(pid=1,created=3.14,launch=verify.sha(one)))
        final = dict(count=1141,exitCode=0,child=verify.sha(two),nativeAuditPending=True)
        with patch.object(audit,'file',side_effect=[one,two,cap.encoded(final)]):
            self.assertEqual(audit.receipts(folder,cfg,lambda p:False)[1],final)
        with patch.object(audit,'file',side_effect=[one,two,cap.encoded(final)]):
            self.assertRaises(ValueError,audit.receipts,folder,cfg,lambda p:True)
        for bad in [dict(exitCode=1),dict(child='stale'),dict(count=37)]:
            with patch.object(audit,'file',side_effect=[one,two,cap.encoded(dict(final,**bad))]):
                self.assertRaises(ValueError,audit.receipts,folder,cfg,lambda p:False)

    def test_measurement_all_shots_and_failures(self):
        rows = [model.packet(s,t//2) for s,t in model.LAST_TICK.items()]
        trace, data = fake_trace(rows)
        measured = audit.measure(trace,data,rows)
        for i,row in enumerate(rows):
            audit.guide.match(row, measured[i])
        self.assertRaises(ValueError,audit.measure,trace,data[:-16],rows)
        self.assertRaises(ValueError,audit.measure,trace,data+b'\0',rows)
        self.assertRaises(ValueError,audit.measure,trace,b'\0\0\x80\x7f'+data[4:],rows)
        self.assertRaises(ValueError,audit.measure,b'\n'.join(trace.splitlines()[::-1]),data,rows)

    def test_pilot_sparse_offsets_and_field_reuse(self):
        rows = [audit.score116.pose(i,t) for i,t in ((21,60),(49,60),(55,0),(57,25))]
        trace, data = fake_trace(rows,True)
        measured = audit.measure(trace,data,rows,version='v1',selected={1,3})
        self.assertEqual(set(measured), {1,3})
        for i,s,t in ((1,'D8',0),(3,'D10',25)):
            row = model.packet(s,t)
            audit.equivalent(row, dict(rows[i], shot=s))
            audit.guide.match(row,measured[i])
        self.assertRaises(ValueError,audit.measure,trace,data[:-16],rows,version='v1',selected={1})

    def test_pixel_flags_differ_from_bad_hash(self):
        row = model.packet('D12',60)
        panels = audit.measure(*fake_trace([row]),[row])[0]
        rgb = synth.synthetic(row)
        flags = []
        with patch.object(audit,'file',return_value=b'mock'), patch.object(verify,'decode',return_value=rgb):
            audit.inspect(Path('mock'),0,row,panels,flags,verify.sha(b'mock'))
            self.assertEqual(flags,[])
            rgb.fill(0)
            audit.inspect(Path('mock'),0,row,panels,flags)
            self.assertEqual(flags[0]['shot'],'D12')
            self.assertRaises(ValueError,audit.inspect,Path('mock'),0,row,panels,flags,'changed')

    def test_every_local_tick_and_bad_turn(self):
        # Simulate the layout using only CPU states. No pilot JPG or PNG is used.
        slots, records, index = {}, [], {}
        for s,last in model.LAST_TICK.items():
            ptrs = slots[s] = []
            for t in range(last+1):
                row = model.packet(s,t)
                key = cap.native_key(row)
                if key not in index:
                    index[key] = dict(source='new',frame=len(records))
                    records.append(dict(shot=s,tick=t,panels=[],pngSha=key))
                ptrs.append(index[key])
        self.assertEqual(len(records),1183)
        with patch.object(audit.guide,'match'), patch.object(audit,'width',return_value=1) as width:
            self.assertEqual(audit.routes(slots,records,[]),[])
            bad = deepcopy(slots)
            bad['D13'][61] = bad['D13'][60]
            self.assertRaises(ValueError,audit.routes,bad,records,[])
            bad = deepcopy(slots)
            bad['D1'][0] = dict(source='new',frame=-1)
            self.assertRaises(ValueError,audit.routes,bad,records,[])
            width.return_value = 900
            self.assertRaisesRegex(ValueError,'label',audit.routes,slots,records,[])

    def test_sheet_sampling_includes_both_sides_of_switches(self):
        cues = [dict(shot=s,focusTick=t) for s,rows in audit.prep116.CUES.items() for _,t,_,_ in rows]
        keys = audit.sheet_keys(cues)
        self.assertEqual(len(set(keys)),len(keys))
        for s,ts in [('D3',[120,121,241,242]), ('D5',[29,30,31]),
                     ('D10',[13,14,24,25,51,52]), ('D13',[59,60,61,120])]:
            self.assertTrue(all((s,t) in keys for t in ts))
        with patch.object(audit,'tile',return_value=None), patch.object(audit.Image,'new') as image:
            pages = list(audit.sheets({'flags':[]},cues))
            self.assertTrue(image.called)
            for lang in ('ko','en'):
                self.assertEqual([k for name,group,_ in pages if name.startswith(lang) for k in group],keys)

    def test_junction_scope(self):
        self.assertTrue(audit.expected_path(cap.W))
        with self.assertRaises(ValueError):
            audit.expected_path(cap.P)
        self.assertFalse(audit.expected_path(cap.W/'..'/'work'))
        with patch.object(Path,'resolve',return_value=Path('F:/moved')):
            self.assertFalse(audit.expected_path(cap.W))

    def test_end_to_end_mock_capture(self):
        # A two-frame isolated fixture exercises settings, receipt and native inventory validation.
        folder = Path('mock')
        rows = [model.packet('D2',0),model.packet('D12',60)]
        trace, data = fake_trace(rows)
        prop = b'{"file":"reed"}'
        settings = {'.txt':b'reed\n','.jsonl':b'\n'.join(map(cap.encoded,rows))}
        batch = dict(requested=[['D2',0],['D12',60]], reuse=[], bindings={'D2':[]})
        key = verify.sha(cap.encoded(batch))
        cfg = dict(count=2,vertices=len(data)//16,routing=key,reuse=[],settings={})
        exit_info = dict(trace=verify.sha(trace),corners=verify.sha(data))
        names = [folder/'00000.png',folder/'00001.png']
        files = {folder/'prop.json':prop,folder/'done.txt':b'6000.6.0f1 2',
                 folder/'trace.jsonl':trace,folder/'corners.f32':data, names[0]:b'0',names[1]:b'1'}
        files.update({folder.with_suffix(k):v for k,v in settings.items()})
        def mock_rgb(data):
            rgb = synth.synthetic(rows[int(data)])
            if data == b'0':
                # D2 has a much tighter lens than the original six-pose fixture.
                rgb[350:386,360:380] = (71,93,192)
            return rgb
        with patch.multiple(audit, COUNT=2,VERTICES=len(data)//16,ROUTING=key), \
             patch.object(cap,'prepare',return_value=('mock',cfg,{},settings)), \
             patch.object(cap,'layout',return_value=batch), patch.object(cap,'sha',return_value=audit.DRIVER), \
             patch.object(cap.native,'job_dir',return_value=folder), \
             patch.object(audit,'expected_path',side_effect=lambda p: p==folder),patch.object(Path,'glob',return_value=names), \
             patch.object(audit,'file',side_effect=files.__getitem__), \
             patch.object(audit,'receipts',return_value=({},exit_info)), \
             patch.object(audit,'pilots',return_value=[]), patch.object(audit,'routes',return_value=[]), \
             patch.object(verify,'PROP',verify.sha(prop)), \
             patch.object(verify,'decode',side_effect=mock_rgb):
            result = audit.check(folder,alive=lambda p: False)
            self.assertEqual((result['count'],result['traceCount']),(2,4))
            self.assertTrue(result['ok'],result['flags'])
            self.assertFalse(result['humanApproved'] or result['visualReview'])
            json.dumps(result,allow_nan=False)
            files[folder/'corners.f32'] = b'wrong'
            self.assertRaises(ValueError,audit.check,folder,alive=lambda p:False)
            files[folder/'corners.f32'] = data
            names.pop()
            self.assertRaises(ValueError,audit.check,folder,alive=lambda p:False)


if __name__ == '__main__':
    unittest.main()
