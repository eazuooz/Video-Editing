"""UE5 narration-only readings. Keep captions and on-screen identifiers verbatim.

Run python -B pronounce.py to check the lesson JSONs without a TTS model.
Add --terms for the original spellings, readings and shot numbers per lesson.
"""
from __future__ import annotations

import re


# 6.1 keeps its existing voice.py and PCM cache. Only these episodes opt in.
LESSONS = ("6.2", "6.3", "6.4", "7.1", "7.2", "7.3", "7.4",
           "5.4", "2.3", "1.1", "1.2", "2.1", "2.2", "3.1", "3.2", "3.3", "3.4",
           "4.1", "4.2", "4.3", "5.1", "5.2", "5.3")

# A word boundary (\b) would miss a label immediately followed by a Korean
# particle. Keep dotted paths, file stems and internal digits as single tokens.
_TOKEN = re.compile(
    r"(?<![A-Za-z0-9_])"
    r"(?P<term>(?:My Widget 1|Player 0|C\+\+|C#)(?![A-Za-z0-9_])|"
    r"[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)*)"
    r"(?P<suffix>[가-힣]*)", re.ASCII | re.IGNORECASE
)

# Explicit project names prevent confusion between file suffixes, counts,
# coordinates and chapter numbers. Entries are matched case-insensitively.
_READ = {
    "My Widget 1": "마이 위젯 원", "MyWidget1": "마이 위젯 원",
    "mywidget": "마이 위젯", "MyMap4": "마이 맵 포", "MyMap1": "마이 맵 원",
    "MyGameMode1": "마이 게임 모드 원", "MyController1": "마이 컨트롤러 원",
    "My3rdPerson": "마이 서드 퍼슨", "Player 0": "플레이어 제로",
    "MyLevelSequence2": "마이 레벨 시퀀스 투", "MyState1": "마이 스테이트 원",
    "MyTPP_BP1": "마이 티피피 비피 원", "TutorialTPP": "튜토리얼 티피피",
    "TutorialTPP_Skeleton": "튜토리얼 티피피 스켈레톤",
    "Tutorial_Idle": "튜토리얼 아이들", "Tutorial_Walk_Fwd": "튜토리얼 워크 포워드",
    "BP_ThirdPersonCharacter": "비피 서드 퍼슨 캐릭터",
    "SM_Bush": "에스엠 부시", "SM_TableRound": "에스엠 테이블 라운드",
    "SM_Chair": "에스엠 체어", "M_Ground_Grass": "엠 그라운드 그래스",
    "MyFountain": "마이 파운틴", "MyNiagara": "마이 나이아가라",
    "MyModule1": "마이 모듈 원", "Engine.DeltaTime": "엔진 닷 델타 타임",
    "Particles.SpriteSize": "파티클즈 닷 스프라이트 사이즈",
    "SphereHit": "스피어 히트", "KissOfDeath": "키스 오브 데스",
    "MiniGameUI": "미니 게임 유아이", "TimeValue": "타임 밸류",
    "ItemValue": "아이템 밸류", "MsgValue": "엠에스지 밸류",
    "MainMenu": "메인 메뉴", "MainWorld": "메인 월드",
    "SM_Rock": "에스엠 록",
    "A": "에이", "B": "비", "D": "디", "E": "이", "F": "에프",
    "R": "알", "W": "더블유", "X": "엑스", "Y": "와이", "Z": "제트",
    "HUD": "에이치 유 디", "UI": "유아이", "UMG": "유엠지", "UV": "유브이",
    "SDK": "에스디케이", "3D": "쓰리디", "2D": "투디",
    "0": "영", "1": "일", "2": "이", "3": "삼", "10": "십",
    "39": "삼십구", "40": "사십", "48": "사십팔", "50": "오십",
    "59": "오십구", "60": "육십", "100": "백", "600": "육백",
    "0.3": "영 점 삼", "0.05": "영 점 영 오", "0.01": "영 점 영 일", "1000": "천", "5.8": "오 점 팔",
    "5": "오", "8": "팔", "6": "육", "CubeRed": "큐브 레드", "Param3": "패럼 삼", "385": "삼백팔십오", "Custom": "커스텀", "75": "칠십오", "85": "팔십오", "1.1": "일 점 일", "35": "삼십오", "0.7": "영 점 칠", "300": "삼백", "32": "삼십이", "5.6": "오 점 육",
    # Installing the engine and keeping the project in Git (1.1).
    "File": "파일", "repository": "레포지토리", "UEClass": "유이 클래스", "Git": "깃", "ignore": "이그노어",
    "gitignore": "깃이그노어", "Unreal": "언리얼", "Engine": "엔진", "Blank": "블랭크", "Desktop": "데스크톱",
    "Maximum": "맥시멈", "MyProject": "마이 프로젝트", "MyProject.uproject": "마이 프로젝트 닷 유프로젝트",
    "Changes": "체인지스", "Config": "컨피그", "Saved": "세이브드", "Intermediate": "인터미디에이트",
    "Publish": "퍼블리시", "StarterBox": "스타터 박스", "Starter": "스타터",
    "Minimal_Default": "미니멀 디폴트",
    # Longer 1.1 (2026-12-26): engine choice, install options, pushing and large files.
    "C++": "씨 플러스 플러스", "C#": "씨 샵", "macOS": "맥 오에스", "iOS": "아이오에스", "First": "퍼스트",
    "Push": "푸시", "origin": "오리진", "LFS": "엘에프에스", "FPS": "에프피에스", "F11": "에프 십일", "1.25": "일 점 이오", "T": "티",
    "WASD": "더블유 에이 에스 디",
    "Real": "리얼", "Capture": "캡처", "Fog": "포그", "1024": "천이십사", "Walnut": "월넛", "AI": "에이아이", "JPG": "제이피지", "PNG": "피엔지", "Inscattering": "인스캐터링", "Density": "덴시티", "Height": "하이트", "Falloff": "폴오프", "Start": "스타트", "Distance": "디스턴스",
    "Materials": "머티리얼즈", "M_YamYami": "엠 얌야미", "Constant4Vector": "콘스턴트 포 벡터", "Constant3Vector": "콘스턴트 쓰리 벡터", "G": "지", "Ctrl": "컨트롤",
    "Constant": "콘스턴트", "Opaque": "오페이크", "Translucent": "트랜스루선트", "Delete": "딜리트", "0.1": "영 점 일", "0.8": "영 점 팔", "0.5": "영 점 오",
    "MyMaterial2": "마이 머티리얼 투", "TextureCoordinate": "텍스처 코디네이트", "LinearGradient": "리니어 그레이디언트", "UGradient": "유 그레이디언트", "VGradient": "브이 그레이디언트",
    "MakeFloat4": "메이크 플로트 포", "DiamondGradient": "다이아몬드 그레이디언트", "RadialGradientExponential": "레이디얼 그레이디언트 익스포넨셜", "CenterPosition": "센터 포지션",
    "Radius": "레이디어스", "Constant2Vector": "콘스턴트 투 벡터", "Sine": "사인", "Lerp": "러프", "Alpha": "알파", "Result": "리절트", "U": "유", "V": "브이", "0.25": "영 점 이오", "0.75": "영 점 칠오",
    "MyTextureMaterial1": "마이 텍스처 머티리얼 원", "MyTextureMaterial2": "마이 텍스처 머티리얼 투", "MyTextureMaterial3": "마이 텍스처 머티리얼 쓰리", "Textures": "텍스처스",
    "T_Brick_Clay_Beveled_D": "티 브릭 클레이 베벨드 디", "T_Ceramic_Tile_M": "티 세라믹 타일 엠", "T_Tech_Dot_M": "티 테크 닷 엠", "Brick_Clay_New": "브릭 클레이 뉴", "RGB": "알지비",
    "Texture": "텍스처", "Sample": "샘플", "UVs": "유브이스", "Masked": "마스크드", "BumpOffset": "범프 오프셋", "Coordinate": "코디네이트", "HeightRatioInput": "하이트 레이시오 인풋", "M": "엠", "N": "엔", "0.3333": "영 점 삼삼삼삼",
    "Volumetric": "볼류메트릭", "BADsize": "배드 사이즈", "F1": "에프 원", "Shift": "시프트", "Light": "라이트",
    "SampleCubeMesh": "샘플 큐브 메시", "Meshes": "메시스", "Cube1": "큐브 원", "Cube": "큐브",
    "Q": "큐", "C": "씨", "Esc": "이에스씨", "15": "십오", "90": "구십", "45": "사십오", "30": "삼십", "20": "이십", "180": "백팔십", "360": "삼백육십",
    # Blueprint, UI, collision, gameplay and animation editor labels.
    "Only": "온리", "Activate": "액티베이트", "Active": "액티브", "Actor": "액터", "Add": "애드",
    "addValue": "애드 밸류", "Anim": "애님", "AnimGraph": "애님 그래프",
    "AnimInstance": "애님 인스턴스", "Animation": "애니메이션",
    "Appearance": "어피어런스", "Append": "어펜드", "Auto": "오토",
    "Begin": "비긴", "BeginPlay": "비긴 플레이", "Blend": "블렌드",
    "Block": "블록", "Blueprint": "블루프린트", "Bold": "볼드",
    "Bool": "부울", "Boolean": "부울리언", "Box": "박스", "Branch": "브랜치",
    "Button": "버튼", "by": "바이", "Camera": "카메라", "CameraActor": "카메라 액터",
    "Canvas": "캔버스", "Character": "캐릭터", "Class": "클래스",
    "Collision": "콜리전", "Component": "컴포넌트", "Condition": "컨디션",
    "Cone": "콘", "Content": "콘텐츠", "Controller": "컨트롤러",
    "Count": "카운트", "counter": "카운터", "Create": "크리에이트",
    "Cursor": "커서", "Cuts": "컷", "Default": "디폴트", "Defaults": "디폴츠",
    "Delta": "델타", "Enable": "인에이블", "End": "엔드", "Entry": "엔트리",
    "Event": "이벤트", "Events": "이벤트", "Exec": "엑섹",
    "False": "폴스", "Finished": "피니시드", "Flag": "플래그", "Font": "폰트",
    "for": "포", "Force": "포스", "Game": "게임", "GameMode": "게임 모드",
    "Generate": "제너레이트", "Get": "겟", "Gravity": "그래비티",
    "Hand": "핸드", "Hello": "헬로", "Hidden": "히든", "Hit": "히트",
    "Idle": "아이들", "in": "인", "Integer": "인티저", "is": "이즈",
    "Item": "아이템", "Jump": "점프", "Landscape": "랜드스케이프",
    "Left": "레프트", "Level": "레벨", "Local": "로컬", "Location": "로케이션",
    "Loop": "루프", "Machine": "머신", "Make": "메이크", "Max": "맥스",
    "Mesh": "메시", "Message": "메시지", "Mobility": "모빌리티", "Mouse": "마우스",
    "Movable": "무버블", "Move": "무브", "Movement": "무브먼트",
    "Multiply": "멀티플라이", "New": "뉴", "None": "넌", "Object": "오브젝트",
    "Offset": "오프셋", "On": "온", "Open": "오픈", "Other": "아더", "Over": "오버",
    "Overlap": "오버랩", "OverlapAll": "오버랩 올", "Overlapped": "오버랩드",
    "Override": "오버라이드", "Owning": "오닝", "Panel": "패널", "Pawn": "폰",
    "Person": "퍼슨", "Physics": "피직스", "PhysicsActor": "피직스 액터",
    "Player": "플레이어", "PlayerStart": "플레이어 스타트", "Playing": "플레잉",
    "Pose": "포즈", "Poses": "포즈", "Pressed": "프레스드", "Primitive": "프리미티브",
    "Print": "프린트", "Reference": "레퍼런스", "Released": "릴리스드",
    "Result": "리절트", "Return": "리턴", "Right": "라이트", "Roboto": "로보토",
    "Rotation": "로테이션", "Seconds": "세컨즈", "Self": "셀프", "Set": "셋",
    "Shift": "시프트", "Show": "쇼", "Simulate": "시뮬레이트", "Speed": "스피드",
    "Sphere": "스피어", "State": "스테이트", "Static": "스태틱", "String": "스트링",
    "Sweep": "스윕", "Target": "타깃", "Teleport": "텔레포트", "Text": "텍스트",
    "Third": "서드", "Tick": "틱", "Time": "타임", "To": "투",
    "Trigger": "트리거", "True": "트루", "Truncate": "트렁케이트", "Use": "유즈",
    "User": "유저", "Value": "밸류", "Vector": "벡터", "Velocity": "벨로시티",
    "Viewport": "뷰포트", "Walk": "워크", "Widget": "위젯", "World": "월드",
    # Fab, packaging, materials and Niagara.
    "Assets": "에셋", "Bot": "봇", "Bridge": "브리지", "Build": "빌드",
    "BumpOffset": "범프 오프셋", "Color": "컬러", "Configuration": "컨피규레이션",
    "Coordinate": "코디네이트", "Delay": "딜레이", "Development": "디벨롭먼트",
    "Duration": "듀레이션", "Editor": "에디터", "Emitter": "이미터", "Epic": "에픽",
    "Fab": "팹", "Float": "플로트", "Fountain": "파운틴", "Games": "게임즈",
    "Height": "하이트", "Hole": "홀", "Infinite": "인피니트",
    "Initialize": "이니셜라이즈", "It": "잇", "Map": "맵", "Maps": "맵스",
    "Material": "머티리얼", "Megascans": "메가스캔", "Module": "모듈",
    "NormalizedAge": "노멀라이즈드 에이지", "O": "오", "Once": "원스",
    "Packaging": "패키징", "Pad": "패드", "Particle": "파티클", "Props": "프롭스",
    "Quixel": "퀵셀", "Random": "랜덤", "Ratio": "레이쇼", "Scale": "스케일",
    "Scratch": "스크래치", "Spawn": "스폰", "SpriteSize": "스프라이트 사이즈",
    "Stack": "스택", "StarterContent": "스타터 콘텐츠", "Startup": "스타트업",
    "Surfaces": "서피시즈", "Table": "테이블", "TexCoord": "텍스코드",
    "Uniform": "유니폼", "Update": "업데이트", "Windows": "윈도우",
    "Wooden": "우든",
    # Second pass (2026-12-23): editor names said aloud in reworded lines.
    "Bind": "바인드", "Binding": "바인딩", "Context": "컨텍스트", "Sensitive": "센서티브", "Equal": "이퀄",
    # Niagara modules and their settings (4.1).
    "Rate": "레이트", "Lifetime": "라이프타임", "Mode": "모드", "Shape": "셰이프", "Life": "라이프", "Cycle": "사이클", "Behavior": "비헤이비어",
    "Inactive": "인액티브", "Response": "리스폰스", "Complete": "컴플리트", "Kill": "킬", "From": "프롬", "Point": "포인트", "Drag": "드래그",
    "Sprite": "스프라이트", "Renderer": "렌더러", "Size": "사이즈", "MySpriteMaterial": "마이 스프라이트 머티리얼", "ParticleColor": "파티클 컬러",
    "1.4": "일 점 사", "1.75": "일 점 칠오",
    # The viewport toolbar of 5.8 (1.2).
    "Anchors": "앵커스", "Realtime": "리얼타임", "Stats": "스탯", "Toolbar": "툴바", "Panes": "페인즈", "Pane": "페인", "Three": "쓰리", "One": "원", "Realtime Viewport": "리얼타임 뷰포트", "Viewport Stats": "뷰포트 스탯", "Show Viewport Toolbar": "쇼 뷰포트 툴바",
    "Three Panes": "쓰리 페인즈", "One Pane": "원 페인", "Perspective": "퍼스펙티브", "Top": "탑", "Front": "프론트", "Lit": "릿", "Grid": "그리드",
    # Two emitters, a curve and a module of our own (4.2).
    "Hanging": "행잉", "Particulates": "파티큘리츠", "Position": "포지션", "Curve": "커브", "Module.addValue": "모듈 닷 애드 밸류",
    "110": "백십", "1.5": "일 점 오", "2.75": "이 점 칠오", "4": "사", "0.2": "영 점 이", "21": "이십일",
    # A landscape and its painted layers (4.3).
    "Basic": "베이직", "Floor": "플로어", "MyLandscapeMaterial1": "마이 랜드스케이프 머티리얼 원", "T_Ground_Grass_D": "티 그라운드 그래스 디",
    "T_Ground_Gravel_D": "티 그라운드 그래블 디", "7x7": "칠 곱하기 칠", "56": "오십육", "2048": "이천사십팔", "500": "오백", "Ramp": "램프",
    "LandscapeLayerBlend": "랜드스케이프 레이어 블렌드", "Grass": "그래스", "Dirt": "더트", "Layer": "레이어", "Grass_LayerInfo": "그래스 레이어 인포",
    "Advanced": "어드밴스드", "Weight": "웨이트", "Blending": "블렌딩",
    # Keys in the Sequencer (5.1).
    "25": "이십오", "MyMap2": "마이 맵 투", "MyLevelSequence1": "마이 레벨 시퀀스 원", "Cube": "큐브", "1.7": "일 점 칠", "3.3": "삼 점 삼", "26": "이십육", "250": "이백오십",
    "260": "이백육십", "101": "백일", "180": "백팔십", "90": "구십",
    # Colour and camera in the Sequencer, the pawn of the game mode (5.2).
    "MyMaterialCollection1": "마이 머티리얼 컬렉션 원", "Param1": "패럼 원", "Param2": "패럼 투", "CollectionParameter": "컬렉션 파라미터",
    "CameraActor2": "카메라 액터 투", "DefaultPawn": "디폴트 폰", "MyGameMode1": "마이 게임 모드 원", "W": "더블유", "40": "사십", "39": "삼십구", "59": "오십구", "60": "육십",
    # A character with a skeleton (5.3).
    "MyMap3": "마이 맵 쓰리", "World": "월드", "Animation": "애니메이션", "Asset": "에셋", "400": "사백", "770": "칠백칠십",
    # A level without a character (7.1).
    "BP_MyMapGameMode": "비피 마이 맵 게임 모드",
    # Words of the scenes added on 2026-12-26 (2.3, 6.2, 6.3, 7.3, 7.4).
    "Visual": "비주얼", "Studio": "스튜디오", "2022": "이천이십이", "2019": "이천십구", "Disabled": "디세이블드", "Shipping": "시핑", "Alt": "알트", "F4": "에프 포", "if": "이프", "Key": "키",
    "ERROR": "에러", "GetText": "겟 텍스트", "Node": "노드", "Normal": "노멀", "Impulse": "임펄스",
    "TextBlock": "텍스트 블록", "TimeText": "타임 텍스트", "ItemText": "아이템 텍스트", "MsgText": "엠에스지 텍스트",
}
_READ = {word.casefold(): reading for word, reading in _READ.items()}

