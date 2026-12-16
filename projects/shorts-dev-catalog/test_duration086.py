import unittest
from decisions import video_seconds


class Clock(unittest.TestCase):
    def setUp(self):
        self.video = dict(codec_type="video", start_pts=0, duration_ts=384000,
                          time_base="1/15360", nb_frames="1500", avg_frame_rate="60/1")

    def test_existing_container(self):
        self.assertEqual(video_seconds({"format":{"duration":"25.125"}}), 25.125)

    def test_single_complete_excerpt(self):
        self.assertEqual(video_seconds({"streams":[self.video]}), 25.0)

    def test_inconsistent(self):
        for changes in [dict(nb_frames=1499), dict(start_pts=1), dict(codec_type="audio"),
                        dict(duration_ts=384001), dict(avg_frame_rate="0/1")]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                video_seconds({"streams":[{**self.video, **changes}]})

    def test_multiplexed(self):
        with self.assertRaises(ValueError):
            video_seconds({"streams":[self.video,self.video]})
