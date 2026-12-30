"""Synthetic revision-board checks. Never open the board, browser or videos."""
import csv
import json
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import patch

import revised_board as b


def timeline(n):
    count = b.SCOPE[n][2]
    cues, subtitles = [], []
    for i in range(count):
        start = 90*i
        cues.append(dict(id=i+1,ko='문장',en='old',start=start,count=90,start48=(start+3)*800-9,
                         end48=(start+85)*800-17,captionStart=start+3,captionEnd=start+85))
        subtitles.append(dict(id=i+1,ko='문장',en='new' if not i else 'old',start=start+3,end=start+85))
    return dict(n=n,plan=b.PINS[n],fps=60,frames=count*90,samples48=count*72000-2,
                localReviewOnly=True,sourceAudio=False,cues=cues),subtitles


def prior():
    skip = [101,102,104,105,107,108,109]
    ready = [i for i in range(13,115) if i not in skip]+[130]
    rows = {f'{i:03}':dict(n=i, original='unchanged') for i in range(1,209)}
    lines = ['header\r\n']
    cards = ['새 검수본 96 / 185 · 남은 89편']
    for i in range(1,209):
        if i in b.SCOPE:
            ref = b.SCOPE[i][0]
            rows[str(i)] = dict(n=i,refs=[ref],title=f'old{i}',status='wait',local='',engines='',planSha=None)
            lines.append(f'{i},{ref},channel,ref,url,old{i},wait,,,auto,\r\n')
            cards.append(f'<article id="e{i}" data-stage="waiting" data-engine="">old{i}</article>')
        else:
            lines.append(f'{i},other\r\n')
            cards.append(f'<article id="e{i:03}">same {i}</article>')
    stat = dict(newReady=ready,remaining=[i for i in range(115,205) if i != 130],excludedClaude=skip,
                previousLocal=12,scheduledPreserved=4,sourceRows=225,plans=96,rows=rows,environment={})
    html = ''.join(cards).encode()
    return {'work.html':html,'review.html':html,'status.json':b.encode(stat),
            'references.csv':(''.join(lines)+'other\r\n'*17).encode('utf-8-sig')}


def article(n,*_):
    url = (b.O/str(n)/'captioned.mp4').as_uri()
    return f'<article id="e{n}" data-stage="video" data-engine="Unity">{url}</article>'


def advance(n, bundle):
    plan = dict(experiments=[dict(shot='D1',engine='Unity',why='Unity 비교, Unreal 비교')])
    rec = dict(n=n,planSha=b.PINS[n],title='game, revision')
    with patch.object(b,'card',side_effect=article):
        return b.updated(n,bundle,rec,plan,Path('mock'))


