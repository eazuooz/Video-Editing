"""ARC Raiders with the recovery lab. Assembly after raw listening only."""
from pathlib import Path
import sys

from PIL import Image

import catalog_edit as cut
import film106_v2 as film
import guide106 as guide
import rush106 as rush
from series import P, W, read, sha

N=106
GATE=film.GATE
SCRIPTS=('edit106.py','rawcheck106.py','gameview106.py','rush106.py','guide106.py',
         'flight106.py','select106.py','survey106.py','score106.py','film106.py',
         'pilot106.py','cue106.py','lock106.py','recovery106.py','cue100.py',
         'rush100.py','trials/106-voice-source-v1.json','film106_v2.py','revised106.py',
         'pickup106.py','match106.py','catalog_revise.py','catalog_reuse.py',
         'test_revised106.py','test_pickup106.py','test_match106.py',
         'trials/106-take-audition-v1.json','trials/106-original-listening.json',
         'trials/106-voice-edit-1.json','drafts/106-voice-1.json')
TITLE=('아크 레이더스의 로봇은','어떻게 움직임을 배울까?')
QUESTIONS={
    'G1':'다리를 움직이는 방법은 누가 정할까요?',
    'D1':'성공했는데 왜 기울어져 있죠?',
    'D2':'로봇이 지금 알 수 있는 건?',
    'D3':'받침 하나당 세 가지 선택',
    'D4':'어떤 행동에 점수를 줄까요?',
    'D5':'한 수 앞의 점수를 기억한다면?',
    'D6':'수평만 맞추라고 하면?',
    'D7':'높이만 맞추라고 하면?',
    'D8':'두 조건을 모두 걸면?',
    'G2':'도중에 균형이 깨진다면?',
    'D9':'외운 순서대로만 움직이면?',
    'D10':'다시 재면 무엇이 달라질까요?',
    'D11':'네발 로봇 연구에서 쓴 방법',
    'D12':'앞으로 갔는데 걸은 게 아니라면?',
    'D13':'본보기와 얼마나 닮았나요?',
    'G3':'실제 게임에서는 무엇을 섞었을까요?',
    'D14':'같은 몸, 다른 목표, 다른 움직임',
}
BREAKS={3:'여기 똑같이 기울어진',5:'그런데 똑바로 일어선 건',13:'그대로 두는',16:'한 번 움직일 때마다',
        19:'왼쪽은 오 센티미터 올리고',22:'바로 앞 행동에도',23:'이런 연습을 반복하는 게',
        28:'그럼 가운데 높이만',30:'가운데는 사십인데',36:'두 기계 모두 왼쪽 받침을',
        37:'왼쪽은 외워 둔 순서대로',38:'중간에 낮아진 만큼',39:'오른쪽 기계는 매번',
        42:'아뇨, 배운 표에서',43:'이 실험에선 발이',47:'다리를 펴는 일,',49:'같은 거리라도',
        52:'그래서 본보기 걸음을',54:'걸음이 얼마나 닮았는지도',58:'상황에 따라 계산한',59:'우리가 처음에 본'}
