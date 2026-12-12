"""Audit the local batch, including its two browser views and their portable CSV counterparts."""
from board3 import *
import soundfile as sf,numpy as np
from PIL import Image
import base64
def boards():
 for name in ['작업표','검수표']:
  with (O/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
   rows=list(csv.DictReader(f))
  assert len(rows)==len(set(r['원본번호'] for r in rows))==225
  assert len(set(r['연결대표'] for r in rows))==208
  assert len(set(r['검수영상'] for r in rows if r['검수영상']))==12
  assert all(None not in r and None not in r.values() for r in rows)
  assert len([r for r in rows if r['3차표현겹침(%)']])==14
  assert len([r for r in rows if r['버전']=='v3'])==14
 for page in ['work','review']:
  js=(O/(page+'.html')).read_text('utf8').split('<script>')[1].split('</script>')[0]
  test="""const assert=require('node:assert/strict'),els={};
function el(){return {value:'',dataset:{},children:[],append(x){this.children.push(x)},add(x){this.append(x)},setAttribute(){}}}
const document={getElementById:k=>els[k]??=el(),querySelectorAll:()=>[],createElement:el,addEventListener(){}},window={scrollTo(){}},Option=function(){},localStorage={getItem(){return null},setItem(){}},location={hash:''},history={replaceState(){}};
"""+js+"""
const count=()=>($('body').innerHTML.match(/<tr /g)||[]).length;
assert.equal(count(),review?12:225);$('all').onclick();assert.equal(count(),225);$('top').onclick();assert.equal(count(),12);$('ready').onclick();assert.equal(count(),12);$('all').onclick();$('q').value='B01';list();assert.equal(count(),1);
for (let r of first){pick(r.code);for(let f of ['captioned.mp4','player.html','clean.mp4','ko.srt','en.srt','cover.jpg'])assert.ok($('focus').innerHTML.includes(r.id+'/'+f));assert.ok($('focus').innerHTML.includes('compare.html#ep'+r.id));assert.equal(($('focus').innerHTML.match(/▶ /g)||[]).length,3)}
$('note').value='qa';$('note').oninput();assert.equal(notes[key].text,'qa');console.log('pass',review,done.length);
"""
  proc=subprocess.run(['node','-'],input=test.encode(),capture_output=True)
  if proc.returncode:print(proc.stderr.decode('utf8')[-1200:]);proc.check_returncode()
  print(proc.stdout.decode('utf8').strip())
def contact(offset):
 cols=2
 m=Image.new('RGB',(1120,2000),'#152133')
 for i in range(4):
  k=f'{i+offset:02d}'
  with Image.open(Q/f'encoded-{k}.jpg') as f:
   f.thumbnail((558,998),Image.Resampling.LANCZOS);m.paste(f,(i%cols*560,i//cols*1000))
 m.save(Q/f'grid-{offset}.jpg',quality=95,subsampling=0)
def montage():
 for stem in ('mobile','cover'):
  m=Image.new('RGB',(4*310,3*552),'#172442')
  for j,k in enumerate(episodes):
   with Image.open(Q/f'mobile-{k}.png' if stem=='mobile' else O/k/'cover.jpg') as pic:
    assert pic.size==((375,667) if stem=='mobile' else (1080,1920))
    m.paste(pic.resize((308,548),Image.Resampling.LANCZOS),(j%4*310,j//4*552))
  m.save(Q/(stem+'s.jpg'),quality=96,subsampling=0)
def audit():
 f=H/'delivery.json';parts=read(f);assert list(parts)==list(episodes)
 trace=read(Z/'capture.json');assert sha(D/'work/capture/trace.csv')==trace['trace']
 assert all(trace['code'][e]==sha(Z/('DevSpatial.'+e+'.txt')) for e in ('cs','shader'))
 totals={'frames':0,'cues':0,'files':0};captions=set()
 for k,r in zip(episodes,primary):
  rec=parts[k];d=O/k;qa=read(H/f'qa-{k}.json');tl=read(H/f'timeline-{k}.json')
  assert list(qa)==['clean','captioned']
  assert len(rec['files'])==10 and all(sha(d/file)==value for file,value in rec['files'].items())
  for variant,info in qa.items():
   assert info['frames']==tl['frames'] and info['sha256']==rec['files'][variant+'.mp4']
   assert info['meanFrameChange']>0 and info['lowContrastFrames']==0
   assert info['captionFrames']==(0 if variant=='clean' else tl['frames'])
  assert qa['clean']['audio']==qa['captioned']['audio']
  encoded=(d/'player.html').read_bytes().split(b'base64,')[1].split(b'"')[0]
  assert hashlib.sha256(base64.b64decode(encoded,validate=True)).hexdigest()==rec['hash']==rec['files']['captioned.mp4']
  old={c['key']:c for c in read(X.parent/f'timeline-{k}.json')['cues']}
  new,t=sf.read(A/f'{k}-voice.wav',dtype='float32')
  assert t==24000 and len(new)==tl['frames']*400
  at=0
  for c in tl['cues']:
   assert c['start']==at
   d0=[None,B/'audio'/old.get(c['key'],{}).get('subdir',''),V/'audio',A][c['origin']]
   p0=d0/(c['key']+'.wav')
   assert sha(p0)==c['source']
   x,sr=sf.read(p0,dtype='float32')
   assert len(x)==c['samples'] and sr==24000 and len(x)<=c['count']*400
   assert abs(new[at*400:at*400+len(x)]-x*10**(c['gain']/20)).max()<.0009
   at+=c['count']
  assert at==tl['frames'] and tl['frames']==tl['gameFrames']+tl['unityFrames']
  assert len(tl['sources'])==3 and sum(q['count'] for q in tl['sources'])==tl['gameFrames']
  for i,q in enumerate(tl['sources']):
   assert sha(G/q['name'])==q['sha256']
   assert all(p['src']!=q['src'] or p['outTime']<=q['inTime']+1e-7 for p in tl['sources'][:i])
   assert all(q['url'] in (d/f'description.{lang}.txt').read_text('utf8') for lang in ('ko','en'))
  assert all((d/f'title.{lang}.txt').read_text('utf8').count('#')==5 for lang in ('ko','en'))
  assert read(H/'comparison.json')[k]['scriptSha']==sha(H/f'timeline-{k}.json')
  assert read(Q/f'mix-asr/asr/{k}.json')['audio_sha256']==sha(Q/f'mix-asr/chunks/{k}-scene.wav')
  captions.add(rec['hash'])
  totals['frames']+=tl['frames'];totals['cues']+=len(tl['cues']);totals['files']+=len(rec['files'])
 assert len(captions)==12 and totals['frames']==trace['frames']+sum(read(H/f'timeline-{k}.json')['gameFrames'] for k in episodes) and totals['cues']>len(trace['job']['shots'])

 save(f,parts);sheet();boards()
 assert read(H/'review-ledger.json')['outputs']==parts
 for i in (1,5,9):contact(i)
 montage()
 save(H/'audit.json',dict(**totals,sourceRows=225,topics=208,clips=12,variants=24,gameBlocks=36,unityFrameCount=trace['frames'],gameFrameCount=totals['frames']-trace['frames'],allVoiceSourceSamplesRetained=True,ledgerSha=sha(H/'review-ledger.json'),boards={p.name:sha(p) for p in O.iterdir() if p.is_file() and p.suffix in ('.csv','.html')},hashCheck=True,embeddedPlaybackCopyIdentical=True,boardLogicTest='node + DOM stubs',browserPlaybackTest=False,humanReview=False,uploaded=False))
 print(totals)
if __name__=='__main__':
 if len(sys.argv)>1:contact(int(sys.argv[1]))
 else:audit()
