"""Resume the six byte-exact JSON records left before starting the first 130 mix."""
from pathlib import Path
import assembly130 as a
from assembly130 import require,sha,encode

PIN='4b7b765fd71420889ae1936b6338abf0250544f886b0948380ed81ee5d7c1db7'


def recover():
    b=a.inputs()
    pin,meta,job,rows,pcm,qa,folder,dest=b
    require(pin==PIN and not folder.exists() and not dest.exists(),'Review existing outputs')
    sub,en=a.captions(job)
    voice,audit,edits,_=a.cut130.selected()
    prior=dict(inputs=meta,subtitles=sub,english=en,timeline=job,selected=voice,audit=audit)
    # JSON number spellings are arrays on disk and Python tuples in DIGITS.
    # Compare the serialized bytes, including every original time and word.
    def fresh():
        require(set(qa.iterdir())=={qa/(name+'.json') for name in prior} and
                all((qa/(k+'.json')).read_bytes()==encode(v) for k,v in prior.items()) and
                sha(qa/'audit.json')==job['audit'] and sha(qa/'selected.json')==job['voice']
                and not folder.exists() and not dest.exists(),'Existing work has changed')
    fresh()
    with a.resource('mix-130'):
        fresh()
        require(a.inputs()[0]==PIN,'Different sources')
        a.edit.once(qa/'listening.json',job['gate'])
        a.edit.once(qa/'resume.json',dict(driver=sha(Path(__file__)),inputs=pin,files=list(prior)))
        for k,data in edits.items():
            with (qa/(k+'-words.json')).open('xb') as f:
                f.write(data)
        levels=a.sound130.mix(folder,qa,job,pcm)
        print('Mix',levels['final'],sha(qa/'levels.json'),flush=True)
    a.preview(b)


if __name__=='__main__':
    recover()
