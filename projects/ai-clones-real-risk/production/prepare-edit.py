"""Align canonical captions and explanation reveals to the measured whole voice."""
from pathlib import Path
from difflib import SequenceMatcher
import hashlib,json,math,re,sys
from PIL import ImageFont
R=Path(__file__).resolve().parents[3];P=R/'projects/ai-clones-real-risk';L=P/'production/local';O=L/'edit';O.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(R/'qwen3-tts'))
import align_project_subtitles as align
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=read(P/'project.json');N=R/m['tts']['outputDir'];stem=m['tts']['filenameStem']
timing=read(N/f'{stem}.timing.json');asr=read(L/'qa/source-asr.timestamps.json')
wav=N/f'{stem}.wav';assert sha(wav)==asr['audio_sha256'],'ASR is not from current voice'
ko=read(P/'script/narration.ko.json');en=read(P/'script/narration.en.json');spoken=read(P/'script/narration.spoken-ko.json')
aliases=read(P/'script/pronunciation.json')['aliases']
def norm(s):
 for a,b in sorted(aliases.items(),key=lambda x:len(x[0]),reverse=True):s=re.sub(re.escape(a),lambda _:b,s,flags=re.I)
 return re.sub(r'[^가-힣a-z0-9]','',s.lower())
align.normalized=norm
def stamp(sec,ass=False):
 scale=100 if ass else 1000;t=round(sec*scale);h,t=divmod(t,3600*scale);mi,t=divmod(t,60*scale);s,sub=divmod(t,scale)
 return f'{h}:{mi:02}:{s:02}.{sub:02}' if ass else f'{h:02}:{mi:02}:{s:02},{sub:03}'
font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',48)
def clauses(line):
 words=line.split();result=[];chunk=[]
 for w in words:
  proposed=' '.join(chunk+[w])
  if chunk and (len(chunk)>=8 or font.getlength(proposed)>1420):result.append(' '.join(chunk));chunk=[]
  chunk.append(w)
  if w.endswith(('.', '?', '!', ',', ';')) and len(chunk)>=2:result.append(' '.join(chunk));chunk=[]
 if chunk:
  if result and len(chunk)==1 and font.getlength(result[-1]+' '+chunk[0])<1450:result[-1]+=' '+chunk[0]
  else:result.append(' '.join(chunk))
 for i in range(1,len(result)):
  if len(result[i].split())==1:
   prior=result[i-1].split();assert len(prior)>=3
   result[i-1]=' '.join(prior[:-1]);result[i]=prior[-1]+' '+result[i]
 assert norm(' '.join(result))==norm(line)
 return result
def wrap(s):
 if font.getlength(s)<=1570:return s
 words=s.split();i=min(range(1,len(words)),key=lambda i:abs(font.getlength(' '.join(words[:i]))-font.getlength(' '.join(words[i:]))))
 out=' '.join(words[:i])+'\n'+' '.join(words[i:]);assert all(font.getlength(x)<=1570 for x in out.splitlines());return out
rows=[];mapping=[];scene_maps=[];offset=0
for scene,eng,voice in zip(ko['scenes'],en['scenes'],spoken['scenes']):
 entries=[x for x in timing['entries'] if x['scene_id']==scene['id']]
 scene_map={'id':scene['id'],'normalizedText':'','starts':[],'ends':[],'origin':entries[0]['start']}
 for line,english,vline,e in zip(scene['lines'],eng['lines'],voice['lines'],entries):
  assert norm(line)==norm(vline)
  words=[w for w in asr['chunks'] if w['timestamp'][0] is not None and w['timestamp'][1] is not None and e['start']-.2 <= (w['timestamp'][0]+w['timestamp'][1])/2 <= e['end']+.2]
  # Whisper transcribed the spoken game title as English 'Way to many PC'.
  # Use its unchanged four word boundaries for the known title; preserve raw
  # recognition in the comparison record. This is alignment, not listening QA.
  raw_words=words
  if scene['id']=='07' and e['index']==13:
   replacements={'Way':'웨이','to':'투','many':'매니','PC는':'피시는'}
   words=[dict(w,text=replacements.get(w['text'].strip(),w['text']))
          if 219.0 <= w['timestamp'][0] <= 220.0 else w for w in words]
  starts,ends,coverage=align.align_characters(vline,words,timing['duration_seconds'])
  parts=clauses(line);translated=align.partition_fixed(english,48,len(parts))
  at=0;ids=[]
  for a,b in zip(parts,translated):
   n=len(norm(a));begin=float(starts[at])+2;end=float(ends[at+n-1])+2
   if rows:begin=max(begin,rows[-1]['end'])
   assert end>begin,(scene['id'],a,begin,end)
   rows.append({'id':len(rows)+1,'scene':scene['id'],'paragraph':e['index'],'start':begin,'end':end,'ko':wrap(a),'en':'\n'.join(align.wrapped_lines(b,48))});ids.append(len(rows));at+=n
  assert at==len(norm(line))
  mapping.append({'paragraph':e['index'],'scene':scene['id'],'matchingCharacterCoverage':coverage,'ko':line,'en':english,'asr':' '.join(w['text'] for w in raw_words),'alignmentAsr':' '.join(w['text'] for w in words),'cues':ids})
  scene_map['normalizedText']+=norm(vline);scene_map['starts']+=starts.tolist();scene_map['ends']+=ends.tolist()
 scene_maps.append(scene_map)
