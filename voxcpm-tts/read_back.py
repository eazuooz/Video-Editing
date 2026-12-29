"""How far a take is from its script, counted in sounds and not in letters.

Whisper writes 5.8 for 오 점 팔, GitHub for 깃허브 and 기시고 for 깃이고. Those are right readings, so numbers, units,
English names and Korean sound changes are brought to one form before the two texts are compared.
off(text, heard) is the number of sounds (consonants and vowels) that are missing, added or different. python read_back.py runs the examples."""
import difflib, re

HEAD, MID, TAIL = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ', 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ', ['', *'ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ']
UNITS = {'gb': '기가바이트', 'mb': '메가바이트', 'kb': '킬로바이트', 'tb': '테라바이트', 'cm': '센티미터', 'mm': '밀리미터', 'km': '킬로미터', 'm': '미터', 'kg': '킬로그램', 'ms': '밀리초', 'fps': '에프피에스', 'hz': '헤르츠', '%': '퍼센트'}
ONES, TENS = ['', '한', '두', '세', '네', '다섯', '여섯', '일곱', '여덟', '아홉'], ['', '열', '스물', '서른', '마흔', '쉰', '예순', '일흔', '여든', '아흔']

ENGLISH = dict(zip('0123456789', '제로 원 투 쓰리 포 파이브 식스 세븐 에잇 나인'.split()))

