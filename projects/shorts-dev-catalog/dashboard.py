"""Read-only inputs. Regenerate local work and review pages without modifying review notes."""
from decisions import *
from production_scope import excluded, production_order
import html,csv,io
from fractions import Fraction
def esc(s):return html.escape(str(s),quote=True)
def link(url,label):
 return '<a href="'+esc(url)+'" target="_blank" rel="noopener">'+esc(label)+'</a>'
def put(path,text):
 data=text.encode('utf8')
 if path.exists() and path.read_bytes()==data:return
 path.parent.mkdir(exist_ok=True,parents=True)
 temp=path.with_suffix('.'+uuid.uuid4().hex+'.tmp');temp.write_bytes(data);os.replace(temp,path)
def source_shot(shots,cut):
 # A survey window may span two edits, or start inside another shot.
 start,last=cut['startMs']/1000,cut['lastMs']/1000
 # The report displays milliseconds rounded to five decimals. Compare
 # against the cut's source clock before testing the half-open interval.
 if 'scale' in cut:
  scale=Fraction(cut['scale'])
  start,last=float(cut['firstPts']*scale),float(cut['lastPts']*scale)
  if scale<=0 or abs(start*1000-cut['startMs'])>0.0000051 or abs(last*1000-cut['lastMs'])>0.0000051:
   raise ValueError('Displayed time disagrees with source time')
 matches=[]
 for key,shot in shots.items():
  if not 0<=shot['start']<=start<=last<shot['end']:continue
  if 'cuts' not in shot:
   if key==cut['window']:matches.append(shot)
   continue
  for part in shot['cuts']:
   if part['window']!=cut['window']:continue
   pts=part['pts']
   if cut['firstPts'] in pts and cut['lastPts'] in pts and pts.index(cut['firstPts'])<=pts.index(cut['lastPts']):
    matches.append(shot)
 if len(matches)!=1:raise ValueError(f"Expected one source interval for {cut['window']} at {start}–{last}, got {len(matches)}")
 return matches[0]

def check_review_evidence(receipt, reports, viewer, viewer_sha):
 # A valid file hash alone does not tie a review to the cut being delivered.
 policy=read(R/'shared/publishing/video-production-control.json')['endToEndReviewPolicy']
 assert receipt['viewerPolicy']==policy['id']
 assert viewer['n']==receipt['n'] and viewer['plan']==receipt['planSha']
 assert viewer_sha in reports[0]['sources']
 stages=('viewer-question-and-answer','demonstration-counterexample','final-output-and-regression')
 for name,report,row in zip(stages,reports,receipt['reviews'],strict=True):
  assert report['checkId']==name and report['status']=='pass',name
  assert report['captionedSha']==receipt['files']['captioned.mp4'],name
  assert all(report[field]==row[field] for field in ('pass','captionedSha','sources','observations','actions','recheck')),name
 # The first two records used an earlier layout. Their three completed reports still match above.
 if receipt['n']>=25:
  checks=viewer['checks']
  for name in policy['checks']:
   assert isinstance(checks.get(name),str) and checks[name].strip(),name

def confirmed(n,p):
 k=f'{n:03}';receipt=P/'delivery'/f'{k}.json'
 if not receipt.is_file():return None
 v=read(receipt);base=O/k
 assert p and p['draft']['status']=='locked' and p['sha256']==v['planSha']
 assert v['n']==n and v['version'] and v['duration']>0
 assert len(v['reviews'])==3 and [x['pass'] for x in v['reviews']]==[1,2,3]
 assert not v['holds'] and v['reviews'][-1]['captionedSha']==v['files']['captioned.mp4']
 for row in v['reviews']:
  assert all(row[k] for k in ('sources','observations','actions','recheck'))
  assert sha(Q/k/('pass-'+str(row['pass'])+'.json'))==row['evidenceSha']
 if n>=23:  # First episode using the end-to-end review policy.
  viewer=P/'trials'/f'{k}-viewer-check.json'
  reports=[read(Q/k/f'pass-{i}.json') for i in (1,2,3)]
  check_review_evidence(v,reports,read(viewer),sha(viewer))
 assert {'captioned.mp4','clean.mp4','ko.srt','en.srt','cover.jpg','title.ko.txt','title.en.txt','description.ko.txt','description.en.txt'}<=v['files'].keys()
 assert all(Path(name).name==name and (base/name).stat().st_size and sha(base/name)==digest for name,digest in v['files'].items())
 return v
