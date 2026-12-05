"""Author sentence-matched edit drafts; no narration, TTS or render changes."""
import json
import re
from pathlib import Path
from config import paths, save, sha

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[3]

def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))

def create(ep):
    source,work,_=paths(ep)
    if (source/'edit-blueprint.json').exists():
        raise RuntimeError('Initial construction only. Keep the reviewed primary beats, phrase anchors and visualSubbeats in the existing blueprint; do not overwrite later edits.')
    n=read(source/'narration.json');plan=read(source/'teaching-plan.json')
    registry=read(source/'source-review.json');details=read(work/'details'/'manifest.json')
    counts={s['id']:len(re.split(r'(?<=[.!?])\s+',' '.join(s['lines']))) for s in n['scenes']}
    beats={};constraints={sid:[] for sid in counts}

    def g(sid,indices,key,window,purpose,rate=1,role='claim-matched',action=None,focus=None):
        r=registry[key]
        return {'sentenceIndices':indices,'kind':'game','source':key,'sourcePath':r['file'],'window':window,'rate':rate,'actionId':action or f'{ep}-{sid}-{key}-{window[0]}-{window[1]}','purpose':purpose,'claimRole':role,'annotationFocus':focus or purpose,'nativeAudio':False,'coordinateStatus':'place-only-after-source-frame-review; no-guessed-coordinates','loop':False}

    def d(sid,indices,purpose,frames=None,hold=None):
        a=plan['scenes'][sid]['diagramAsset'];f=frames or [a['startFrame'],a['endFrame']]
        out={'sentenceIndices':indices,'kind':'diagram','assetPath':str(REPO/a['path']),'assetFrames':f,'rate':1,'actionId':f'{ep}-{sid}-principle-{f[0]}','purpose':purpose,'classification':'authored-explanation','doNotStretchToSpeech':True,'loop':False}
        if hold is not None:out.update(assetFrame=hold,holdPurpose=purpose)
        return out

    def p(sid,indices,stage,purpose,source_sid=None):
        ss=source_sid or sid;a=details['scenes'][ss]['assets'][stage]
        out={'sentenceIndices':indices,'kind':'plate','assetPath':a['path'],'assetSha256':a['sha256'],'actionId':f'{ep}-{sid}-detail-{ss}-{stage}','purpose':purpose,'holdPurpose':purpose,'classification':'authored-explanation','visualReviewed':a['visualReviewed']}
        if 'withinSentenceFraction' in a:out['withinSentenceFraction']=a['withinSentenceFraction']
        return out

    def ani(sid,indices,purpose):
        a=details['scenes'][sid]['animation']
        return {'sentenceIndices':indices,'kind':'diagram','assetPath':a['path'],'assetFrames':[0,a['endFrame']],'rate':1,'actionId':f'{ep}-{sid}-detail-motion','purpose':purpose,'classification':'authored-explanation','doNotStretchToSpeech':True,'loop':False,'nativeDuration':a['ffprobe']['duration'],'visualReviewed':a['visualReviewed']}

    def still(sid,indices,key,second,purpose,comp=None):
        out={'sentenceIndices':indices,'kind':'plate','source':key,'assetPath':registry[key]['file'],'assetFrame':round(second*60),'sourceTimeSeconds':second,'actionId':f'{ep}-{sid}-observed-hold-{key}-{second}','purpose':purpose,'holdPurpose':purpose,'classification':'observed-game-frame-explanation','nativeAudio':False}
        if comp:out['comparisonFrames']=[{'source':key,'sourceTimeSeconds':t,'assetPath':registry[key]['file']} for t in comp]
        return out

    # Baseline allocation. Concrete exceptions below keep game claims on the exact source window.
    for sid,cnt in counts.items():
        scene=plan['scenes'][sid];refs=scene.get('sourceWindowRefs',[])
        if sid==n['scenes'][-1]['id']:
            cards=read(work/'summary'/'recap-evidence.json')['cards'];beats[sid]=[]
            for k in range(cnt):
                a=cards[min(k,len(cards)-1)]
                beats[sid].append({'sentenceIndices':[k],'kind':'plate','assetPath':a['image'],'assetSha256':a['imageSha256'],'actionId':f'{ep}-{sid}-recap-{k}','purpose':a['label'],'holdPurpose':'정리 문장을 해당 관계 그림과 함께 읽기','classification':'authored-explanation','visualReviewed':a['visualReviewed']})
            constraints[sid].append('마지막 핵심 정리를 약 10초로 유지하되 무음이나 TTS 배속으로 맞추지 않는다.')
        elif sid in details['scenes']:
            sc=details['scenes'][sid];assets=sc['assets'];animation=sc.get('animation');limit=animation['sentenceIndex'] if animation else cnt
            out=[]
            for i,a in enumerate(assets):
                anchor=a['sentenceIndex']
                if anchor>=limit:continue
                next_anchor=next((b['sentenceIndex'] for b in assets[i+1:] if b['sentenceIndex']>anchor),limit)
                indices=([anchor] if any(b['sentenceIndex']==anchor for b in assets[i+1:]) else list(range(anchor,min(next_anchor,limit)))) or [anchor]
                out.append(p(sid,indices,i,a['purpose']))
            if animation:
                anchor=animation['sentenceIndex'];out.append(ani(sid,list(range(anchor,max(anchor+1,cnt-1))),animation['purpose']))
                if cnt-1>anchor:out.append(p(sid,[cnt-1],len(assets)-1,'변화 후 상태를 유지하며 마지막 관계 설명'))
            beats[sid]=out
        elif refs and scene['preferredPresentation'] in ('gameplay','mixed'):
            out=[];size=(cnt+len(refs)-1)//len(refs)
            for j,r in enumerate(refs):
                ids=list(range(j*size,min(cnt,(j+1)*size)))
                if ids:out.append(g(sid,ids,r['source'],[r['start'],r['end']],r['role'],role=r.get('claimRole','context')))
            beats[sid]=out
        else:
            beats[sid]=[d(sid,list(range(cnt)),scene['diagramConcept']['title'])]

    if ep=='DS13':
        beats['01']=[g('01',[0,1,2],'kart',[0,19],'아이템 상자→슬롯 회전→확정→주행을 먼저 정상 속도 관찰',focus='왼쪽 위 아이템 칸과 주행 위치'),still('01',[3],'kart',12,'확정된 아이템이 새로운 선택을 만드는 질문을 유지')]
        beats['02']=[g('02',[0,1,2],'kart',[0,19],'등껍질을 보유한 주행을 대응 가능성과 연결'),g('02',[3,4],'kart',[37,52],'다른 아이템 확정 뒤에도 조향과 판단이 이어지는 흐름 관찰')]
        beats['05']=[p('05',[0,1],0,'추첨이 승패를 곧바로 정하는 구조와 경기 목적 연결',source_sid='03'),p('05',[2,3],2,'대응 여지가 있는 구조와 함께 노는 목적 연결',source_sid='03'),g('05',[4],'peach',[21.5,28.8],'스매시의 실제 대전 맥락을 다음 선택 방식 설명에 연결',role='context')]
        beats['06']=[p('06',[0],0,'피치의 입력 각도와 도구 선택 관계'),p('06',[1],1,'같은 입력이면 같은 도구 선택'),p('06',[1],2,'다른 각도에 대응하는 세 번째 도구'),g('06',[2,3,4],'heroCommand',[92.5,98],'첫 네 기술 후보 제시→커서→사용 전체',focus='왼쪽 아래 커맨드 네 줄과 커서'),g('06',[5],'heroCommand',[107.5,112.5],'두 번째 목록 제시→선택 전체'),still('06',[6],'heroCommand',94,'두 실제 기술 목록을 나란히 읽고 후보 변화 확인',comp=[94,109.3]),g('06',[7,8],'heroCommand',[93.25,97.5],'목록을 읽고 선택한 기술이 행동으로 이어지는 과정을 안내 재관찰',action='DS13-Hero-menu-one-guided-replay')]
        constraints['06']+=['메뉴 네 줄이 자막에 가려지지 않게 안전 영역에 배치. 후보와 커서만 강조하며 플레이어의 속마음은 추정하지 않는다.','첫 목록 전체 동작 5.5초가 대사를 수용하지 못하면 실제 94초 목록 프레임에서 읽기 설명을 멈춰 진행한다. 기술 실행을 느리게 늘려 시간 채우지 않는다.']
        beats['07']=[g('07',[0,1,2],'kart',[59,76],'아이템을 얻고 사용할 기회가 주행 판단에 연결되는 실제 사례',focus='아이템 칸·선수 간 거리'),g('07',[3,4],'kart',[106,125],'다음 아이템/주행 구간에서 운 이후 조작이 계속됨을 관찰')]
        beats['08']=[d('08',[0,1,2],'같은 계산과 시드의 관계를 먼저 표시',hold=970),d('08',[3,4],'같은 요청 순서에서 두 결과 열이 같게 채워지는 실제 원리 애니메이션')]
        constraints['09'].append('운영체제 난수원·서버 관리는 저장 도식 위에서 원칙으로 설명. 도식이 실제 OS/서버 동작을 측정했다고 표현하지 않는다.')
    elif ep=='DS14':
        beats['02']=[g('02',[0,1,2,3],'mario',[46.5,66.5],'순위·아이템·선두와의 관계를 실제 주행에서 관찰'),d('02',[4],'두 차 기본 주행을 같게 둔 추격 기회 모형',[0,480])]
        beats['05']=[d('05',[0,1,2,3],'캐릭터 능력과 공통 경기 규칙을 구분하며 스매시볼·게이지·아이템 원리 설명',[480,960]),g('05',[4],'smash',[126.5,129.5],'실제 차지 비장의 무기 설정 메뉴',focus='FS Meter 설정'),g('05',[4,5],'smash',[134.2,143.5],'아이템 설정 확인→이번 경기의 변수 선택',focus='아이템 설정 목록')]
        constraints['05'].append('메뉴 클립은 설정 항목 존재를 입증한다. 게이지 충전량이나 뒤진 순위의 보정치를 실제 측정한 영상으로 쓰지 않는다.')
        beats['06']=[g('06',[0],'smash',[144,159.5],'경기 설정을 고르는 실제 메뉴 맥락',role='context'),d('06',[1,2,3,4],'집에서 말로 조정하는 조건과 다음 경기 설정의 관계',[960,1440],hold=1250)]
        beats['08']=[g('08',[0],'smash',[130,134.1],'실제 피해 핸디캡 설정 항목 확인',focus='Damage Handicap 항목'),p('08',[1,2],0,'이전 경기 결과를 다음 조건과 연결'),p('08',[3],1,'자동 조정으로 이전 승자의 시작 피해 증가'),p('08',[4,5],2,'조정된 출발 조건 아래에도 이동·공격 선택은 참가자에게 남음')]
    elif ep=='DS15':
        beats['01']=[g('01',[0,1],'sfB',[1.2,19.8],'JP 장거리 견제와 Juri의 접근을 정상 속도 공방으로 관찰'),p('01',[2,3],0,'두 도구의 차이를 두고 밸런스 질문과 개론 연결',source_sid='02')]
        beats['03']=[d('03',[0,1,2],'긴 사거리와 공격 뒤 회복 창을 같은 기준으로 비교',[0,480]),d('03',[3,4],'공격이 끝난 뒤 접근할 기회를 강조한 상태에서 대응 설명',[0,480],hold=400)]
        beats['05']=[g('05',[0,1,2,3],'sfB',[1.2,19.8],'먼 거리의 보라색 공격→서로 가까워짐을 첫 정상 속도 공방으로 확인',focus='발 사이의 공간과 공격 효과 후 위치'),g('05',[4,5],'sfB',[3,8],'공격 직후 누가 전진하고 누가 남는지 목적을 바꿔 재관찰',action='DS15-sfB-after-attack-replay'),g('05',[6,7],'sfD',[9,25],'별도 근거리 교환을 한 번 끝까지 정상 속도 관찰'),still('05',[8,9],'sfB',4,'먼 거리와 근거리의 위치·도구 비교로 밸런스 질문 정리',comp=[4,12])]
        constraints['05'].append('정지 두 프레임은 거리와 자세 비교용. 공격 회복 프레임 수를 추산하거나 경기 승률을 계산하지 않는다.')
        beats['06']=[g('06',[0,1,2],'sfB',[24.9,32.1],'Juri의 가까운 발차기 교환을 대사와 정확히 맞춤'),g('06',[3,4,5,6],'sfD',[43.6,54],'같은 조합의 다른 조건을 관찰하며 평가의 조건 설명')]
        beats['07']=[d('07',[0,1,2],'공개된 과거 87명 전체 집계 범위의 두 끝값만 표시',[960,1440]),d('07',[3,4,5],'47.18–51.43% 전체 범위를 정지해 읽고 해석',[960,1440],hold=1250)]
        constraints['07'].append('과거 공개 전체 집계임을 유지. 개별 캐릭터 순위·현재 승률 표를 만들지 않는다.')
        beats['09']=[g('09',[0,1,2,3],'sfD',[9,25],'같은 근거리 교환을 강점/대응의 질문과 함께 재관찰',action='DS15-sfD-closing-guided-replay')]
    elif ep=='DS16':
        beats['01']=[g('01',[0,1],'salmon',[3,23.8],'무기 배정→웨이브 시작→주변 상황을 정상 속도로 관찰'),p('01',[2,3],0,'복잡한 상태 결합이라는 개론 질문',source_sid='03')]
        beats['02']=[g('02',[0,1,2],'salmon',[24,40.5],'적과 알 획득 과정을 따라가기'),g('02',[3,4,5],'salmon',[41.8,58],'바구니로 돌아와 납품하는 연결된 행동 관찰'),p('02',[6],0,'기능 결합의 작은 문 예시로 연결',source_sid='03')]
        beats['04']=[g('04',[0,1,2],'salmon',[41.8,58],'시간·납품 수·알 보유·바구니 방향을 함께 관찰',focus='왼쪽 위 시간과 납품 수, 플레이어와 바구니'),g('04',[3,4,5,6],'salmon',[61,79],'다른 위치/물건/동료 상황과 앞선 상태 기록 연결'),g('04',[7,8],'salmon',[41.8,51],'기록할 앞선 행동을 목적에 맞춰 안내 재관찰',action='DS16-report-context-replay')]
        beats['06']=[g('06',[0],'salmon',[80.5,105],'출시된 게임의 다양한 행동 순서라는 맥락',role='context'),p('06',[1],0,'1/1000 가정과 100회/100만 회 규모 차이'),p('06',[2],1,'플레이 수가 늘며 제보가 나타나는 기회 설명'),p('06',[3,4,5],2,'앞선 조건과 버전을 모아 재현하는 제보 단서 연결')]
        beats['07']=[d('07',[0],'공식 2.0.0 패치 항목의 제트팩/수위 관계',[1440,1920],hold=1560),p('07',[1],1,'기술 시작·환경 변화·기술 종료 상태 결합'),ani('07',[2],'수위 변화 전 출발→비행 중 수위 상승→기존 기준점 복귀 1회'),p('07',[3,4],2,'새먼 런 영상과 구분된 수정 조건 원리도식의 결과 상태')]
        constraints['07']+=['일반 새먼 런 영상은 이 버그를 재현한 영상이 아니다. 대사의 현재 플레이 영상 언급은 앞뒤 독립 자료의 맥락이며 모델과 실제 오류 발생처럼 교차시키지 않는다.','8초 상태 애니메이션은 축소 배속/긴 무음 없이 이어지는 설명 문장까지 배치할 수 있으나 대사는 바꾸지 않는다.']
        beats['08']=[d('08',[0,1],'오류 수정과 Big Run 데이터 추가를 별도 항목으로 비교',[1440,1920],hold=1670),p('08',[2],1,'결정→구현→검사 과정에 필요한 인력'),p('08',[3,4],2,'배포까지 포함한 작업과 다음 작품/운영 계획 연결')]
        constraints['08'].append('ordinary Salmon Run 영상을 Big Run 행사 영상으로 대체하지 않는다.')
    elif ep=='DS17':
        beats['01']=[g('01',[0,1,2],'resident',[12.7,32.7],'문 접근→문 열기→다음 방까지 원속 관찰'),d('01',[3,4],'화면 전환 시간과 조작 재개 질문을 개론으로 제시',[0,480],hold=300)]
        beats['02']=[d('02',[0,1,2],'화면 전환과 입력 제한을 독립된 두 시간띠로 비교',[0,480]),d('02',[3,4],'시각 전환 후 남는 입력 제한 위치를 짚어 설명',[0,480],hold=420)]
        beats['03']=[p('03',[0,1],1,'보이는 문 연출 뒤에서 다음 공간을 준비하는 관계'),g('03',[2,3,4],'resident',[12.7,32.7],'문 너머가 열리기까지의 실제 연출을 긴장/맥락 관점에서 재관찰',action='DS17-resident-loading-context-replay')]
        beats['04']=[g('04',[0,1,2],'resident',[35.8,45.8],'다른 문 접근·열기·도착 후 움직임 전체 원속'),still('04',[3],'resident',44,'도착 공간을 유지하며 남겨야 할 연결 정보 확인'),g('04',[4],'resident',[0,5.6],'방 안의 움직임에서 2D 공간 연결 예시로 넘어가기',role='context')]
        beats['05']=[g('05',[0,1,2],'zelda',[82.7,95.3],'시공의 장 화면 가장자리→지형 스크롤→다음 지역 원속'),g('05',[3,4],'zelda',[101.8,117.8],'또 다른 인접 화면에서 나무·땅 경계와 방향 읽기')]
        beats['08']=[d('08',[0,1,2],'열쇠 구멍 모양이 줄어들며 화면을 닫는 자체 도식',[960,1440]),g('08',[3,4,5],'smash',[24.8,41],'실제 경기 종료→경계 이동→승리 포즈→결과 화면 원속',focus='움직이는 화면 경계와 그 뒤의 승리 포즈')]
    elif ep=='DS18':
        beats['01']=[g('01',[0,1],'kirby',[67.5,85.5],'대포 위치와 탄이 앞으로 날아가는 실제 발사 흐름 원속'),d('01',[2,3],'이동 기준과 표시 위치를 구분하는 개론',[0,480],hold=300)]
        beats['02']=[d('02',[0,1,2],'같은 기준점 이동과 오른쪽 그림의 위치 차이',[0,480]),d('02',[3,4],'기준 경로는 같고 표시 위치가 다른 순간을 읽기',[0,480],hold=400)]
        beats['04']=[g('04',[0,1,2],'kirby',[67.5,85.5],'정상 발사 흐름을 탄 주변 초점으로 안내 재관찰',action='DS18-kirby-projectile-guided-replay'),p('04',[3,4],0,'현대 녹화의 액정 잔상 한계를 말하며 별도 오프셋 원리로 돌아옴',source_sid='03')]
        constraints['04'].append('Game Boy LCD의 과거 잔상을 현대 녹화에서 직접 측정했다고 표현하지 않는다. CRT 효과로 바꾸지 않는다.')
        beats['05']=[g('05',[0],'linkBomb',[29.5,34],'Link 폭탄 생성→도약→투척→착지 전체 원속'),d('05',[1,2,3,4,5],'실제 투척 이후 별도 폭탄 모형의 중심점/피벗과 같은 경로 비교',[480,960])]
        beats['07']=[g('07',[0,1,2],'pyraBlazing',[113,116.25],'검을 놓고 앞에서 회전한 뒤 회수하는 실제 전체 동작을 원속',focus='호무라의 손·분리된 회전 검·회수'),d('07',[3,4,5],'자체 검 모형의 손잡이 축/이동한 축에서 칼끝·손잡이 궤적 비교',[960,1440]),g('07',[6],'pyraBlazing',[114.1,115.75],'처음 본 동작 중 손에서 떨어진 회전 구간만 0.5배 재관찰',rate=.5,action='DS18-BlazingEnd-guided-slow-spin',focus='공중에서 회전하는 검 외곽; 손잡이 축 좌표 추정 금지')]
        constraints['07']+=['3.25초 첫 동작 뒤 설명이 남으면 다른 정상 동작(78–84초)을 별도 명시한 관찰로 사용할 수 있다. 첫 동작 자체를 임의 배속 연장하지 않는다.','slow 구간은 전체 정상 속도 관찰 이후에만 쓰고 0.5배 표기. 실제 게임 내부 피벗 좌표를 영상에서 측정한 것처럼 표시하지 않는다.']

    out={'episode':ep,'stage':'sentence-matched-edit-draft-awaiting-tts','narrationSha256':sha(source/'narration.json'),'detailManifest':str(work/'details'/'manifest.json'),'sceneOrder':plan['sceneOrder'],'scenes':{},'finalCompositionComplete':False,'actualRatioStatus':'pending-real-TTS-and-final-edit; keep-default-body-60/40-without-padding','globalConstraints':['원문 완성 강의 영상은 연구용이며 편집 재료에 넣지 않는다.','게임 첫 관찰은 정상 속도로 전후 동작을 보여준다. 부분 느린 관찰과 정지는 별도 목적을 표시한다.','길이가 부족하면 아래 constraints를 해결한다. 무의미한 루프·무음·도식 배속 늘리기로 대사를 맞추지 않는다.','하단 고정 자막과 게임 UI를 보호하고 좌표는 최종 실제 프레임 검수 후 기록한다.']}
    for sid,cnt in counts.items():
        cover=set()
        for beat in beats[sid]:
            assert beat['sentenceIndices'],(ep,sid,beat)
            for i in beat['sentenceIndices']:assert 0<=i<cnt,(ep,sid,i,cnt);cover.add(i)
            if 'assetPath' in beat:assert Path(beat['assetPath']).exists(),beat['assetPath']
            if beat['kind']=='game':
                r=registry[beat['source']];a,z=beat['window'];assert any(a>=x-0.01 and z<=y+0.01 for x,y in r['verifiedWindows']),(ep,sid,beat)
        assert cover==set(range(cnt)),(ep,sid,'missing',set(range(cnt))-cover)
        if any(x['kind']=='game' for x in beats[sid]):constraints[sid].append('TTS 문장 시간이 실제 확보된 동작 길이를 초과하면, 사건을 더 확보하거나 설명 목적이 있는 정지 비교를 명시한다. 기본 루프는 금지.')
        if any(x['kind']=='diagram' for x in beats[sid]):constraints[sid].append('원리 애니메이션은 고유 속도로 재생. 문장이 길면 읽는 상태에서 정지하고 필요한 다음 변화만 이어간다.')
        out['scenes'][sid]={'title':next(s['title'] for s in n['scenes'] if s['id']==sid),'sentenceCount':cnt,'beats':beats[sid],'constraints':constraints[sid]}
    ratio_followup={
      'DS13':[
        {'scene':'04','sentences':[0,1,2,3,4],'candidate':'독립 RPG의 실제 행운 능력치 투자 메뉴: 포인트 사용 전→행운 상승→설명 툴팁','status':'additional-source-not-secured','reason':'원문 RPG 능력치 예시에 해당하며 도식만 반복하는 대신 실제 선택 대상/기대 변화를 관찰할 수 있다. 현재 도식의 가상 아이템 확률을 그 게임의 규칙으로 붙이지 않는다.'},
        {'scene':'06','sentences':[2,3,4,5,6,7,8],'candidate':'확보된 heroCommand 92.5–98 /107.5–112.5의 두 목록 전체 +94/109.3 읽기 비교','status':'verified-native-actions-and-purposeful-hold','reason':'두 목록을 읽고 실제 기술 실행까지 보여준다. 각 목록의 끝까지 관찰할 시간을 확보한다.'},
        {'scene':'07','sentences':[0,1,2,3],'candidate':'독립 스매시 아이템 등장→양쪽 접근→획득→사용의 완결 구간','status':'additional-source-not-secured','reason':'기존 Hero 50–66은 일반 전투 맥락이며 아이템 획득의 증거로 부족. 실제 아이템 경쟁을 찾으면 대사 그대로 게임 관찰이 가능하다.'}],
      'DS15':[
        {'scene':'03','sentences':[0,1,3,4],'candidate':'실제 SF6에서 JP의 긴 공격이 빗나감→Juri 접근의 전후 완결 구간','status':'additional-exact-miss-to-approach-window-needs-review','reason':'sfB 3–8의 거리 변화는 확인했으나 확정적인 헛침/회복 수치를 주장하지 않는다. 도식이라고 말하는 sentence2는 도식을 유지한다.'},
        {'scene':'04','sentences':[0,1,2,3,4],'candidate':'같은 버전 Juri 대 Juri 미러 경기와 JP 대 Juri 대결의 비교','status':'mirror-match-source-not-secured','reason':'같은 도구/다른 거리라는 기존 대사를 실제 두 대결 화면으로 비교할 수 있다. 캐릭터·버전·카메라를 명확히 표시한다.'},
        {'scene':'05','sentences':[0,1,2,3,4,5,6,7,8,9],'candidate':'검증된 sfB 1.2–19.8, sfD9–25의 완결 공방과 목적 있는 거리 재관찰','status':'verified','reason':'앞뒤 공방을 유지하고 해당 발 위치·도구를 설명한다. 루프나 프레임 데이터 가공을 하지 않는다.'}],
      'DS16':[
        {'scene':'02','sentences':[0,1,2,3,4,5],'candidate':'salmon24–58의 적 처리→알 획득→바구니 납품을 인접 구간으로 연결','status':'two-verified-adjacent-windows','reason':'빠른 설명 삽입으로 행동을 자르지 않고 연속 기능을 실제로 관찰한다.'},
        {'scene':'04','sentences':[0,1,2,3,4,5,6,7,8],'candidate':'salmon41.8–58와61–79; 시간/납품/보유물/동료 상태 비교','status':'verified','reason':'두 다른 상태와 제보에 필요한 앞선 행동을 보여주므로 안내 재관찰에 목적이 있다.'},
        {'scene':'09','sentences':[0,1,2,3,4,5],'candidate':'finalWave의 검증된0–21.2 이후 같은 웨이브 시작→다음 조작 연속 구간 확대','status':'additional-window-needs-review','reason':'첫 경험과 안정적인 기본 흐름이라는 대사에 맞는 정상 플레이를 더 확보한다. 실제 버그 사례라고 부르지 않는다.'}],
      'DS18':[
        {'scene':'05','sentences':[0],'candidate':'linkBomb29.5–34의 생성·도약·투척·착지 전체','status':'verified','reason':'실제 동작을 끝까지 보고 이후 모형으로 넘어간다. sentence1–5의 명시적 폭탄 모형을 게임으로 분류하지 않는다.'},
        {'scene':'07','sentences':[0,1,2,6],'candidate':'pyraBlazing113–116.25 및78–84; 손에서 떨어짐/회전/회수의 두 실제 동작','status':'verified-two-distinct-actions','reason':'첫 관찰은 정상 속도. 자체 모형 비교 뒤114.1–115.75 회전만0.5배로 재관찰한다. 내부 축을 측정하지 않는다.'},
        {'scene':'04','sentences':[0,1,2],'candidate':'kirby67.5–85.5의 완결 발사; 또 다른 대포 발사 구간 탐색','status':'one-verified-action; second-exact-cannon-window-needed','reason':'기존143.8–163.5는 일반 진행 맥락이라 또 다른 대포라고 주장하지 않는다.'}]
    }
    out['ratioReview']={'contract':'body actual gameplay 60 / explanation 40','status':'unmeasured-until-TTS; risk-of-insufficient-actual-footage' if ep in ratio_followup else 'unmeasured-until-TTS','narrationLocked':True,'candidatePlacements':ratio_followup.get(ep,[]),'constraints':['강의 M의 내용 중심 비율 예외를 이 DS 배치에 적용하지 않는다.','이 후보는 검수된 게임 동작과 아직 확보하지 않은 자료를 구분한다. 미확보 후보를 확보한 것으로 계산하지 않는다.','명시적인 자체 모형/도식 문장은 설명으로 유지한다. 실제 게임 비중을 채우려고 모형을 실제 영상으로 재분류하지 않는다.','실제 TTS 뒤 부족량을 측정하고, 의미 있는 관찰을 확보할 수 없는 경우 자동 루프나 대사 축약으로 해결하지 않는다.']}
    for item in ratio_followup.get(ep,[]):
        out['scenes'][item['scene']]['constraints'].append('60/40 검토: '+item['candidate']+' ['+item['status']+']. '+item['reason'])
    save(source/'edit-blueprint.json',out)
    plan['narrationLock']={'sha256':out['narrationSha256'],'status':'locked-after-observation-expansion-and-validation','validated':['prepare','KO_EN_sentence_alignment','caption_widths'],'validationEvidence':'prepare.py DS13 DS14 DS15 DS16 DS17 DS18 and per-episode caption_readback.py --validate-only passed 2026-12-05','nextAllowedChange':'Notify root before any narration change; body plates and edit timing may proceed.'}
    save(source/'teaching-plan.json',plan)
    print(ep,len(out['scenes']),'scenes, all sentences covered; edit timing pending TTS',flush=True)

if __name__=='__main__':
    for episode in ['DS13','DS14','DS15','DS16','DS17','DS18']:create(episode)