class Review(TestCase):
    def test_sequential_and_only_target_rows(self):
        current = prior()
        with self.assertRaises(ValueError):
            advance(116,current)
        for n,ready in ((115,97),(116,98)):
            before = json.loads(current['status.json'])
            changed = advance(n,current)
            after = json.loads(changed['status.json'])
            self.assertEqual((len(after['newReady']),after['plans']), (ready,ready))
            self.assertEqual(after['remaining'],before['remaining'][1:])
            for k in before['rows']:
                if k != str(n):
                    self.assertEqual(before['rows'][k],after['rows'][k])
            for key in ('previousLocal','scheduledPreserved','sourceRows','excludedClaude'):
                self.assertEqual(after[key],before[key])
            self.assertIn(130,after['newReady'])
            self.assertEqual(after['rows'][str(n)]['planSha'],b.PINS[n])
            lines = changed['references.csv'].decode('utf-8-sig').splitlines()
            cols = list(csv.reader(lines))[n]
            self.assertEqual(cols[5:8], ['game, revision', b.STATUS, 'Unity'])
            self.assertIn('Unreal',cols[8])
            self.assertEqual(cols[-1],after['rows'][str(n)]['local'])
            self.assertEqual([i for i,(a,c) in enumerate(zip(current['references.csv'].splitlines(),
                              changed['references.csv'].splitlines(), strict=True)) if a != c], [n])
            for name in ('review.html','work.html'):
                html = changed[name].decode()
                self.assertIn(article(n),html)
                self.assertEqual(html.count('same '),206)
                self.assertIn(f'남은 {185-ready}편',html)
            with self.assertRaises(ValueError):
                advance(n,changed)
            current = changed

    def test_duplicate_or_missing_card_and_wrong_reference_fail(self):
        for name in ('work.html','review.html'):
            old = prior()
            old[name] += b'<article id="e115"></article>'
            with self.assertRaises(ValueError):
                advance(115,old)
        old = prior()
        old['references.csv'] = old['references.csv'].replace(b'115,B66',b'115,B67')
        with self.assertRaises(ValueError):
            advance(115,old)

    def test_player_has_all_links_and_correct_duration(self):
        for n in b.SCOPE:
            player = b.page(n,'a < b',b.FILES,7201).decode()
            self.assertIn('a &lt; b',player)
            self.assertIn('2분 0.02초',player)
            for name in b.FILES:
                self.assertIn((b.O/str(n)/name).as_uri(),player)
            with self.assertRaises(ValueError):
                b.page(n,'title',b.FILES-{'ko.srt'},7201)
        with self.assertRaises(ValueError):
            b.Edition(130, 'a'*20)
        with self.assertRaises(ValueError):
            b.Edition(116, '../wrong')

    def test_caption_gaps_and_corrected_translation(self):
        for n in b.SCOPE:
            job,subs = timeline(n)
            targets = b.clock(n,job,subs,{'1':'new'})
            self.assertEqual(targets[:3], [3,44,84])
            self.assertEqual(targets[-1], job['frames']-1)
            self.assertEqual(targets, sorted(set(targets)))
            with self.assertRaises(ValueError):
                b.clock(n,job,subs,{})
            subs[2]['start'] -= 1
            with self.assertRaises(ValueError):
                b.clock(n,job,subs,{'1':'new'})

    def test_playback_proof_rejects_stalls_and_wrong_episode(self):
        proof = dict(mode='player',source='html',validation='decode',method=b.PROBE_SHA,sha='captioned',
                     src=(b.O/'115/captioned.mp4').as_uri(),dimensions=[1080,1920],ended=True,
                     rate=1,dropped=0,drops=[],audioBytes=300,videoBytes=2000,duration=10,outputMuted=True,
                     humanPlayback=False,events=[['waiting',0],['playing',0],['pause',10],['ended',10]],
                     decoded=600,callbacks=599,elapsed=10,seen=[0,9.98])
        def check(p,n=115):
            b.playback_check(n,600,p,p['mode'],'html','decode','captioned',[3,599])
        check(proof)
        with self.assertRaises(ValueError):
            check(proof,116)
        for key,value in [('dropped',1),('callbacks',598),('events',[['stalled',6]]),('outputMuted',False)]:
            with self.assertRaises(ValueError):
                check(dict(proof,**{key:value}))
        seek = dict(proof,mode='board',events=[['shown',3],['shown',599]],callbacks=2,seen=[[3,.4],[599,10]])
        check(seek)
        with self.assertRaises(ValueError):
            check(dict(seek,seen=[[3,.4],[599,9]]))

    def test_player_is_exclusive_and_waits_for_all_nine_files(self):
        from edit103 import sidecar
        edition = b.Edition(115,'1'*20)
        q,d = edition.qa,edition.folder
        job,subs = timeline(115)
        copy = {key:dict(title=key+' title',description=key+' description') for key in ('ko','en')}
        content = {d/f'{k}.{lang}.txt':(copy[lang][k]+'\n').encode()
                   for k in ('title','description') for lang in copy}
        content.update({d/(lang+'.srt'):sidecar(subs,lang).encode() for lang in copy})
        content[d/'player.html'] = b.page(115,copy['ko']['title'],b.FILES,job['frames'])
        proof = dict(n=115,frames=job['frames'],samples48=job['samples48'],plan=job['plan'],inputs='1'*64,
                     encoded='2'*64,copy='3'*64,subtitles='4'*64,english='5'*64,
                     files={k:'6'*64 for k in b.FILES},localReviewOnly=True,humanApproved=False,
                     publicUseConfirmed=False)
        data = {q/'decoded.json':proof,q/'timeline.json':job,q/'subtitles.json':subs,
                q/'english.json':dict(holds=[],corrections={'1':'new'}),edition.copy:copy,
                q/'inputs.json':dict(subtitles=proof['subtitles'],clock='7'*64,plan=job['plan'])}
        pins = {q/(k+'.json'):proof[k] for k in ('inputs','encoded','subtitles','english')}
        pins.update({q/'decoded.json':'8'*64,edition.copy:proof['copy'],q/'timeline.json':'7'*64})
        pins.update({d/k:v for k,v in proof['files'].items()})
        with patch.object(b,'canonical',side_effect=lambda p:p), patch.object(b,'read',side_effect=data.__getitem__), \
             patch.object(b,'sha',side_effect=pins.__getitem__), patch.object(b,'check_owner') as own, \
             patch.object(b,'guard',return_value='guard'), patch.object(b,'keep') as keep, \
             patch.object(Path,'read_bytes',autospec=True,side_effect=content.__getitem__):
            edition.package('8'*64)
            keep.assert_not_called()
            pins[d/'cover.jpg'] = 'f'*64
            with self.assertRaisesRegex(ValueError,'Changed review files'):
                edition.package('8'*64, create_player=True)
            keep.assert_not_called()
            pins[d/'cover.jpg'] = '6'*64
            edition.package('8'*64, create_player=True)
            own.assert_called_once_with('guard',115,'player')
            keep.assert_called_once_with(d/'player.html',content[d/'player.html'])

    def test_review_records_must_belong_to_this_edition(self):
        edit = b.Edition(116,'3'*20)
        receipt = dict(n=116,versionKey=edit.key,version='test',planSha=b.PINS[116],frames=60,
                       duration=1,holds=[],localReviewOnly=True,uploaded=False,humanApproved=False,
                       releaseApproved=False,publicUseConfirmed=False,files={'captioned.mp4':'cap'},
                       title='test',browserPlayback={'proof':'hash'},
                       reviews=[dict(evidenceSha='h',sources=['x'],observations='observed',actions='changed',
                                     recheck='checked',**{'pass':i}) for i in (1,2,3)])
        data = {edit.receipt:receipt,edit.plan:dict(status='locked'),edit.copy:dict(ko=dict(title='test')),
                edit.qa/'english.json':dict(corrections={}),edit.viewer:{}}
        data.update({edit.qa/f'pass-{i}.json':{'pass':i} for i in (1,2,3)})
        with patch.object(b,'read',side_effect=data.__getitem__), \
             patch.object(b,'sha',side_effect=lambda p:b.PINS[116] if p==edit.plan else 'h'), \
             patch.object(b,'canonical',side_effect=lambda p:p), \
             patch.object(edit,'package',return_value=(receipt['files'],60,[59])), \
             patch.object(edit,'replay',return_value=dict(sha256='hash')), \
             patch.object(b.dashboard,'check_review_evidence') as check:
            edit.deliverable('h')
            self.assertEqual([p['pass'] for p in check.call_args.args[1]],[1,2,3])
            receipt['reviews'][0]['evidenceSha'] = 'other'
            with self.assertRaisesRegex(ValueError,'Incomplete review'):
                edit.deliverable('h')

    def test_card_uses_real_pts_not_relative_frame_counts(self):
        n,qa = 115,Path('mock')
        plan = dict(gameShots={})
        cues = []
        for j in range(1,4):
            shot = f'G{j}'
            pts = [15360*j + 256*i for i in range(60)]
            plan['gameShots'][shot] = {'cuts':[dict(pts=pts,timeBase=[1,15360])]}
            cues.append(dict(shot=shot,sourcePts=pts,start=120*j,count=60))
        data = {qa/'timeline.json':dict(cues=cues),qa/'pass-1.json':
                dict(referenceMap=[dict(ref=[0,1],cutFrames=[0,60],cues=[1,2])])}
        receipt = dict(files={},reviews=[],audioReview='check',visualReview='check',
                       version='v3',frames=4700,duration=4700/60)
        with patch.object(b,'read',side_effect=data.__getitem__), patch.object(b.dashboard,'check'), \
             patch.object(b.dashboard,'source',return_value=dict(url='https://example.org',channel='fixture')), \
             patch.object(b.dashboard,'details',return_value=''),patch.object(Path,'read_text',return_value='text'):
            card = b.card(n,receipt,dict(local='url',title='actual'),{},plan,qa)
            self.assertIn('G1 · 본편 2.000–3.000초 · 원본 1.000–2.000초',card)
            cues[1]['sourcePts'] = [0]*60
            with self.assertRaises(ValueError):
                b.card(n,receipt,dict(local='url',title='actual'),{},plan,qa)

    def test_post_install_history_and_no_stale_board_install(self):
        edition = b.Edition(116,'9'*20)
        folder = edition.qa/('board-'+'a'*20)
        stage = dict(n=116,edition=edition.key,plan=b.PINS[116],receipt='a'*64,validation='proof',
                     viewer='b'*64,player={},source=b.PROBE_SHA,driver='b'*64,
                     checkedTargets=1,previous={'previous':'1'},files={'new':'2'})
        rec = dict(files={'captioned.mp4':'cap'})
        with patch.object(b,'canonical',side_effect=lambda p:p), \
             patch.object(b,'sha',side_effect=lambda p:'a'*64 if p==edition.receipt else 'b'*64), \
             patch.object(b,'read',return_value=stage), patch.object(b,'previous',return_value=stage['previous']), \
             patch.object(edition,'deliverable',return_value=(rec,'proof',(rec['files'],60,[59]),{})), \
             patch.object(b,'hashes',side_effect=lambda d:stage['files'] if d==folder else stage['previous']), \
             patch.object(edition,'replay',return_value={}),patch.object(b,'check_owner'),patch.object(b,'guard'), \
             patch.object(Path,'exists',return_value=True),patch.object(b,'replace_board') as replace, \
             patch.object(b,'keep') as keep, self.assertRaisesRegex(ValueError,'Never reinstall'):
            edition.board('install','b'*64)
        replace.assert_not_called()
        keep.assert_not_called()


if __name__ == '__main__':
    main()
