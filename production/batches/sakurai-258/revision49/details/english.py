"""English cue repairs, by cue number in the archived bilingual files."""
EDITS = {
    'A01': {
        14: '“Work at the desk,',
        15: 'then enjoy music and a book on your break.”',
        70: 'If they say “Sleeping,”',
    },
    'A04': {
        11: 'The rules a game should follow are',
        12: 'its specifications.',
    },
    'C04': {
        47: 'Practice observation, basic shapes,\nproportion, silhouette,',
        48: 'composition, value and color.',
    },
    'C12': {
        113: 'The work markers stay visible.',
        114: 'Watch the workers and terrain change\nto tell what’s planned from what’s underway.',
    },
    'C17': {
        28: 'In Super Smash Bros.,',
        29: 'you pick and control a fighter\nfrom a large roster.',
        30: 'Having to level up first can limit that choice.',
        111: 'In Kirby Air Ride,',
        112: 'the checklist resembles achievement systems\nlater seen on consoles.',
    },
    'C26': {
        19: 'Are the odds fair?',
        20: 'Do they feel fair to players? Both matter.',
    },
    'C28': {
        12: 'In DOOM, you aim and fire at eye level.',
        13: 'It’s a first-person shooter.',
    },
    'E07': {82: 'That’s 190,104 cases.'},
    'F02': {17: 'Near the upper ledge,'},
    'G03': {
        46: 'With only tiny changes,',
        47: 'even if input registers,',
    },
    'G04': {
        19: 'Watch the first cue and the windup',
        20: 'as two stages of the lead-in.',
    },
    'G07': {
        9: 'Gaze, expression and body tension',
        10: 'work together to show emotion.',
    },
    'G12': {20: 'With that in mind,'},
    'G17': {53: 'To recreate it, check'},
    'M05': {24: 'What’s Button dreaming of?'},
}

NOTES = {
    'A01': ['책상·음악·독서를 소개하는 문구를 인용 두 줄로 나눴어요.',
            '잠들었다는 관찰자의 대답을 짧은 직접 인용으로 바꿨어요.'],
    'A04': ['게임이 따라야 할 규칙을 먼저 읽고 다음 줄에서 사양이라는 용어를 확인할 수 있어요.'],
    'C04': ['비례와 실루엣을 앞 자막에 옮겨 구도·명암·색이 설명과 맞물려요.'],
    'C12': ['작업 표시는 그대로 남고 인물과 지형은 바뀌는 순서로 나눴어요.'],
    'C17': ['게임 이름, 파이터 선택, 누적 강화의 제약을 세 자막에 순서대로 배치했어요.',
            '커비의 에어라이드 제목 뒤에 과제판과 실적 시스템 비교가 이어져요.'],
    'C26': ['규칙상 확률과 플레이어가 느끼는 공정함을 두 질문으로 분리했어요.'],
    'C28': ['눈높이에서 쏘는 행동을 먼저 보여 주고 다음 자막에서 장르를 짚어요.'],
    'E07': ['경우의 수를 숫자 190,104로 바꿔 바로 읽히게 했어요.'],
    'F02': ['위층 발판 끝을 가리키는 문구를 줄여 낙하 예측과 이어지게 했어요.'],
    'G03': ['작은 움직임을 먼저 짚고 입력이 처리됐다는 설명을 다음 줄로 넘겼어요.',
            '입력이 처리된 조건을 짧게 표현해 다음 줄의 반응 설명과 연결했어요.'],
    'G04': ['첫 신호와 힘을 모으는 동작을 소개한 뒤 두 단계를 준비 동작으로 묶었어요.'],
    'G07': ['눈·표정·몸의 긴장을 앞줄에 두고 셋이 감정을 전한다는 결론을 뒤에 뒀어요.'],
    'G12': ['앞선 설명을 짧게 받아 얼굴 움직임을 보는 장면으로 이어요.'],
    'G17': ['앞 동작을 대명사로 이어 목표 위치와 윤곽의 비교가 자연스럽게 읽혀요.'],
    'M05': ['버튼의 이름과 꿈을 묻는 말투를 살려 짧게 줄였어요.'],
}
