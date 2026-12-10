"""Choose wiki images from the finished clean MP4 using its actual shot ledger."""
from edit import W,E,P,read,save,ff,sha
Q=W/'wiki-stills';Q.mkdir(exist_ok=True);source=W/'delivery/shader-journey.clean.mp4';ledger=read(E/'cut-ledger.json')
chosen=[('R02-scene','01-courtyard','같은 골목과 캐릭터를 유지하며 화면을 만드는 단계를 설명합니다.'),('R06-data','02-skinning-weights','선택한 실제 정점에 아래팔 80%, 위팔 20%의 가중치가 들어 있습니다.'),('R10-coordinates','03-uv-coordinates','캐릭터 정점과 텍스처의 대응 위치를 실제 UV 좌표로 표시했습니다.'),('R21-impulse','04-wave','컴퓨트 셰이더의 높이표가 실제 물 메시를 위아래로 움직입니다.'),('R25-bloom','05-bloom','같은 프레임에서 밝은 부분을 고르고, 흐린 결과를 원래 화면과 합성합니다.'),('R26-depth-reused','06-depth-reuse','앞에서 읽은 같은 카메라의 깊이가 초점과 흐림을 정하는 데 다시 쓰입니다.')];rows=[]
for key,name,caption in chosen:
 cut=next(x for x in ledger if x['key']==key);time=(cut['startFrame']+cut['frames']*.5)/60;dest=Q/(name+'.png');ff(['-ss',time,'-threads','2','-i',source,'-frames:v','1',dest],'wiki-'+name);rows.append({'cut':key,'timeSeconds':time,'file':str(dest),'caption':caption,'sourceVideoSha256':sha(source),'imageSha256':sha(dest)})
save(P/'planning/wiki-stills.json',{'fromFinalCleanMP4':True,'images':rows});print(Q,flush=True)
