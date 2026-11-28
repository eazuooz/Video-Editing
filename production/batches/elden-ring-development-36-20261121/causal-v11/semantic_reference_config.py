"""Resolve authored phrase cues to complete, positive ASR word boundaries."""
import re
from pathlib import Path
from prepare_reference_edit import HERE,WORK,read,sha,norm,validate_spelling

class Words:
    def __init__(self,n,key=None,spelling=None):
        self.n=n;self.lock=HERE/'locked'/f'{key or n}.json';self.script=read(self.lock)['narrationKo']
        root=WORK/'voice'/n/sha(self.lock)[:12]
        self.qa=[read(root/'voice-qa-source'/f'{n}-{i}.json') for i in range(len(self.script))]
        self.spelling=spelling or {};self.parts=[]
        for i,q in enumerate(self.qa):
            parts=[norm(w['text']) for w in q['timestamped']]
            for j,word in enumerate(q['timestamped']):
                recognized=word['text'].strip()
                caption=re.sub(r'^Elden', '엘든', recognized, flags=re.I)
                caption=re.sub(r'^Ring', '링', caption, flags=re.I)
                if caption!=recognized:
                    self.spelling.setdefault(str(i),[]).append(dict(wordIndex=j,recognized=recognized,caption=caption,reason='Official title transliteration; unchanged whole-word timing.'))
            for change in self.spelling.get(str(i),[]):
                assert q['timestamped'][change['wordIndex']]['text'].strip()==change['recognized']
                validate_spelling(change)
                parts[change['wordIndex']]=norm(change['caption'])
            assert ''.join(parts)==norm(self.script[i]),(n,i,q['recognized'])
            self.parts.append(parts)

    def phrase(self,t,phrase,which='start'):
        wanted=norm(phrase);matches=[];parts=self.parts[t]
        for a in range(len(parts)):
            for b in range(a,len(parts)):
                found=''.join(parts[a:b+1])
                if found==wanted:matches.append((a,b))
                if len(found)>=len(wanted):break
        assert len(matches)==1,(self.n,t,phrase,matches)
        a,b=matches[0];index=a if which=='start' else b
        word=self.qa[t]['timestamped'][index];assert word['end']>word['start']
        return [t,index,which]

    def anchor(self,t,phrase,progress,which='start'):
        return dict(wordEdge=self.phrase(t,phrase,which),progress=progress)

    def clauses(self):
        # Captions may split at complete words; no proportional timing inside a word.
        rows=[]
        for q,parts in zip(self.qa,self.parts):
            ends=[];count=0
            for j,(word,part) in enumerate(zip(q['timestamped'],parts)):
                count+=len(part)
                if re.search(r'[.!?,]$',word['text'].strip()) or count>=15 or j==len(parts)-1:
                    ends.append(j);count=0
            rows.append(ends)
        return rows

def independent(n,key,filename):
    return str(WORK/'voice'/n/sha(HERE/'locked'/f'{key}.json')[:12]/'independent-context'/sha(HERE/filename)[:12]/'review.json')
