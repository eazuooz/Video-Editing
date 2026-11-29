"""Exact recorded spelling decisions; retain all original ASR times/results."""
from pathlib import Path
import copy,re
from make_approved_voice_v2 import read,sha
def norm(s):return re.sub('[^가-힣a-z0-9]','',s.lower())
def validate_spelling_evidence(c):
    p=Path(c['evidence']);assert sha(p)==c['evidenceSha256'];q=read(p)
    before=norm(c['recognized']);after=norm(c['caption']);kind=c.get('reviewKind')
    if kind=='number-format':
        assert (c['recognized'],c['caption']) in [('2024년','이천이십사 년'),('1','일'),('.07','점 영 칠')]
        assert c['recognized'] in q['recognized'];return
    assert q.get('wholeTakeRerun') is False and q['sourceSha256']==c['sourceSha256']
    actual=norm(q['recognized']);expected=norm(q['expected'])
    if kind=='independent-context-match':
        assert actual==expected and after in actual;return
    if kind=='possessive-orthography':
        assert before[:-1]==after[:-1] and {before[-1],after[-1]}=={'의','에'}
    elif kind=='homophone-orthography':
        assert (before,after)==('집습니다','짚습니다')
    else:raise ValueError('Unreviewed spelling decision')
    assert actual.count(before)==1 and actual.replace(before,after,1)==expected

def apply_reviews(episode,root,reviews,lock,spelling):
    corrected=copy.deepcopy(reviews)
    for i,q in enumerate(corrected):
        original=reviews[i];p=root/'voice-qa-source'/f'{episode}-{i}.json'
        for c in spelling.get(str(i),[]):
            assert c['sourceAsrSha256']==sha(p)
            j=c['wordIndex'];word=q['timestamped'][j]
            assert word['text'].strip()==c['recognized'] and word['end']>word['start']
            assert c['sourceSha256']==q['sha256'];validate_spelling_evidence(c)
            word['text']=c['caption']
        q['recognized']=' '.join(w['text'] for w in q['timestamped'])
        assert norm(q['recognized'])==norm(lock['narrationKo'][i]),(episode,i,original['recognized'])
    return corrected
