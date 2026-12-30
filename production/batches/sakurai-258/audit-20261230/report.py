"""Publish an offline, searchable review sheet; no change to publication status."""
from collections import defaultdict, Counter
from pathlib import Path
import json
from collect import base, load, save, BOARD
from inspect_three import srt
from archive_view import FILES

root=Path(__file__).parent
SRC={'C10b':'C10','C19pub':'C19','C19':'C19local'}
def get(key):
    return load(base/(key+'.json'))
def hms(v):
    s=round(v)
    return f'{s//3600:02}:{s//60%60:02}:{s%60:02}'
def tag(c):
    return SRC.get(c,c)
def question(code):
    return 'C19' if code=='C19local' else code

def issue(q,part,start,reason,action):
    return dict(rank=q,kind=part,sec=start,reason=reason,action=action)
def main():
    board=load(BOARD/'progress.json')
    topics={t['id'].split(' · ')[0]:t for t in board['rows']}
    rows={r['code']:r for k in ['core','archive1','archive2','new'] for r in get(k)}
    assert len(rows)==259
    checks={k:load(base/'analysis'/(k+'.json')) for k in rows}
    assert len({r['sha'] for r in checks.values()})==259
    notes=defaultdict(list)
    points={}
    eyes=get('eyes')
    ears=get('ears')
    stamps=dict(B12=36.73,B14=25.08,B18=13.87,B20=207.52,B26=4.27,E15=210.52,J09=31.43,M26=77.28)
    first=set('B12 B14 B18 B26 D04 D09 D15 D18 E15 M16'.split())
    for name in ['editorial','legacy-editorial','design','visual1','visual2']:
        for item in get(name):
            key=item['code']
            if key=='C10a': continue
            if 'point' in item:points[key]=item['point']
            if 'seconds' in item:eyes[key]=item['seconds']
            if key=='C13':continue
            for v in item['findings']:
                sec=stamps[key] if key in stamps else v['sec']
                kind='화면' if name in ['design','visual1','visual2'] else '설명'
                if key in ('C15','C23'):kind='마무리'
                notes[key].append(issue(1 if key in first else 2,kind,sec,v['reason'],v['action']))
    for entry in get('english'):
        notes[entry['code']].append(issue(3,'영문',entry['sec'],entry['reason'],entry['action']))
    for key in ('B07','K05','L09','M13','M14','N13'):
        for a,b in checks[key]['audio']['silent']:
            if a not in (279.5,560.15):continue
            notes[key].append(issue(3,'반주',a,'설명이 쉬는 사이 반주가 잦아든 뒤 약 1.15초 비었다가 첫 박이 다시 들린다. 대사 누락은 없다.',
                                   '다음 편집 때 반주의 앞뒤를 약 3초 겹쳐 연결한다.'))
    notes['C19pub'].append(issue(2,'한글',58.485,'“보세요.”가 0.35초, 06:36의 “있습니다.”가 0.36초, 06:43의 “봅니다.”가 0.30초 동안 따로 뜬다. 0.6초 미만인 조각이 총 13개다.',
                               '말끝을 앞 자막과 합치고 문장 단위로 두 줄을 배치한다. 로컬 개정본과 구별해 업로드본 자막을 확인한다.'))
    notes['G02'].append(issue(2,'음량',77.25,'전체 음량이 −20.2 LUFS로 G01(−16.6)과 G03(−16.5) 사이에서 작게 들린다.',
                              '재출력할 때 목소리와 반주를 분리해 대사를 먼저 맞추고, 세 편을 같은 재생 음량으로 이어 듣는다.'))
    # Keep the historical record apart from this new local chapter.
    rec=get('c13-cut/clock')
    points['C13']='대화 없이 다시 찾아간 경우와 질문한 뒤의 인사를 비교한다. 동료가 등대에 있을 때와 돌아왔을 때의 두 번째 답, 전투 결과별 인사, 통과 후의 응답을 별도로 보여 준다.'
    eyes['C13']=[round((l['start']+l['end'])/120,2) for l in rec['lines']]
    ears['C13']=247.18
    results=[]
    for k,row in sorted(rows.items()):
        q=checks[k]; vid=q['picture']; aud=q['audio']; sub=q['captions']; story=q['story']
        code=tag(k); ref=topics[question(code)]
        assert Path(row['file']).is_file()
        assert not row.get('sha256') or row['sha256']==q['sha']
        if code in FILES:assert Path(row['file'])==FILES[code]
        assert not vid['timingErrors'] and not story['mismatch']
        assert not aud['quietOnCue'] and vid['packets'] and sub['ko'] and sub['en']
        assert all(e[1]=='ko/en' for e in sub['issues'])
        for lang in ('ko','en'):
            assert srt(row,lang)[1]==sub['hashes'][lang]
        findings=sorted(notes[k],key=lambda x:(x['rank'],x['sec']))
        assert all(0<=f['sec']<vid['duration'] for f in findings)
        assert 0<=ears[k]<vid['duration']
        times=eyes.get(k,[])
        if not times:assert k[0]=='D'
        assert all(0<=t<vid['duration'] for t in times)
        location=row.get('url') or 'http://127.0.0.1:9358/'+code+'.mp4'
        place=('새 제작' if k=='C13' else '별도 개정본' if k=='C19' else
               'Studio 사본' if vid['width']==1280 else '보관본' if k[0] in 'CG' else '검수본')
        metrics={key:vid[key] for key in ('width','height','fps','duration','packets','samples')}
        metrics.update({key:aud[key] for key in ('lufs','peak','lra')})
        metrics.update(ko=sub['ko'],en=sub['en'],fast=sum(1 for x in sub['hurry'] if x[1]=='en'),
                       chapters=story['chapters'],audioAt=ears[k],eyes=times)
        # Only aggregate dates with the archived labels, not the current public state.
        watch=('https://www.youtube.com/watch?v='+row['videoId']) if row.get('videoId') and k!='C19' else ''
        title=row['title'].replace('왜 지루할까_ _','왜 지루할까? |')
        if k=='C24':title+='?'
        results.append(dict(id=code,topic=ref['ko'],title=title,where=place,
                            point=points[k],rank=min([x['rank'] for x in findings] or [4]),
                            issues=findings,metrics=metrics,source=ref['source'],play=location,
                            watch=watch,sha=q['sha']))
    newcut=next(r for r in results if r['id']=='C13')
    newcut['landmarks']=[[round((rec['lines'][i-1]['start']/60),2),label] for i,label in [(13,'다시 만난 문지기'),(45,'동료가 돌아온 뒤'),(68,'승리와 구조'),(91,'네 경로 테스트')]]
    mainrows=[r for r in results if r['id']!='C19local']
    assert len({r['id'] for r in mainrows})==258
    count=Counter(r['rank'] for r in mainrows)
    totals=dict(files=len(results),topics=len(mainrows),runtime=hms(sum(r['metrics']['duration'] for r in results)),
                grades=dict(count),high=sorted(first),
                sources=dict(Counter(r['where'] for r in results)),
                **{k:sum(r['metrics'][k] for r in results) for k in ('packets','samples','ko','en')})
    categories={k:board['categories'][k]['name'] for k in 'ABCDEFGHIJKLMNS'}
    data=dict(summary=totals,categories=categories,rows=results)
    packed=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    view=(root/'page.html').read_text(encoding='utf8')
    assert view.count('/*REVIEW*/null')==1
    (BOARD/'audit-3.html').write_text(view.replace('/*REVIEW*/null',packed),encoding='utf8')
    save(base/'summary.json',data)
    print(totals)
    print(Counter((r['where'],r['rank']) for r in results))

if __name__=='__main__':main()
