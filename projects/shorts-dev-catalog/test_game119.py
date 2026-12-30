"""#119 metadata and mock RGB only. No AAC, movie files, jobs or board changes."""
from copy import deepcopy
from hashlib import sha256
import unittest
from unittest.mock import Mock, patch

import game119 as g


def clock(plan):
    """Synthetic word windows deliberately exercise every licensed local crop boundary."""
    cues = []
    start = game = 0
    for line in plan['lines']:
        i,name = line['id'],line['shot']
        count = {1:80,2:120,3:152,43:220,44:86,66:40,67:114}.get(i,60)
        c = dict(line,start=start,count=count)
        if name in g.TARGETS:
            word,anchor,_ = g.TARGETS[name]
            hit = start+{2:15,43:138,67:4}.get(i,2)
            phrase = word if i==anchor else line['ko'].split()[0].strip('?,')
            tokens = line['ko'].split()
            k = tokens.index(phrase) if i==anchor else 0
            changes = dict(phrase=phrase,words=[phrase],firstWord=k,afterWord=k+1,
                           start48=hit*800,end48=hit*800+3840,frame=hit)
            c.update(firstWord=0,afterWord=len(tokens),captionStart=start+1,captionEnd=start+count-1,
                     start48=(start+1)*800,end48=(start+count-1)*800,changes=changes,anchorFrame=hit)
            game += count
        cues.append(c)
        start += count
    for name,s in plan['gameShots'].items():
        g.attach_game([c for c in cues if c['shot']==name],s)
    gate = dict(n=119,plan=g.PLAN,acceptedRaw=True,listened=True,reviewed=list(range(1,68)),holds=[])
    return dict(n=119,plan=g.PLAN,sourceAudio=False,localReviewOnly=True,fps=60,
                samples48=start*800,frames=start,gameFrames=game,engineFrames=start-game,cues=cues,gate=gate)


