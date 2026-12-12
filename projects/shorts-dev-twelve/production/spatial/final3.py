"""Record review evidence after inspecting the final changes. No video upload."""
from links import verify
from prep import *
from collections import Counter
import shutil
from revise import original
def finalize():
 summary=verify()
 edges=read(Z/'edges.json')
 assert sum(v['subtitleEdges'] for v in edges.values())==592
 assert sum(v['gameStarts'] for v in edges.values())==36
 assert all(v['file']==sha(O/k/'captioned.mp4') for k,v in edges.items())
 counts=Counter();rows=[];scripts=[];sources=set()
 audit=read(Z/'audit.json');redo=read(Z/'retakes.json');delivery=read(Z/'delivery.json')
 old=read(original/'meta/paired.json');new=read(Z/'paired.json')
 assert set(redo)==set('01 04 06 07 08 10 12'.split())
 assert sum(len(v['changes']) for v in redo.values())==7
 assert list(shots())==read(Z/'capture.json')['job']['shots']
 for k,r in summary.items():
  ep=read(Z/f'timeline-{k}.json')
  sources.update(q['sha256'] for q in ep['sources'])
  counts.update(c['origin'] for c in ep['cues'])
  scripts.append(dict(id=k,title=r['title'],lines=[c['ko'] for c in ep['cues']]))
  voice=read(Z/'voice-comparison.json')[k];v=read(Z/f'levels-{k}.json')
  assert v['voice']==sha(A/f'{k}-voice.wav') and v['aac']==sha(A/f'{k}.m4a')
  assert voice['audio']==sha(Q/f'mix-asr/chunks/{k}-scene.wav')
  assert new[k]['file']==delivery[k]['hash'] and len(old[k]['anchors'])==r['points']
  if k in redo:
   assert old[k]['file']==redo[k]['first']!=redo[k]['final']==new[k]['file']
  else:assert new[k]['file']==old[k]['file']
  assert sha(Q/f'paired-{k}.jpg')==new[k]['sheet']
  assert set(delivery[k]['files'])==set(p.name for p in (O/k).iterdir())
  assert all(sha(O/k/n)==s for n,s in delivery[k]['files'].items())
  rows.append(dict(k=k,**r,first=old[k]['file'],sha256=new[k]['file'],refSha=new[k]['original'],finalPairSheet=new[k]['sheet'],narrationCues=len(ep['cues']),asrSimilarity=voice['ratio'],LUFS=float(v['final']['input_i']),truePeak=float(v['final']['input_tp']),gameFrames=ep['gameFrames'],unityFrames=ep['unityFrames'],changes=redo.get(k,{}).get('changes',[])))
 for file,h in audit['boards'].items():assert sha(O/file)==h
 assert sum(counts.values())==audit['cues']==296
 save(Z/'script.json',dict(scenes=scripts))
 save(Z/'review-notes.json',dict(rows=rows,rounds=[
  dict(scope='12 originals and first exports. Aligned narration and teaching beats, comparison frames, full decode, ASR and listening copies.',paired=sha(original/'meta/paired.json'),audio=sha(original/'meta/voice-comparison.json')),
  dict(scope='Rechecked comparison points after replacing seven narration lines, localized captions, 3D callouts and selected posters. Reviewed corrected audio against intended meaning.',retakes=sha(Z/'retakes.json'),paired=sha(Z/'paired.json'),audio=sha(Z/'voice-comparison.json')),
  dict(scope='Checked final reference links and cut positions, cover and caption samples, matched final audio, both encodes, delivery metadata and navigation.',audit=sha(Z/'audit.json'),edges=sha(Z/'edges.json'))],
  notes=['Only primary reference videos are compared. ASR can misrecognize words. The original commentary was reauthored, not copied.',
  'Whisper on the full mix and separate listening copies. Visual inspection uses samples, not three complete real-time screenings.',
  'Actual gameplay illustrates outcomes. The independent 3D scenes are demonstrations, not assertions about proprietary game code.'],
  fullRealtimeViewing=False,humanApproved=False,uploaded=False))
 oldProject=read(P/'project.json')
 assert sha(P/'project.json')=='1455893c7f92eec2e82dfca67cbce8b555e3e0f87d767301c1658a8c7bfba6a1'
 paths={k:t.replace('/gameplay/','/spatial/').replace('/v2/','/v3/') for k,t in oldProject['paths'].items()}
 project=dict(oldProject,version='v3',output=str(O),paths=paths,previous={k:oldProject[k] for k in ['version','output','paths','previous']})
 save(Z/'checkpoint.json',dict(status='local-review-ready',version='v3',scope=list(book),previous=oldProject['paths']['review'],boards=[paths[k] for k in ('review','work','comparison')],audit=sha(Z/'audit.json'),delivery=sha(Z/'delivery.json'),reviewNotes=sha(Z/'review-notes.json'),comparison=sha(Z/'comparison.json'),script=sha(Z/'script.json'),ready=len(rows),frames=audit['frames'],gameFrames=audit['gameFrameCount'],unityFrames=audit['unityFrameCount'],unityScenes=sum(r['sceneCount'] for r in rows),uniqueSourceVideos=len(sources),comparisons=sum(r['points'] for r in rows),voiceCuesByVersion=dict(counts),voiceProof={v:sha(Z/(v+'.json')) for v in ['voice','micro-voice','rev-voice','retakes','voice-comparison']},humanApproved=False,publicUseConfirmed=False,uploaded=False,scheduled=False))
 assert all((R/t).exists() for t in paths.values() if not t.startswith('file:'))
 assert all((O/(page+'.html')).as_uri()==paths[key] for page,key in [('review','review'),('work','work'),('compare','comparison')])
 save(P/'project.json',project)
 print('Ready',len(rows),sum(counts.values()),len(sources),[e['LUFS'] for e in rows])
if __name__=='__main__':finalize()
