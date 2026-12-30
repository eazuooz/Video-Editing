"""No filesystem writes, browser launch, worker, or production output required."""
from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import board130 as b


def fixture():
    # Equal measured edges at seven joins. The other 52 retain short natural gaps.
    rows,clock = [],[]
    for i in range(60):
        a = i*118
        z = 7058 if i==59 else a+(118 if i<7 else 110)
        rows.append(dict(id=i+1,ko='문장',en='A sentence.',start=a,end=z))
        clock.append(dict(id=i+1,ko='문장',start48=a*800,end48=z*800,captionStart=a,captionEnd=z))
    final = deepcopy(rows)
    final[53]['en'] = 'It turned between updates.'
    return dict(frames=7063,cues=clock),rows,final


def board_html():
    articles = [f'<article id="e{i:03}"><p>unchanged {i}</p></article>' for i in range(1,209)]
    articles[129] = '<article id="e130" data-stage="planned" data-engine="Unity">plan</article>'
    return ('새 검수본 95 / 185 남은 90편'+''.join(articles)).encode()


def playback():
    return dict(mode='player',source='s',validation='a',method=b.PROBE_SHA,src=b.URL,sha='b',
                dimensions=[1080,1920],ended=True,rate=1,dropped=0,drops=[],audioBytes=12,
                videoBytes=254,duration=b.FRAMES/60,elapsed=b.FRAMES/60+.15,
                outputMuted=True,humanPlayback=False,decoded=b.FRAMES,callbacks=b.FRAMES,
                seen=[0,(b.FRAMES-1)/60],events=[['waiting',0],['playing',0],['pause',117.7],['ended',117.7]])


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self,tag,attrs):
        self.links.extend(v for a,v in attrs if a in ('href','src','poster'))


