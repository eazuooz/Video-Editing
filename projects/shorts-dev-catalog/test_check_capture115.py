"""Synthetic geometry and tamper checks. Never open, render or write any media."""
import json
import unittest
from unittest.mock import patch

import check_capture115 as qa
import drop115
import score115


def pair(row, frame=0):
    result = []
    for j in range(2):
        boards = []
        for k in range(1 + int(j == 1 and row['view'] == 10)):
            state = score115.expected(row, k == 1)
            boards.append({**state, **score115.anchors(row, state, j, k == 1)})
        result.append(dict(frame=frame, panel=j, view=row['view'], tick=row['tick'], id=row['id'], boards=boards))
    return result


class CheckCapture115(unittest.TestCase):
    def test_sand_geometry(self):
        row = score115.pose(37, 25)
        records = pair(row)
        _, info = qa.measure(row, 0, list(map(json.dumps, records)))
        self.assertEqual(len(info['boards']), 3)
        for field, value in [('frame', False), ('panel', 1), ('tick', 24)]:
            broken = [dict(records[0], **{field: value}), records[1]]
            with self.assertRaises(ValueError):
                qa.measure(row, 0, list(map(json.dumps, broken)))
        records[1]['boards'][1]['grain'][1] += .3
        with self.assertRaises(ValueError):
            qa.measure(row, 0, list(map(json.dumps, records)))

    def test_drop_geometry(self):
        row = drop115.pose(14, 48)
        sample = dict(frame=3, pose=row, boards=drop115.expected(row))
        _, result = qa.measure(row, 3, [json.dumps(sample)])
        self.assertEqual(result['floor'], [3, 4])
        with self.assertRaises(ValueError):
            qa.measure(row, 4, [json.dumps(sample)])
        sample['boards'][2]['columns'][1] += 3
        with self.assertRaises(ValueError):
            qa.measure(row, 3, [json.dumps(sample)])

    def test_route_uses_new_cue_not_model_id(self):
        route = [('pilot', 0)]*61
        route[1] = ('new', 0)
        bank = dict(poses=[score115.pose(12, 1)], route={'16': route})
        self.assertEqual(qa.cue_map(bank), {0: 16})
        route[2] = ('new', 0)
        with self.assertRaises(ValueError):
            qa.cue_map(bank)

    def test_samples_include_transition(self):
        rows = [drop115.pose(13, t) for t in range(61)]
        indices = qa.samples(rows)
        self.assertTrue({0, 11, 12, 20, 21, 30, 56, 57, 60}.issubset(indices))
        rows = [score115.pose(21, t) for t in range(61)]
        self.assertTrue({0, 30, 31, 32, 60}.issubset(qa.samples(rows)))

    def test_provenance_checks_child_and_exit(self):
        cfg = {'count': 67, 'bank': 'drop115'}
        folder = qa.W/'drop115-1234567890abcdef'
        child = dict(launch='a', pid=123, created=50.0)
        end = dict(child='b', exitCode=0, count=67, nativeAuditPending=True, trace='trace')
        def validate(alive):
            with patch.object(qa, 'document', side_effect=[(cfg, 'a'), (child, 'b'), (end, 'c')]), \
                 patch.object(qa.cap.bind, 'local', side_effect=lambda p, root: p):
                return qa.provenance(folder, cfg, lambda identity: alive)
        self.assertEqual(validate(False)['trace'], 'trace')
        with self.assertRaises(ValueError):
            validate(True)
        end['child'] = 'wrong'
        with self.assertRaises(ValueError):
            validate(False)


if __name__ == '__main__':
    unittest.main()
