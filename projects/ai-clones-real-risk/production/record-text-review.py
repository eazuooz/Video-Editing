"""Record the editorial comparison actually read for this delivery."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[3];P=R/'projects/ai-clones-real-risk';Q=P/'production/local/qa'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
report={'sourceFullTextReviewed':True,'finalFullTextReviewed':True,
 'scope':'All31 expected paragraphs and all31 complete source/final ASR paragraphs directly read; final ending contains no extra recognized speech.',
 'method':'Direct full-text comparison, then individual timestamp differences; no inference of human listening.',
 'sourceAudioSha256':json.loads((Q/'source-complete-comparison.json').read_text(encoding='utf-8'))['audioSha256'],
 'finalMixSha256':json.loads((Q/'final-complete-comparison.json').read_text(encoding='utf-8'))['audioSha256'],
 'sourceComparisonSha256':sha(Q/'source-complete-comparison.json'),
 'finalComparisonSha256':sha(Q/'final-complete-comparison.json'),
 'missingOrRepeatedSentencesFound':False,'inventedGreetingsOrEndingSpeechFound':False,
 'alignmentNotes':[{'paragraph':13,'raw':'Way to many PC / way too many pc','canonical':'Way Too Many Fish!','spoken':'웨이 투 매니 피시','action':'Four existing source word boundaries normalized only for caption alignment. Raw ASR and actual PCM preserved.'},
 {'paragraph':1,'action':'Final ASR aligned its first word across preceding branding music; complete first-window transcript contains the word. Included the original word rather than treating it as omitted.'}],
 'pronunciationListeningPending':[{'paragraph':9,'time':147.2,'expected':'데스크톱 캣 카페','recognized':'데스크터 캣 카페'},
 {'paragraph':24,'time':418.9,'expected':'언리얼','recognized':'얼리얼'}],
 'otherDifferences':'Spacing/punctuation, Korean 의/에, 분류에서/분류해서, and C#/C샵 spelling. Meaning and complete explanation retained; pronunciation awaits listening.',
 'translation':'All31 Korean/English paragraphs read during script review; all canonical words retained in216 matching timed cues.',
 'humanListening':False,'status':'full-text-review-complete; final-pronunciation-listening-pending'}
(Q/'text-review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Recorded complete source and final text review, not human listening')
