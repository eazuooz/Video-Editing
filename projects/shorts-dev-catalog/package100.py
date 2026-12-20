"""Local player for the complete BeamNG.drive cut. Staging does not add a card."""
import html
import shutil
import subprocess
import sys
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path
from PIL import Image
import edit100_v3 as e
import verify100 as verify
import timing100 as clock
from series import D, O, P, Q, read, refs, reserve, sha, source, store
from run_remaining import sibling_exists, scope_check

FOLDER=O/'100'
ROOT=Q/'100'
METHOD=P/'probe_catalog.cjs'
SHORT={2:'Watch this mail van.',7:'At all four wheels,',8:'measure the gap to the ground.',14:'Compress it more. It pushes up harder.',
       27:'It rises as its centre crosses.',28:'Can height alone reveal slip?',
       34:'That’s 2 m of wheel slip.',46:'At the same tilt,',47:'we tripled the force righting the van.',
       53:'Place points with mass on the car body.',70:'track gaps between points on the body.',
       59:'The sidewall can flex.',67:'We just measured four gaps',68:'to show the van tilt.'}
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths=[]
    def handle_starttag(self,tag,attrs):
        for name,value in attrs:
            if name in ('href','src','poster'):
                assert value.startswith('file:///')
                self.paths.append(Path(urllib.parse.unquote(urllib.parse.urlparse(value).path).lstrip('/')))

def proof(path,data):
    if not path.exists(): store(path,data)
    assert read(path)==data

def safe():
    if not __debug__ or sibling_exists(100): raise ValueError('Check production scope')
    if not (P/'delivery/100.json').exists(): assert 100 in scope_check(read(O/'status.json'))

def english():
    source_file=e.dest/'en.srt'
    entries=source_file.read_text('utf8').strip().split('\n\n')
    corrections={}
    for i,(row,c) in enumerate(zip(entries,e.split(),strict=True),1):
        first,timecode,text=row.splitlines()
        assert first==str(i) and timecode==e.stamp(c['start'])+' --> '+e.stamp(c['end'])
        assert text==c['en']==e.plan['lines'][i-1]['en']
        if i in SHORT:
            text=SHORT[i]
            corrections[str(i)]=text
            entries[i-1]='\n'.join((first,timecode,text))
        assert len(text)*60<=18*(c['end']-c['start']) and len(text)<=42,(i,text)
    dest=e.qa/'en-checked.srt'
    data=('\n\n'.join(entries)+'\n').encode()
    if not dest.exists():
        with dest.open('xb') as stream:stream.write(data)
    assert dest.read_bytes()==data
    proof(e.qa/'en-recheck.json',dict(sourcePlan=e.h,pre=sha(source_file),post=sha(dest),
          corrections=corrections,tested=len(entries),changedTiming=False,changeSource=sha(Path(__file__))))
    return dest

