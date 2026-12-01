"""Commit only this publication, preserving unrelated staged and working changes."""
from pathlib import Path
from datetime import date
import importlib.util,json,re
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('scoped_commit',P/'commit-preproduction.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
scope=json.loads((P/'worklist-scope.json').read_text(encoding='utf-8'))
row=json.loads((P/'worklist-row.json').read_text(encoding='utf-8'))
receipt=json.loads((P.parent/'publishing/youtube-upload.json').read_text(encoding='utf-8'))
ledger=json.loads((P.parent/'publishing/schedule-shift-20261201.json').read_text(encoding='utf-8'))
assert scope['status']=='youtube-scheduled' and receipt['status']=='scheduled-verified'
assert receipt['pending']==[] and receipt['schedule']['scheduledFor']=='2026-12-02T08:00:00+09:00'
assert len(ledger['rows'])==len({r['id'] for r in ledger['rows']})==69
assert sum(r['format']=='long' for r in ledger['rows'])==30
for r in ledger['rows']:
 assert r['status']=='saved-reopened-verified' and r['id']!=receipt['videoId']
 assert (date.fromisoformat(r['afterDate'])-date.fromisoformat(r['beforeDate'])).days==1
def replace_key(s,key,value):
 match=re.search(r'"'+re.escape(key)+r'"\s*:\s*',s);assert match,key
 start=match.end();_,end=json.JSONDecoder().raw_decode(s,start)
 return s[:start]+json.dumps(value,ensure_ascii=False,indent=2).replace('\n','\n  ')+s[end:]
def replace_row(s):
 match=re.search(r'"rows"\s*:\s*\[',s);assert match
 pos=match.end()
 while True:
  while s[pos].isspace() or s[pos]==',':pos+=1
  assert s[pos]!=']','Missing own worklist row'
  obj,end=json.JSONDecoder().raw_decode(s,pos)
  if obj.get('id')==mod.ID:return s[:pos]+json.dumps(row,ensure_ascii=False,indent=2).replace('\n','\n    ')+s[end:]
  pos=end
section='''<!-- AI-CLONES-20261201-START -->
## 2026-12-01 선택 제작: AI 복제와 인디게임

| 영상 | 제작 상태 | 검수 | YouTube |
|---|---|---|---|
| S-AI-CLONES · AI가 내 게임을 베끼면 끝일까? 진짜 위험은 따로 있다 | 1080p60 완성·한영 자막·썸네일·위키 | 사용자 승인본과 동일 해시 업로드, 저장 상태 재열람 확인 | 2026-12-02 오전 08:00 KST 예약 |

- [YouTube 영상](https://youtu.be/mc0q0xP8Rt8) · [게임 업계 이야기, 프로그래밍 이야기 재생목록](https://www.youtube.com/playlist?list=PLRjuWm96f0KY)
- [게시 기록](../projects/ai-clones-real-risk/publishing/youtube-upload.json) · [기존 69편 예약 변경 기록](../projects/ai-clones-real-risk/publishing/schedule-shift-20261201.json)
- [동반 위키](https://www.yamyamcoding.com/4290b1ff-a61e-8142-b737-c3e4848f4124): 본문·그림·홈페이지 목차·영상 링크와 임베드 확인.
- 사용자 요청에 따라 기존 예약 69편(일반 30편·쇼츠 39편)의 날짜만 하루씩 뒤로 이동했다. 기존 시간과 순서는 유지했으며 각 저장 상태를 다시 열어 확인했다.
- 자동 더빙은 초안 상태로 유지. 공개 후 댓글 작업은 아직 하지 않았으며, 예약 영상의 작업 파일은 삭제하지 않았다.
<!-- AI-CLONES-20261201-END -->'''
def patch(path,raw):
 s=raw.decode('utf-8')
 if path.endswith('.md'):
  result,n=re.subn(r'<!-- AI-CLONES-20261201-START -->.*?<!-- AI-CLONES-20261201-END -->',lambda _:section,s,flags=re.S);assert n==1
  return result.encode('utf-8')
 result=replace_key(s,mod.KEY,scope)
 if path.endswith('video-worklist.json'):result=replace_row(result)
 before=json.loads(s);after=json.loads(result)
 for d in [before,after]:
  d.pop(mod.KEY)
  if 'rows' in d:d['rows']=[r for r in d['rows'] if r['id']!=mod.ID]
 assert before==after,'Unrelated state modified'
 return result.encode('utf-8')
mod.patch=patch
original_git=mod.git
def git(*args,**kwargs):
 if args and args[0]=='commit':return original_git('-c','gc.auto=0','commit','-m','Publish AI-cloning video and shift existing schedules one day',**kwargs)
 return original_git(*args,**kwargs)
mod.git=git
if __name__=='__main__':mod.main()
