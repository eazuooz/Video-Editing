"""Text-only equivalences for subtitle alignment; original ASR stays intact."""
import re

def sino_number(match):
    value=int(match.group())
    if value==0:return '영'
    assert value<10000,value
    digits='영일이삼사오육칠팔구';result=''
    for power,unit in [(1000,'천'),(100,'백'),(10,'십'),(1,'')]:
        n,value=divmod(value,power)
        if n:result+=('' if n==1 and power>1 else digits[n])+unit
    return result

def alignment_equivalences(text):
    text=text.lower().replace('%','퍼센트')
    text=re.sub(r'\d+',sino_number,text)
    for latin,korean in [('rs','알에스'),('mg','엠지'),('ip','아이피'),('pc','피시')]:
        text=re.sub(r'\b'+latin+r'\b',korean,text)
    text=re.sub(r'[^가-힣a-z0-9]','',text)
    # The recognizer drops the glide in this proper name. Keep raw ASR and
    # listening flags intact; this equivalence only positions canonical captions.
    for alternate,canonical in [('쉐이프','셰이프'),('덴디','댄디'),('네오이즈','네오위즈')]:
        text=text.replace(alternate,canonical)
    # Native and Sino-Korean counters express the same verified quantities.
    for native,sino in [('열네편','십사편'),('네편','사편'),('열편','십편'),('여섯프로젝트','육프로젝트'),('세프로젝트','삼프로젝트')]:
        text=text.replace(native,sino)
    return text
