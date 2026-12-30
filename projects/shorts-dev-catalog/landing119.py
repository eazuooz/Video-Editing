"""Look for an unobscured TABS landing, separate from the lightning and the opening."""
from fractions import Fraction
from pathlib import Path
import sys

import revision_windows117 as source
from scene_windows import require
from series import D,P,Q,read,sha,reserve,guard

field = source.field
ORIGINAL = '43bf23480077581b6e94c338704ee72803938faafe9fbe09e615c182f9ed895a'
SCOUT = {131:(128,136,556),323:(315,323,540),507:(505,513,518)}


def candidate(sec):
    require(__debug__ and sec in SCOUT,'Unknown candidate')
    info = source.prepare(119)
    prior = source.target(info)/'frames.json'
    require(sha(prior)==ORIGINAL,'Inspect the first study')
    report = read(prior)
    require(all(report[k]==v for k,v in info.items()) and report['sourceRehashed']
            and report['decoded'] and not report['sourceAudio'],'Different local source')
    a,b,x = SCOUT[sec]
    scan = Path(info['sourcePath']).parents[2]/'review'/('scan-'+info['clip'])/f's{sec:05}.jpg'
    require(scan.is_file() and not scan.is_symlink(),'Missing scout')
    row = dict(shot='G3',cues=[66,67],start=a,end=b,viewport=[x,0,900,900],
               inspect='Follow one moving soldier to the ground. Reject if lost or obscured.',
               confirmed=False)
    cut = field.window(row,report['clock'],list(report['shots'].values()))
    return dict(info,priorObservation=ORIGINAL,supplement=sha(Path(__file__)),scout=sec,scoutSha=sha(scan),
                clock=report['clock'],cut=cut,selectedForEdit=False,continuousReview=False)


def target(data):
    folder = Q/'119'/('landing-'+str(data['scout'])+'-'+field.digest(data)[:16])
    require(folder.resolve()==D.resolve()/'review/119'/folder.name,'Unexpected target')
    return folder


def observe(sec,key):
    doc = candidate(sec)
    require(field.digest(doc)==key,'Preview first')
    folder = target(doc)
    source_path = Path(doc['sourcePath'])
    dest = folder/'frames.json'
    cut = doc['cut']
    g = guard()
    with reserve('inspect-119-landing'):
        source.active(g,119)
        require(sha(source_path)==doc['source'] and candidate(sec)==doc,'Source changed')
        source.active(g,119)
        identity = dict(doc,sourceRehashed=True,decoded=True)
        if not dest.exists():
            folder.mkdir(exist_ok=True)
            part = folder/'G3.json'
            require(all(p.is_file() and p.resolve()==folder.resolve()/p.name for p in folder.iterdir()),
                    'Unexpected output entry')
            if not part.exists():
                import av
                with av.open(str(source_path)) as media:
                    video = field.stream(media)
                    require(video.time_base==Fraction(*doc['clock']['timeBase']) and
                            video.codec_context.name=='h264','Source format changed')
                    video.thread_count = 2
                    result = field.inspect(media,video,'G3',cut,folder)
                source.rev.save_new(part,result)
            result = read(part)
            require(all(result[k]==v for k,v in cut.items()) and
                    all(result[k]=='G3-'+k+'.jpg' and sha(folder/result[k])==result[pin]
                        for k,pin in field.SHEETS),'Different study')
            source.active(g,119)
            require(sha(source_path)==doc['source'] and candidate(sec)==doc,'Changed during study')
            source.active(g,119)
            shots = {'G3':result}
            source.rev.save_new(dest,dict(identity,shots=shots,shotsSha=field.digest(shots)))
        field.verify(folder,identity,{'G3':cut})
        source.active(g,119)
        print(folder.name,sha(dest),len(cut['pts']))


if __name__=='__main__':
    if len(sys.argv)==1:
        for t in SCOUT:
            data = candidate(t)
            print(t,field.digest(data),target(data).name)
    elif len(sys.argv)==4 and sys.argv[1]=='--observe':
        observe(int(sys.argv[2]),sys.argv[3])
    else:
        raise SystemExit('Preview, then --observe SCOUT KEY')