# Only rewrite complete suffixes on matched tokens. Don't touch verbs, units
# or punctuation following the token (e.g. 10도를 and 1초는).
_PARTICLES = {
    suffix: (closed, open_)
    for closed, open_ in (
        ("은", "는"), ("이", "가"), ("을", "를"), ("과", "와"),
        ("으로", "로"), ("으로는", "로는"), ("이라고", "라고"),
        ("이라는", "라는"), ("이라면", "라면"),
    )
    for suffix in (closed, open_)
}


def _read(key: str, term: str, suffix: str) -> str:
    # 5.3 in this handoff denotes section 3 of chapter 5, not a UE release.
    if (key, term, suffix) == ("5.4", "5.3", "에서는"):
        return "오 장 삼 절에서는"
    word = _READ.get(term.casefold())
    if word is None:
        return term + suffix
    if suffix in _PARTICLES:
        batchim = (ord(word[-1]) - ord("가")) % 28
        # Final rieul takes 로 just like a vowel (일로, 사십팔로).
        use_open = batchim == 0 or (batchim == 8 and suffix in {"로", "으로", "로는", "으로는"})
        suffix = _PARTICLES[suffix][int(use_open)]
    elif suffix.startswith(("초", "센티미터", "프레임", "장에서", "퍼센트", "기가바이트")) and term[0].isdigit():
        word += " "
    return word + suffix