def samples(plan):
 n=plan['draft']['n'];doc=P/'trials'/f'{n:03}.json'
 if not doc.is_file() and n==23 and plan['draft']['status']=='draft':
  doc=P/'trials/023-lens-observation.json'
 if not doc.is_file():return ''
 r=read(doc)
 if r['plan']!=plan['sha256']:
  archive=P/'drafts'/f'{n:03}-preflight.json'
  if r['plan']!=plan['draft'].get('priorPlanSha') or not archive.exists():return ''
  if sha(archive)!=r['plan']:
   # A framing revision may sit between the original draft and the pilot.
   framed=P/'drafts'/f'{n:03}-framing.json'
   if not r.get('samples') or not framed.is_file() or sha(framed)!=r['plan']:return ''
   if read(framed).get('previousDraft')!=sha(archive) or plan['draft'].get('previousDraft')!=sha(archive):return ''
   if r.get('lockedPlan')!=plan['sha256'] or not (Q/f'{n:03}'/'pilot.json').is_file():return ''
   if r.get('pilotSha')!=sha(Q/f'{n:03}'/'pilot.json'):return ''
  # Differences from the keyframe trial are reconciled in the new plan-bound report.
  bridge=Q/f'{n:03}'/'pilot.json'
  if not bridge.exists():return ''
  evidence=read(bridge)
  if evidence.get('originalPilotPlan')!=r['plan'] or evidence['planSha']!=plan['sha256']:return ''
  if any(rec['capture']['sha256']!=r['sha256'] for rec in evidence['experiments'].values()):return ''
 base=Q/f'{n:03}'
 evidence=base/r['proof']
 assert evidence.resolve().is_relative_to(base.resolve()) and sha(evidence)==r['sha256']
 capture=read(evidence);folder=Path(capture['capture'])
 assert capture['inputs']['plan']==r['plan'] and folder.resolve().is_relative_to(W.resolve())
 links=[]
 if r.get('movie'):
  m=base/r['movie']
  assert m.resolve().is_relative_to(base.resolve()) and sha(m)==r['movieSha']
  links.append(link(m.as_uri(),'2초 비교 영상 · 무음'))
 for image in r.get('extra',[]):
  file=base/image['path']
  assert file.resolve().is_relative_to(base.resolve()) and sha(file)==image['sha256']
  links.append(link(file.as_uri(),image['title']))
 for name,title in r['samples'].items():
  f=folder/name
  assert f.resolve().is_relative_to(folder.resolve()) and sha(f)==capture['frames'][name]
  links.append(link(f.as_uri(),title))
 return '<details><summary>시험 촬영 표본 · 편집 전</summary><p>'+esc(r['observation'])+'</p><p>'+'　'.join(links)+'</p><p>'+esc(r['remaining'])+'</p></details>'
