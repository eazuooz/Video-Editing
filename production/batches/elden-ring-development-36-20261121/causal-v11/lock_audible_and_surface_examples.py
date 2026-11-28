"""Lock audible examples and observed surface marks without inventing game internals."""
from pathlib import Path
from prepare_reference_edit import HERE,WORK,read,save,sha

def main():
    originals=Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v1/sources')
    reference=HERE.parents[3]/'projects/shorts-mario-one-action/production/local/tts-execution.json'
    cases={
      '27':dict(title='같은 발소리인데 공간은 왜 다르게 들릴까?',method='CausalAcousticsReference',
        ko=['발걸음 뒤에 남는 울림을 들어 보세요. 동굴과 열린 들판은 귀로도 구분할 수 있을까요?',
            '먼저 직접 만든 같은 발소리를 두 번 재생합니다. 첫 번째에는 원음만, 두 번째에는 벽과 천장에서 늦게 돌아오는 소리를 더합니다. 발소리는 그대로인데, 뒤에 남는 울림이 달라집니다.',
            '엘든 링의 넓은 필드에는 많은 소리를 배치해야 했습니다. 사운드 담당자는 엔지니어와 함께 효과음과 잔향 설정을 효율적으로 넣는 방식을 만들었습니다. 실제 동굴과 들판의 소리도 들어 보세요.',
            '시연의 캐릭터가 동굴을 나가면 뒤따르는 울림이 줄어듭니다. 같은 원음에 공간의 반응만 바꾼 겁니다. 어떤 소리를 만들지뿐 아니라, 어느 장소에서 어떻게 울릴지도 함께 설계해야 합니다.'],
        en=['Listen to what remains after a footstep. Can our ears distinguish a cave from an open field?',
            'We play the same authored footstep twice: first the dry sound, then with delayed returns from walls and a ceiling. The original step is unchanged; the sound remaining afterward differs.',
            'Elden Ring needed many sounds across its large fields. Its sound designer worked with engineers to implement effects and reverberation settings efficiently. Listen to the actual cave and field ambience too.',
            'As our character leaves the cave, the trailing reverberation decreases. Only the space response to the same dry source changes. We design both the sound and where and how it resonates.'],
        claim=[dict(url='https://careers.fromsoftware.jp/jp/interview_018.html',scope='Direct employee account: effects/reverberation implementation automation for large open fields; not an Elden Ring impulse response or Ambisonics claim.')],
        paths=[Path('D:/YamyamProduction/elden-ring-development-36/source-holding/xGMXMs1rVns.mp4')],
        av=['av-xGMXMs1rVns-800-860','av-xGMXMs1rVns-1610-1670'],
        observed='Cave816–826 and field1630–1643: walking at ground level, enclosed ceiling versus open sky. Game excerpts are not controlled same-step trials. Own dry/wet model supplies that control.',
        rights='Royalty Free Game Clips explicitly permits commercial and noncommercial reuse in source description. Original game audio kept for this local review; recorder permission is not a no-claim guarantee.',
        variable='Same dry footstep samples, only delayed reflections change. Fixed camera and stage; spatial transition then verifies the response.',
        audio='Original synchronized gameplay sound plus original synthetic footstep comparison; no narration during explicit listening holds.'),
      '28':dict(title='라단 축제의 노래를 금관 연주자가 부른 이유',method='CausalFestivalRecordingReference',
        ko=['라단 축제에서 들리는 노래, 왜 전문 합창단만으로 녹음하지 않았을까요? 먼저 전투를 앞둔 사람들의 모임을 봅시다.',
            '노래를 부르는 설정 속 사람들은 용병과 병사입니다. 모두 노래 전문가일 필요는 없죠. 그래서 매끈한 합창만 목표로 하면, 장면 속 사람들과 목소리의 인상이 멀어질 수 있습니다.',
            '작곡가 사이토는 처음에는 합창단원만 녹음할 계획이었다고 했습니다. 하지만 전사들이 부르는 느낌을 위해 금관 연주자들에게도 노래를 부탁했습니다. 그 결과 장면에 어울리는 노래를 얻었습니다.',
            '시연에서 악기를 연주하던 사람들이 노래 역할도 맡고, 그 소리가 전사들의 모임에 연결됩니다. 실제 축제 노래의 질감을 들어 보세요. 가장 매끈한 목소리보다, 누가 부르는 듯한 소리인지가 선택의 기준이 된 겁니다.'],
        en=['Why was the song heard at the Radahn Festival not recorded only by professional choristers? First, look at this gathering before battle.',
            'The imagined singers are mercenaries and soldiers, not necessarily trained singers. A perfectly polished choir could make the voice feel distant from those people.',
            'Composer Tsukasa Saito said he originally planned to record only choir members. To evoke warriors singing, he also asked the brass players to sing, obtaining a song that suited the scene.',
            'Our model shows instrumentalists taking a singing role and connects that sound to a gathering of warriors. Listen to the actual festival song. Whom the sound seems to come from mattered more than maximum polish.'],
        claim=[dict(url='https://blog.playstation.com/?p=369262',scope='First-person Song of Honor production account. Initially planned choir-only recording, brass section invited to sing. No invented rejected recording or audition comparison.')],
        paths=[originals/'-R05er9E4io.mp4'],av=['av--R05er9E4io-0-75'],
        observed='Actual Redmane gathering and approach0–32; no unrelated coast excerpt or Radahn cutscene as evidence of this song. Recorded music is present in original audio; listening remains a separate review.',
        rights='Kruczx Creative Commons Attribution recording; original game music is retained solely as contextual local-review evidence. No claim of copyright-safe duration.',
        variable='Select singers for the scene: brass instruments visibly lowered and performers take singing roles; connect to the gathering, not invented audio amplitude bars.',
        audio='Actual synchronized Song of Honor context. No fabricated original rejected choir. Added BGM muted through the excerpt and its listening holds.'),
      '29':dict(title='카메라를 돌려도 땅의 흔적은 왜 붙어 있을까?',method='CausalSurfaceMarkReference',
        ko=['눈밭에서 몸을 돌려도 바닥에 남은 붉은 흔적은 그 자리에 있습니다. 화면이 움직이는데 무늬는 어떻게 땅에 붙어 있을까요?',
            '시연에서 무늬를 화면에만 붙여 봅시다. 카메라가 돌면 무늬가 바닥 위에서 미끄러집니다. 화면의 어느 점인지뿐 아니라, 그 점이 실제로 보고 있는 표면의 위치도 알아야 합니다.',
            '스크린 스페이스 데칼은 화면 좌표와 깊이로 표면 위치를 구하고, 정해 둔 범위 안에 무늬를 놓는 방식입니다. 실제 영상은 땅에 남은 흔적을 관찰하는 예시이고, 시연은 이 일반 원리를 설명합니다.',
            '이번에는 표면 위치를 따라 무늬를 붙입니다. 같은 카메라로 돌아보면 화면 속 자리는 바뀌어도 바닥의 같은 곳에 남죠. 화면의 픽셀을 공간의 표면과 연결하는 것이 핵심입니다.'],
        en=['The red marks remain on the snowy ground as the player turns. How can a mark stay on the ground while the screen moves?',
            'Attach the mark only to the screen in our model. It slides across the floor as the camera rotates. We need not just the screen point, but the location of the surface that point sees.',
            'Screen-space decals reconstruct a surface position from screen coordinates and depth, then place a mark within a defined volume. Actual footage illustrates persistent ground marks; our demonstration explains the general technique.',
            'Now attach the mark using the surface position. Rotating the same camera changes its screen position while it stays on the same spot of ground. Connecting screen pixels to spatial surfaces is the key.'],
        claim=[dict(url='https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@14.0/manual/renderer-feature-decal.html',scope='General screen-space decal explanation only; visible Elden Ring marks do not identify its shader implementation.')],
        paths=[WORK/'sources/snow-assassin/joined.ts',WORK/'sources/snow-assassin/pts-marks.json',WORK/'sources/snow-assassin/download-proof.json'],av=[],
        observed='Sequential PTS samples20–42 show persistent ground marks while actor/camera turns. Record source motion without replay; actual source is Ordina Black Knife Assassin combat. This does not prove Elden Ring uses a particular decal shader.',
        rights='Sedgehun DIUUba7wRwk, Creative Commons Attribution. Native1920×1080/60 original recording, video only.',
        variable='Same ground, same red patch, same orbiting camera; screen-fixed failure versus surface-attached result. A geometric visualization, not a captured game shader.',audio='video only')}
    for n,c in cases.items():
        paths=c['paths']+[reference,HERE/'reference-adoption-20261128.json']
        sound=[]
        for folder in c['av']:
            base=WORK/'sources'/folder
            for kind,file in [('video','joined.ts'),('audio','joined.aac')]:
                proof=base/kind/'download-proof.json';data=read(proof);media=base/kind/file
                assert sha(media)==data['sha256'];paths.extend([proof,media]);sound.append(dict(kind=kind,path=str(media),sha256=sha(media),source=data['source'],retained=data['retained']))
        result=dict(id=n,version='causal-v11',title=c['title'],scriptLockedForVoice=True,narrationKo=c['ko'],narrationEn=c['en'],claimEvidence=c['claim'],
            footageEvidence=dict(retainedRights=c['rights'],sampleReview=c['observed'],sources=[str(x) for x in c['paths']],audioSources=sound,audioUse=c['audio'],continuousPlaybackReviewed=False,actualHumanListening=False),
            demonstration=dict(nativeProject='unity/VideoEditing',sceneMethod=c['method'],classification='independent illustrative model',variable=c['variable'],finalVoiceTimedCapture=False),
            inputs=[dict(path=str(p),sha256=sha(p)) for p in paths],humanReview='pending',finalRenderComplete=False)
        p=HERE/'locked'/f'{n}.json'
        if p.exists():assert read(p)==result
        else:save(p,result)
        print(n,sha(p))
if __name__=='__main__':main()
