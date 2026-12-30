import unittest

import frames130 as player
import score130 as score
from series import read


class Tests(unittest.TestCase):
    def test_states(self):
        index = player.catalogue(read(player.PILOT))
        rows = [score.pose(i,t) for i in score.VIEWS for t in range(61)]
        resolved = player.lookup(rows,index)
        self.assertEqual((len(rows),len(index),len(set(resolved))), (3294,92,92))
        self.assertEqual({k[0] for k in index}, set(range(1,19)))

    def test_conflict(self):
        proof = read(player.PILOT)
        seen = set()
        for row in proof['checks']:
            name = player.key(row['pose'])
            if name in seen:
                proof['frames'][f"{row['frame']:05}.png"] = '0'*64
                with self.assertRaisesRegex(ValueError, 'conflict'):
                    player.catalogue(proof)
                return
            seen.add(name)
        self.fail('Expected repeat capture for a stationary clock')

    def test_static_clock_has_multiple_stages(self):
        before,after = score.pose(56,29),score.pose(56,30)
        self.assertEqual(before['clock'],after['clock'])
        self.assertNotEqual(player.key(before),player.key(after))
        with self.assertRaisesRegex(ValueError,'Unmeasured'):
            player.lookup([after], {player.key(before):(0,'')})
        with self.assertRaisesRegex(ValueError,'Inconsistent'):
            player.key(dict(after,stage=before['stage']))

    def test_reverse_cursor(self):
        rows=[score.pose(i,t) for i in [27,28,29] for t in range(61)]
        states=player.lookup(rows,player.catalogue(read(player.PILOT)))
        self.assertEqual(len(set(states)),10)
        self.assertEqual([score.expected(x)['upper'] for x in (rows[0],rows[-1])],[34,25])


if __name__ == '__main__':
    unittest.main()