def details(plan,env,receipt=None):
 x=plan['draft'];out=[]
 for s,t in zip(x['experiments'],plan['checks']):
  e=s['engine']
  label='편집기·후보 에셋 확인' if t['inputsFound'] else '입력 확인 필요'
  status='시험 근거 연결됨' if x['status']=='locked' else ('시험 표본 있음 · 확인 중' if samples(plan) else '시험 촬영 미확인')
  out.append('<section><b>'+esc(s['shot']+'　'+s['question'])+'</b><p>'+esc(s['change'])+' → '+esc(s['result'])+'</p><p>'+esc(s['why'])+'</p><small>'+esc('대사 '+', '.join(map(str,s['cues']))+' · '+e+' '+env[e]['version']+' · '+s['project']+' · '+s['assets'])+'</small><p>'+esc(label+' · '+status+' · '+s['needs'])+'</p></section>')
 # The locked speech plan can predate a caption-only translation fix.
 translations=(receipt or {}).get('englishCorrections',{})
 for cue,caption in translations.items():
  assert int(cue) in range(1,len(x['lines'])+1) and caption.strip()
  assert caption in (O/f"{x['n']:03}"/'en.srt').read_text('utf8').splitlines()
 narration=''.join('<p><small>'+str(l['id']).zfill(2)+' · '+esc(l['shot'])+'</small> '+esc(l['ko'])+'<br><small lang="en">'+esc(translations.get(str(l['id']),l['en']))+'</small></p>' for l in x['lines'])
 maps=''.join('<p>'+esc(k)+'　'+esc(t)+'</p>' for k,items in x['refmap'].items() for t in items)
 clips=''
 for key in dict.fromkeys([x['clip']]+x.get('otherClips',[])):
  assert re.fullmatch('[A-Za-z0-9_-]{11}',key)
  ev=D/'game'/key/'evidence.json'
  if ev.exists():
   c=read(ev);assert c['id']==key
   sheets=' '.join(link(p.as_uri(),'표본 '+p.stem) for p in (Q/'game'/key).glob('*.jpg'))
   clips+='<p>'+link(c['url'],c['author'] or c['id'])+' · '+esc(c['title'])+' '+sheets+'</p>'
 if x.get('gameShots'):
  clips+='<p>실제 게임 · 편집에 사용할 수 있는 원본 범위</p>'
  for name,g in x['gameShots'].items():
   clips+='<p>'+esc(f"{name}　{g['start']:.2f}–{g['end']:.2f}초　"+g['observation'])+'</p>'
  for folder in dict.fromkeys(g['clip'] for g in x['gameShots'].values()):
   base=Q/f"{x['n']:03}"/folder
   if (base/'decode.json').is_file():
    scan=read(base/'decode.json')
    assert scan['source']==read(D/'game'/folder/'evidence.json')['sha256']
    for j,(path,digest) in enumerate(scan['sheets'].items(),1):
     assert sha(base/path)==digest
     clips+=link((base/path).as_uri(),f'원본 표본 {j}')+'　'
 return ('<details><summary>엔진 선택 이유와 시험 항목</summary>'+''.join(out)+'</details><details><summary>한영 대본 · '+str(len(x['lines']))+'개 대사</summary><p>G는 실제 게임 장면, D는 자체 시연</p>'+narration+'</details><details><summary>참고작 대응과 게임 자료</summary>'+maps+clips+''.join('<p>'+esc(t)+'</p>' for t in x['notes'])+' '.join(link(url,'기술 자료') for url in x['docs'])+'</details>')
def load_scan():
 proof=read(P/'trials/023-204-source-scan.json')
 f=W/proof['snapshot']
 assert f.resolve().parent==W.resolve() and sha(f)==proof['sha256']
 scan=read(f)
 assert scan['phase']=='source-preparation-ended' and not scan['inspect']
 assert proof['automaticOnly'] and proof['queue']==scan['queue']==sha(P/'queue.json')
 assert scan['order']==list(range(23,205)) and len(scan['analyzed'])==proof['topics']==182
 assert sum(len(v['signals']) for v in scan['analyzed'].values())==proof['references']==196
 return scan['analyzed']
def scan_html(n,scan,refs):
 item=scan[str(n)]
 assert list(item['signals'])==refs and item['survey']==sha(Q/f'{n:03}/reference-survey.json')
 out='<details><summary>참고작에서 먼저 살펴볼 구간</summary>'
 for code,m in item['signals'].items():
  assert m['sha256']==sha(Q/'reference/changes-v1'/(code+'-signals.json'))
  spans=' · '.join(f'{a:.2f}–{b:.2f}초' for a,b in m['highChangeWindows'][:3])
  out+='<p>'+esc(f"{code}　{m['seconds']:.2f}초 · 화면 표본 {m['frames']}장")+'</p><p>'+esc(spans)+'</p>'
 return out+'<small>화면 변화가 큰 표본 사이의 구간입니다. 실제 컷과 대사 흐름은 원본에서 확인합니다.</small></details>'