for lang in ['ko','en']:
 (O/f'captions.{lang}.srt').write_text('\n\n'.join(f"{r['id']}\n{stamp(r['start'])} --> {stamp(r['end'])}\n{r[lang]}" for r in rows)+'\n',encoding='utf-8')
header='''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Malgun Gothic,48,&H00090B08,&H00090B08,&H00181B16,&H00323C07,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
keywords=[('IL2CPP','term'),('PCK','term'),('네이티브 코드','term'),('중간 코드','term'),('위시리스트','term'),('암호화','term'),('배포 파일','term'),('복제','problem'),('혼동','problem'),('피드백','result'),('완성','result')]
colors={'term':'&H00666B0B','result':'&H00377F1A','problem':'&H001823B4'};events=[]
for r in rows:
 s=r['ko'];styled=s;r['emphasis']=None
 for word,role in keywords:
  if word in s:
   styled=s.replace(word,'{\\c'+colors[role]+'\\b1}'+word+'{\\c&H00090B08\\b0}',1);r['emphasis']={'span':word,'role':role};break
 lines=s.splitlines();w=math.ceil(max(font.getlength(x) for x in lines))+44;h=len(lines)*62+22;x=960-w//2;y=970-h//2;a=stamp(r['start'],True);b=stamp(r['end'],True)
 r['box']={'x':x,'y':y,'w':w,'h':h}
 events.append(f'Dialogue: 0,{a},{b},Default,,0,0,0,,{{\\an7\\pos({x+14},{y+14})\\p1\\bord0\\shad0\\1c&H323C07&}}m 0 0 l {w} 0 {w} {h} 0 {h}')
 events.append(f'Dialogue: 1,{a},{b},Default,,0,0,0,,{{\\an7\\pos({x},{y})\\p1\\bord3\\shad0\\1c&HFFFFFF&\\3c&H181B16&}}m 0 0 l {w} 0 {w} {h} 0 {h}')
 events.append(f'Dialogue: 2,{a},{b},Default,,0,0,0,,{{\\an5\\pos(960,970)\\bord0\\shad0}}'+styled.replace('\n',r'\N'))
(O/'captions.ko.ass').write_text(header+'\n'.join(events)+'\n',encoding='utf-8')
save(O/'caption-layout.json',{'style':'boxed-white-forest-v1','cueRule':'caption-clause-keyword-v1','rows':rows,'sourceAudioSha256':sha(wav),'wholeAsrSha256':sha(L/'qa/source-asr.timestamps.json')})
save(O/'speech-map.json',{'scenes':scene_maps})
save(L/'qa/source-script-comparison.json',{'sourceAudioSha256':sha(wav),'sourceAsrSha256':sha(L/'qa/source-asr.timestamps.json'),'paragraphs':mapping,'fullTextComparisonRequired':True,'humanListening':False})
m['paths'].update(narration=wav.relative_to(R).as_posix(),captionsKo=(O/'captions.ko.srt').relative_to(R).as_posix(),captionsEn=(O/'captions.en.srt').relative_to(R).as_posix());save(P/'project.json',m)
print(json.dumps({'captions':len(rows),'paragraphs':len(mapping),'minMatch':min(x['matchingCharacterCoverage'] for x in mapping)},ensure_ascii=False))
