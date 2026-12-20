"""Use synthetic take lengths for sizing, never release them as voice evidence."""
import copy
import unittest
import cue106 as cue
import film106 as film
import flight106 as flight
import lock106
from series import read


def fixture():
    plan=lock106.proposal()
    items,checks,raw=[],[],[]
    for line in plan['lines']:
        i=line['id']
        digest=f'{i:064x}'
        samples=24000+i
        items.append(dict(id=i,shot=line['shot'],file=f'c{i:03}.wav',samples=samples,sha256=digest))
        checks.append(dict(id=i,sha256=digest,expected=line['ko'],seconds=samples/24000,
                           firstActiveMs=10,lastActiveMs=975))
        raw.append(dict(scene=f'c{i:03}',audio_sha256=digest,words=[
            dict(text='첫째',timestamp=[.01,.48]),dict(text='둘째',timestamp=[.48,.98])]))
    return plan,dict(items=items),dict(items=checks),raw,read(flight.LOG)


class Timeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args=fixture()
        cls.job,cls.rows=cue.build(*cls.args)

    def test_full_clock(self):
        film.check_clock(self.job,self.rows)
        self.assertEqual(len(self.rows)+762,self.job['frames'])
        self.assertEqual(self.job['gameFrames'],self.job['uniqueGameFrames'])
        self.assertEqual(len(self.job['cues']),62)
        for c in self.job['cues']:
            self.assertGreaterEqual(c['silence'],400*c['lead'])
            self.assertEqual(c['silence']+c['samples'],c['count']*400)
            self.assertEqual(c['edges']['start'],c['lead'])
            self.assertEqual(c['edges']['release'],c['lead']+59)

    def test_exact_fit_single_and_multiple(self):
        checks=self.args[2]['items']
        for name in flight.GAMES:
            ids=flight.INSERTS[name]
            lengths={i:30 for i in ids}
            n=flight.TOTALS[name]
            gaps=sum(cue.pause(checks[i-1],checks[i],30,False) for i in ids[:-1])
            lengths[ids[-1]]=n-30*(len(ids)-1)-gaps
            got=cue.game_timing(name,dict(frames=n),lengths,checks)
            self.assertEqual(sum(k for lead,k in got.values()),n)
            self.assertEqual(got[ids[0]][0],0)
            lengths[ids[-1]]+=1
            with self.assertRaises(ValueError):
                cue.game_timing(name,dict(frames=n),lengths,checks)

    def test_wrong_audio_and_reused_frame(self):
        plan,voice,audit,raw,limits=copy.deepcopy(self.args)
        raw[0]['audio_sha256']=raw[1]['audio_sha256']
        with self.assertRaises(ValueError):
            cue.build(plan,voice,audit,raw,limits)
        cues=copy.deepcopy(self.job['cues'])
        pts=cues[0]['sourcePts']
        pts[1]=pts[0]
        with self.assertRaises(ValueError):
            flight.validate(cues)


if __name__=='__main__':
    unittest.main()
