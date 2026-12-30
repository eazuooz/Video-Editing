"""Text-only regression checks for the #117 V3 schedule. No engine, images or audio."""
import json
import unittest
from hashlib import sha256

import prep117_states as prep
import score117 as score
import explain117 as guide


class ExposureInventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = prep.plan()

    def test_score(self):
        p = self.p
        self.assertEqual(set(p["bindings"]), set(score.VIEWS))
        self.assertEqual(sum(map(len, p["bindings"].values())), 3843)
        self.assertEqual((p["pilotStates"], len(p["pilotUsed"])), (74, 72))
        self.assertEqual((len(p["toFilm"]), p["traceRows"]), (960, 1818))
        self.assertEqual(sum(k == "pilot" for refs in p["bindings"].values() for k, _ in refs), 2109)
        data = prep.capture_bytes(p)
        self.assertEqual(sha256(data).hexdigest(),
                         "4997d0b17b5f0a48f28052438b3f5fad495e6631445f2260786fcb6cf2e5a981")
        self.assertEqual([json.loads(line) for line in data.splitlines()],
                         [score.pose(*pair) for pair in p["toFilm"]])
        self.assertFalse(p["pilotMediaRehashed"] or p["actualWordTiming"] or p["finalCapture"])

    def test_earliest_missing_only(self):
        seen = {prep.native_key(row) for row in prep.POSES}
        missing = []
        used = set()
        for i in score.VIEWS:
            for t in range(61):
                for spoken in (False, True):
                    state = prep.resolve(self.p, i, t, spoken)
                    src = guide.source_cue(i, spoken)
                    row = score.pose(src, 30 if src != i or i == 64 else t)
                    self.assertEqual(state["row"], row)
                    native = prep.native_key(row)
                    if native not in seen:
                        seen.add(native)
                        missing.append((i, t))
                    kind, j = state["primary"]
                    if kind == "pilot":
                        used.add(j)
                        actual = prep.POSES[j]
                    else:
                        actual = score.pose(*missing[j])
                    self.assertEqual(row["lanes"], actual["lanes"])
                    for field in ("road", "following", "uniform"):
                        self.assertEqual(row[field], actual[field])
        self.assertEqual(self.p["toFilm"], missing)
        self.assertEqual(self.p["pilotUsed"], sorted(used))
        self.assertFalse(used & {81, 82})

    def test_star_counterexample(self):
        for i in (45, 46):
            for t in (0, 15, 60):
                for spoken in (False, True):
                    z = prep.resolve(self.p, i, t, spoken)
                    self.assertEqual(z["row"], score.pose(43, 30))
                    self.assertEqual(z["primary"], ("pilot", 78))
                    self.assertEqual(z["prior"], ("pilot", 72) if spoken or i == 46 else None)
        self.assertNotEqual(score.validate(prep.POSES[82])[0]["wheel"],
                            score.validate(prep.POSES[72])[0]["wheel"])

    def test_unspoken_shutter(self):
        for i, spoken, serial in ((63, False, 116), (63, True, 116), (64, False, 116),
                                   (64, True, 121), (65, False, 121), (65, True, 121)):
            r = prep.resolve(self.p, i, 1, spoken)
            self.assertEqual(r["primary"], ("pilot", serial))
            self.assertEqual([m["sweep"] for m in score.validate(r["row"])],
                             [6., 3.] if serial == 116 else [3., 3.])

    def test_no_selector_or_period_alias(self):
        refs = self.p["bindings"]
        self.assertNotEqual(refs[66][60], refs[67][0])
        self.assertNotEqual(refs[67][60], refs[68][0])
        self.assertEqual(refs[68][60], refs[69][0])
        self.assertEqual(refs[4], refs[23])
        self.assertEqual(refs[35], refs[41])
        self.assertNotEqual(refs[35], refs[38])
        self.assertNotEqual(refs[4][0], refs[4][60])
        self.assertEqual(refs[4][60], refs[5][0])
        self.assertEqual(len(set(refs[34][40:])), 1)
        self.assertEqual(len(set(refs[6])), 5)

    def test_guide_tracks_requested_phase_and_post(self):
        self.assertEqual(len(set(self.p["bindings"][56])), 1)
        for t in range(61):
            phase = prep.resolve(self.p, 56, t, True)["row"]["phase"]
            self.assertAlmostEqual(phase, t / 60)
            z = prep.resolve(self.p, 37, t, True)["row"]
            post = guide.post_marker(z)
            self.assertEqual(post, 988 - 32*(t//2))
            self.assertEqual((post - score.validate(z)[0]["post"]) % 288, 0)

    def test_cadence_across_boundary(self):
        for i, start in ((47, 47), (48, 47), (49, 47), (50, 47), (51, 51), (52, 51), (53, 51), (54, 51)):
            for t in range(60):
                clock = (i - start)*60 + t
                row = prep.resolve(self.p, i, t, True)["row"]
                self.assertEqual([lane["frame"] for lane in row["lanes"]],
                                 [clock//2 if start == 47 else clock, clock])
                self.assertEqual([lane["turns"] for lane in row["lanes"]], [1, 1 if start == 47 else 2])

    def test_bad_requests_and_evidence_fail(self):
        for args in ((1, 0, True), (45, 61, True), (46, False, True), (64, -1, False), (37, 0, 1)):
            with self.assertRaises(ValueError):
                prep.resolve(self.p, *args)
        with self.assertRaises(ValueError):
            prep.pinned(prep.REVIEW, "0"*64)
        broken = dict(self.p, bindings={4: [("pilot", 72)]})
        with self.assertRaises(ValueError):
            prep.resolve(broken, 4, 0, True)

    def test_bad_trace_and_wrong_card(self):
        form, report, cards, pins = prep._inputs()
        trace = prep.records(prep.PILOT / "trace.jsonl", pins["trace"])
        trace[0]["tick"] += 1
        with self.assertRaises(ValueError):
            prep._verify_trace(report, prep.POSES, trace)
        next(x for x in cards["rows"] if x["cue"] == 64 and not x["spoken"])["frame"] = 121
        with self.assertRaises(ValueError):
            prep._verify_cards(self.p, form, report, cards)


if __name__ == "__main__":
    unittest.main()
