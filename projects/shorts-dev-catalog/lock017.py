"""Bind editorial decisions to the actual 5.8.4 study and the checked source intervals."""
from decisions import *
from PIL import Image
import numpy as np
import pilot017
key='3573dc883e1f8972'
studio=W/('ue017-'+key);root=Q/'017';draft=P/'drafts/017-framing.json'
def verify_study():
 cfg=read(studio/'inputs.json');assert cfg==pilot017.inputs()
 assert sha(draft)==cfg['plan'] and sha(studio/'doll.json')==cfg['geometrySha']
 stats=read(studio/'done.json');assert stats['engine'].startswith('5.8.4-') and stats['count']==35
 assert all(sha(studio/n)==sha(P/n) for n in ['native017.py','paint017.hlsl.txt','edges017.hlsl.txt']+[c['node']for c in cfg['checks'].values()])
 trace=[json.loads(s)for s in (studio/'trace.txt').read_text('utf8').splitlines()if s.startswith('[')]
 assert len(trace)==35 and {x[1]for x in trace}==set(range(3,27))-{13}
 assert trace[24][-1]['hit'] and not trace[24][-1]['shaded'] and trace[25][-1]['shaded']
 assert trace[34][-1]['blink']==1 and trace[33][-1]['blink']==0
 files={f.relative_to(studio).as_posix():sha(f)for f in (studio/'Content/Study').rglob('*') if f.suffix in ('.uasset','.umap')}
 assert all(f'Content/Study/D{n}.umap'in files for n in range(1,6))
 frames={};pictures=[]
 for j in range(35):
  f=studio/'frames'/f'{j:03}.png'
  with Image.open(f) as pic:
   assert pic.size==(1080,1080)
   rgb=np.asarray(pic.convert('RGB'))
  assert rgb[38,35].sum()>110 and rgb.std()>25
  pictures.append(rgb)
  frames[f.name]=sha(f)
 diff={}
 for i,j,threshold in [(2,3,80000),(10,11,200000),(13,14,11000),(17,18,21000),(20,21,70000),(23,24,3700),(24,25,100000),(26,27,2300),(27,28,2800),(33,34,3100)]:
  changed=np.abs(pictures[i].astype('int16')-pictures[j]).max(-1)>55
  diff[f'{i:03}-{j:03}']=int(changed.sum())
  assert int(changed.sum())>threshold,(i,j,diff)
 assert all('Failed to compile' not in s and ': Error:' not in s for s in (studio/'progress.log').read_text('utf8','ignore').splitlines())
 refs=read(P/'trials/017-source-notes.json')['sources']
 assert all(sha(Q/f'reference/asr/{n}.json')==r['audit']['asr'] and sha(root/f'ref-{n}-64.jpg')==r['visualSheet']for n,r in refs.items())
 result=root/('pilot-'+key+'.json')
 store(result,dict(inputs=cfg,capture=(studio/'frames').as_posix(),frames=frames,assets=files,trace=trace,stats=stats,changedOver55=diff,sheet=sha(root/('tests-'+key+'.jpg')),realTime=False,fullFilm=False))
 return result
obs=[
 '동일한 47개 부품의 두 인형에 같은 빛을 보냈다. 왼쪽 볼은 서서히 변하고 오른쪽은 기준 0.42에서 색이 갈린다. 노란 법선, 두 눈의 닫힘, 보라색에서 주황색으로 바뀌는 그늘을 확인했다.',
 '시연 배경에 실제 평면을 두었다. 한 겹일 때 긴 선이 두 겹일 때 짧고 서로 다른 물결로 나뉜다. 수면의 물리 모사가 아니라 도안의 조합을 보여 준다.',
 '확대한 뒷면은 턱과 소매 바깥에 색을 더한다. 인형을 멀리 보낸 뒤에도 선이 남는다. 화면 깊이와 법선의 인접 칸을 비교하면 단추와 눈 안쪽에도 선이 생긴다.',
 '코 주위의 강한 선을 끄고 얼굴의 빛과 방향을 보정했다. 지붕 아래에서도 밝던 얼굴에 노란 선이 닿자 그늘이 생긴다. 이마의 그림자와 앞머리에 비치는 눈은 따로 켰다.',
 '같은 조명에서 볼에는 붉은 그늘이, 귀걸이에는 파란 그늘이 진다. 머리의 긴 반짝임과 작은 금속 반사점에 이어 가장자리 빛을 켰다.']