def speech(key: str, line: str) -> str:
    """Produce only a Qwen speech input. Never use it as caption or UI text."""
    if key not in LESSONS:
        return line
    line = re.sub(r"(?<![A-Za-z0-9_])-(?=\d)", "마이너스 ", line)
    return _TOKEN.sub(lambda match: _read(key, *match.groups()), line)


def _audit(show_terms: bool) -> None:
    import json
    from pathlib import Path

    checks = (
        ("6.1", "MyMap4의 BeginPlay", "MyMap4의 BeginPlay"),
        ("6.2", "MyController1로 X에 10도를", "마이 컨트롤러 원으로 엑스에 십도를"),
        ("6.3", "HUD라고 UMG로 48로", "에이치 유 디라고 유엠지로 사십팔로"),
        ("6.4", "My Widget 1의 1센티미터씩", "마이 위젯 원의 일 센티미터씩"),
        ("7.1", "Player 0으로 600센티미터는", "플레이어 제로로 육백 센티미터는"),
        ("7.2", "PhysicsActor로 Add Force를", "피직스 액터로 애드 포스를"),
        ("7.3", "OverlapAll로", "오버랩 올로"),
        ("7.4", "SphereHit으로 FINISHED를", "스피어 히트로 피니시드를"),
        ("5.4", "5.3에서는 MyTPP_BP1을 0.3초로", "오 장 삼 절에서는 마이 티피피 비피 원을 영 점 삼 초로"),
        ("2.3", "5.8로 3D Assets와", "오 점 팔로 쓰리디 에셋과"),
        ("3.4", "UV와 BumpOffset을", "유브이와 범프 오프셋을"),
        ("4.2", "Particles.SpriteSize를 1로", "파티클즈 닷 스프라이트 사이즈를 일로"),
        ("4.3", "Shift를", "시프트를"),
        ("5.2", "39프레임에", "삼십구 프레임에"),
        ("5.3", "Tutorial_Walk_Fwd를", "튜토리얼 워크 포워드를"),
    )
    for key, original, expected in checks:
        if speech(key, original) != expected:
            raise ValueError((key, original, speech(key, original), expected))
    folder = Path(__file__).resolve().parent / "episodes"
    total = replaced = tokens = 0
    for key in LESSONS:
        if not (folder / f"{key}.json").exists():
            continue  # a new section whose script is not written yet
        scenes = json.loads((folder / f"{key}.json").read_text(encoding="utf-8"))["scenes"]
        examples = {}
        for index, scene in enumerate(scenes, 1):
            line = scene["ko"]
            spoken = speech(key, line)
            if not spoken.strip() or re.search(r"[A-Za-z0-9_]", spoken):
                raise ValueError(f"{key} #{index} unresolved reading: {spoken}")
            if speech(key, spoken) != spoken:
                raise ValueError(f"{key} #{index} not idempotent")
            total += 1
            replaced += spoken != line
            for match in _TOKEN.finditer(line):
                tokens += 1
                pair = match.group(0), _read(key, *match.groups())
                examples.setdefault(pair, []).append(index)
        print(f"{key}: {len(scenes)} scenes, {len(examples)} distinct forms")
        if show_terms:
            for (raw, spoken), shots in examples.items():
                print(f"  {raw} -> {spoken}  {shots}")
    print(f"OK: {len(LESSONS)} lessons, {total} scenes, {replaced} changed lines, {tokens} tokens")


if __name__ == "__main__":
    import sys

    _audit("--terms" in sys.argv)
