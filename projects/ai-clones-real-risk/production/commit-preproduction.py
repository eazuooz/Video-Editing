"""One scoped commit; preserve unrelated staged and working-tree edits bytewise."""
from pathlib import Path
import hashlib,json,os,re,subprocess,uuid
R=Path(__file__).resolve().parents[3];P=R/'projects/ai-clones-real-risk'
L=P/'production/local/git';L.mkdir(parents=True,exist_ok=True)
KEY='aiClonesRealRisk20261201';ID='S-AI-CLONES'
ROOTS=['projects/ai-clones-real-risk','motion-canvas/src/projects/ai-clones-real-risk','motion-canvas/vite.ai-clones-real-risk.config.ts']
SHARED=['shared/publishing/video-production-control.json','shared/publishing/video-worklist.json','docs/VIDEO_WORKLIST.md']
def git(*args,data=None,env=None):
    p=subprocess.run(['git',*args],cwd=R,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
    if p.returncode:raise RuntimeError((args,p.stderr.decode('utf-8','replace')))
    return p.stdout
def text(b):return b.decode('utf-8')
def read(p):return json.loads(p.read_text(encoding='utf-8'))
scope=read(P/'production/worklist-scope.json');row=read(P/'production/worklist-row.json')
def add_key(s,k,v):
    assert k not in json.loads(s), ('Refuse duplicate/rerun',k)
    at=s.index('{')+1
    return s[:at]+'\n  '+json.dumps(k)+': '+json.dumps(v,ensure_ascii=False,indent=2).replace('\n','\n  ')+','+s[at:]
def append_array(s,k,v):
    match=re.search(r'"'+re.escape(k)+r'"\s*:\s*\[',s);assert match
    start=match.end()-1;a,end=json.JSONDecoder().raw_decode(s,start)
    assert v not in a
    close=end-1;trim=close
    while s[trim-1].isspace():trim-=1
    rendered=json.dumps(v,ensure_ascii=False,indent=2).replace('\n','\n    ')
    return s[:trim]+(',' if a else '')+'\n    '+rendered+s[trim:]
section='''
<!-- AI-CLONES-20261201-START -->
## 2026-12-01 선택 제작: AI 복제와 인디게임

| 영상 | 제작 상태 | 검수 | YouTube |
|---|---|---|---|
| S-AI-CLONES · AI가 내 게임을 베끼면 끝일까? | 대본·게임 자료·16개 설명 화면 준비. GPU 음성 생성 대기 | 대본·장면 배치 점검. 완성 영상·자막·음량·사용자 검수는 미완료 | 미업로드 |

- [대본과 장면 구성](../projects/ai-clones-real-risk/production/storyboard-review.html) — 최종 영상 검수본이 아니다.
- [전체 대본](../projects/ai-clones-real-risk/planning/outline.md) · [검수 기록](../projects/ai-clones-real-risk/production/review-ledger.json) · [진행 상태](../projects/ai-clones-real-risk/production/checkpoint.json)
- [동반 위키](https://www.yamyamcoding.com/4290b1ff-a61e-8142-b737-c3e4848f4124): 본문과 그림3장 공개 확인. 목차의 홈페이지 반영 대기.
- 게임·화면 공유 중 GPU TTS 대기 조건에 대한 확인 질문을 남겼으며 답변은 아직 받지 않았다. 다른 영상의 제작·예약·게시 상태는 변경하지 않는다.
<!-- AI-CLONES-20261201-END -->
'''
def patch(path,raw):
    s=text(raw)
    if path.endswith('.md'):
        assert '<!-- AI-CLONES-20261201-START -->' not in s
        return raw+section.encode('utf-8')
    old=json.loads(s)
    s=add_key(s,KEY,scope)
    if path.endswith('video-worklist.json'):
        assert all(x['id']!=ID for x in old['rows'])
        s=append_array(s,'rows',row);s=append_array(s,'workOrder',ID)
    new=json.loads(s);new.pop(KEY)
    if 'rows' in new:
        new['rows']=[x for x in new['rows'] if x['id']!=ID];new['workOrder'].remove(ID)
    assert new==old, 'Unrelated JSON state changed'
    return s.encode('utf-8')
def entries():return {p:meta for meta,p in (x.split(b'\t',1) for x in git('ls-files','--stage','-z').split(b'\0') if x)}
def put_index(path,blob,env=None):
    oid=text(git('hash-object','-w','--stdin',data=blob)).strip()
    git('update-index','--add','--cacheinfo',f'100644,{oid},{path}',env=env)
def main():
    before_head=text(git('rev-parse','HEAD')).strip();before_entries=entries()
    tracked=git('ls-files','-z','--',*ROOTS).split(b'\0')
    untracked=git('ls-files','--others','--exclude-standard','-z','--',*ROOTS).split(b'\0')
    own=sorted({text(x) for x in tracked+untracked if x and '/local/' not in text(x) and '__pycache__' not in text(x)})
    assert own
    allowed={'.py','.json','.md','.txt','.ts','.tsx','.cjs','.html','.meta'}
    for path in own:
        selected_thumbnail=path=='projects/ai-clones-real-risk/publishing/thumbnail-v1.png'
        assert '/local/' not in path and '__pycache__' not in path and (Path(path).suffix in allowed or Path(path).name=='.gitignore' or selected_thumbnail),path
        assert (R/path).stat().st_size<(2_000_000 if selected_thumbnail else 500_000),path
    snapshot={p:{'head':git('show',f'HEAD:{p}'),'index':git('show',f':{p}'),'work':(R/p).read_bytes()} for p in SHARED}
    prepared={p:{kind:patch(p,b) for kind,b in variants.items()} for p,variants in snapshot.items()}
    token=str(uuid.uuid4());env=os.environ.copy();env['GIT_INDEX_FILE']=str(L/f'index-{token}')
    git('read-tree',before_head,env=env);git('add','--',*own,env=env)
    for p in SHARED:put_index(p,prepared[p]['head'],env)
    git('diff','--cached','--check',env=env)
    changed={text(x) for x in git('diff','--cached','--name-only','-z',env=env).split(b'\0') if x}
    assert changed<=set(own+SHARED) and changed
    print(text(git('diff','--cached','--stat',env=env)),flush=True)
    assert entries()==before_entries and text(git('rev-parse','HEAD')).strip()==before_head, 'Concurrent Git state changed'
    for p in SHARED:assert (R/p).read_bytes()==snapshot[p]['work'],('Concurrent edit',p)
    for p in SHARED:
        (L/(Path(p).name+'.index-before')).write_bytes(snapshot[p]['index'])
        (R/p).write_bytes(prepared[p]['work'])
    print(text(git('commit','-m','Prepare AI-cloning essay script, sourced scenes and companion wiki',env=env)),flush=True)
    commit=text(git('rev-parse','HEAD')).strip()
    # New owned paths now match HEAD; shared files retain all prior staged changes
    # plus this task's scoped additions. No wholesale real-index reset.
    git('reset','--quiet','HEAD','--',*own)
    for p in SHARED:put_index(p,prepared[p]['index'])
    after=entries();excluded={p.encode() for p in own+SHARED}
    assert {p:v for p,v in before_entries.items() if p not in excluded}=={p:v for p,v in after.items() if p not in excluded},'Unrelated index entries changed'
    for p in SHARED:assert git('show',f':{p}')==prepared[p]['index']
    branch=text(git('branch','--show-current')).strip();assert branch.startswith('codex/')
    print(text(git('push','origin',f'HEAD:refs/heads/{branch}')),flush=True)
    remote=text(git('ls-remote','origin',f'refs/heads/{branch}')).split()[0];assert remote==commit,(remote,commit)
    receipt={'commit':commit,'remote':remote,'branch':branch,'files':sorted(changed),'unrelatedIndexPreserved':True,'sharedUnrelatedContentPreserved':True}
    (L/'commit-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'commit':commit,'remoteVerified':True,'paths':len(changed)}),flush=True)
if __name__=='__main__':main()
