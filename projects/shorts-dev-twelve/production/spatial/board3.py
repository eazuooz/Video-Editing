from notes3 import *
H=Z
import io,csv
cat=R/'production/batches/shorts-game-dev-catalog-20261212/catalog.json'
data=read(cat)
refs=Path('D:/YamyamProduction/shorts-game-dev-catalog/v1/work')
def short(f):return f.relative_to(R).as_posix()
primary=[r for r in data['rows'] if r['status']=='우선 추천']
assert [r['code'] for r in primary]=='B01 A52 C01 B07 C08 A26 B61 A18 C09 B05 C54 B30'.split()
def sheet():
 entries=[];shared=[];parts=read(H/'delivery.json') if (H/'delivery.json').exists() else {}
 for r in data['rows']:
  if r['status']=='제외':continue
  k=f"{r['n']:02d}" if r in primary else ''
  v=parts.get(k,{})
  old=r['status']=='예약 완료'
  phase=('PC 검수 가능' if v else '영상 검사 중' if (O/k/'captioned.mp4').exists() else 'Unity 촬영 완료' if (H/'capture.json').exists() else '시연 검토 중' if (H/'pilot2.json').exists() else '녹음 완료' if (H/'voice.json').exists() else '녹음 완료' if all((A/(c['key']+'.wav')).exists() for c in episodes[k]['cues']) else '녹음 중' if any(A.glob(k+'-*.wav')) else '대본 완료') if k else r['status']
  clip=dict(order=r['n'],id=k,topic=r['title'],area=r['area'],demo=r['demo'],flow=r['sequence'],phase=phase,previous=r['previous'],link=r['link'],platform='예약됨' if old else '미업로드' if k else '미선정',qa='영상·소리·자막 자동 검사 통과' if v else '기존 4편 기록 참조' if old else '미실시',review='직접 검수 전' if v else '기존 예약' if old else '대기',version='v3' if k else 'v1' if old else '',**v)
  if k:
   ep=episodes[k]
   tl=H/f'timeline-{k}.json'
   clip['note']=''
   if v:
    clip['compare']=read(Z/'comparison.json')[k]
    clip['topic']=clip['compare']['title'];clip['demo']=notes[k]['intro'];clip['flow']=' · '.join(q['point'] for q in v['shots'])
   clip['lines']=[x['ko'] for x in (read(tl) if tl.exists() else ep)['cues']]
   clip['cues']=[round(x['start']/60,3) for x in read(tl)['cues']] if tl.exists() else []
   shared.append(dict(id='SHORT-DEV12-'+k,slug=P.name+'-'+k,title=v.get('title',r['title']),series='게임 개발 실험실',productionStatus=phase,reviewStatus=clip['review'],platformStatus='미업로드',reviewUrl=O.as_uri()+'/review.html#'+r['code'],evidence=[short(H/'review-ledger.json'),short(H/f'timeline-{k}.json'),short(H/'comparison.json')]))
  for j,code in enumerate(r['refs']):
   src=data['sources'][code];assert (refs/src['local']).exists()
   entries.append(dict(**clip,code=code,channel=src['channel'],source=src['title'],url=src['url'],local=(refs/src['local']).as_uri(),seconds=round(src['duration'],2),main=r['code'],relation='연결 참고' if j else '대표',refQA='전체 음성·화면 표본' if k and not j else '화면 표본'))
 assert len(entries)==len(set(r['code'] for r in entries))==225 and len(shared)==12
 for mode in ['work','review']:
  buf=io.StringIO();z=csv.writer(buf)
  z.writerow('원본번호 제작순서 구분 연결대표 채널 원제 원본주소 원본길이(초) 자료확인 분야 기획가제 자체시연안 제작상태 버전 기술검사 직접검수 게시상태 기존작 기존주소 검수영상 SHA256 검수메모 청취확인사항 원본대본비교대상 2차표현겹침(%) 3차표현겹침(%) 게임화면(초) 전체(초) 주요차이'.split())
  for a in entries:z.writerow([a[c] for c in 'code order relation main channel source url seconds refQA area topic demo phase version qa review platform previous link'.split()]+[(O/a['id']/'captioned.mp4').as_uri() if a.get('hash') else '',a.get('hash',''),'',a.get('note',''),a['main'] if a.get('hash') else '',a.get('compare',{}).get('v2',''),a.get('compare',{}).get('v3',''),a.get('original',''),a.get('duration',''),a.get('compare',{}).get('diff','')])
  if mode=='review':
   cols=[0,1,2,3,4,9,10,12,13,14,15,16,19,20,21,22,6,23,24,25,26,27,28]
   rows=list(csv.reader(io.StringIO(buf.getvalue())));buf=io.StringIO();z=csv.writer(buf)
   for j,row in enumerate(rows):z.writerow([row[m] for m in cols]+(['화면·자막','내레이션·음량','설명 이해','수정 시각','수정 확인'] if not j else ['']*5))
  (O/('작업표.csv' if mode=='work' else '검수표.csv')).write_bytes(buf.getvalue().encode('utf-8-sig'))
  page=(H/'board.html').read_text('utf8').replace('/*DATA*/',json.dumps(entries,ensure_ascii=False).replace('</','<\\/')).replace('/*MODE*/',mode)
  (O/(mode+'.html')).write_bytes(page.encode())
 save(H/'worklist-rows.json',shared)
 save(H/'review-ledger.json',dict(source=short(cat),catalogSha=sha(cat),order=[r['code'] for r in entries],primary=[r['code'] for r in primary],outputs=parts,review=(O/'review.html').as_uri(),work=(O/'work.html').as_uri(),humanReview=False,uploaded=False))
 print('225 sources / 208 topics / first 12 / ready',len(parts))
if __name__=='__main__':sheet()
