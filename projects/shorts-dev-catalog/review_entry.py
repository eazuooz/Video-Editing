"""Check the first seconds a viewer sees on entering the review page at a direct episode link."""
from series import D, O, P, Q, W, read, reserve, sha
import json
import subprocess
import sys

CHECK = r"""
const {join} = require('node:path');
const {pathToFileURL} = require('node:url');
const assert = require('node:assert/strict');
const [root, key] = process.argv.slice(2);
const {chromium} = require(join(root, 'work/qa-browser/node_modules/playwright-core'));
(async () => {
  const browser = await chromium.launch({channel:'chrome', headless:true,
    args:['--mute-audio','--autoplay-policy=no-user-gesture-required']});
  try {
    const page = await browser.newPage({viewport:{width:1366,height:860}});
    await page.route(/^https?:/,route=>route.abort());
    const url = pathToFileURL(join(root, 'output/review.html')).href + '#e' + key;
    await page.goto(url, {waitUntil:'load'});
    await page.evaluate(() => document.fonts.ready.then(()=>true));
    await page.waitForTimeout(1600);
    const video = page.locator('#e'+key+' video');
    const box = await video.boundingBox();
    assert(box && box.y < 860 && box.y + box.height > 0, 'Target not in view');
    const result = await video.evaluate(async v => {
      const events=[];
      for (const k of ['error','waiting','playing','stalled','seeking'])
        v.addEventListener(k,()=>events.push([k,v.currentTime]));
      await v.play();
      const start = performance.now();
      while (v.currentTime < 5 && performance.now()-start < 10000)
        await new Promise(resolve=>setTimeout(resolve,40));
      v.pause();
      const q=v.getVideoPlaybackQuality();
      return {src:v.currentSrc,end:v.currentTime,rate:v.playbackRate,events,
        decoded:q.totalVideoFrames,dropped:q.droppedVideoFrames,audio:v.webkitAudioDecodedByteCount};
    });
    assert.equal(result.src,pathToFileURL(join(root,'output',key,'captioned.mp4')).href);
    assert(result.end>=5 && result.rate===1 && result.decoded>290 && result.audio>0);
    console.log(JSON.stringify({url,box,version:browser.version(),delayMs:1600,...result}));
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
"""

def check(key):
    assert key == f'{int(key):03d}' and 13 <= int(key) <= 204
    episode = read(P / 'delivery' / (key + '.json'))
    video = O / key / 'captioned.mp4'
    board = O / 'review.html'
    digest = sha(board)
    assert sha(video) == episode['files']['captioned.mp4']
    target = Q / key / ('entry-' + digest[:16] + '.json')
    if not target.exists():
        with reserve('review-entry-' + key):
            result = subprocess.check_output(['node', '-', str(D), key], input=CHECK.encode(), cwd=W, timeout=55)
            assert sha(board) == digest and sha(video) == episode['files']['captioned.mp4']
            log = dict(result=json.loads(result), source=digest, video=sha(video), method=sha(P/'review_entry.py'), muted=True)
            with target.open('x',encoding='utf8') as f:
                json.dump(log, f, indent=2)
    log = read(target)
    assert log['source'] == digest and log['video'] == sha(video) and log['method'] == sha(P/'review_entry.py')
    print(target.name, sha(target), log['result'])

if __name__ == '__main__':
    check(sys.argv[1])