class Board(unittest.TestCase):
    def test_local_player(self):
        raw = b.page('벽 <문> & 빛',b.FILES).decode()
        links = Links()
        links.feed(raw)
        self.assertEqual(set(links.links),{(b.FOLDER/k).as_uri() for k in b.FILES})
        self.assertEqual(raw.count('<video '),1)
        self.assertIn('벽 &lt;문&gt; &amp; 빛',raw)
        self.assertIn('1분 57.72초',raw)
        with self.assertRaises(ValueError):
            b.page('제목',b.FILES-{'cover.jpg'})

    def test_real_gaps_and_caption_free_end(self):
        timeline,source,final = fixture()
        targets = b.clock(timeline,source,final)
        self.assertEqual((len(targets),targets[0],targets[-1]),(180,0,7062))
        for i,k,v in [(53,'en','wrong'),(12,'start',final[11]['end']),(59,'end',b.FRAMES),(5,'ko','다름')]:
            with self.subTest(i),self.assertRaises(ValueError):
                changed = deepcopy(final)
                changed[i][k] = v
                b.clock(timeline,source,changed)
        timeline['cues'][14]['end48'] += 1
        with self.assertRaises(ValueError):
            b.clock(timeline,source,final)

    def test_playback_is_not_approval(self):
        record = playback()
        b.playback_check(record,'player','s','a','b',[])
        for k,v in dict(rate=1.5,outputMuted=False,humanPlayback=True,dropped=1,decoded=b.FRAMES-1,
                        src='foreign',source='changed',audioBytes=0,events=[['ended',117.7]]).items():
            with self.subTest(k),self.assertRaises(ValueError):
                b.playback_check(dict(record,**{k:v}),'player','s','a','b',[])

    def test_seek_uses_every_target(self):
        targets = b.clock(*fixture())
        record = dict(playback(),mode='board',callbacks=len(targets),
                      seen=[[n,min(n/60+.3,b.FRAMES/60)] for n in targets],
                      events=[['shown',n] for n in targets])
        b.playback_check(record,'board','s','a','b',targets)
        record['seen'].pop(4)
        with self.assertRaises(ValueError):
            b.playback_check(record,'board','s','a','b',targets)

    def test_update_only_130(self):
        article = '<article id="e130" data-stage="video">'+b.URL+'</article>'
        stat = dict(newReady=list(range(13,108)),remaining=[130]+list(range(131,220)),
                    rows={f'{i:03}':dict(n=i) for i in range(1,209)},environment={})
        stat['rows']['130'].update(planSha=b.PLAN_SHA,local='',title='game',status='plan',
                                  refs=['B84'],engines='Unity')
        head = 'title\r\n'+'previous\r\n'*224
        table = (head+'130,B84,channel,ref,url,game,plan,Unity,info,done,\r\n').encode('utf-8-sig')
        prior = {'references.csv':table,'work.html':board_html(),'review.html':board_html(),
                 'status.json':b.encode(stat)}
        with patch.object(b,'card',return_value=article),\
             patch.object(b,'scope_check',side_effect=lambda s:s['remaining']),\
             patch.object(b,'production_order',return_value=stat['remaining'][1:]):
            result = b.updated(prior,dict(title='game, two'))
        data = json.loads(result['status.json'])
        self.assertEqual(data['remaining'],stat['remaining'][1:])
        self.assertEqual(data['newReady'],stat['newReady']+[130])
        for k,v in data['rows'].items():
            if k!='130':
                self.assertEqual(v,stat['rows'][k])
        self.assertEqual(data['rows']['130']['local'],b.URL)
        self.assertTrue(result['references.csv'].startswith(head.encode('utf-8-sig')))
        self.assertIn('"game, two"',result['references.csv'].decode())
        for k in ('review.html','work.html'):
            self.assertIn('남은 89편',result[k].decode())
            self.assertIn(article,result[k].decode())
            self.assertEqual(result[k].count(b'unchanged '),207)
            with self.assertRaises(ValueError):
                b.html_update(result[k],article)

    def test_card_uses_source_pts_and_current_title(self):
        timeline = dict(shots=[dict(shot='G1',start=0,count=60,sourceFirst=30,sourceStop=90)])
        copy = dict(edits=[dict(shot='G1',firstPts=15360*152,endPts=15360*153)])
        data = {b.PLAN:{},b.QA.parent/'pass-1.json':{},b.QA/'timeline.json':timeline,b.COPY:copy}
        doc = dict(duration=117.7167,version='test',visualReview='visual',audioReview='audio',
                   reviews=[],files={k:'sha' for k in b.FILES})
        with patch.object(b,'read',side_effect=lambda p:data[p]),patch.object(b.dashboard,'check'),\
             patch.object(b.dashboard,'source',return_value=dict(url='https://example.org',channel='test')),\
             patch.object(b.dashboard,'details',return_value=''),patch.object(Path,'read_text',return_value='title'):
            result = b.card(doc,dict(title='현재 제목 #게임제작'),{})
            self.assertIn('현재 제목 #게임제작',result)
            self.assertIn('원본 152.000–153.000초',result)
            self.assertNotIn('원본 0.500',result)
            self.assertIn((b.FOLDER/'player.html').as_uri(),result)
            self.assertIn(b.URL,result)

    def test_install_checks_receipt_and_english_corrections(self):
        _,original,final = fixture()
        receipt = dict(versionKey=b.KEY,frames=b.FRAMES,duration=b.FRAMES/60,holds=[],
                       uploaded=False,humanApproved=False,releaseApproved=False,publicUseConfirmed=False,
                       files={'a':'b'},title='현재 제목 #게임제작',browserPlayback=dict(proof='proof'),
                       englishCorrections={'54':final[53]['en']})
        data = {b.PLAN:dict(lines=original),b.COPY:dict(ko=dict(title=receipt['title'])),
                b.QA/'final-english.json':dict(corrections=dict(receipt['englishCorrections']))}
        with patch.object(b,'read',side_effect=lambda p:data[p]),patch.object(b,'sha',return_value='pin'),\
             patch.object(b,'package',return_value=(receipt['files'],final,[])),\
             patch.object(b,'replay',return_value=dict(sha256='proof')),\
             patch.object(b.dashboard,'confirmed',return_value=receipt):
            b.deliverable('pin')
            for k,v in [('holds',['unresolved']),('title','old'),('englishCorrections',{}),('uploaded',True)]:
                with self.subTest(k),patch.dict(receipt,{k:v}),self.assertRaises(ValueError):
                    b.deliverable('pin')

    def test_duplicate_and_wrong_schema(self):
        with self.assertRaises(ValueError):
            b.html_update(board_html()+b'<article id="e130">duplicate</article>',b.URL)
        with self.assertRaises(ValueError):
            b.csv_update(b'130,two\n130,two\n',{},{})

    def test_conflicting_live_board_cannot_be_overwritten(self):
        doc = dict(previous={'status.json':'old'},files={'status.json':'next'})
        with patch.object(b,'hashes',side_effect=[doc['previous'],doc['files'],{}]),\
             patch.object(b.os,'replace') as replace,patch.object(b,'keep') as keep:
            with self.assertRaises(ValueError):
                b.replace_board(Path('mock'),doc)
            replace.assert_not_called()
            keep.assert_not_called()

    def test_partial_install_rolls_back_only_own_changes(self):
        old = {name:b'v0' for name in b.PAGES}
        new = {name:b'v1' for name in b.PAGES}
        folder = Path('mock')
        store = {p/k:data for p,files in [(folder/'before',old),(folder,new),(b.O,old)]
                 for k,data in files.items()}
        def replace(temp,dest):
            if dest.name=='review.html':
                raise OSError('locked browser page')
            store[dest] = store.pop(temp)
        with patch.object(b,'canonical',side_effect=lambda p:p),\
             patch.object(b,'sha',side_effect=lambda p:store[p]),\
             patch.object(b,'keep',side_effect=store.__setitem__),\
             patch.object(Path,'read_bytes',side_effect=lambda:b'v1') as read,\
             patch.object(b.os,'replace',side_effect=replace):
            read.side_effect = [b'v1']*3+[b'v0']*2
            with self.assertRaises(OSError):
                b.replace_board(folder,dict(previous=old,files=new))
            self.assertEqual(b.hashes(b.O),old)


if __name__=='__main__':
    unittest.main()