def check_master():
    safe()
    e.configure()
    encoded=verify.validate_encoded()
    qa=e.qa
    gate=read(e.GATE)
    assembly=read(P/'trials/100-assembly-source-v3.json')
    assert gate['reviewed']==assembly['reviewed']==list(range(1,71))
    assert assembly['plan']==e.h and assembly['voice']==gate['voice']==e.pins['voice']
    assert assembly['voiceGate']==sha(e.GATE) and gate['listened'] and gate['acceptedRaw'] and not gate['holds']
    assert assembly['rawSamples']==sum(c['samples'] for c in e.cues)==gate['samples']
    assert sha(ROOT/'pilot.json')==read(P/'trials/100.json')['pilotSha']
    for key in ('capture','timing','panels','grid'):
        evidence=assembly[key]
        assert sha(ROOT/evidence['path'])==evidence['sha256']
        if key!='grid':assert e.pins[key]==evidence['sha256']
    grid=read(ROOT/assembly['grid']['path'])
    assert assembly['patch']==e.pins['patch'] and assembly['cropSource']==sha(P/'framing100.py')
    assert assembly['gridSource']==sha(P/'assist100.py')
    assert grid['driver']==sha(P/'review100_v3.py') and all(sha(qa/k)==v for k,v in grid['sheets'].items())
    assert {i for i,f in grid['samples']}==set(range(1,71))
    assert [row['source'] for row in read(qa/'levels.json')['items']]==[c['sha256'] for c in e.cues]
    frames=e.timeline['frames']
    assert frames==assembly['frames']==e.engine['shown']+len(e.game['frames']) and frames<=10800
    assert e.timeline['nativeImages']==len(e.engine['hashes'])==3242 and len(e.engine['identicalPilots'])==221
    assert sha(Path(e.engine['folder'])/'trace.csv')==e.engine['trace']
    assert sha(P/'rush100.py')==e.game['impl'] and e.game['decision']['originalAudio'] is False
    checked=read(qa/'validation.json')
    assert checked['encodedSha']==sha(qa/'encoded.json') and not checked['userApproved']
    assert set(checked['files'])==verify.ENCODED|verify.EXTRAS
    assert all(sha(e.dest/name)==digest for name,digest in checked['files'].items())
    assert all(checked['files'][name]==digest for name,digest in encoded['files'].items())
    assert checked['metadata']['cover']==checked['files']['cover.jpg'] and checked['metadata']['shot']=='G1'
    with Image.open(e.dest/'cover.jpg') as cover:cover.load();assert cover.size==(1080,1920)
    for token in ('ko','en'):
        assert (e.dest/f'title.{token}.txt').read_text('utf8').count('#')==5
        text=(e.dest/f'description.{token}.txt').read_text('utf8')
        assert text.rstrip().endswith(verify.MUSIC_URL)
        assert all(text.splitlines().count(url)==1 for url in e.plan['docs'])
        assert text.count(source('B45')['url'])==text.count(read(P/'trials/100-lead.json')['url'])==1
    for name in verify.MOVIES:
        path=qa/(name+'-audit.json')
        doc=read(path)
        assert checked[name]==sha(path) and doc['verifier']==sha(P/'verify100.py')
        assert doc['file']==checked['files'][name+'.mp4'] and doc['decodedAudio']==checked['audio']
        assert doc['frames']==frames and doc['width']==1080 and doc['height']==1920 and doc['fps']==60
        assert doc['sheet']==sha(qa/(name+'-decoded.jpg')) and len(doc['checks'])==210
        assert not doc['captionMismatch'] and all(x<z for x,z in zip(doc['anchorMax'],(6,10,6),strict=True))
        assert doc['motionFrames']==doc['sectionFramesChecked']==e.engine['shown']==doc['projectedSamples']
        assert doc['colorSamples']==6*e.engine['shown'] and len(doc['landmarks'])==62
        assert doc['gameSamples']==816 and doc['gameFrames']==1632
        assert len(doc['panels'])==140 and all(row['maxError']<13 and row['minCorrelation']>.94 for row in doc['panels'].values())
        assert doc['sideFrames']=={str(c['id']):c['count'] for c in e.cues if 'views' in c}
        verify.check_passages(lambda i:doc['landmarks'][str(i)]['measurement'])
    audit=read(qa/'mix-readback/audit.json')
    assert audit['method']==sha(P/'mix100.py') and audit['plan']==e.h
    assert audit['audio']==sha(e.media/'master.m4a') and audit['copy']==sha(qa/'listen-24k.wav')
    assert all(sha(qa/'mix-readback'/k)==v for k,v in audit['files'].items())
    assert all(sha(qa/'mix-readback/chunks'/(x['scene']+'-scene.wav'))==x['audio'] for x in audit['records'])
    assert len(audit['records'])==70 and audit['records'][-1]['frames'][-1]==frames
    continuity=read(qa/'continuity.json')
    assert continuity['mix']==sha(qa/'mix-readback/audit.json') and continuity['driver']==sha(P/'continuity100.py')
    assert len(continuity['joins'])==69 and len(continuity['readings'])==70
    comparison=read(qa/'compare.json')
    assert comparison['impl']==sha(P/'contrast100.py') and comparison['sheet']==sha(qa/'compare.jpg')
    assert comparison['result']==checked['files']['captioned.mp4']
    assert comparison['original']=={'B45':sha(refs/source('B45')['local'])}
    assert comparison['cut']==e.game['decision']
    origin=read(P/'trials/100-reference-listening.json')
    assert origin['survey']==sha(ROOT/'reference-survey.json') and origin['fullAudioReviewedByAssistant']
    rows=comparison['referenceMap']
    assert len(rows)==14 and sum((r['cues'] for r in rows),[])==list(range(1,71))
    for j,(item,text) in enumerate(zip(rows,e.plan['refmap']['B45'],strict=True)):
        assert item['source']=='B45' and item['ref']==origin['edges']['B45'][j:j+2]
        assert item['note']==origin['timing']['B45'][j] and text.endswith(item['note']+' → '+item['extension'])
        for i,cut in zip(item['cues'],item['cutFrames'],strict=True):
            c=e.cues[i-1]
            assert cut==[c['start'],c['start']+c['count']]
    assert len(comparison['sourceWindows'])==8
    for i,win in enumerate(comparison['sourceWindows'],1):
        assert win['window']==f'G{i}' and win['scale']=='1/1000'
        pts=[r['sourcePts'] for r in e.game['frames'] if win['first']<=r['frame']<=win['last']]
        assert (pts[0],pts[-1])==(win['firstPts'],win['lastPts'])==(win['startMs'],win['lastMs'])
        clock.validate(e.plan['gameShots'][win['window']]['cuts'][0]['pts'],pts)
    return checked

