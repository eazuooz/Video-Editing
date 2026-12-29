"""Digits as they are read in Korean, so that recognised text ("2026", "22살", "20%") can be compared with the spoken script letter by letter."""
import re
N, U = ['', '일', '이', '삼', '사', '오', '육', '칠', '팔', '구'], ['', '십', '백', '천']
ONE, TEN = ['', '한', '두', '세', '네', '다섯', '여섯', '일곱', '여덟', '아홉'], ['', '열', '스물', '서른', '마흔', '쉰', '예순', '일흔', '여든', '아흔']
def group(n): return ''.join((N[d] if d > 1 or not i else '') + U[i] if d else '' for i, d in reversed(list(enumerate(int(c) for c in reversed(str(n))))))
def sino(n): return (group(n // 10000) if n // 10000 > 1 else '') + '만' + group(n % 10000) if n >= 10000 else group(n) or '영'
def native(n): return '스무' if n == 20 else TEN[n // 10] + ONE[n % 10]
def spell(t):
    t = t.replace(',', ''); t = re.sub(r'(\d+)(?=\s*(살|달|개|가지|시간|석))', lambda m: native(int(m[1])) if 0 < int(m[1]) < 100 else sino(int(m[1])), t)
    t = re.sub(r'\d+', lambda m: sino(int(m[0])), t); return t.replace('%', '퍼센트').replace('PMF', '피엠에프').replace('MMF', '엠엠에프')
