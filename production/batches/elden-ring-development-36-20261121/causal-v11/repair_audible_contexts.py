"""Three clearer takes after independently repeated ambiguous source recognition."""
from copy import deepcopy
from prepare_reference_edit import HERE,WORK,read,save,sha

def main():
    changes={
      '27':{
        2:('이처럼 넓은 필드에는 많은 소리를 배치해야 했습니다. 사운드 담당자는 엔지니어와 함께 효과음과 잔향 설정을 효율적으로 넣는 방식을 만들었습니다. 실제 동굴과 들판의 소리도 들어 보세요.',
           'Such large fields needed many sounds. The sound designer worked with engineers to implement effects and reverberation settings efficiently. Listen to the actual cave and field ambience too.'),
        3:('시연의 캐릭터가 동굴을 나가면 뒤따르는 울림이 줄어듭니다. 발소리 원본은 그대로 두고, 공간에서 돌아오는 소리만 바꾼 겁니다. 어떤 소리를 만들지뿐 아니라, 어느 장소에서 어떻게 울릴지도 함께 설계해야 합니다.',
           'As our character leaves the cave, trailing reverberation decreases. The original footstep stays unchanged; only the returning sound changes. We design both the sound and where and how it resonates.')},
      '28':{2:('작곡가 사이토는 처음에 전문 합창단을 녹음하려 했습니다. 하지만 전사들이 부르는 느낌을 위해 금관 연주자들에게도 노래를 부탁했습니다. 그 결과 장면에 어울리는 노래를 얻었습니다.',
               'Composer Tsukasa Saito initially planned to record the professional choir. To evoke warriors singing, he also asked the brass players to sing, obtaining a song that suited the scene.')}}
    for n,takes in changes.items():
        previous=HERE/'locked'/f'{n}.json';item=deepcopy(read(previous));root=WORK/'voice'/n/sha(previous)[:12]
        for i,(ko,en) in takes.items():item['narrationKo'][i]=ko;item['narrationEn'][i]=en
        item.update(priorLockSha256=sha(previous),revisionReason='Complete-context independent recognition repeated the ambiguity. Rephrase only these takes; retain the claim, approved speaker, original files, and unchanged PCM.',reuseUnchangedVoice=[])
        for i in range(4):
            if i in takes:continue
            wav=root/'approved-voice'/f'{n}-{i}.wav'
            item['reuseUnchangedVoice'].append(dict(take=i,lock=str(previous),lockSha256=sha(previous),wav=str(wav),sha256=sha(wav)))
        path=HERE/'locked'/f'{n}-r2.json'
        if path.exists():assert read(path)==item
        else:save(path,item)
        print(n,sha(path),'new',list(takes))
if __name__=='__main__':main()