REACTIONS={2:'puzzled',62:'relief'}
# Use only where measured display time demands it. Match the original line exactly.
SHORT={
    'Left support, 20 cm.':'Left 20 cm.',
    'Which side, and how far?':'Side? Distance?',
    'We give it no move list.':'No move list.',
    'But was that earlier move':'Was that move',
    'a good choice? How can we tell?':'any good? How?',
    'Save that score in a table.':'Log the score.',
    'We never set a height.':'No height goal.',
    'Left 30, right 50.':'L 30, R 50.',
    'It stays tilted after the drop.':'It stays tilted.',
    'Here the feet stay on the ground.':'Feet stay down.',
    'In a quadruped study,':'In one study,',
    'mixed learned steps, physics,':'mixed gait, physics,',
    'Change the goal,':'New goal,',
    'and the learned moves change.':'new moves.',
    'Those legs…':'Legs…',
    'All hand-animated?':'By hand?',
    'Three platforms start at the same tilt.':'Three platforms. Same tilt.',
    'All three reached their targets.':'All three succeeded.',
    'Only one stood up properly.':'Only one stood tall.',
    "Let's train one to find out why.":"Let’s train one.",
    'Left support, twenty centimeters.':'Left, 20 cm.',
    'Right, forty centimeters.':'Right, 40 cm.',
    "We won't give it":"We skip",
    'a sequence of moves.':'a move list.',
    'It reads the two lengths.':'Read both lengths.',
    'Each can rise, lower,':'Up, down,',
    'or stay. Nine combinations.':'or hold. Nine pairs.',
    'Start with random choices.':'Try random moves.',
    'Level earns twelve points.':'Level? +12 points.',
    'Each move costs a little.':'Moves cost points.',
    'How do we know':'How to tell',
    'which earlier moves helped?':'what helped before?',
    'Left up five, right down five.':'Left +5, right −5.',
    'Now it is level. Score!':'Level! Score!',
    'Store a share of that in a table.':'Save it in a table.',
    'An earlier move gets credit too.':'Prior moves get credit.',
    "That's reinforcement learning.":'Reinforcement learning.',
    'Now use what it learned.':'Use that training.',
    'Both sides stop at 30 cm.':'Both stop at 30 cm.',
    'Level. Goal met.':'Level. Done.',
    'Nothing said to stand taller.':'No height goal.',
    'What if the center must reach 40?':'Center at 40?',
    'One side at 30, one at 50.':'30 and 50.',
    'Right height. Still tilted.':'At 40. Still tilted.',
    'Now require both.':'Require both.',
    'Both sides reach 40.':'Both hit 40.',
    'Same controls.':'Same moves.',
    'Different rewards. Different results.':'Rewards changed it.',
    'What if it takes a hit?':'What if hit?',
    'Drop each left support ten centimeters.':'Drop both left jacks 10 cm.',
    'Left, replay the old commands.':'Left, replay moves.',
    'That side stays low.':'Still low.',
    'The other reads both lengths.':'Right, read both.',
    'Notice the drop and recover.':'Spot the drop. Recover.',
    'Did it train all over again?':'New training?',
    'No. Same table, different row.':'No. Same table, new row.',
    'Our feet stayed planted.':'Feet stayed planted.',
    'What if the robot flips over?':'What if it flips?',
    'One real robot study trained':'One study trained',
    'rolling the body upright,':'rolling upright,',
    'standing up and walking separately.':'standing and walking separately.',
    'A selector chose which to use.':'A selector chose.',
    'Same distance. Same gait?':'Same gait?',
    'If distance is all that counts,':'Distance only?',
    'hopping can work too.':'Hops work too.',
    'Train a judge on example walks.':'Teach a gait judge.',
    'Show it two poses in a row.':'Two poses in order.',
    'Reward similar movement too.':'Reward similar steps.',
    "That's the idea behind AMP.":'The idea of AMP.',
    'The ARC Raiders team':'ARC devs',
    'combined learned movement, physics':'mixed learned steps, physics',
    'and procedural animation.':'and procedural motion.',
    'Look again at our three machines.':'Back to our three.',
    'Balance, height, or both.':'Level, height, both.',
    'How we defined success':'The goal we set',
    'changed how they moved.':'changed the moves.',
}


def label(c,sub):
    i=c['id']
    return cut.label(TITLE,QUESTIONS[c['shot']],sub['ko'],BREAKS.get(i),REACTIONS.get(i))


