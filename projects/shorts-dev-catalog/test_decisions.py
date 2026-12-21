"""Regression checks for the scene gate and the offline PC review page."""
from decisions import *
from copy import deepcopy
import unittest, csv, urllib.parse, re
from html.parser import HTMLParser

def named_demos(refmap):
 # Both D2~3 and D2~D3 are inclusive. D10 alone must never count as D1.
 names=set()
 for notes in refmap.values():
  for note in notes:
   for a,b in re.findall(r'(?<![A-Za-z0-9_])D([1-9]\d*)(?:\s*~\s*D?([1-9]\d*))?(?![A-Za-z0-9_])',note):
    start,end=int(a),int(b or a)
    if end<start:raise ValueError('Reversed demo range')
    names.update(f'D{i}' for i in range(start,end+1))
 return names

class Page(HTMLParser):
 def __init__(self):
  super().__init__();self.cards=[];self.links=[];self.videos=0
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='article':self.cards.append(a)
  if t=='video':self.videos+=1
  for k in ('src','poster','href'):
   if k in a and a[k].startswith('file:'):
    self.links.append(Path(urllib.parse.unquote(urllib.parse.urlparse(a[k]).path).lstrip('/')))
class Verify(unittest.TestCase):
 def test_023_trail_uses_only_the_fixed_side_view(self):
  from film023 import check_trail
  cue=dict(id=29,shot='D4')
  rows=[['','5',str(t),'2']for t in (0,23,27,30,34)]
  check_trail(cue,'trailStudy',34,rows)
  check_trail(cue,'trail',0,[rows[0]]*5)
  for col,value in [(1,'4'),(2,'24'),(3,'0')]:
   wrong=deepcopy(rows)
   wrong[1][col]=value
   with self.assertRaises(AssertionError):check_trail(cue,'trailStudy',34,wrong)
  with self.assertRaises(AssertionError):check_trail(dict(cue,id=28),'trail',34,rows)
  with self.assertRaises(AssertionError):check_trail(cue,'exposure',34,rows)
 def test_continuous_scope(self):
  from dashboard import load_scan
  from remaining import sequence
  q=read(P/'queue.json');scan=load_scan();board=read(O/'status.json')
  self.assertEqual(sequence(q,list(range(13,22))),list(range(22,205)))
  from production_scope import excluded, production_order
  external = [101,102,104,105,107,108,109]
  self.assertEqual(list(excluded()),external)
  self.assertEqual(board['excludedClaude'],external)
  self.assertEqual(sequence(q,board['newReady']+external),board['remaining'])
  self.assertEqual(production_order(board['newReady']),board['remaining'])
  self.assertEqual(production_order(list(range(13,99)))[:5],[99,100,103,106,110])
  for bad in ([101],[13,13],[12],[205]):
   with self.assertRaises(ValueError):production_order(bad)
  for n in external:
   self.assertFalse(board['rows'][str(n)]['local'])
   self.assertIn('재제작 제외',board['rows'][str(n)]['status'])
  self.assertEqual(sequence(q,list(range(13,205))),[])
  self.assertEqual([int(k) for k in scan],list(range(23,205)))
  self.assertEqual([code for k,v in scan.items() for code in v['signals']],
                   [code for n in range(23,205) for code in scope[n]['refs']])
  self.assertEqual(sum(m['frames'] for v in scan.values()for m in v['signals'].values()),12544)
  for n in board['remaining']:
   self.assertFalse(board['rows'][f'{n:03}']['local'])
  for n in q['reserved']:
   self.assertEqual(board['rows'][f'{n:03}']['status'],'기존 예약 보존')
 def test_gate(self):
  env,plans=collect()
  for n,p in plans.items():
   x=p['draft'];shot=x['experiments'][0]
   for key,value in [('engine','automatic'),('why',''),('project','wrong'),('cues',[])]:
    bad=deepcopy(x);bad['experiments'][0][key]=value
    with self.assertRaises((AssertionError,KeyError)):check(n,bad,env)
   bad=deepcopy(x);bad['experiments'].pop()
   with self.assertRaises(AssertionError):check(n,bad,env)
   if x['status']=='draft':
    with self.assertRaises((AssertionError,FileNotFoundError)):check(n,x,env,True)
 def test_016_hat_inputs(self):
  from fit016 import measure
  from pose016 import test as check_pose
  self.assertEqual(measure(),read(P/'fixtures/016-fit.json'))
  self.assertEqual(check_pose(),read(P/'fixtures/016-poses.json'))
 def verify_reference_shots(self,plan,sections):
  # Each row must keep the exact reference text and name the actual shots for all mapped lines.
  lines={c['id']:c['shot'] for c in plan['lines']}
  self.assertEqual([(s['source'],s['note']) for s in sections],
                   [(k,t) for k,entries in plan['refmap'].items() for t in entries])
  used=set()
  for row in sections:
   self.assertTrue(row['cuts'])
   for c in row['cuts']:
    self.assertEqual(c['shot'],lines[c['id']])
    used.add(c['id'])
  self.assertEqual(used,set(lines))
  return {c['shot'] for r in sections for c in r['cuts']}
 def test_reference_shot_gaps(self):
  plan={'lines':[{'id':1,'shot':'D1'},{'id':2,'shot':'G1'}],'refmap':{'A':['first','last']}}
  sections=[dict(source='A',note=t,cuts=[dict(c)]) for t,c in zip(plan['refmap']['A'],plan['lines'])]
  self.assertEqual(self.verify_reference_shots(plan,sections),{'D1','G1'})
  for field,value in [('note','wrong'),('cuts',[]),('cuts',[{'id':1,'shot':'D2'}]),('cuts',[{'id':2,'shot':'G1'}])]:
   broken=deepcopy(sections);broken[0][field]=value
   with self.assertRaises(AssertionError):self.verify_reference_shots(plan,broken)
 def test_numbered_demos(self):
  self.assertEqual(named_demos({'A':['G1, D2~3과 D10','D6~D8.'], 'B':['D11에서']}),{'D2','D3','D6','D7','D8','D10','D11'})
  self.assertEqual(named_demos({'A':['G1~3, D10, ID5, D2x']}),{'D10'})
  with self.assertRaises(ValueError):named_demos({'A':['D4~D2']})
 def test_demo_sources(self):
  from timing019 import simulate
  self.assertEqual(simulate(),read(P/'fixtures/019-timing.json'))
  self.assertEqual(sha(cat),read(P/'queue.json')['catalogSha'])
  self.assertEqual(len({r for n in scope for r in rows[n]['refs']}),207)
  env,plans=collect()
  for n,v in plans.items():
   x=v['draft']
   self.assertTrue(all(c['inputsFound'] for c in v['checks']))
   self.assertTrue(all(l['shot'].startswith('G') or l['id'] in next(s['cues'] for s in x['experiments'] if s['shot']==l['shot']) for l in x['lines']))
   links=P/f'trials/{n:03}-reference-shots.json'
   if links.is_file():
    record=read(links)
    self.assertEqual(record['plan'],v['sha256'])
    self.assertEqual(record['reference'],sha(P/f'trials/{n:03}-reference-listening.json'))
    mapped=self.verify_reference_shots(x,record['sections'])
   else:
    mapped=named_demos(x['refmap'])
   for sh in x['experiments']:
    self.assertIn(sh['shot'],mapped, f'{n:03} missing {sh["shot"]}')
   if n<=19:
    ev=read(D/'game'/x['clip']/'evidence.json')
    self.assertEqual(ev['id'],x['clip'])
    stream=ev['probe']['streams'][0]
    self.assertEqual((stream['width'],stream['height']),(1920,1080))
 def test_019_pilot(self):
  from pose019 import exercise
  from pilot019 import keys,score
  proof=read(P/'trials/019-preflight.json')
  self.assertTrue(exercise())
  self.assertEqual(len(keys()),proof['plannedFrames'])
  self.assertEqual(hashlib.sha256(score()).hexdigest(),proof['score'])
  notes=read(P/'trials/019-source-notes.json')
  pts=Q/'019/timeline-source.json'
  self.assertEqual(sha(pts),proof['sourcePTS'])
  survey=read(pts)
  self.assertEqual(survey['game']['source'],notes['gameCandidate']['sha256'])
  self.assertEqual(len(survey['reference']['times']),64)
  self.assertEqual(survey['game']['discontinuities'],[])
  windows=[a['frameRange'] for a in notes['gameShots'].values()]
  self.assertTrue(all(x[1]<=y[0] for x,y in zip(windows,windows[1:])))
  self.assertTrue(windows[1][0]<2378<2385<windows[1][1])
  for name,record in survey['game']['sheets'].items():
   self.assertEqual(sha(pts.parent/name),record['file'])
 def test_ui_comparison(self):
  from cue013 import score,validate
  from film013 import build
  from pixel014 import test
  self.assertEqual(test(),read(P/'fixtures/014-sampling.json'))
  self.assertIn(b'class CatalogFilm013',build())
  plan=read(planpath(13))
  self.assertEqual(sha(planpath(13)),read(P/'trials/013-sources.json')['plan'])
  cues=[dict(id=v['id'],shot=v['shot'],count=210,start=i*210) for i,v in enumerate(plan['lines'])]
  s=score(cues);validate(s)
  next(z for z in s if z[1]==21)[7]=1
  with self.assertRaises(AssertionError):validate(s)
  spans=sorted((i['inFrame'],i['outExclusive']) for i in plan['gameShots'].values())
  self.assertTrue(all(a[1]<=b[0] for a,b in zip(spans,spans[1:])))
  self.assertEqual(sha(Q/'013/pilot.json'),read(P/'trials/013-sources.json')['pilotSha'])
 def test_014(self):
  from film014 import build, destination
  from pilot014 import verify
  from narrate import locked
  x,h=locked(14)
  self.assertEqual(build(),destination.read_bytes())
  trial=read(P/'trials/014.json');trial_path=Q/'014'/trial['proof']
  self.assertEqual(verify(Path(read(trial_path)['capture'])),trial['grid'])
  self.assertEqual(trial['grid']['samples'],3456)
  record=read(P/'delivery/014.json');self.assertEqual(record['planSha'],h)
  self.assertEqual(record['frames'],record['gameFrames']+record['unityFrames'])
  cuts=read(Q/'014/pass-1.json');spans=cuts['sourceWindows']
  self.assertEqual(sum(r['last']-r['first']+1 for r in spans),record['gameFrames'])
  pairs=cuts['referenceMap']
  self.assertEqual(pairs[0]['ref'][0],0)
  self.assertAlmostEqual(pairs[-1]['ref'][1],source('A02')['duration'],places=3)
  self.assertTrue(all(a[k][1]==b[k][0] for a,b in zip(pairs,pairs[1:]) for k in ['ref','cutFrames']))
  self.assertEqual(pairs[-1]['cutFrames'][1],record['frames'])
  for name in ('work','review'):
   html=(O/(name+'.html')).read_text('utf8')
   self.assertIn('403.200–405.183',html)
   self.assertIn((O/'014/captioned.mp4').as_uri(),html)
 def test_review_must_belong_to_this_cut(self):
  from dashboard import check_review_evidence
  receipt=read(P/'delivery/034.json')
  viewer=P/'trials/034-viewer-check.json'
  reports=[read(Q/'034'/f'pass-{i}.json') for i in (1,2,3)]
  def validate(records,findings):
   check_review_evidence(receipt,records,findings,sha(viewer))
  validate(reports,read(viewer))
  for index,field,value in [(0,'captionedSha','prior version'),(1,'status','pending'),(2,'checkId',reports[0]['checkId']),(1,'observations','from another edit')]:
   with self.subTest(field=field):
    records=deepcopy(reports)
    records[index][field]=value
    with self.assertRaises(AssertionError):validate(records,read(viewer))
  for key in ('n','plan'):
   findings=read(viewer);findings[key]=None
   with self.assertRaises(AssertionError):validate(reports,findings)
  findings=read(viewer);findings['checks']['criticalCaseCoverage']=' '
  with self.assertRaises(AssertionError):validate(reports,findings)
  with self.assertRaises(AssertionError):check_review_evidence(receipt,reports,read(viewer),'unrelated')
 def test_board(self):
  state=read(O/'status.json')
  with (O/'references.csv').open(encoding='utf-8-sig',newline='') as f:rows_csv=list(csv.reader(f))[1:]
  self.assertEqual(len(rows_csv),225)
  self.assertEqual([x[1] for x in rows_csv],[z for r in rows.values() for z in r['refs']])
  for name in ('work','review'):
   page=(O/(name+'.html')).read_text('utf8');a=Page();a.feed(page)
   self.assertNotIn('@@',page)
   self.assertEqual([x['id'] for x in a.cards],[f'e{n:03}' for n in rows])
   self.assertEqual(a.videos,12+len(state['newReady']))
   self.assertTrue(all(p.exists() for p in a.links))
   code=page.split('<script>')[1].split('</script>')[0]
   stub="""const nodes={},elements="""+json.dumps([dict(id=c['id'],dataset=dict(stage=c['data-stage'],engine=c['data-engine']),textContent='') for c in a.cards])+""";
   for(const a of elements)a.querySelector=()=>null;
   const document={getElementById:k=>nodes[k]??={value:'',addEventListener(){}},querySelectorAll:()=>elements,addEventListener(){}},location={hash:''};
   """
   js=stub+code+"""
   const test=(n)=>{if(elements.filter(a=>!a.hidden).length!==n)throw Error(n)};
   test("""+str(a.videos if name=='review' else 208)+""");
   stage.value='excluded';apply();test(7);
   stage.value='all';term.value='014';apply();test(1);
   term.value='';stage.value='scheduled';apply();test(4);
   stage.value='all';engine.value='Unreal';apply();test(elements.filter(a=>a.dataset.engine.includes('Unreal')).length);
   """
   subprocess.run(['node','-'],input=js.encode(),check=True)
if __name__=='__main__':unittest.main()