def main():
 env,plans=collect();scan=load_scan();skip=excluded()
 for n,p in plans.items():
  # Display the game-framed draft only while it still descends from the active draft.
  f=P/f'drafts/{n:03}-framing.json';e=P/f'trials/{n:03}-framing.json'
  if p['draft']['status']!='draft' or not (f.is_file() and e.is_file()):continue
  d=read(f)
  if d.get('previousDraft')!=p['sha256'] or read(e).get('draftSha')!=sha(f):continue
  assert d['status']=='draft'
  plans[n]=dict(draft=d,sha256=sha(f),checks=check(n,d,env))
 old=read(prev/'delivery.json');q=read(P/'queue.json')
 assert q['previousDelivery']==sha(prev/'delivery.json') and len(old)==12 and q['new']==list(scope)
 trans=read(P/'reference-checkpoint.json')['items']
 done={k for k,v in trans.items() if (Q/'reference/asr'/(k+'.json')).is_file() and sha(Q/'reference/asr'/(k+'.json'))==v['asr'] and v['words']>0}
 cards=[];table=io.StringIO();c=csv.writer(table)
 c.writerow(['작업 순서','참고작','채널','참고작 제목','원본','제작 제목 또는 후보','상태','시연 엔진','장면 및 선택 사유','원본 자동 전사','로컬 검수 경로'])
 complete=[];registry={};seen=[]
 flags=read(P/'reference-flags.json')['flagged'] if (P/'reference-flags.json').exists() else {}
 for n,r in rows.items():
  k=f'{n:03}';p=plans.get(n);x=p['draft'] if p else None
  title=x['title'] if x else r['title']
  eng=' · '.join(dict.fromkeys(s['engine'] for s in x['experiments'])) if x else ''
  reviewed=confirmed(n,p);url='';body='';why='';stage='waiting';meta=''
  count=sum(key in done for key in r['refs'])
  if n<=12 or reviewed:
   stage='video';kfile=f'{n:02}' if n<=12 else k
   v=old[kfile] if n<=12 else reviewed
   if n<=12:eng='Unity';title=v['title'].split(' #')[0]
   else:complete.append(n)
   folder=(v3/'output' if n<=12 else O)/kfile
   assert all((folder/name).is_file() for name in v['files'])
   version='v3' if n<=12 else v['version']
   status='기존 검수본' if n<=12 else '3차 대조 완료'
   url=(folder/'captioned.mp4').as_uri()
   meta=esc(f"{version} · {v['duration']:.2f}초 · ")+link(folder.as_uri()+'/','출력 폴더')
   if n<=12:meta+='　'+link((folder/'player.html').as_uri(),'기존 검수 화면')
   body='<video controls preload="none" playsinline poster="'+esc((folder/'cover.jpg').as_uri())+'" src="'+esc(url)+'"></video><p>'+link(url,'자막 영상')+'　'+link((folder/'clean.mp4').as_uri(),'클린 영상')+'　'+link((folder/'ko.srt').as_uri(),'한국어')+'　'+link((folder/'en.srt').as_uri(),'English')+'</p>'
   body+='<details><summary>제목 · 설명 · SHA-256</summary>'+''.join('<pre>'+esc((folder/name).read_text(encoding='utf-8-sig'))+'</pre>' for name in ['title.ko.txt','description.ko.txt','title.en.txt','description.en.txt'])+''.join('<small>'+esc(s+' '+digest)+'</small><br>' for s,digest in v['files'].items())+'</details>'
   if reviewed:
    body+='<p>'+link((folder/'player.html').as_uri(),'별도 재생 화면')+'　'+link((folder/'cover.jpg').as_uri(),'실제 게임 표지')+'</p>'
    body+='<details><summary>세 차례 대조 기록과 검수 범위</summary>'
    body+='<p>'+esc(v['visualReview']+' · '+v['audioReview'])+'</p><p>실시간 연속 재생과 사용자 승인은 별도입니다.</p>'
    for rev in v['reviews']:
     body+='<section><b>'+esc(str(rev['pass'])+'차 대조')+'</b>'+''.join('<p>'+esc(rev[z])+'</p>' for z in ('observations','actions','recheck'))+'</section>'
    body+='</details>'
    evidence=read(Q/k/'pass-1.json')
    reference=evidence.get('referenceMap',evidence.get('mapping'))
    if not reference and isinstance(evidence.get('comparison'),list):
     reference=evidence['comparison']
    if reference:
     body+='<details><summary>참고작과 본편 설명 순서 · 초 단위</summary>'
     for pair in reference:
      ra,rb=pair['ref'];cuts=pair['cutFrames'];i,j=pair['cues'][0],pair['cues'][-1]
      a,b=(cuts[0][0],cuts[-1][-1]) if isinstance(cuts[0],list) else cuts
      assert 0<=a<b and i<=j
      label=pair.get('sourceLabel','')
      if label:assert label in r['refs']
      body+='<p>'+esc(('' if not label else label+' · ')+f'참고 {ra:.2f}–{rb:.2f} → 본편 {a/60:.2f}–{b/60:.2f} · 대사 {i}–{j}')+'</p>'
     body+='</details>'
    windows=evidence.get('sourceWindows') or evidence.get('gameWindows')
    if windows:
     body+='<details><summary>본편에 들어간 실제 게임 화면 · 첫 프레임과 마지막 프레임</summary>'
     for cut in windows:
      source_shot(x['gameShots'],cut)
      body+='<p>'+esc(f"본편 {cut['first']/60:.3f}–{cut['last']/60:.3f}초 · 원본 {cut['startMs']/1000:.3f}–{cut['lastMs']/1000:.3f}초")+'</p>'
     body+='</details>'
  elif n in skip:
   stage='excluded'
   title=skip[n]['title']
   status='Claude 완성본 · 재제작 제외'
   meta='대본 및 산출물 10개 대조 완료 · 별도 제작본 보존'
   eng='기존 제작본'
  elif n>=205:
   status='기존 예약 보존';stage='scheduled';meta=esc(r['previous'])+' · '+link(r['link'],'기존 링크')
  else:
   status='원본 전사 대기' if not count else '원본 전사 '+str(count)+'/'+str(len(r['refs']))
   if p:stage='planned';status='대본 초안 · 시연 설계' if x['status']=='draft' else '대본 확정'
   if p and x['status']=='draft' and samples(p):status='시연 시험 촬영 · 대본 검토'
   if p and x['status']=='locked':
    from narrate import proofpath,verify
    voice=proofpath(n,p['sha256'])
    if voice.is_file():
     voiceDoc=verify(n,p['sha256'])
     audit=Q/k/('blind-'+sha(voice)[:20])/'audit.json'
     status=f"음성 {len(voiceDoc['items'])}개 생성 · 발음 확인 전"
     if audit.exists() and read(audit)['voice']==sha(voice):
      status='음성 자동 대조 · 청취 확인 중'
      proof=P/'trials'/f'{k}-assembly-source.json'
      if not proof.exists():
       proof=P/'trials'/f'{k}-assembly-source-v1.json'
      if proof.exists():
       data=read(proof);base=Q/k
       if data['plan']==p['sha256'] and data['voice']==sha(voice) and data['blindSha']==sha(audit):
        def source_record(label):
         spec=data[label];file=base/spec['path']
         assert file.resolve().is_relative_to(base.resolve()) and sha(file)==spec['sha256']
         return read(file)
        engine=source_record('capture');panels=source_record('panels')
        assert engine['inputs']['timing']==panels['timing']==data['timing']['sha256']
        timing=source_record('timing')
        displayed=len(engine['hashes'])
        if 'nativeImages' in timing:
         assert timing['nativeImages']==len(engine['hashes']) and timing['engineFrames']==engine['shown']
         displayed=sum(len(c.get('views',[])) for c in timing['cues'])
         assert displayed==timing['engineFrames']
         used={i for c in timing['cues'] for view in c.get('views',[]) for i in view[2:]}
         assert used==set(range(timing['nativeImages']))
        assert timing['frames']==data['frames']==displayed+len(panels['frames'])
        assert data['reviewed']==list(range(1,len(voiceDoc['items'])+1))
        assert sha(P/'trials'/f'{k}-voice-gate.json')==data['voiceGate']
        assert all(Path(engine['folder'],s).is_file()for s in engine['hashes'])
        assert all(Path(panels['base'],z['file']).is_file() for z in panels['frames'])
        status=f"발화 {len(data['reviewed'])}개 청취 · 엔진 촬영 {len(engine['hashes']):,}장 · 게임 장면 {len(panels['frames']):,}장 · 편집 중"
      body+='<p>'+esc('우선 청취할 대사 번호　'+(', '.join(str(i) for i in read(audit)['needsListening']) or '자동 표시 없음'))+'</p>'
    else:
     have=sum((A/k/(k+f"-{l['id']:03}-"+hashlib.sha256(l['ko'].encode()).hexdigest()[:18]+'.wav')).exists() for l in x['lines'])
     status=f"대본 확정 · 음성 파일 {have}/{len(x['lines'])}개 · 검증 전"
   meta=esc('참고작 자동 전사 '+str(count)+'/'+str(len(r['refs']))) if p else esc(r['demo'])
   if str(n) in scan:
    if not p:status='참고작 화면·음량·대사 시각 분석'
    body+=scan_html(n,scan,r['refs'])
   if r['previous']:meta+=' · '+link(r['link'],'기존작과 차이 검토')
  issues=[] if n in skip else [key for key in r['refs'] if key in flags]
  if issues:
   body+='<p><strong>원음 대조 필요</strong> · '+esc(', '.join(issues))+'<br>단어 시각이 겹친 구간이나 잘못 인식된 끝부분은 제외하고 원음을 확인합니다.</p>'
  if p:
   body+=('' if reviewed else samples(p))+details(p,env,reviewed)
   why=' / '.join(s['shot']+' '+s['engine']+' · '+s['why'] for s in x['experiments'])
  sources=[]
  for z in r['refs']:
   seen.append(z);a=source(z);sources.append(link(a['url'],z+' '+a['channel']))
   c.writerow([k,z,a['channel'],a['title'],a['url'],title,status,eng,why,('원음 대조 필요' if z in flags else '자동 전사' if z in done else '대기') if n in scope else '기존',url])
  registry[k]=dict(n=n,refs=r['refs'],checkOriginalAudio=issues,title=title,status=status,engines=eng,planSha=p['sha256'] if p else None,local=url)
  cards.append(f'<article id="e{k}" data-stage="{stage}" data-engine="{esc(eng)}"><div class="top"><b>{k} · {esc(r["area"])}</b><span>{esc(status)}</span></div><h2>{esc(title)}</h2><div class="line">{esc(eng or ("초안 작성 후 엔진 비교" if n in scope else ""))}</div><p>{meta}</p>{body}<footer>{"　".join(sources)}</footer></article>')
 assert len(seen)==len(set(seen))==225 and len(cards)==208
 put(O/'references.csv','\ufeff'+table.getvalue())
 remaining=production_order(complete)
 assert set(remaining)<=set(map(int,scan)) and len(remaining)+len(complete)+len(skip)==192
 store(O/'status.json',dict(newReady=complete,remaining=remaining,excludedClaude=list(skip),previousLocal=12,scheduledPreserved=4,sourceRows=len(seen),transcripts=len(done),plans=len(plans),environment=env,rows=registry))
 htmlpage=(P/'index.html').read_text('utf8').replace('@@STATS@@',f'연속 제작　 ·　새 검수본 {len(complete)} / {len(scope)-len(skip)}　 ·　Claude 제작 제외 {len(skip)}편　 ·　남은 {len(remaining)}편　 ·　참고작 전사 {len(done)} / 207개').replace('@@CARDS@@',''.join(cards))
 for page in ['work','review']:put(O/(page+'.html'),htmlpage.replace('@@MODE@@','video' if page=='review' else 'all'))
 print('Board',len(seen),'references',len(cards),'topics',len(plans),'drafted or locked',len(done),'ASR',len(complete),'new outputs')
if __name__=='__main__':main()
