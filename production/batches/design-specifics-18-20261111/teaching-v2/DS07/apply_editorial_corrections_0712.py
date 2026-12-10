"""Minimal pre-TTS factual clarification authorized by root, 2026-12-11."""
import hashlib,json,re
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
CHANGES={
 'DS09':('09',
  '높이와 경로는 지도에서, 당장 필요한 행동은 플레이 화면에서 읽게 해 보세요. 시선의 목적에 맞춰 정보를 나누는 겁니다.',
  '전체 경로는 지도에서, 높이 차이와 당장 필요한 행동은 플레이 화면에서도 읽게 해 보세요. 시선의 목적에 맞춰 정보를 나누는 겁니다.',
  'Let the map clarify the overall route, while the play view also reveals height differences and guides immediate actions. Divide information by the purpose of attention.',
  'Scene03 explains that a flat projection loses height. The recap now retains that distinction rather than promising height from the same flat map.'),
 'DS11':('06',
  '빠른 기울임에 의미를 주면, 급히 방향만 바꾸려다 대시가 나오는 실수도 생길 수 있습니다. 천천히 걷고 싶은 의도와 빠르게 젖힌 손동작이 서로 어긋나는 거죠. 스매시 얼티밋에는 스틱 민감도를 고르는 설정도 있어서, 입력 판정과 사용자의 손버릇을 함께 살펴볼 수 있습니다. 설정을 바꾼 뒤에는 걷기와 대시, 스매시 공격을 따로 해 보며 어떤 행동의 입력이 달라졌는지 확인해야 합니다.',
  '빠른 기울임에 의미를 주면, 급히 방향만 바꾸려다 대시가 나오는 실수도 생길 수 있습니다. 천천히 걷고 싶은 의도와 빠르게 젖힌 손동작이 서로 어긋나는 거죠. 스매시 얼티밋의 스틱 민감도 설정은 스틱을 빠르게 민 뒤, 공격 버튼을 눌러 스매시 공격으로 인정받는 시간 범위를 조절합니다. 이렇게 바뀌는 입력 판정을 정확히 구분하고, 걷기와 대시, 스매시 공격을 각각 시험해 손버릇에 맞춰야 합니다.',
  'Giving quick tilts a separate meaning also creates the risk of an accidental dash during a hurried turn. The intended walk and the quick hand movement can disagree. Smash Ultimate\'s stick sensitivity setting adjusts the time window for pressing attack after a stick flick to register a smash attack. Identify the affected input rule precisely, then test walking, dashing, and smash attacks separately against your hand movements.',
  'The current native model changes a generic dash recognition window; Ultimate stick sensitivity changes the smash-input window and must not be illustrated as changing dash thresholds.'),
}
for ep,(sid,before,after,en,reason) in CHANGES.items():
 folder=BASE/ep;n=load(folder/'narration.json');s=next(x for x in n['scenes'] if x['id']==sid)
 if s['lines']==[after]:print(ep,'already revised');continue
 assert s['lines']==[before],(ep,'unexpected current narration')
 old=sha(folder/'narration.json');s['lines']=[after];s['en']=en;save(folder/'narration.json',n);new=sha(folder/'narration.json')
 change=dict(date='2026-12-11',scene=sid,before=before,after=after,englishAfter=en,reason=reason,previousNarrationSha256=old,currentNarrationSha256=new,ttsWasGenerated=False,orderAndSentenceCountPreserved=True)
 if ep=='DS11':change['sources']=['https://www.ssbwiki.com/Control_stick#Stick_sensitivity','https://gaming.stackexchange.com/questions/353851/what-exactly-does-stick-sensitivity-do-in-smash-ultimate-custom-controls']
 save(folder/'narration-clarification-20261211.json',change)
 p=load(folder/'teaching-plan.json');p['narrationLock']['sha256']=new;p['narrationLock']['status']='minimal-clarification-awaiting-prepare-and-caption-validation';p['scenes'][sid]['narrationClarification']=change
 if ep=='DS11':
  p['scenes'][sid]['sourceCorrection']=reason
  p['scenes'][sid]['visualIntent']['result']='일반 대시 모형을 마친 뒤, 스매시 입력의 스틱→공격 버튼 시간 구간을 별도로 보여 준다.'
 else:p['scenes'][sid]['visualIntent']['result']='전체 경로는 지도, 높이 차이와 즉시 행동은 실제 플레이 시야에서 확인한다.'
 save(folder/'teaching-plan.json',p)
 r=load(folder/'source-order-review.json');r.setdefault('factualClarifications',[]).append(change);save(folder/'source-order-review.json',r)
 u=load(folder/'unity-scene-plan.json');u['lockedNarrationSha256']=new
 for item,text in zip(u['scenes'][sid]['sentenceCoverage'],re.split(r'(?<=[.!?])\s+',after),strict=True):item['text']=text
 u['scenes'][sid]['editorialClarification']=change
 if ep=='DS11':
  u['scenes'][sid]['pendingNarrationVisualAlignment']={'status':'requires-new-native-action-or-companion-input-diagram-before-render','sentenceIndices':[2,3],'reason':reason,'requiredAction':'Finish generic dash model at sentences0/1. For Ultimate setting, display flick then A-button at the same time against short/long smash acceptance windows; execute normal/strong attack outcomes, retain separate unchanged walking/dashing checks. Do not show changing dash result beneath the Ultimate claim.','noFakeRetailTelemetry':True}
 save(folder/'unity-scene-plan.json',u)
 bp=load(folder/'edit-blueprint.json');bp['narrationSha256']=new;bp['teachingPlanSha256']=sha(folder/'teaching-plan.json');bp['scenes'][sid]['narrationClarification']=change
 if ep=='DS11':bp['scenes'][sid]['constraints'].append('Before final assembly, sentence2/3 need an attack-input-window illustration; the generic walk/dash sensitivity comparison is valid only for sentence0/1, not evidence of the Ultimate setting.')
 save(folder/'edit-blueprint.json',bp)
 print(ep,old,'->',new)