def sino(n):
    if n == 0: return '영'
    out = ''
    for big, name in ((10 ** 8, '억'), (10 ** 4, '만')):
        if n >= big: k = n // big; out += ('' if k == 1 and name == '만' and not out else sino(k)) + name; n %= big
    for v, name in ((1000, '천'), (100, '백'), (10, '십')):
        if n >= v: out += ('' if n // v == 1 else '일이삼사오육칠팔구'[n // v - 1]) + name; n %= v
    return out + ('일이삼사오육칠팔구'[n - 1] if n else '')
def numbers(s):
    """The ways one written number is read aloud, the usual one first."""
    s = s.replace(',', ''); whole, _, part = s.partition('.'); n = int(whole); digits = lambda x: ''.join('영일이삼사오육칠팔구'[int(c)] for c in x)
    if part: return [sino(n) + '점' + digits(part)]
    out = [sino(n), digits(whole), digits(whole).replace('영', '공')]
    if 0 < n < 100:
        # Counted and standalone forms also differ after a tens prefix (열두 발, 열둘).
        tens, ones = divmod(n, 10)
        out.append(TENS[tens] + ONES[ones])
        if n == 20:
            out.append('스무')
        if 1 <= ones <= 4:
            out.append(TENS[tens] + ('하나', '둘', '셋', '넷')[ones - 1])
    return out
def spoken(t, other):
    """Numbers and units written out, in the reading that the other text uses."""
    for a, b in (('c++', '씨 플러스 플러스'), ('c#', '씨 샵')): t = t.replace(a, b).replace(a.upper(), b)
    bare = re.sub(r'[\W_]+', '', other)
    def one(m):
        unit = UNITS.get((m[2] or '').lower(), m[2] or ''); ways = numbers(m[1])
        if m[1] in ENGLISH: ways.append(ENGLISH[m[1]])   # MakeFloat4 is read 메이크 플로트 포; another number there stays a digit and counts as wrong
        if re.search('[a-zA-Z]$', t[:m.start()]) and not any(w in bare for w in ways): return m[0]
        after = re.sub(r'[\W_]+', '', t[m.end():])[:1]
        if not after:
            for word in sorted(ways, key=len, reverse=True):
                if bare.endswith(word + unit):
                    return word + unit
        return next((w for tail in (unit + after, unit, '') for w in ways if w + tail in bare), ways[0]) + unit
    return re.sub(r'(\d[\d,]*(?:\.\d+)?)\s*(gb|mb|kb|tb|cm|mm|km|kg|ms|fps|hz|%|m(?![a-z]))?', one, t, flags=re.I)

def sounds(t):
    out = ''
    for c in t:
        k = ord(c) - 0xAC00
        if 0 <= k < 11172: h, m, e = HEAD[k // 588], MID[k % 588 // 28], TAIL[k % 28]; out += ('-' if h == 'ㅇ' else h) + m + e
        else: out += c
    for a, b in (('ㅐ', 'ㅔ'), ('ㅒ', 'ㅖ'), ('ㅙ', 'ㅚ'), ('ㅞ', 'ㅚ'), ('ㅢ', 'ㅣ'), ('ㅟ', 'ㅣ'), ('ㄶ', 'ㄴㅎ'), ('ㅀ', 'ㄹㅎ'), ('ㅄ', 'ㅂㅅ'), ('ㄵ', 'ㄴㅈ'), ('ㄳ', 'ㄱㅅ'), ('ㄺ', 'ㄹㄱ'), ('ㄻ', 'ㄹㅁ'), ('ㄼ', 'ㄹㅂ')): out = out.replace(a, b)
    out = re.sub('ㅂㅅ?(?=[ㄴㅁ])', 'ㅁ', out); out = out.replace('ㅈㅎ', 'ㅈㅊ'); out = re.sub('[ㄷㅅㅆㅊㅌ]ㅎ', 'ㅌ', out); out = out.replace('ㄱㅎ', 'ㅋ').replace('ㅂㅎ', 'ㅍ').replace('ㅎ-', '').replace('-', '')
    out = re.sub('ㄴ(?=[ㅁㅂㅃㅍ])', 'ㅁ', out); return re.sub('[ㅅㅆㅈㅊㅌ](?=[ㄱ-ㅎ])', 'ㄷ', out)
def bones(t):
    """Consonant classes, the same for a Korean spelling of an English word and the word itself."""
    t = t.lower()
    for a, b in (('ough', 'ㅍ'), ('ch', 'ㅊ'), ('sh', 'ㅅ'), ('ph', 'ㅍ'), ('th', 'ㅅ'), ('ck', 'ㅋ'), ('qu', 'ㅋ'), ('x', 'ㅋㅅ')): t = t.replace(a, b)
    t = re.sub('c(?=[eiy])', 'ㅅ', t); t = re.sub('g(?=[ey])', 'ㅈ', t); t = sounds(t)
    k = {'ㄱㄲㅋkgcq': 'k', 'ㄷㄸㅌdt': 't', 'ㅂㅃㅍbpfv': 'p', 'ㅅㅆszㄳ': 's', 'ㅈㅉㅊj': 'j', 'ㄹlr': 'r', 'ㅁm': 'm', 'ㄴn': 'n', 'ㅎh': 'h'}
    return re.sub(r'(.)\1+', r'\1', ''.join(next((v for g, v in k.items() if c in g), '') for c in t))
LETTERS = dict(zip('abcdefghijklmnopqrstuvwxyz', '에이 비 씨 디 이 에프 지 에이치 아이 제이 케이 엘 엠 엔 오 피 큐 알 에스 티 유 브이 더블유 엑스 와이 제트'.split()))
def names(text, heard):
    """English words in one text replaced by the words that stand there in the other, when they can be the same sound."""
    a, b = (re.sub(r'[\W_]+', '', x).lower() for x in (text, heard)); out = ''
    for op, i, j, x, y in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        p, q = a[i:j], b[x:y]
        if op == 'replace' and re.search('[a-z]', p + q) and not re.search('[0-9]', p + q):
            u, v = bones(p), bones(q)
            aloud = [sounds(''.join(LETTERS.get(c, c) for c in z)) for z in (p, q)]
            if difflib.SequenceMatcher(None, u, v, autojunk=False).ratio() >= .55 or not u + v or aloud[0] == aloud[1]: q = p
        out += q
    return a, out
def off(text, heard):
    a, b = names(spoken(text, heard), spoken(heard, text)); more = len(a) != len(b); a, b = sounds(a), sounds(b); row = list(range(len(b) + 1))
    for i, c in enumerate(a, 1):
        last, row[0] = row[0], i
        for j, d in enumerate(b, 1): last, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, last + (c != d))
    return row[-1] + more   # a lost syllable without a consonant, such as 이, is one sound only
def score(text, heard): return round(1 - off(text, heard) / max(1, len(sounds(re.sub(r'[\W_]+', '', text)))), 4)

if __name__ == '__main__':
    same = [('그래픽 메모리 팔 기가바이트 이상을', '그래픽 메모리 8GB 이상을'), ('오 점 팔에는 없어서, 오 점 육에서', '5.8에는 없어서 5.6에서'), ('깃허브는 백메가바이트가 넘는', 'GitHub은 100MB가 넘는'), ('도구가 깃이고, 깃허브는', '도구가 기시고 기터브는'),
            ('체인지스를 볼까요? 컨피그와 세이브드와 인터미디에이트', 'changes를 볼까요 config와 saved와 intermediate'), ('파일이 세 개 있고 두 번', '파일이 3개 있고 2번'), ('매출이 백만 달러', '매출이 100만 달러'), ('푸시 오리진', '푸쉬 오리진'), ('맥 오에스 버전', '맥OS 버전'), ('서드 퍼슨은', '서드 퍼스는'), ('뉴 레포지토리를', 'New Repository를'), ('스무 번 이십사 시간', '20번 24시간'), ('유니티는 씨 샵이라는', '유니티는 C샵이라는'), ('물체끼리 부딪혔는지', '물체끼리 부딪쳤는지'), ('씨 플러스 플러스로도 게임을', 'C++로도 게임을'), ('이름은 마이 머티리얼 투로 하겠습니다', '이름은 MyMaterial2로 하겠습니다'), ('메이크 플로트 포의 엑스에', 'MakeFloat4의 X에'), ('러프의 알파에', 'rough의 알파에'), ('메탈릭 값만 흑백으로', '메탈릭감만 흑백으로'), ('마이 텍스처 머티리얼 원으로', '마이텍스처 머티리얼1으로')]
    wrong = [('내 컴퓨터의 사양은', '맥 컴퓨터의 사양은'), ('씨 플러스 플러스로도', '플러스 플러스로도'), ('있지만, 이 강의는', '있지만 강의는'), ('깃이그노어에는 기록에서', '펌쿠치 그노에는 기록에서'), ('스타터 박스라는', '스타트업 박스라는'), ('오 점 팔에는', '5.6에는'), ('이번 시간에는 여기까지입니다', '두 번씩 시간에 예 마치 시간이네'), ('세이브드와', '세 세이브도와'), ('메이크 플로트 포의 엑스에', 'MakeFloat3의 X에')]
    same.extend([('체력은 스물넷이에요', '체력은 24이에요'),
                 ('십을 십이로 올려 열넷과 열둘이 남아요', '10을 12로 올려 14과 12이 남아요'),
                 ('스물세 발 중 스물셋', '23발 중 23'), ('열한 번과 열하나', '11번과 11')])
    wrong.extend([('체력은 열넷으로 줄죠', '체력은 24으로 줄죠'), ('열둘이 남아요', '14이 남아요')])
    for a, b in same: assert off(a, b) <= 1, (a, b, off(a, b), names(spoken(a, b), spoken(b, a)))
    for a, b in wrong: assert off(a, b) >= 2, (a, b, off(a, b))
    print('ok')
