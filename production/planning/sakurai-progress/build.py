"""Rebuild the local board from the playlist inventory, production ledger and dated Studio observations."""
from pathlib import Path
from collections import Counter
import html, json, re
from datetime import date
P=Path(__file__).resolve().parent
ROOT=P.parents[2]
def read(p):
    return json.loads((ROOT/p).read_text('utf-8-sig'))
def text(s):
    return ' '.join(html.unescape(re.sub('<[^>]+>',' ',s)).split())
def get(pattern,s):
    return re.search(pattern,s)[1]
inventory=(P.parent/'sakurai-coverage-20261119/index.html').read_text('utf-8-sig')
ledger={r['id']:r for r in read('shared/publishing/video-worklist.json')['rows']}
latest={r['episode']:r for r in read('production/batches/design-specifics-18-20261111/teaching-v2/evidence_v3/review-20261212.json')['episodes']}
demos={r['episode']:r for r in read('production/batches/design-specifics-18-20261111/teaching-v2/collection-review-20261212.json')['episodes']}
reserved={r['id']:r for r in read('projects/reference-video-20261210/publishing/schedule-shift-20261212.json')['videos']}
names={k:v.split('|') for k,v in (line.split(' ',1) for line in (P/'topics.ko.txt').read_text('utf-8-sig').splitlines() if line)}
# Studio content list, KST 2026-12-12. Private dates are upload dates, not publication dates.
studio={}
for line in (P/'studio.txt').read_text('utf-8-sig').splitlines():
    if line:
        vid,day,st=line.split()
        studio[vid]=(str(date.fromisoformat('2026-'+day)),st)
cats={}
data=[]
for line in inventory.splitlines():
    if 'data-category="' in line and 'class="category"' in line:
        k=get('data-category="([^"]+)"',line)
        cats[k]=dict(name=text(get('<button[^>]+>(.*?)</button>',line)),link=get('href="([^"]+)"',line),count=int(get('>([0-9]+)편</a>',line)))
    if not '<tr data-state="' in line:continue
    state=get('data-state="([^"]+)"',line)
    pos=json.loads(html.unescape(get('data-positions="([^"]+)"',line)))
    code=get('scope="row">([^<]+)',line)
    cat='N' if 'N' in pos else next(key for key in pos if not key.startswith('uploads-'))
    origin,ours,old=line.split('<td>')[1:]
    ref=get('href="([^"]+)"',origin)
    links=re.findall('href="([^"]+)"',ours)
    own=get('class="ours-id">([^<]+)',ours) if 'ours-id' in ours else ''
    name=text(ours).removeprefix(own).strip().replace('—','')
    topic=names[cat][pos[cat]-1] if cat in names else name.split(' | ')[0]
    title=text(origin)
    status={'reference':'참고','unmatched':'미착수','covered':'대체','local':'검수 대기','unknown':'확인 필요'}.get(state)
    day='';duration='';note=''
    if own:assert own in ledger
    if cat=='D':
        item=demos[own];review=latest[own];assert item['decodedBoth'] and review['hashes'][own+'.captioned.mp4']==ledger[own]['reviewMasterSha256']
        name=item['title'];topic=name.split(' | ')[0];links=[review['review']]
        duration='%d:%02d'%divmod(round(item['duration']),60)
        note=('수정본' if review['interval'] else '기존 유지')+' · '+duration+' · 실제 게임 %.1f%%'%review['screenShare']
    elif status is None:
        vid=get(r'(?:v=|video/)([\w-]{11})',links[0])
        if vid in reserved:
            status='예약';day=reserved[vid]['scheduledKst'][:16].replace('T',' ');name=reserved[vid]['title']
            links=['https://studio.youtube.com/video/'+vid+'/edit']
        else:
            day,status=studio[vid]
            if status=='비공개':note='업로드일 '+day;day=''
    if cat=='C' and code=='C10':topic='자연스럽게 배우는 튜토리얼';note='기존 두 영상으로 대체'
    if code=='C13':note='이전 업로드 기록 있음 · Studio 주소 오류'
    if state=='unmatched' and name:note='연관 영상만 있음'
    if state=='reference':
        topic={'공지 01':'채널 소개','공지 02':'주요 작품','공지 03':'소개 영상'}.get(code,'')
        if not topic:
            key=title.split(':')[0];topic=(cats[key]['name'] if key in cats else '주제별')+' 모음'
    if code.startswith('N13'):note='S04와 동일한 영상'
    data.append(dict(id=code,pos=pos,cat=cat,source=ref,title=title,ko=topic,ours=own,name=name,status=status,day=day,links=links,note=note))
assert len(cats)==19 and len(data)==len({x['source'] for x in data})==300
for k,v in cats.items():
    assert sorted(d['pos'][k] for d in data if k in d['pos'])==list(range(1,v['count']+1))
    if k in names:assert len(names[k])==v['count']
assert all(('uploads-first' in d['pos'])==('uploads-last' in d['pos']) for d in data)
counts=Counter(d['status'] for d in data)
assert counts=={'미착수':192,'검수 대기':18,'공개':34,'예약':9,'비공개':3,'확인 필요':1,'대체':1,'참고':42},counts
payload=dict(asOf='2026-12-12',categories=cats,counts=counts,rows=data)
(P/'progress.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if (P/'board.template.html').exists():
    template=(P/'board.template.html').read_text('utf8')
    (P/'index.html').write_text(template.replace('/*DATA*/null',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')),encoding='utf8')
print(counts)