def capture_check(job,rows,record,meta,capture):
    folder=Path(capture['folder'])
    if (folder.resolve()!=folder or folder.parent!=W or not folder.name.startswith('film106-')
            or capture['inputs']!=meta or capture['config']['score']!=job['scoreSha']
            or capture['config']['engine']!=record['inputs']['engine']
            or capture['config']['source']!=film.SOURCE or capture['assetReport']!=read(guide.REVIEW)['assetReport']
            or capture['projectionChecks']!=6*len(rows) or capture['shown']!=job['engineFrames']
            or capture['final'] or capture['visualReview']):
        raise ValueError('Recheck Unity capture and cargo mesh')
    pilot=film.native.frames('pilot')
    missing,sources=film.partition(rows,pilot,record['frames'])
    batch,cfg,_=film.batch_spec(record,missing)
    assert capture['config']==dict(cfg,kind='full',score=job['scoreSha'],count=len(rows),guide=job['guide'])
    origins={'pilot':(pilot,record['frames'])}
    if missing:
        path=film.ROOT/(batch.name+'-record.json')
        assert capture['batch']==batch.as_posix() and sha(path)==capture['validatedRecord']
        assert read(path)['config']==cfg
        origins['batch']=(missing,read(path)['frames'])
    else:
        assert capture['batch'] is None and capture['validatedRecord'] is None
    trace,edge,_=film.trace_rows(folder,rows)
    assert trace==capture['trace'] and edge==capture['minEdge']
    assert len(capture['hashes'])==len(rows)==len(list(folder.glob('*.png')))
    for i,((origin,j),source) in enumerate(zip(sources,capture['sourceRows'],strict=True)):
        poses,hashes=origins[origin]
        assert [origin,j,poses[j]['tick']]==source
        assert film.signature(poses[j])==film.signature(rows[i])
        name=f'{i:05}.png'
        assert sha(folder/name)==capture['hashes'][name]==hashes[f'{j:05}.png']


def inputs():
    import revised106
    scripts=cut.check_sources(N,SCRIPTS)
    gate=read(GATE)
    job,rows,record,meta=film.inputs()
    checks=revised106.verify(gate,job)
    panels,file,receipt,pics,_=rush.prepare()
    rush.verify(panels,file,receipt,pics)
    path,=(p for p in film.ROOT.glob('capture-film106-*-'+meta['timing'][:12]+'.json')
           if read(p)['inputs']==meta)
    capture=read(path)
    capture_check(job,rows,record,meta,capture)
    assert receipt['timing']==meta['timing']==gate['timing']
    assert meta['voiceGate']==receipt['voiceGate']==sha(GATE)
    assert job['frames']==len(pics)+capture['shown'] and len(pics)==762
    script=read(rush.PLAN)
    assert ' '.join(TITLE)==script['title'] and set(QUESTIONS)=={l['shot'] for l in script['lines']}
    assert not receipt['publicApproved'] and not receipt['decision']['originalAudio']
    pins=dict(n=N,plan=job['plan'],voice=job['voice'],timing=meta['timing'],capture=sha(path),
              panels=sha(file),voiceGate=sha(GATE),listening=checks,music=sha(cut.M),sources=scripts)
    return script,job,capture,read(file),pins


def material(edition,c,n):
    j=n-c['start']
    assert 0<=j<c['count']
    if 'sourcePts' in c:
        row=edition.gameIndex[n]
        assert row['id']==c['id'] and row['sourcePts']==c['sourcePts'][j]
        assert row['shot']==c['shot'] and row['sourceIndex']==c['sourceOffset']+j
        file=Path(edition.game['base'])/row['file']
        assert sha(file)==row['sha256']
        with Image.open(file) as src:
            assert src.size==(984,984)
            return src.convert('RGB')
    shot,f,index=c['views'][j]
    assert shot==c['shot'] and f==j and n not in edition.gameIndex
    pose=edition.poses[index]
    assert pose['id']==c['id'] and pose['tick']==j and pose['lastTick']==c['count']-1
    name=f'{index:05}.png'
    image=Path(edition.engine['folder'])/name
    assert sha(image)==edition.engine['hashes'][name]
    with Image.open(image) as src:
        return guide.panel(src,pose)


def samples(cues):
    """Both sides of speech and marker edges. Follow the falls, foot contacts and table decisions."""
    result=[]
    for c in cues:
        i,end=c['id'],c['count']-1
        points={0,end,end//2}
        for k in ('start','end','release'):
            edge=c['edges'][k]
            points.update((max(0,edge-1),min(end,edge)))
        if 'sourcePts' in c:
            points.update(range(end+1))
        else:
            points.update(t*end//8 for t in range(9))
            if 36<=i<=55:
                points.update(range(0,end+1,5))
        if min(points)<0 or max(points)>end:
            raise ValueError('Invalid review point')
        result.extend([i,c['start']+t] for t in sorted(points))
    return result


if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in ('preview','inspection','mix','encode'):
        raise SystemExit('Expected preview | mix | inspection | encode')
    cut.Edition(sys.modules[__name__]).main(sys.argv[1])
