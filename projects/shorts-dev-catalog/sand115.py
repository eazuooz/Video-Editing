"""Acquire one silent, independently credited Sandboxels candidate for study."""
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys

import assembly106 as slot
from cc_sources import setup
from media_recovery113 import CC, Quiet, create, reason, require
import run_remaining as queue
from series import D, O, P, Q, W, disk, guard, read, reserve, sha

CLIP='a9JdU7HlT90'
ROOT=Q/'115'
FOLDER=D/'game'/CLIP
LEAD=Q/'leads/115'/f'{CLIP}.json'
QUERY=D/'game/115-cc-37a880d5f6f67e.json'
ATTEMPT=ROOT/f'sand-{CLIP}-start.json'
RESULT=ROOT/f'sand-{CLIP}-result.json'
SCRIPT=Path(__file__)
SIZE=36002842


def inputs():
    require(__debug__ and 115 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(115),
            'check-scope')
    require(not any(p.exists() for p in (P/'plans/115.json',P/'delivery/115.json',O/'115')), 'already-produced')
    require(sha(P/'media_recovery113.py')=='243b890fa724e5d4741483be41c5cc1c090c32f99bdd36e963e738dfa25ba458'
            and sha(P/'footage.py')=='e302835109c71812fdb97158a9a0a6861e35d9b9cb7c5357b9f5ed05de5cba5e'
            and sha(P/'cc_sources.py')=='f7774b5cc23270ab710bb23d41362470e255fd861787e84b6da42a09897a3659','source-change')
    require(sha(QUERY)=='d8994687fa6c85d91ed92838ff214732532c2ab1cb1cacddaf55d07ee3d26c12'
            and sha(LEAD)=='4fae5ea70bc80d47eebfd71f0b803658421de8bf3a6f60eb46290f39a554b104'
            and any(i['id']==CLIP for i in read(QUERY)['items']), 'changed-search')
    require(not any(CLIP in f.read_text('utf8') for f in (P/'plans').glob('*.json')), 'previous-use')
    require(sha(ROOT/'survey-qFxByrCNwNs-f41a05ab9b7e.json')=='b4308901ae17ce800e0163540b1527ce5e3cf64668bd41317c8f802ea0ca4a90','previous-study')
    return read(LEAD)


def match(info,lead):
    require(info.get('availability')=='public' and not any(info.get(k) for k in
            ('is_live','has_drm','age_limit','requested_formats')),'check-source')
    require(all(info.get(k)==lead[k] for k in ('id','title','duration','license','description'))
            and info['id']==CLIP and info['license']==CC and info.get('webpage_url')==lead['url']
            and info.get('channel_url')==lead['channel'] and info.get('uploader')==lead['author'],'metadata-changed')
    expected=dict(width=1920,height=1080,format_id='137',ext='mp4',vcodec='avc1.640028',acodec='none',
                  protocol='https',fps=30,filesize=SIZE)
    require(all(info.get(k)==v for k,v in expected.items()),'changed-format')


def acquire(pin):
    lead=inputs()
    require(pin==sha(SCRIPT) and not any(p.exists() for p in (ATTEMPT,RESULT,FOLDER)), 'inspect-attempt')
    disk()
    g=guard()
    require(slot.clear(g),'await-slot')
    with reserve('sand115-media'):
        require(slot.base.permitted(g) and inputs()==lead and pin==sha(SCRIPT),'recheck-source')
        create(ATTEMPT,dict(driver=pin,lead=sha(LEAD),query=sha(QUERY),format='137',n=115))
        phase='metadata'
        target=FOLDER/'game-avc-137.mp4'
        try:
            with setup(format='137',outtmpl=str(target),overwrites=False,continuedl=False,logger=Quiet()) as y:
                y.params.update(retries=0,extractor_retries=0)
                info=y.extract_info(lead['url'],download=False)
                match(info,lead)
                require(inputs()==lead and sha(SCRIPT)==pin and slot.base.permitted(g),'recheck-transfer')
                phase='transfer'
                FOLDER.mkdir()
                y.process_info(info)
            phase='probe'
            require(target.is_file() and target.stat().st_size==SIZE and target.resolve()==target,'file-mismatch')
            probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
                  'format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate',
                  '-of','json',str(target)],stderr=subprocess.DEVNULL,timeout=60))
            stream,=probe['streams']
            require((stream['codec_type'],stream['codec_name'],stream['width'],stream['height'])==
                    ('video','h264',1920,1080) and Fraction(stream['avg_frame_rate'])==30 and
                    abs(float(probe['format']['duration'])-lead['duration'])<1,'check-stream')
            phase='evidence'
            doc={k:lead[k] for k in ('url','id','title','author','channel','license')}
            doc.update(name=target.name,format='137',probe=probe,sha256=sha(target),muted=True,source=sha(LEAD),
                       study=sha(QUERY),localReviewOnly=True,publicUseConfirmed=False,humanApproved=False,
                       selected=False,observationOnly=True,alternateGame=True,game='Sandboxels')
            proof=FOLDER/'evidence.json'
            create(proof,doc)
            create(RESULT,dict(start=sha(ATTEMPT),status='acquired-only',evidence=sha(proof)))
            print(sha(proof),doc['sha256'],probe)
        except Exception as exc:
            code=reason(exc)
            if not RESULT.exists():
                create(RESULT,dict(start=sha(ATTEMPT),status='hold',phase=phase,reason=code))
            raise RuntimeError((phase,code)) from None


if __name__=='__main__':
    if len(sys.argv)==1:
        print(inputs()['title'],sha(SCRIPT))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        acquire(sys.argv[2])
    else:
        raise SystemExit('Use the checked source digest')
