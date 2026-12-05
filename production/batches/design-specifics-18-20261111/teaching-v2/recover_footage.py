"""Finite public-source recovery to D; no GPU, re-encoding or registry mutation."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from config import HERE, ROOT, load, save, sha

RECOVERY = Path('D:/YamyamProduction/design-specifics-18-teaching-v2/recovered-footage')
MANIFEST = HERE / 'source-recovery-manifest.json'


def command(args, **kwargs):
    return subprocess.run(list(map(str, args)), creationflags=subprocess.CREATE_NO_WINDOW,
                          check=True, **kwargs)


def recover(row):
    dest = Path(row['destination']).resolve()
    assert dest.is_relative_to(RECOVERY.resolve()) and dest.suffix == '.mp4'
    assert re.fullmatch(r'https://www\.youtube\.com/watch\?v=[\w-]{11}', row['url'])
    temp = RECOVERY / 'temp' / row['id']
    dest.parent.mkdir(parents=True, exist_ok=True); temp.mkdir(parents=True, exist_ok=True)
    command(['node', ROOT/'scripts/production-storage.cjs', dest, temp], capture_output=True)
    receipt_path = dest.with_suffix('.recovery.json')
    if receipt_path.exists() and dest.exists():
        old = load(receipt_path)
        if old.get('status') == 'acquired-pending-window-review' and old.get('sha256') == sha(dest):
            print(row['id'], 'reuse verified download', flush=True)
            return old
    assert shutil.disk_usage(RECOVERY).free > 10*1024**3, 'Keep10GiB free for ongoing D work.'
    request = row['request']; assert request['mode'] in ('section', 'full-source')
    env = os.environ.copy(); env.update(TEMP=str(temp), TMP=str(temp), CUDA_VISIBLE_DEVICES='-1')
    args = ['yt-dlp','--ignore-config','--no-cache-dir','--no-playlist','--js-runtimes','node',
            '--retries','3','--fragment-retries','3','--socket-timeout','25',
            '--concurrent-fragments','2','--newline','--progress-delta','15',
            '-f','bv[width>=1080][height>=1080]+ba/b[width>=1080][height>=1080]',
            '-S','res:1080,vcodec:h264,acodec:aac','--merge-output-format','mp4',
            '--write-info-json','--no-overwrites',
            '--paths',f'home:{dest.parent}','--paths',f'temp:{temp}',
            '-o',dest.stem+'.%(ext)s',
            '--downloader-args','ffmpeg_i:-threads 2',
            '--downloader-args','ffmpeg_o:-threads 2',
            '--postprocessor-args','Merger+ffmpeg_i:-threads 2',
            '--postprocessor-args','Merger+ffmpeg_o:-threads 2']
    if request['mode'] == 'section':
        start, end = request['startSeconds'], request['endSeconds']
        assert 0 <= start < end and end-start < 900
        args += ['--download-sections', f'*{start}-{end}']
    else:
        args += ['--max-filesize','2G']
    args.append(row['url'])
    started = datetime.now(timezone.utc).isoformat()
    print(row['id'], 'download', dest.name, request['mode'], flush=True)
    try:
        with dest.with_suffix('.download.log').open('a',encoding='utf-8') as log:
            command(args,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=1800)
        assert dest.is_file(), 'The requested native1080+ source was not downloaded.'
        probe = json.loads(command(['ffprobe','-v','error','-threads','2','-show_streams',
            '-show_format','-of','json',dest],capture_output=True,text=True).stdout)
        video = next(s for s in probe['streams'] if s['codec_type']=='video')
        assert min(video['width'],video['height']) >= 1080
        duration = float(probe['format']['duration'])
        assert duration + .1 >= row['currentEditorialNeeds']['maxLocalEndSeconds'], 'Recovered source is shorter than the recorded edit window.'
        digest = sha(dest)
        receipt = {'id':row['id'],'status':'acquired-pending-window-review',
            'startedUtc':started,'completedUtc':datetime.now(timezone.utc).isoformat(),
            'url':row['url'],'file':str(dest),'sha256':digest,'bytes':dest.stat().st_size,
            'oldExpectedPath':row['oldExpectedPath'],'oldExpectedSha256':row['oldExpectedSha256'],
            'byteIdenticalToOld':digest==row['oldExpectedSha256'],'request':request,
            'probe':probe,'nativeVideo':[video['width'],video['height'],video['avg_frame_rate']],
            'durationSeconds':duration,'audioPresent':any(s['codec_type']=='audio' for s in probe['streams']),
            'gpuUsed':False,'reencoded':False,'visualWindowReview':False,
            'timelineOffsetVerified':False,'nativeAudioRightsReview':'pending',
            'note':'Successful transfer does not approve old timecodes, annotations, narrative match, or final output.'}
        save(receipt_path,receipt)
        print(row['id'],'acquired',video['width'],video['height'],round(duration,2),flush=True)
        return receipt
    except Exception as error:
        receipt={'id':row['id'],'status':'recovery-failed','file':str(dest),'url':row['url'],
            'error':str(error)[:1500],'downloadLog':str(dest.with_suffix('.download.log')),
            'completedUtc':datetime.now(timezone.utc).isoformat()}
        save(receipt_path,receipt)
        print(row['id'],'FAILED',str(error)[:180],flush=True)
        return receipt


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--ids',nargs='+',required=True)
    parser.add_argument('--workers',type=int,choices=(1,2),default=2)
    args=parser.parse_args()
    manifest=load(MANIFEST)
    rows={r['id']:r for r in manifest['files']}
    assert len(args.ids)==len(set(args.ids)) and set(args.ids)<=set(rows)
    assert all(rows[k]['owner']=='root-recovery-queue' for k in args.ids)
    results=[]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures={pool.submit(recover,rows[key]):key for key in args.ids}
        for future in as_completed(futures):
            results.append(future.result())
            save(RECOVERY/'queue-status.json',{'manifestSha256':sha(MANIFEST),
                'selectedIds':args.ids,'finished':len(results),'total':len(args.ids),'results':results,
                'gpuVoiceStillWaiting':True,'registriesModified':False})
    raise SystemExit(1 if any(r['status']=='recovery-failed' for r in results) else 0)
