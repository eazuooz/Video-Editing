"""Text-only equivalences for subtitle alignment; original ASR stays intact."""
import re

def sino_number(match):
    value=int(match.group())
    return number_text(value)

def number_text(value):
    if value==0:return '영'
    if value>=10000:
        result=''
        for power,unit in [(10**12,'조'),(10**8,'억'),(10000,'만')]:
            n,value=divmod(value,power)
            if n:result+=('' if n==1 and power==10000 else number_text(n))+unit
        return result+(number_text(value) if value else '')
    digits='영일이삼사오육칠팔구';result=''
    for power,unit in [(1000,'천'),(100,'백'),(10,'십'),(1,'')]:
        n,value=divmod(value,power)
        if n:result+=('' if n==1 and power>1 else digits[n])+unit
    return result

def alignment_equivalences(text):
    text=text.lower().replace('%','퍼센트')
    text=re.sub(r'(?<=\d)\s*,\s*(?=\d{3}(?:\D|$))','',text)
    text=re.sub(r'\d+',sino_number,text)
    for latin,korean in [('rs','알에스'),('mg','엠지'),('ip','아이피'),('pc','피시')]:
        text=re.sub(r'(?<![a-z])'+latin+r'(?![a-z])',korean,text)
    text=re.sub(r'[^가-힣a-z0-9]','',text)
    # The recognizer drops the glide in this proper name. Keep raw ASR and
    # listening flags intact; this equivalence only positions canonical captions.
    for alternate,canonical in [('쉐이프','셰이프'),('덴디','댄디'),('네오이즈','네오위즈')]:
        text=text.replace(alternate,canonical)
    # Native and Sino-Korean counters express the same verified quantities.
    for native,sino in [('열네편','십사편'),('네편','사편'),('열편','십편'),('아홉편','구편'),('여덟편','팔편'),('다섯명','오명'),('두명','이명'),('네명','사명'),('세사람','삼사람'),('여섯프로젝트','육프로젝트'),('세프로젝트','삼프로젝트')]:
        text=text.replace(native,sino)
    return text


def join_numeric_asr_chunks(words):
    """Whisper may split '14,600' into '14' and ',600'; retain raw input."""
    merged=[]
    for word in words:
        current={'text':word['text'],'timestamp':list(word['timestamp'])}
        if merged and re.search(r'\d\s*$',merged[-1]['text']) and re.match(r'^\s*,\s*\d{3}(?:\D|$)',current['text']):
            merged[-1]['text']=merged[-1]['text'].rstrip()+current['text'].strip()
            merged[-1]['timestamp'][1]=current['timestamp'][1]
        else:merged.append(current)
    return merged