changes={
 2:('하이파이 러시가 만화처럼 보이는 비결은요?', 'What gives Hi-Fi Rush that hand-drawn look?'),
 3:('인형 두 개에 똑같이 빛을 비춰 볼게요.','Let’s light two identical dolls the same way.'),
 5:('왼쪽은 화살표가 빛을 향할수록 조금씩 밝아져요.','On the left the cheek brightens gradually as the arrow faces the light.'),
 6:('오른쪽은 경계를 딱 하나 정했어요. 그걸 넘으면 밝은 색, 아니면 어두운 색이에요.','On the right we set one threshold. Above it you get light paint, below it dark paint.'),
 8:('머리의 반짝임도 경계 안에서만 환하게 칠해 볼게요.','Paint the highlight only inside its own boundary, too.'),
 11:('물결무늬 한 장을 밀어 볼게요. 여기에 다른 방향으로 움직이는 무늬를 한 장 더 얹으면요?', 'Slide one wave pattern across the pond. What happens if we add another going a different way?'),
 13:('목도리 끝에 선이 따라가죠?', 'See the line follow the tip of the scarf?'),
 14:('인형을 하나 더 겹치고 살짝 키워요. 뒷면만 칠하면 밖으로 삐져나온 부분이 테두리가 되죠.', 'Enlarge a second copy of our doll. Paint only its back faces and the protruding edges form an outline.'),
 16:('멀어지면 선까지 가늘어지니까, 멀수록 껍질을 더 키워서 굵기를 맞춰요.', 'The line would thin out at a distance. Expand the shell more as the doll recedes.'),
 17:('그럼 단추 안쪽 선은요? 손으로 그리는 대신 화면에서 바로 옆 칸을 살펴볼게요.', 'What about the button? Instead of drawing the line by hand, inspect adjacent pixels.'),
 19:('그런데 코까지 동그랗게 둘러치니, 코만 눈에 띄네요.','Now the nose has a ring around it. It steals the show.'),
 20:('얼굴에선 그 선을 빼고, 피부의 방향을 살짝 앞으로 돌려서 얼굴 전용 빛을 줘요.', 'Remove the extra lines. Tilt the surface normals forward and light the face separately.'),
 21:('볼에 지던 그늘이 걷혔죠? 문제는 지붕 밑에서도 얼굴이 환하다는 거예요.', 'The dark patch on the cheek is gone. But why is the face still bright under a roof?'),
 23:('이마에 앞머리 그림자를 따로 칠해요. 가려진 눈만 살짝 비치게 하면 표정도 읽히죠.', 'Paint the shadow of the fringe separately. Let the covered eye show through to keep the expression clear.'),
 26:('끝으로 옆으로 비스듬히 돌아선 면에 가느다란 빛을 칠했어요.', 'Finally, add a thin rim of light where the surface turns away from us.'),
 27:('볼과 옷깃, 어디에 선이 남았죠?', 'Look at the cheek and collar. Which lines remain?')}
