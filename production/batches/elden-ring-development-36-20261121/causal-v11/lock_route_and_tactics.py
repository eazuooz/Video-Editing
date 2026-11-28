"""Lock independently observed connected-route and same-boss examples."""
from pathlib import Path
from prepare_reference_edit import HERE, WORK, read, save, sha

def main():
    baseline=Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v10/manifest.json')
    original=read(baseline);scripts=read(HERE/'narration-ko.json')
    reference=Path('D:/Github/VideoEditing/projects/shorts-mario-one-action/production/local/tts-execution.json')
    source_root=baseline.parent.parent/'pc-review-v1/sources'
    for n in ['04','21']:
        ko=list(scripts[n]);footage=[];inputs=[baseline,reference]
        if n=='04':
            ko[0]='멀리 성이 보이는데, 바로 앞에는 작은 교회가 있습니다. 넓은 월드에서는 무엇이 다음 목적지를 고르게 할까요?'
            en=[
              'A castle is visible in the distance, while a small church stands nearby. What helps us choose our next destination in a large world?',
              'A distant castle alone provides few decisions along the way. Let a middle-distance building appear as our character moves, then reveal its entrance up close. The same journey gains a new choice.',
              'Elden Ring landscapes contain clues at different distances: distant silhouettes, nearby buildings and close entrances. New information becomes visible as we approach, helping us decide whether to pass or stop.',
              'As the character moves, the highlight shifts from castle to building to entrance. Instead of forcing a destination change, the scene reveals information in sequence. Wayfinding does not rely only on arrows.'
            ]
            source=WORK/'sources/elleh--ITj-omBrNU-3760-3970.mp4';provenance=source.with_suffix('.provenance.json');p=read(provenance)
            assert sha(source)==p['sha256']
            observation=WORK/'sources/04-elleh-route-dense.json'
            footage=[dict(path=str(source),url=p['url'],recorder=p['creator'],rights=p['license'],sha256=sha(source),size=[1920,1080],
                candidateLocalSeconds=[102,135],observation='102–114: distant castle and near church remain visible; 117–126: approach its arches; 129–135: enter Church of Elleh and approach grace. Keep chronological direction; exclude pickup UI before102 and discovery banner after135.',
                provenance=str(provenance),nominalOriginalStartIsNotExactTimestamp=True)]
            inputs += [source,provenance,observation]
            boundary='Visible hierarchy of distances is our scene analysis. The direct interview supports optional guidance and free exploration, not a developer claim about this specific church placement or this recorder intention.'
            model=dict(sceneMethod='Landmarks',persistentObjects=['traveler','distant castle','near building','entrance'],
                variable='Reveal nearer route information as traveler and camera approach; same destination remains visible.',
                before='Only far destination is legible.',action='Traveler moves past occluder and turns toward nearby building.',after='Entrance becomes a concrete optional destination.')
        else:
            ko[2]='엘든 링은 장비와 전투 방식, 보조 수단을 고를 여지를 둡니다. 같은 멀기트라도 검으로 붙거나 마법과 소환을 활용하는 등, 다른 준비와 접근을 시도할 수 있습니다.'
            en=[
              'When the same enemy blocks your progress, what can you change besides taking another route? Freedom does not exist only on the map.',
              'Compare approaching closely with keeping your distance against the same opponent. Different equipment and positions turn a choice into a different action.',
              'Elden Ring offers choices of equipment, combat methods and support. Against Margit, players can approach with a sword or use magic and summons, trying different preparations and approaches.',
              'Our demonstration keeps the opponent and layout while changing the player preparation. This does not show that one method is always stronger. Players can choose how to fight as well as where to go.'
            ]
            melee=source_root/'y7G02jp1h0I.mp4';magic=source_root/'-b1tasnLhCY.mp4';metadata=magic.with_suffix('.info.json')
            m=read(metadata);assert 'Free for commercial and non-commercial projects' in m['description']
            old=original['episodes']['21']['record']['cuts'][0];assert old['sha256']==sha(melee)
            footage=[dict(path=str(melee),url=old['url'],recorder=old['recorder'],rights=old['rights'],sha256=sha(melee),size=[1920,1080],candidateLocalSeconds=[238,256],
                observation='Margit: close sword approach and rolling; jellyfish spirit is also present. This is not a no-assist trial.'),
              dict(path=str(magic),url='https://www.youtube.com/watch?v=-b1tasnLhCY',recorder=m['uploader'],rights='Recorder description explicitly permits commercial and non-commercial reuse; credit retained.',sha256=sha(magic),size=[1920,1080],candidateLocalSeconds=[20,52],
                observation='Same boss Margit: player raises staff, blue projectiles travel across distance; Sorcerer Rogier is an NPC cooperator. No player-coop claim. Different recordings/equipment/stats; not a controlled damage or difficulty comparison.')]
            inputs += [melee,magic,metadata,WORK/'sources/21-margit-melee-230.json',WORK/'sources/21-margit-magic.json']
            boundary='Miyazaki direct interview, Famitsu2021-06-14: equipment/magic choices, freely combined skills and strategic spirit support. Same-boss recordings illustrate options, not equal-condition superiority.'
            model=dict(sceneMethod='ObservedTactics21',persistentObjects=['player','same opponent','arena'],variable='Player approach distance and attack preparation',
                before='Close approach with sword.',action='Keep opponent and arena; change to ranged preparation.',after='Projectile crosses the intervening distance; no damage comparison.')
        item=dict(id=n,version='causal-v11',scriptLockedForVoice=True,narrationKo=ko,narrationEn=en,
          claimEvidence=[dict(url='https://www.famitsu.com/news/202106/14223605.html',reviewed='2026-11-28',scope=boundary)],
          footageEvidence=dict(retainedRights=footage,continuousPlaybackReviewed=False,audioUse='video only',timedFinalSelection='Use reviewed local source windows after measuring narration; no replay or speed change.'),
          demonstration=dict(nativeProject='unity/VideoEditing',classification='independent illustrative model',finalVoiceTimedCapture=False,**model),
          inputs=[dict(path=str(p),sha256=sha(p)) for p in dict.fromkeys(inputs)],humanReview='pending',finalRenderComplete=False)
        dest=HERE/'locked'/f'{n}.json'
        if dest.exists():assert read(dest)==item
        else:save(dest,item)
        print(n,sha(dest))
if __name__=='__main__':main()