class TABS(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = g._read(g.binding.PLAN,g.PLAN)
        cls.log = g._records(cls.plan)
        cls.job = clock(cls.plan)
        cls.rows = g.index(cls.job,cls.plan,cls.log)

    def test_both_studies_and_exact_endpoints(self):
        self.assertEqual(len(self.rows),352+306+154)
        for name,(word,i,hit) in g.TARGETS.items():
            start,stop,x,w = g.BOUNDS[name]
            rows = [r for (shot,_),r in self.rows.items() if shot==name]
            self.assertEqual([r['pts'] for r in rows],list(range(start*1001,stop*1001,1001)))
            event = self.rows[name,hit*1001]
            c = self.job['cues'][i-1]
            self.assertEqual((event['frame'],event['id']),(c['anchorFrame'],i))
            self.assertEqual(c['changes']['phrase'],word)
            self.assertEqual(event['viewport'],(x,0,x+w,w))
        second = self.rows['G3',19012*1001]
        self.assertEqual(second['sourceIndex'],130)
        self.assertEqual(second['crop'],'aa12c611004f227446be215e36774d301c541ce02aafb585085ef8d1a6d5f8c4')
        self.assertTrue(all(r['pointerForbidden'] for (name,_),r in self.rows.items() if name=='G3'))
        self.assertNotIn(('G3',32380*1001),self.rows)

    def test_g2_repeat_and_marker_limit(self):
        r = self.rows
        self.assertEqual(r['G2',8597*1001]['crop'],r['G2',8598*1001]['crop'])
        self.assertEqual(r['G2',8597*1001]['frame']+1,r['G2',8598*1001]['frame'])
        self.assertFalse(r['G2',8732*1001]['pointerForbidden'])
        self.assertTrue(r['G2',8733*1001]['pointerForbidden'])

    def test_cover_and_credit(self):
        still = g.cover_row(self.plan,self.log)
        self.assertEqual((still['frame'],still['shot'],still['sourceIndex'],still['pts']),(None,'G2',150,8670662))
        self.assertEqual(still['crop'],self.rows['G2',still['pts']]['crop'])
        self.assertEqual(self.log['credit']['author'],'No Copyright Gameplay')
        for k,v in [('publicUseConfirmed',True),('sourceAudio',True),('status','draft')]:
            self.assertRaises(ValueError,g._records,dict(self.plan,**{k:v}))
        changed = dict(self.log,credit=dict(self.log['credit'],license='unknown'))
        self.assertRaises(ValueError,g.index,self.job,self.plan,changed)

    def test_unreviewed_replacement_or_crop(self):
        for tag in ('G1','G2','G3','cover'):
            log = deepcopy(self.log)
            log['shots'][tag]['pixels'][0] = 'different'
            self.assertRaises(ValueError,g.index,self.job,self.plan,log)
            self.assertRaises(ValueError,g.cover_row,self.plan,log)
        plan = deepcopy(self.plan)
        plan['gameShots']['G3']['scout'] = 131
        self.assertRaises(ValueError,g.index,self.job,plan,self.log)

    def test_no_retime_or_overwrite(self):
        last = self.job['cues'][-2:]
        record = self.plan['gameShots']['G3']
        self.assertRaises(ValueError,g.attach_game,last,record)
        for delay in (True,False):
            group = deepcopy(last)
            for c in group:
                for key in ('sourceFrame','sourcePts','sourceSha','clip','viewport','window','sourceAudio'):
                    del c[key]
            c = group[-1]
            if delay:
                c['anchorFrame'] += 1
                c['changes']['frame'] += 1
                c['changes']['start48'] += 800
            else:
                c['count'] += 1
            before = deepcopy(group)
            self.assertRaisesRegex(ValueError,'G3',g.attach_game,group,record)
            self.assertEqual(before,group)

    def test_bad_anchor_or_missing_policy(self):
        for which,change in [(2,dict(changes=None)),(43,dict(sourceAudio=True)),(67,dict(sourceFrame=19013)),
                             (66,dict(viewport=[605,0,984,984])),(1,dict(clip='other')),(4,dict(sourcePts=[]))]:
            job = deepcopy(self.job)
            job['cues'][which-1].update(change)
            self.assertRaises(ValueError,g.index,job,self.plan,self.log)
        job = deepcopy(self.job)
        job['cues'][-1]['changes']['phrase'] = '쓰러질'
        self.assertRaises(ValueError,g.index,job,self.plan,self.log)
        job = deepcopy(self.job)
        job['cues'][1]['sourcePts'][0] += 1001
        self.assertRaises(ValueError,g.index,job,self.plan,self.log)
        job = dict(self.job,gate=dict(self.job['gate'],holds=['missing']))
        self.assertRaises(ValueError,g.index,job,self.plan,self.log)

    def test_prepare_hashes_only_the_local_copy_after_validation(self):
        seen = []
        real = g.sha
        def fake(path):
            if path.suffix=='.mp4':
                seen.append(path)
                return self.log['source'] if len(seen)==1 else 'drift'
            return real(path)
        with patch.object(g,'sha',fake),patch.object(g,'frames',side_effect=AssertionError):
            self.assertRaises(ValueError,g.prepare,dict(self.job,gameFrames=0))
            self.assertFalse(seen)
            self.assertEqual(g.prepare(self.job),self.rows)
            self.assertRaisesRegex(ValueError,'Changed game source',g.prepare,self.job)
        self.assertEqual(seen,[g.SOURCE,g.SOURCE])

    def test_reader_checks_pixels_then_enlarges_once(self):
        entry = dict(self.rows['G3',19012*1001],full=sha256(b'rgb').hexdigest(),crop=sha256(b'legs').hexdigest())
        full = Mock(mode='RGB',size=(1920,1080))
        full.tobytes.return_value = b'rgb'
        crop = full.crop.return_value
        crop.size = (900,900)
        crop.tobytes.return_value = b'legs'
        pts = entry['pts']
        def packets(first):
            yield Mock(pts=first,to_image=Mock(return_value=full))
        with patch.object(g,'frames',side_effect=packets):
            reader = g.Reader({('G3',pts):entry})
            reader('G3',pts)
            reader('G3',pts)
            full.crop.assert_called_once_with((540,0,1440,900))
            crop.resize.assert_called_once_with((1080,1080),g.Image.Resampling.LANCZOS)
            self.assertEqual(reader.seen,{entry['frame']})
            reader.close()
            for field in ['crop','full','viewport']:
                reader = g.Reader({('G3',pts):dict(entry,**{field:'tamper'})})
                self.assertRaises(ValueError,reader,'G3',pts)
                self.assertIsNone(reader.cursor)
                self.assertFalse(reader.seen)
            self.assertEqual(crop.resize.call_count,1)


if __name__=='__main__':
    unittest.main()
