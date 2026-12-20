"""An attic shadow and a running sum. Point at what is visible before the change."""
from pathlib import Path
import shutil
import sys
import time

from PIL import Image, ImageChops

import assembly106 as assembly
import assembly110 as earlier
import catalog_edit as cut
import edit110 as base
from edit110 import N, TITLE, GATE, REACTIONS, SHORT, material, samples
from series import P, Q, W, disk, guard, read, reserve, sha

SCRIPTS = (*base.SCRIPTS,'focus110.py','test_focus110.py')
FIRST = Q/'110/edition-67351a6b9b83a4f7e29e'
INSPECTION = '5c345b9f57029d15b3ff2301b1528d9b8c974279e0e83260c7b532835f409085'
QUESTIONS = {
    14:'6 m를 0.5 m씩 나누면 몇 칸일까요?',
    18:'노란 점은 모두 몇 개일까요?',
    22:'노란 막대가 하나씩 켜져요',
    26:'가운데 줄에 남은 노란 점은?',
    37:'창이 사라질 때 양쪽을 보세요',
    48:'칸이 크면 이 그늘은 어떻게 될까요?',
}

def label(c,sub):
    i=c['id']
    if i not in QUESTIONS:
        return base.label(c,sub)
    return cut.label(TITLE,QUESTIONS[i],sub['ko'],base.BREAKS.get(i),REACTIONS.get(i))


def inputs():
    script,job,capture,panels,pins=base.inputs()
    assert sha(FIRST/'inputs.json')=='c59382e404223ee23f0468204d3ef427758bde1668e808686c349611d3c50f79'
    assert pins==read(FIRST/'inputs.json') and sha(FIRST/'inspection.json')==INSPECTION
    sources=cut.check_sources(N,SCRIPTS)
    return script,job,capture,panels,dict(pins,sources=sources,previousInspection=INSPECTION)


def transfer(src,dst,digest):
    if sha(src)!=digest:
        raise ValueError('Changed source '+src.name)
    if not dst.exists():
        with src.open('rb') as f,dst.open('xb') as out:
            shutil.copyfileobj(f,out)
    if sha(dst)!=digest:
        raise ValueError('Conflicting file '+dst.name)


def verify_change(old,new,i):
    box=ImageChops.difference(old,new).getbbox()
    if i in QUESTIONS:
        if not box or box[1]<300 or box[3]>393:
            raise ValueError('Question region changed incorrectly')
    elif box:
        raise ValueError('Unrelated frame changed')


def prepare():
    disk()
    old=cut.Edition(base)
    assert old.qa==FIRST and not (FIRST/'encoded.json').exists()
    old.preview_check()
    levels=old.verify_mix()
    inspection=old.check_inspection()
    current=cut.Edition(sys.modules[__name__])
    assert current.qa!=old.qa and not (current.qa/'encoded.json').exists()
    segs=current.captions()
    assert segs==read(FIRST/'subtitles.json') and current.timeline==old.timeline
    with reserve('preview-110-focus'):
        if not (current.qa/'preview.json').exists():
            current.pilot(segs)
            cut.once(current.qa/'preview.json',dict(images={f.name:sha(f) for f in sorted(current.qa.glob('*.png'))},
                sheet=sha(current.qa/'proof.jpg'),inputs=sha(current.qa/'inputs.json'),
                english=sha(current.qa/'english.json'),subtitles=sha(current.qa/'subtitles.json')))
        current.preview_check()
        for i in range(len(segs)):
            file=f'check-{i:02}.png'
            with Image.open(old.qa/file) as a,Image.open(current.qa/file) as b:
                verify_change(a,b,i+1)
        for name,k in [('master.m4a','aac'),('mix.wav','mix'),('voice.wav','voice')]:
            transfer(old.media/name,current.media/name,levels[k])
        cut.once(current.qa/'levels.json',levels)
        assert current.verify_mix()==old.verify_mix()
        # The contact sheets contain only material() panels. No headings or subtitles.
        assert material is base.material and samples is base.samples
        for file,digest in inspection['sheets'].items():
            transfer(FIRST/file,current.qa/file,digest)
        cut.once(current.qa/'inspection.json',dict(inspection,inputs=sha(current.qa/'inputs.json'),
            preview=sha(current.qa/'preview.json'),previousInspection=INSPECTION))
        current.check_inspection()
        current.unchanged()
        print('Reviewed regions',sorted(QUESTIONS),current.qa,sha(current.qa/'inspection.json'),flush=True)


def once(pin):
    g=guard()
    ticket=g.SingleWorker(path=W/'focus110-wait.json')
    ticket.acquire()
    try:
        while assembly.base.permitted(g) and sha(Path(__file__))==pin:
            if (not earlier.WAIT.exists() and not any(W.glob('*106*-wait.json'))
                    and not assembly.WAIT.exists() and assembly.clear(g)):
                worker=g.SingleWorker(path=assembly.ACTIVE)
                worker.acquire()
                try:
                    if assembly.clear(g,True):
                        return prepare()
                finally:
                    worker.close()
            time.sleep(10)
    finally:
        ticket.close()


if __name__=='__main__':
    if not sys.argv[1:]:
        print('Question revision',sha(Path(__file__)),sorted(QUESTIONS))
    elif sys.argv[1:]==['--prepare',sha(Path(__file__))]:
        once(sys.argv[2])
    elif sys.argv[1:]==['encode']:
        cut.Edition(sys.modules[__name__]).main('encode')
    else:
        raise SystemExit('Use --prepare with the source hash or encode after preview review.')
