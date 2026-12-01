"""Reuse the isolated-index commit workflow with scoped updates, not additions."""
from pathlib import Path
import importlib.util,json,re
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('scoped_commit',P/'commit-preproduction.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
scope=json.loads((P/'worklist-scope.json').read_text(encoding='utf-8'));row=json.loads((P/'worklist-row.json').read_text(encoding='utf-8'))
assert scope['status']=='local-final-review-ready'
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
  if obj.get('id')=='S-AI-CLONES':return s[:pos]+json.dumps(row,ensure_ascii=False,indent=2).replace('\n','\n    ')+s[end:]
  pos=end
section='''<!-- AI-CLONES-20261201-START -->
## 2026-12-01 선택 제작: AI 복제와 인디게임

| 영상 | 제작 상태 | 검수 | YouTube |
|---|---|---|---|
| S-AI-CLONES · AI가 내 게임을 베끼면 끝일까? | 1080p60 완성 검수본·한영 자막·위키 | 화면·대본 대조·재생 검사 완료. 사용자 최종 시청·청취 대기 | 미업로드 |

- [완성 영상과 한영 자막](../projects/ai-clones-real-risk/production/local/delivery/output/ai-clones-real-risk/index.html)
- [전체 대본](../projects/ai-clones-real-risk/planning/outline.md) · [검수 기록](../projects/ai-clones-real-risk/production/review-ledger.json) · [진행 상태](../projects/ai-clones-real-risk/production/checkpoint.json)
- [동반 위키](https://www.yamyamcoding.com/4290b1ff-a61e-8142-b737-c3e4848f4124): 본문·그림3장·홈페이지 목차 연결 확인.
- 이번 승인 범위는 최종 로컬 검수본까지다. YouTube 업로드·게시와 다른 영상의 상태는 변경하지 않는다.
<!-- AI-CLONES-20261201-END -->'''
def patch(path,raw):
 s=raw.decode('utf-8')
 if path.endswith('.md'):
  result,n=re.subn(r'<!-- AI-CLONES-20261201-START -->.*?<!-- AI-CLONES-20261201-END -->',lambda _:section,s,flags=re.S);assert n==1
  return result.encode('utf-8')
 old=json.loads(s);result=replace_key(s,mod.KEY,scope)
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
 if args and args[0]=='commit':return original_git('-c','gc.auto=0','commit','-m','Finish AI-cloning video, bilingual captions and local review delivery',**kwargs)
 return original_git(*args,**kwargs)
mod.git=git
mod.main()
