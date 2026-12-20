"""103 teaching cut. Bind explicit BT.709 tags to the existing reviewed pair.

The parent uses paired103's locks, review and outcomes. Only step zero runs
through this module again. The old editor and its proof hashes stay intact.
"""
import json
import runpy
import subprocess
import sys
import time
import traceback

import edit103
from edit103 import encode_args as original_args
from paired103 import ACTIVE, WAIT, STEPS, STUDY, assembly, allowed, checked, check_result
import paired103
from series import W, P, R, sha, read, guard, approved

DRIVER=P/'paired103_bt709.py'
TEST=P/'test_paired103_bt709.py'
TEACHING='c80bb221848ade298b0e0c55495471fae0dd591453093d77f0b8633bdc0a012f'
FRAME='setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
VUI='h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1'
START=DRIVER.name+'.start.json'


def encode_args(folder,master):
    args=original_args(folder,master)
    j=args.index('-filter_complex')+1
    graph=args[j]
    anchor='out_color_matrix=bt709,format=yuv420p,setsar=1,'
    if (graph.count(anchor+'split=2[all][sub]')!=1 or 'setparams=' in graph
            or '-bsf:v' in args or args.count('-filter_complex')!=1):
        raise ValueError('Recheck the shared RGB to YUV conversion')
    # Tag the already converted frames. Do not run another color transform.
    args[j]=graph.replace(anchor,anchor+FRAME+',',1)
    first=j+1
    for name in ('clean','captioned'):
        target=str(folder/(name+'.mp4'))
        stop=args.index(target,first)
        part=args[first:stop]
        if (part[:4]!=['-map','['+name+']','-map','1:a:0'] or args.count(target)!=1
                or any(part[part.index(k)+1]!=value for k,value in (
                    ('-c:v','libx264'),('-pix_fmt','yuv420p'),('-c:a','copy'),
                    ('-color_primaries','bt709'),('-color_trc','bt709'),('-colorspace','bt709')))):
            raise ValueError('Changed paired output '+name)
        # FFmpeg clears output options at each file boundary.
        args[stop:stop]=['-bsf:v',VUI]
        first=stop+3
    if first!=len(args):
        raise ValueError('Unexpected output')
    return args


def sources(key):
    if not __debug__ or sha(STUDY)!=TEACHING or sha(DRIVER)!=key:
        raise ValueError('Changed BT.709 runner or teaching record')
    return paired103.sources()


def record(path,fields):
    with path.open('xb') as out:
        out.write((json.dumps(fields,indent=2)+'\n').encode())


def clean_start(qa,dest):
    paired103.clean_start(qa,dest)
    if (qa/START).exists() or any(qa.glob('*.bt709.log')):
        raise FileExistsError('Inspect previous BT.709 attempt')


def policy(key,fingerprint,pins):
    return dict(runner=key,test=sha(TEST),teachingSource=TEACHING,review=fingerprint,
                editor=pins['edit103_terms.py'],paired=pins['paired103.py'],frameFilter=FRAME,
                bitstreamFilter=VUI,outputs=['clean','captioned'])


def encode_child(fingerprint,start_sha):
    key=sha(DRIVER)
    pins=sources(key)
    qa,=(assembly.ROOT/'terms').glob('edition-*')
    checked(qa,fingerprint)
    stage=qa/'edit103_terms.py.start.json'
    assert sha(stage)==start_sha and read(qa/START)==policy(key,fingerprint,pins)
    launch=read(stage)
    assert launch['step']==0 and launch['source']==pins['edit103_terms.py']
    assert launch['runner']==key and launch['review']==fingerprint and launch['policy']==sha(qa/START)
    assert ACTIVE.is_file() and WAIT.is_file() and not (qa/'encoded.json').exists()
    # Invoke the pinned CLI unmodified. Its "from edit103 import encode_args"
    # resolves this one binding in the isolated encode child only.
    argv=sys.argv
    try:
        edit103.encode_args=encode_args
        sys.argv=[str(P/'edit103_terms.py'),'encode']
        runpy.run_path(sys.argv[0],run_name='__main__')
    finally:
        edit103.encode_args=original_args
        sys.argv=argv


def launch(qa,dest,index,key,fingerprint,pins,g,worker):
    name,proof=STEPS[index]
    stage=qa/(name+'.start.json')
    log=qa/(name+'.bt709.log')
    assert not stage.exists() and not (qa/proof).exists()
    if index==0:
        clean_start(qa,dest)
        record(qa/START,policy(key,fingerprint,pins))
    assert read(qa/START)==policy(key,fingerprint,pins)
    record(stage,dict(step=index,source=pins[name],runner=key,review=fingerprint,
                      policy=sha(qa/START),log=log.name,at=time.time()))
    args=[sys.executable,'-B','-u','-X','utf8']
    args+=([DRIVER,'--encode-child',fingerprint,sha(stage)] if index==0 else [P/name])
    print(time.ctime(),'Starting',name,log,flush=True)
    with log.open('xb',buffering=0) as out:
        try:
            proc=subprocess.Popen(args,cwd=R,creationflags=subprocess.CREATE_NO_WINDOW,
                                  stdout=out,stderr=subprocess.STDOUT)
            try:worker.update(child=g.identity(proc.pid),step=index)
            finally:code=proc.wait()
            worker.update(child=None)
            if code:
                raise RuntimeError((name,code,log))
            check_result(qa,dest,index)
        except Exception:
            out.write(traceback.format_exc().encode('utf8'))
            raise
    print(time.ctime(),name,sha(qa/proof),flush=True)


def run(fingerprint):
    if not __debug__:raise ValueError('Assertions required')
    key=sha(DRIVER)
    sources(key)
    qa,= (assembly.ROOT/'terms').glob('edition-*')
    dest=W/('edition103-'+qa.name.removeprefix('edition-'))
    checked(qa,fingerprint)
    clean_start(qa,dest)
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        for index in range(len(STEPS)):
            while allowed(g):
                if not assembly.studies.idle(g) or (index==3 and approved.headroom()[0]<9216):
                    time.sleep(12)
                    continue
                worker=g.SingleWorker(path=ACTIVE)
                worker.acquire()
                try:
                    checked(qa,fingerprint)
                    pins=sources(key)
                    if (any(p!=ACTIVE for p in W.glob('*worker.json')) or not allowed(g)
                        or any(p!=assembly.queue.session for p in W.glob('*-session.json'))
                        or read(assembly.queue.state)['mode'] not in ('waiting-for-verified-inputs','waiting-for-current-worker')
                        or (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
                        or g.LEASE.exists() or g.busy_reason()):continue
                    launch(qa,dest,index,key,fingerprint,pins,g,worker)
                    break
                finally:
                    worker.close()
            else:return
    finally:
        ticket.close()


if __name__=='__main__':
    if not sys.argv[1:]:
        print('Checked methods',len(sources(sha(DRIVER))),'runner',sha(DRIVER))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        run(sys.argv[2])
    elif len(sys.argv)==4 and sys.argv[1]=='--encode-child':
        encode_child(sys.argv[2],sys.argv[3])
    else:
        raise SystemExit('Supply --once and the original preview check SHA-256')
