"""Selected one-video production; preserve unrelated work and existing deliveries."""
from pathlib import Path
import json, datetime, hashlib, shutil
R=Path(__file__).resolve().parents[3]; P=R/'projects/ai-clones-real-risk'
for folder in ('script','planning','sources','publishing','audio','production/local/assets','production/local/review','production/local/narration'):
    (P/folder).mkdir(parents=True,exist_ok=True)
def save(name,data):
    (P/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
source=Path('C:/Users/1/.codex/attachments/cb0d9995-912a-4a62-9ccd-fdf6da1a1c54/붙여넣은 텍스트.txt')
shutil.copy2(source,P/'production/local/source-transcript.txt')
save('production/checkpoint.json',{'project':P.name,'stage':'research-and-source-acquisition','selectedOnKst':'2026-12-01','userRequest':'이내용으로 우리 영상규칙에 맞춰서 대본만들고 영상제작하고 검수하고 해줘~','scope':'One supplied AI-cloning essay through local complete video, internal QA, KO/EN captions and companion wiki. No platform upload or changes to other videos.','source':'https://www.youtube.com/watch?v=m_n9q23pLOU','sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'inputRole':'user-provided transcript for transformation; original video is research only','humanReview':'pending','publicationAuthorized':False,'storageBudget':{'observedFreeGB':{'C':4.4,'D':1.8},'policy':'Reuse existing sources; no image sequence or unselected cleanup; monitor headroom before render.'}})
save('planning/production-plan.json',{'schemaVersion':1,'project':P.name,'approvals':{'videoSelection':{'status':'production-authorized','authorizedScope':['research','script','footage','tts','edit','qa','wiki','local-review'],'userEvidence':'이내용으로 우리 영상규칙에 맞춰서 대본만들고 영상제작하고 검수하고 해줘~'}},'thesis':'복제 위험 때문에 게임을 숨기기보다, 복제하기 어려운 완성도와 발견될 기회를 함께 쌓는다.','sourceLogic':['복제 공포와 공개 지연','화제가 된 사례만 보고 위험을 확대하는 문제','핵심 기믹과 전체 경험의 차이','홍보·발견 비용','완성도·개성·플레이테스트','제작자와 플레이어의 관계','데모 내용 분리','엔진별 방어 수단','번역·개발 기록·신고','완성과 공개로 귀결'],'format':'developer-industry reality-check essay','ratioPolicy':'reality-check-no-ratio-v1','ratioReason':'Current standing policy expressly covers future selected reality-check videos. Use directly relevant game footage, official store/tool evidence and narrated causal diagrams; report actual mix, no padding.','sourceCorrections':[],'sourceSectionMap':[],'gameCandidates':[],'chapters':[],'publishingAuthorized':False})
save('production/review-ledger.json',{'schemaVersion':1,'project':P.name,'humanReview':'pending','checks':[]})
print(P)