def stage(checked):
    assert checked==read(e.qa/'validation.json')
    english_file=english()
    files={**checked['files'],'en.srt':sha(english_file)}
    FOLDER.mkdir(exist_ok=True)
    for name,digest in files.items():
        src=english_file if name=='en.srt' else e.dest/name
        path=FOLDER/name
        if not path.exists():
            with path.open('xb') as stream, src.open('rb') as infile:
                shutil.copyfileobj(infile,stream)
        assert sha(path)==digest
    page=('<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
          '<title>빔엔지 드라이브 · 로컬 검수</title><style>body{background:#101d32;color:white;text-align:center;font:16px Malgun Gothic}'
          'a{display:inline-block;color:#79e3ce;padding:6px}video{height:70vh;max-width:96vw}</style><body><h2>'+
          html.escape(e.plan['title'])+'</h2><video preload="metadata" controls src="'+(FOLDER/'captioned.mp4').as_uri()+
          '" poster="'+(FOLDER/'cover.jpg').as_uri()+'"></video><p>'+format(e.timeline['frames']/60,'.3f').rstrip('0').rstrip('.')+
          '초 · 로컬 검수용</p>')
    for name in files:
        page+='<a href="'+(FOLDER/name).as_uri()+'">'+html.escape(name)+'</a> '
    doc=FOLDER/'player.html'
    data=(page+'</body></html>').encode()
    if not doc.exists():
        with doc.open('xb') as stream:stream.write(data)
    assert doc.read_bytes()==data
    parsed=Links();parsed.feed(page)
    assert {p.name for p in parsed.paths}==set(files)
    assert all(p.parent==FOLDER and sha(p)==files[p.name] for p in parsed.paths)
    return dict(files,**{'player.html':sha(doc)})

def playback(mode):
    assert mode in ('player','board','continuous')
    doc=check_master()
    if mode=='player':stage(doc)
    else:assert 100 in read(O/'status.json')['newReady'] and 'id="e100"' in (O/'review.html').read_text('utf8')
    key=e.qa.name.removeprefix('edition-')
    page=FOLDER/'player.html' if mode=='player' else O/'review.html'
    suffix='' if mode=='player' else '-'+sha(page)[:16]
    result=e.qa/(mode+suffix+'-playback.json')
    if not result.exists():
        subprocess.run(['node',METHOD,D,mode,'100',key,sha(e.qa/'validation.json')],check=True,timeout=290)
    record=read(result)
    assert record['sha']==doc['files']['captioned.mp4']==sha(FOLDER/'captioned.mp4')
    assert record['source']==sha(page) and record['method']==sha(METHOD)
    assert record['mode']==mode and record['rate']==1 and record['audioBytes']>0 and record['ended']
    assert record['validation']==sha(e.qa/'validation.json') and record['outputMuted']
    print(mode,sha(result))
    return record

if __name__=='__main__':
    with reserve('review-100'):playback(sys.argv[1])
