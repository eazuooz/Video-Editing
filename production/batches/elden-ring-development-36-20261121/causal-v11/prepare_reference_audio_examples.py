"""Plan audible evidence with quiet listening intervals and unchanged narration PCM."""
import argparse,wave
from pathlib import Path
import numpy as np
from prepare_reference_edit import HERE,WORK,read,save,sha,prepare,pin
from prepare_reference_17_18 import native
from semantic_reference_config import Words

def main():
    p=argparse.ArgumentParser();p.add_argument('--episodes',nargs='+',default=['27','28']);args=p.parse_args()
    for n in args.episodes:
        w=Words(n,n+'-r2');a=w.anchor
        if n=='27':
            cave=WORK/'sources/av-xGMXMs1rVns-800-860/local-time';field=WORK/'sources/av-xGMXMs1rVns-1610-1670/local-time'
            pools=[(cave/'video.mp4',816-read(cave/'remux-proof.json')['originalFirstPtsSeconds'],31),(field/'video.mp4',21.4,54)];order=[0,1,1]
            folders=[cave,field];holds={'1':6,'2':6};title='엘든 링 · 발소리와 공간의 울림'
            labels=['동굴과 들판은 귀로도 구분될까?','같은 발소리 · 돌아오는 소리만 더하기','실제 동굴과 들판의 소리','같은 발소리 · 동굴 밖으로 이동','소리와 그 소리가 울리는 장소']
            first=[a(1,'먼저',0),a(1,'첫 번째에는',.05),a(1,'원음만',.43),a(1,'두 번째에는',.51),a(1,'더합니다',.77,'end'),dict(afterTakeSpeech=[1,.25],progress=.78),dict(afterTakeSpeech=[1,2.75],progress=.89),dict(afterTakeSpeech=[1,3.25],progress=.90),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연의',.08),a(3,'나가면',.49,'end'),a(3,'줄어듭니다',.90,'end'),dict(end=True,progress=1)]
            ns={'1':native(first,['원음 그대로','벽과 천장의 지연된 소리','직접 비교 · 원음만','직접 비교 · 울림 추가'],[0,3,5,7],[2,5,7],'동일한 자체 발소리 · 늦게 돌아오는 소리만 변경'),
                '3':native(verify,['동굴 안에서 출발','열린 공간으로 이동','원음은 유지 · 울림 감소'],[0,2,3],[1,2,3],'독립 음향 모형 · 실제 게임의 잔향 데이터 아님')}
            end=w.phrase(3,'바꾼 겁니다','end')
        else:
            festival=WORK/'sources/av--R05er9E4io-0-75/local-time';folders=[festival];pools=[(festival/'video.mp4',0,34)];order=[0,0,0]
            holds={'3':6};title='엘든 링 · 전사들이 부르는 듯한 노래'
            labels=['축제 노래에 어떤 목소리가 필요했을까?','장면 속 사람들은 용병과 병사','실제 라단 축제의 모임','금관 연주자도 노래 역할을 맡기','실제 축제 노래 · 질감 들어 보기']
            first=[a(1,'노래를 부르는',0),a(1,'용병과 병사입니다',.42,'end'),a(1,'모두',.50),a(1,'멀어질 수 있습니다',.99,'end'),dict(end=True,progress=1)]
            verify=[dict(localSeconds=.13,progress=0),a(3,'시연에서',.12),a(3,'노래 역할도',.45),a(3,'그 소리가',.72),a(3,'연결됩니다',.99,'end'),dict(end=True,progress=1)]
            ns={'1':native(first,['전투를 앞둔 모임','용병과 병사라는 설정','전문 가수만의 모임은 아님'],[0,1,2],[0,1,3],'설정 속 인물의 역할 설명 · 가상의 탈락 녹음 아님'),
                '3':native(verify,['금관 악기 연주자','악기를 내리고 노래 역할','장면 속 전사들의 모임에 연결'],[0,2,3],[1,2,4],'공개 제작 일화의 독립 모형 · 실제 녹음실 영상 아님')}
            end=w.phrase(3,'연결됩니다','end')
        audio=dict(gameAudio={str(f/'video.mp4'):dict(path=str(f/'original-audio.wav'),sha256=sha(f/'original-audio.wav')) for f in folders},footsteps=[],addedBgm=False,speedChanged=False,actualListeningPerformed=False)
        cfg=dict(episode=n,lock=str(w.lock),compactBodyTitle=title,clauseEnds=w.clauses(),spellingReviews=w.spelling,verificationEnd=end,native=ns,
          afterTakeListeningHoldSeconds=holds,audioDemonstration=audio,
          additionalEvidence=[str(HERE/'render_reference_audio.py'),str(HERE/'audio-example-plan-v1.json')]+[str(f/'remux-proof.json') for f in folders]+[str(f/'original-audio.wav') for f in folders],
          selectionReview=dict(sampleReview=True,continuousPlayback=False,observation=read(w.lock)['footageEvidence']['sampleReview'],fieldExtension='Actual local20/27/34/40/47/54 samples: continuous open-sky path, rock and item pickups; not a controlled same-step trial.' if n=='27' else None),
          gameplayPools={str(i):dict(path=str(p),sha256=sha(p),start=s,observedUntil=e) for i,(p,s,e) in enumerate(pools)},
          beats=[dict(kind=k,role=r,label=labels[i],**({'pool':order[[0,2,4].index(i)]} if k=='gameplay' else {})) for i,(k,r) in enumerate([('gameplay','question'),('unity','problem-and-constraint'),('gameplay','solution-context'),('unity','controlled-verification'),('gameplay','application-and-payoff')])])
        if n=='27':cfg['verificationStartAtTake']=3
        dest=HERE/f'reference-config-{n}.json'
        if dest.exists():assert read(dest)==cfg
        else:save(dest,cfg)
        prepare(dest)
        ep=HERE/f'edit-{n}-reference.json';plan=read(ep)
        if n=='27':
            middle=plan['cuts'][2];end=middle['endFrame'];quiet=end-360;assert quiet>middle['startFrame']
            first=dict(middle,endFrame=quiet,frames=quiet-middle['startFrame'],sourceEnd=middle['sourceStart']+(quiet-middle['startFrame'])/60)
            listening=[]
            for j,(folder,start,label) in enumerate([(cave,28,'실제 동굴 · 내레이션 없이 듣기'),(field,first['sourceEnd'],'실제 들판 · 내레이션 없이 듣기')]):
                path=folder/'video.mp4';a0=quiet+j*180
                listening.append(dict(id=f'27-audible-{j}',kind='gameplay',role='audible-evidence',label=label,startFrame=a0,endFrame=a0+180,frames=180,appendix=False,path=str(path),sha256=sha(path),sourceStart=start,sourceEnd=start+3))
            plan['cuts']=plan['cuts'][:2]+[first]+listening+plan['cuts'][3:]
            timed=read(HERE/'timing-27-reference.json')['cuts'];events=[]
            for c in timed:
                cut=next(x for x in plan['cuts'] if x.get('nativeId')==c['id'])
                if c['shot']==1:
                    runs=[(.05,.43,False),(.56,.77,True),(.78,.89,False),(.90,1,True)]
                    for lo,hi,wet in runs:
                        for j in [0,1,2]:
                            t=float(np.interp(lo+(hi-lo)*j/3,c['cueProgress'],c['cueSeconds']))+cut['startFrame']/60
                            events.append(dict(atSeconds=round(t,6),wet=wet))
                else:
                    for j in range(6):
                        u=j/6;t=float(np.interp(.08+.82*u,c['cueProgress'],c['cueSeconds']))+cut['startFrame']/60
                        events.append(dict(atSeconds=round(t,6),wet=(-4.8+9.3*u<-.2)))
            plan['audioDemonstration']['footsteps']=events
            plan['audioDemonstration']['listeningComparisons']=dict(authoredHoldTake=1,actualCaveFieldHoldTake=2,gameExcerptsControlledSameSource=False)
            plan['inputs'].append(pin(Path(__file__)))
            save(ep,plan)
        print(n,'audible plan ready',plan['bodyFrames']/60)
if __name__=='__main__':main()