def lock():
 result=verify_study()
 t=read(P/'trials/017-framing.json');assert sha(Path(t['file']))==t['sha256']
 source=read(Path(t['file']));p=read(draft);assert sha(draft)==t['draftSha']
 original=P/'drafts/017-origin.json';archive=P/'drafts/017-preflight.json'
 if not original.exists():
  assert sha(planpath(17))==t['priorPlan'];original.write_bytes(planpath(17).read_bytes())
 assert sha(original)==t['priorPlan']
 if not archive.exists():archive.write_bytes(draft.read_bytes())
 assert sha(archive)==sha(draft)
 for line in p['lines']:
  if line['id']in changes:line['ko'],line['en']=changes[line['id']]
 p.update(status='locked',gameShots={},priorPlanSha=sha(archive),title='하이파이 러시의 얼굴이 손으로 그린 만화처럼 보이는 이유')
 for k,v in p['gameCandidates'].items():
  a=next(x for x in source['items'] if x['shot']==v['testShot']);assert a['ms']==v['rangeMs'] and a['square']==v['crop']
  meta=read(D/'game'/v['sourceId']/'evidence.json')
  assert meta['author']=='LunarGaming' and meta['license']=='Creative Commons Attribution license (reuse allowed)' and meta['sha256']==source['source']==v['sourceSha']
  p['gameShots'][k]=dict(clip=v['sourceId'],sha256=v['sourceSha'],start=a['ms'][0]/1000,end=a['ms'][1]/1000,crop=v['crop'],ptsSha=t['sha256'],kind=v['type'],observation=v['observed'][0],localScopeChecked=True,publicApproved=False)
 proof={};cap=dict(path=result.name,sha256=sha(result))
 for j,s in enumerate(p['experiments']):
  tag=s['shot']
  s.update(assets='LevelPrototyping/Meshes/SM_Cube.uasset',used='배경 벽과 처마에 프로젝트 입방체 사용. 얼굴은 직접 설계한 47부품과 엔진 기본 도형으로 구현.',level='/Game/Study/'+tag,levelFile=(studio/f'Content/Study/{tag}.umap').as_posix(),engineVersion='Unreal 5.8.4',sequence='native017.py pose(cue,f,secs)',recording='SceneCapture2D · 1080×1080 · 40° · 60fps 시간표 · MRQ 미사용',settings='studio017.ini · FXAA · 자동 노출, 잔상, 나나이트 끔',pilot=obs[j])
  proof[tag]=dict(engine='Unreal',matchesExplanation=True,observation=obs[j],capture=cap,diagnostics=cap)
 p['experiments'][1]['change']='같은 평면에서 한 겹과 서로 직각으로 흐르는 두 겹의 무늬를 비교한다.'
 p['experiments'][3]['change']='둥근 내부선과 밝기 경계를 분리한 뒤 얼굴 보정, 지붕 차폐, 앞머리와 눈 마스크를 차례로 켠다.'
 p['notes']+=['대사의 시연은 하이파이 러시의 내부 구현을 단정하지 않는 자체 실험이다. 일반적인 단계별 음영과 선, 빛 계산을 설명한다.','게임 장면은 LunarGaming의 CC 표시 자료로 로컬 검수에만 한정한다. 공식 영상은 사용하지 않으며 게임 원음과 결말은 제외한다.','D1–D5의 언리얼 장면은 편집 가능한 대표 자세이고 실제 움직임은 같은 렌더러에서 시각별로 계산한다. 마네킹은 사용하지 않았다.']
 p['refmap']['A06'][3]='36–54.2 채도 높은 배경과 파도 무늬 두 장 → D2 직접 만든 연못 도안에서 한 겹을 먼저 보여 주고 두 방향이 겹치는 결과를 표시.'
 check(17,p,inventory())
 assert sha(planpath(17))==t['priorPlan'] or read(planpath(17))==p
 store(planpath(17),p)
 store(root/'pilot.json',dict(planSha=sha(planpath(17)),originalPilotPlan=sha(archive),experiments=proof))
 check(17,p,inventory(),True)
 samples={f'{j:03}.png':s for j,s in [(2,'두 볼 비교'),(11,'물결 두 겹'),(15,'외피'),(18,'안쪽 선'),(24,'지붕 검사'),(25,'그늘'),(28,'눈 비침'),(32,'가장자리 빛')]}
 store(P/'trials/017.json',dict(n=17,plan=sha(archive),lockedPlan=sha(planpath(17)),pilotSha=sha(root/'pilot.json'),config=pilot017.inputs(),proof=result.name,sha256=sha(result),samples=samples,observation=' '.join(obs),remaining='표본 35장과 저장한 장면 5개를 확인했다. 내레이션, 전체 촬영, 편집과 3차 대조는 별도 작업이다.',localOnly=True,final=False,priorKeys=['d9175cc379192e82','a9d3d9f996a769b4','b6077d54a622fd2f','2ac3c7016eb88f77','5bf7a0581c9c68f8','ade3b1df37984e54']))
 print(sha(planpath(17)),sha(result))
if __name__=='__main__':lock()
