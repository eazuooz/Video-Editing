// Record our own 1920x1080/60 browser screens of the public source pages and
// remember where each quoted sentence sat on screen (marks: time + line rectangles),
// so the edit can draw its guides on the real text instead of on a guess.
// Usage: node projects/gpt-ada-game-dev-claims/production/record-browser.cjs [shotId ...]
// Output: production/local/recordings/<shot>.webm + <shot>.json (+ <shot>-<n>.png stills)
// A page that answers with a bot check or a sign-in wall is recorded as blocked and skipped.
const puppeteer = require('../../../motion-canvas/node_modules/puppeteer');
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const P = path.resolve(__dirname, '..');
const OUT = path.join(P, 'production/local/recordings'); fs.mkdirSync(OUT, {recursive: true});
const W = 1920, H = 1080, FOCUS_Y = 330;
// zoom: CSS viewport = 1920/zoom x 1080/zoom at deviceScaleFactor zoom, so page text is large enough to read in the video.
let Z = 2;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const V = 'https://openai.com/ko-KR/index/voyager/', G = 'https://openai.com/ko-KR/index/next-generation-game-development/';

const SHOTS = {
  'voyager-page': {url: V, steps: [{hold: 4},
    {find: ['단 하나의 프롬프트로 만들었습니다'], hold: 7}, {find: ['Epic Games'], hold: 7},
    {find: ['단 이틀 만에 JavaScript 엔진'], hold: 6}, {find: ['평균 5.0배의 추정 처리량'], hold: 7},
    {find: ['최저 2,800만 달러'], hold: 7}, {find: ['음악을 제외한 모든 것은 모델이 생성'], hold: 7},
    {find: ['375,000줄'], hold: 7}, {find: ['한 번에 약 70개의 GPT-Ada 에이전트'], hold: 6},
    {find: ['폭넓게 제공되는 모델에도 도입할 계획'], hold: 7}]},
  'voyager-scroll': {url: V, zoom: 1, steps: [{hold: 3}, {scroll: 5200, step: 4}, {hold: 2}]},
  'gamedev-page': {url: G, steps: [{hold: 4},
    {find: ['2주 동안 게임 두 편을 만들며'], hold: 6}, {find: ['연구 프리뷰 버전입니다'], hold: 7},
    {find: ['한 시간 만에 저희는 직접 퀘스트'], hold: 7}, {find: ['약 2주가 걸렸습니다'], hold: 7},
    {find: ['첫 주는 게임 잼처럼'], hold: 6}, {find: ['오후 한나절 만에'], hold: 6},
    {find: ['큰 조각 16개와 작은 파편 37개'], hold: 7}, {find: ['약 600개'], hold: 7}]},
  'steam-spgp': {url: 'https://store.steampowered.com/app/2459860/', zoom: 1.5, steps: [{hold: 7},
    {find: ['앞서 해보기 게임', 'Early Access Game'], hold: 7}, {find: ['매우 긍정적', 'Very Positive'], hold: 6}, {scroll: 1400, step: 4}, {hold: 2}]},
  'toms-rozz': {tidy: 'news', url: 'https://tech.yahoo.com/gaming/articles/indie-dev-quits-game-development-151749474.html', steps: [{hold: 6},
    {find: ['5 years work stolen with $11 dollars and 20mins'], hold: 8}, {find: ['messaging me night and day'], hold: 8},
    {find: ['exit the world of game development in February 2027'], hold: 7}, {find: ['abuse, threats and stolen my work'], hold: 7}]},
  'dexerto-rozz': {tidy: 'news', url: 'https://www.dexerto.com/gaming/indie-dev-quitting-games-after-chatgpt-used-to-clone-his-game-in-20-minutes-3438299/', steps: [{hold: 7},
    {find: ["It's not fun anymore", 'not fun anymore'], hold: 8}, {find: ['Why did you waste 5 years of your life'], hold: 8}, {scroll: 900, step: 3}, {hold: 2}]},
  'x-rozz': {tidy: 'fixed', url: 'https://x.com/games_rozz/status/2134026825496232082', steps: [{hold: 4}, {find: ['OK plan is to release v1.0 in late Jan'], hold: 10}]},
  'gamesradar-valve': {tidy: 'news', url: 'https://www.gamesradar.com/games/valve-says-devs-can-fight-ai-clones-on-steam-by-not-relying-on-a-single-mechanic-that-someone-can-easily-copy-and-report-extortion-to-law-enforcement-while-youre-at-it/', steps: [{hold: 6},
    {find: ["If you don't pay, we'll clone your game with AI and release it first"], hold: 8},
    {find: ['Rather than relying on a single mechanic that someone can easily copy'], hold: 8},
    {find: ['closer to an issue for law enforcement agencies'], hold: 8}]},
  'gamerant-cliffb': {tidy: 'news', url: 'https://gamerant.com/cliff-bleszinski-gears-of-war-ai-use/', steps: [{hold: 6},
    {find: ['the vast majority of them are using it in some manner'], hold: 9}, {find: ['throw some posters on the wall'], hold: 8}, {find: ['like this scarlet letter'], hold: 6}]},
  'inven-cliffb': {tidy: 'news', url: 'https://www.invenglobal.com/articles/30307/gears-of-war-creator-cliff-bleszinski-says-most-developers-he-knows-use-ai', steps: [{hold: 6},
    {find: ['the vast majority of them are using it in some manner'], hold: 7}, {find: ['it is a scarlet letter'], hold: 7}, {find: ['AI assisted'], hold: 8}]},
  // The side column of this page lists unrelated articles with their thumbnails; it is left out so that only the quoted article is on screen.
  'insider-paradox': {tidy: 'news', aside: true, url: 'https://insider-gaming.com/paradox-makes-generative-ai-mandatory/', steps: [{hold: 6},
    {find: ['a company direction, not a personal choice'], hold: 8}, {find: ['be ready to show where AI is part of your work'], hold: 8},
    {find: ['AI tools were used to support the development of this game'], hold: 7}]},
  'wccftech-vogel': {tidy: 'news', url: 'https://wccftech.com/epic-games-coo-says-game-development-will-never-be-the-same-as-openai-gpt-ada-builds-a-3d-platformer-in-2-weeks/', steps: [{hold: 6},
    {find: ['how many ideas we can now just try'], hold: 8}, {find: ['gradually, then all at once'], hold: 7}]},
  'jillclimb': {url: 'https://github.com/openai/jillclimb', zoom: 1.5, steps: [{hold: 6}, {scroll: 1500, step: 3}, {hold: 2}]},
};

// Find the first visible occurrence of a sentence and return its line rectangles.
const LOCATE = sub => {
  const norm = s => s.replace(/[\u2060\u200b\ufeff]/g, '').replace(/\u00a0/g, ' ').replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"').toLowerCase();
  const want = norm(sub).replace(/\s+/g, ' ');
  const nodes = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) { const n = w.currentNode, p = n.parentElement; if (!p || /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE)$/.test(p.tagName)) continue; if (!n.data.trim()) continue; nodes.push(n); }
  let chars = [], owner = [];
  for (let i = 0; i < nodes.length; i++) { const d = nodes[i].data; for (let k = 0; k < d.length; k++) { const c = norm(d[k]); if (!c) continue; const ch = /\s/.test(c) ? ' ' : c; if (ch === ' ' && chars[chars.length - 1] === ' ') continue; chars.push(ch); owner.push([i, k]); } if (chars[chars.length - 1] !== ' ') { chars.push(' '); owner.push([i, d.length - 1]); } }
  const hay = chars.join(''); let from = 0, fallback = null;
  while (true) {
    const at = hay.indexOf(want, from); if (at < 0) return fallback; from = at + 1;
    const [ni, ki] = owner[at], [nj, kj] = owner[at + want.length - 1];
    const r = document.createRange(); r.setStart(nodes[ni], ki); r.setEnd(nodes[nj], Math.min(nodes[nj].data.length, kj + 1));
    const rects = Array.from(r.getClientRects()).filter(x => x.width > 2 && x.height > 2); if (!rects.length) continue;
    // Skip copies that are not actually drawn: transparent text, or text lying under a fixed bar.
    const host = nodes[ni].parentElement; let drawn = true, hidden = null;
    for (let e = host; e && e !== document.body; e = e.parentElement) { const st = getComputedStyle(e); if (st.visibility === 'hidden' || parseFloat(st.opacity) < 0.05) { drawn = false; hidden = 'style'; break; } }
    const cx = rects[0].left + rects[0].width / 2, cy = rects[0].top + rects[0].height / 2;
    if (drawn && cx >= 0 && cy >= 0 && cx < innerWidth && cy < innerHeight) { const top = document.elementFromPoint(cx, cy); if (top && !host.contains(top) && !top.contains(host)) drawn = false; }
    const lines = [];
    for (const x of rects) { const l = lines.find(q => Math.abs(q.top - x.top) < x.height * 0.6); if (l) { const right = Math.max(l.left + l.width, x.right), bottom = Math.max(l.top + l.height, x.bottom); l.left = Math.min(l.left, x.left); l.top = Math.min(l.top, x.top); l.width = right - l.left; l.height = bottom - l.top; } else lines.push({left: x.left, top: x.top, width: x.width, height: x.height}); }
    const out = lines.map(l => ({x: Math.round(l.left), y: Math.round(l.top), w: Math.round(l.width), h: Math.round(l.height)}));
    // A copy that is not drawn is only used when the page holds no drawn copy.
    if (drawn) return out; if (!fallback && hidden !== 'style') fallback = out;
  }
};
async function wheelBy(page, total, step = 6, delay = 16) {
  await page.mouse.move(W / Z / 2, 560 / Z); const dir = Math.sign(total); let left = Math.abs(total);
  while (left > 0) { const d = Math.min(step, left); try { await page.mouse.wheel({deltaY: dir * d}); } catch (e) { await sleep(200); } left -= d; await sleep(delay); }
}
async function dismiss(page) {
  await page.evaluate(() => {
    const b = Array.from(document.querySelectorAll('button, a[role=button]')).find(x => /^(비필수사항 거부|Reject non-essential|Reject all|모두 거부|Decline|No,? thanks|Not now)$/i.test((x.textContent || '').trim()));
    if (b) b.click();
    const y = document.querySelector('#ageYear'); if (y) { y.value = '1990'; const v = document.querySelector('#view_product_page_btn'); if (v) v.click(); }
  }).catch(() => {});
}
// Reader-style clean-up for news pages: third-party ads, sign-up pop-ups, floating players and sticky bars are hidden
// before recording (display rules only). The article's own text, images and embedded posts are left as published.
async function tidy(page, mode) {
  // Page containers that merely carry an ad-like class name but hold the article itself are kept.
  const HIDE = ['ins.adsbygoogle', '[id^="google_ads"]', '[id^="div-gpt-ad"]', '[id*="taboola" i]', '[class*="taboola" i]', '[id*="outbrain" i]', '[class*="outbrain" i]', '[data-ad-slot]', '[data-ad-unit]', '[data-ad]', '[aria-label="Advertisement" i]', '[class*="ad-slot" i]', '[class*="ad-unit" i]', '[class*="ad-container" i]', '[class*="ad-wrapper" i]', '[class*="adthrive" i]', '[class*="advert" i]', '[id*="advert" i]', '[class*="sponsored" i]', '[class*="native-ad" i]', '[class*="newsletter" i]', '[id*="newsletter" i]', '[class*="popup" i]', '[id*="popup" i]', '[class*="paywall" i]', '[class*="leaderboard" i]', '[class*="billboard" i]', '[class*="sticky-video" i]', '[class*="video-dock" i]', '[class*="floating" i]', '[class*="jwplayer" i]', '[id*="primis" i]', '[class*="primis" i]', '[class*="connatix" i]', '[id*="connatix" i]', '[class*="vidazoo" i]', '[class*="ad-zone" i]', '[class*="adzone" i]', '[class*="ad_wrapper" i]', '[class*="adWrapper" i]', '[class*="ad-banner" i]', '[class*="adbanner" i]', '[id^="ad-"]', '[id^="ad_"]', '[class^="ad-"]', '[class*=" ad-"]', '[class~="ad"]', '[class~="ads"]'];
  await page.evaluate(list => { for (const el of document.querySelectorAll(list.join(','))) if ((el.textContent || '').length > 2500 || el.querySelector('h1, article')) el.classList.add('yc-keep'); }, HIDE).catch(() => {});
  const css = `iframe:not([src*="bsky"]):not([src*="twitter.com"]):not([src*="x.com"]):not([src*="youtube"]) { visibility: hidden !important; }
    ${HIDE.map(x => x + ':not(.yc-keep)').join(', ')} { display: none !important; }
    .yc-hidden-by-recorder { display: none !important; }`;
  await page.addStyleTag({content: mode === 'fixed' ? '.yc-hidden-by-recorder { display: none !important; }' : css}).catch(() => {});
  await page.evaluate(mode => {
    const INLINE = 'p, h1, h2, h3, h4, blockquote, li, figcaption', TEXT = INLINE + ', article, main';
    const sweep = () => {
      const scrolled = window.scrollY > 120;
      for (const el of document.body.querySelectorAll('*')) {
        if (el.classList.contains('yc-hidden-by-recorder')) continue;
        const st = getComputedStyle(el); if (st.display === 'none') continue;
        const r = el.getBoundingClientRect();
        const header = r.top <= 4 && r.height <= 150 && r.width >= innerWidth * 0.6 && !scrolled;
        if (st.position === 'fixed' && !header && r.width * r.height > 900 && !el.matches(TEXT)) { el.classList.add('yc-hidden-by-recorder'); continue; }
        if (st.position === 'sticky' && scrolled && r.top <= 6 && r.height < 260 && !el.matches(TEXT)) { el.classList.add('yc-hidden-by-recorder'); continue; }
        if (mode === 'fixed') continue;
        const own = Array.from(el.childNodes).filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(' ').trim();
        // Only a stand-alone label box is hidden; anything inside or around the article's own paragraphs is left alone.
        if ((/^(advertisement|article continues after ad|ad|ads|sponsored|광고|sponsored content|story continues below)$/i.test(own) || /^sponsored by:?/i.test(own)) && !el.closest(INLINE)) {
          let box = el; while (box.parentElement && box.parentElement !== document.body && !box.parentElement.matches(TEXT) && !box.parentElement.querySelector('p') && (box.parentElement.innerText || '').trim().length < 80) box = box.parentElement;
          box.classList.add('yc-hidden-by-recorder'); continue;
        }
        if (el.tagName === 'IFRAME' && st.visibility === 'hidden') {
          let box = el; while (box.parentElement && box.parentElement !== document.body && !box.parentElement.matches(TEXT) && (box.parentElement.innerText || '').trim().length < 40) box = box.parentElement;
          box.classList.add('yc-hidden-by-recorder');
        }
      }
      document.documentElement.style.overflow = 'auto'; document.body.style.overflow = 'auto';
    };
    sweep(); window.__ycSweep = setInterval(sweep, 350);
  }, mode).catch(() => {});
}
async function main() {
  const ids = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(SHOTS);
  for (const id of ids) for (let attempt = 1; attempt <= 3; attempt++) {
    const shot = SHOTS[id]; if (!shot) throw new Error('unknown shot ' + id); Z = shot.zoom || 2; let interrupted = false;
    const browser = await puppeteer.launch({headless: false, userDataDir: path.join(process.env.TEMP, 'chrome-rec-' + id + '-' + Date.now()),
      // The recorder crops to the browser's native pixel size, so the zoom is the browser's own device scale factor.
      args: [`--window-size=${Math.round(W / Z)},${Math.round(H / Z) + 100}`, '--window-position=-2600,40', '--hide-scrollbars', '--lang=ko-KR', `--force-device-scale-factor=${Z}`, '--no-first-run', '--disable-infobars'], defaultViewport: {width: Math.round(W / Z), height: Math.round(H / Z), deviceScaleFactor: 0}});
    // A fresh foreground tab: a restored or background tab delivers no screencast frames.
    await sleep(800); const page = await browser.newPage(); for (const other of await browser.pages()) if (other !== page) await other.close().catch(() => {});
    await page.bringToFront();
    // The window is kept off-screen. A minimized window draws no frames: restore it and repeat the whole shot.
    const cdp = await browser.target().createCDPSession(); const {windowId} = await cdp.send('Browser.getWindowForTarget', {targetId: page.target()._targetId}).catch(() => cdp.send('Browser.getWindowForTarget'));
    await cdp.send('Browser.setWindowBounds', {windowId, bounds: {left: -2600, top: 40}}).catch(() => {});
    const watch = setInterval(async () => { try { const {bounds} = await cdp.send('Browser.getWindowBounds', {windowId}); if (bounds.windowState === 'minimized') { interrupted = true; await cdp.send('Browser.setWindowBounds', {windowId, bounds: {windowState: 'normal'}}); } } catch (e) {} }, 700);
    const px = lines => lines && lines.map(l => ({x: Math.round(l.x * Z), y: Math.round(l.y * Z), w: Math.round(l.w * Z), h: Math.round(l.h * Z)}));
    const meta = {shot: id, url: shot.url, startedAt: new Date().toISOString(), width: W, height: H, zoom: Z, marks: []};
    try {
      await sleep(800);
      await page.goto(shot.url, {waitUntil: 'domcontentloaded', timeout: 90000});
      await page.waitForNetworkIdle({idleTime: 1200, timeout: 20000}).catch(() => {}); await sleep(2500);
      // A bot check may clear by itself in an ordinary browser; wait, never interact with it.
      for (let i = 0; i < 12 && /잠시만 기다리십시오|just a moment|attention required/i.test(await page.title()); i++) await sleep(2500);
      meta.pageTitle = await page.title(); meta.urlAfterLoad = page.url();
      const body = await page.evaluate(() => (document.body.innerText || '').slice(0, 4000));
      meta.blocked = /잠시만 기다리십시오|just a moment|attention required|verify you are human|access denied/i.test(meta.pageTitle + ' ' + body.slice(0, 400)) || /just a quick check|slider puzzle|complete this short|press and hold|are you a robot/i.test(body) || /\/i\/flow\/login|\/login/.test(page.url());
      if (meta.blocked) { console.log(id, 'BLOCKED', meta.pageTitle); fs.writeFileSync(path.join(OUT, id + '.json'), JSON.stringify(meta, null, 2) + '\n'); clearInterval(watch); await browser.close(); break; }
      await dismiss(page); await sleep(1500); await dismiss(page); await sleep(800);
      if (shot.tidy) { await tidy(page, shot.tidy); await sleep(1500); meta.tidy = 'ads, sign-up pop-ups, floating players and sticky bars hidden by display rules before recording; article text unaltered'; }
      if (shot.aside) { meta.asideHidden = await page.evaluate(() => { let n = 0; for (const el of document.querySelectorAll('aside, [class*="sidebar" i], [id*="sidebar" i], [class*="side-bar" i], [role="complementary"]')) { if (el.querySelector('h1') || el.matches('p, article, main')) continue; el.classList.add('yc-hidden-by-recorder'); n++; } return n; }).catch(() => 0); if (meta.asideHidden) meta.tidy += '; the side column of unrelated article links hidden'; await sleep(800); }
      await page.evaluate(() => window.scrollTo(0, 0)); await sleep(600);
      const file = path.join(OUT, id + '.webm');
      const recorder = await page.screencast({path: file, fps: 60}); const t0 = Date.now(); const now = () => (Date.now() - t0) / 1000;
      try {
        let n = 0;
        for (const step of shot.steps) {
          if (step.find) {
            let lines = null, used = null;
            for (const text of step.find) { lines = await page.evaluate(LOCATE, text); if (lines) { used = text; break; } }
            if (!lines) { meta.marks.push({text: step.find[0], found: false}); continue; }
            for (let k = 0; k < 6; k++) {
              const delta = lines[0].y - FOCUS_Y / Z; if (Math.abs(delta) < 4) break;
              await wheelBy(page, delta, Math.max(6, Math.min(48, Math.round(Math.abs(delta) / 70)))); await sleep(700);
              lines = await page.evaluate(LOCATE, used); if (!lines) break;
            }
            if (!lines) { meta.marks.push({text: used, found: false}); continue; }
            await sleep(600); lines = await page.evaluate(LOCATE, used) || lines; const start = now();
            await page.screenshot({path: path.join(OUT, `${id}-${++n}.png`)}).catch(() => {});
            await sleep(step.hold * 1000);
            const after = await page.evaluate(LOCATE, used) || lines;
            meta.marks.push({text: used, found: true, start, end: now(), lines: px(lines), stable: JSON.stringify(after) === JSON.stringify(lines), still: `${id}-${n}.png`});
          } else if (step.scroll) { const start = now(); await wheelBy(page, step.scroll, step.step || 4); meta.marks.push({scroll: step.scroll, start, end: now()}); }
          else { const start = now(); if (!n) await Promise.race([sleep(15000).then(() => { throw new Error('no frames: the browser tab is not being drawn'); }), page.screenshot({path: path.join(OUT, `${id}-probe.png`)})]); if (!n) await page.screenshot({path: path.join(OUT, `${id}-0.png`)}).catch(() => {}); await sleep(step.hold * 1000); meta.marks.push({hold: true, start, end: now()}); }
        }
        await wheelBy(page, 2, 2); await sleep(400);
        // Audit for the record: every text-bearing block the clean-up hid, so that hidden article text would be noticed.
        if (shot.tidy) meta.hiddenBlocks = await page.evaluate(() => Array.from(document.querySelectorAll('*')).filter(e => getComputedStyle(e).display === 'none' && e.parentElement && getComputedStyle(e.parentElement).display !== 'none' && !/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|LINK|META|HEAD|TITLE)$/.test(e.tagName) && (e.textContent || '').replace(/\s+/g, ' ').trim().length > 60 && (e.classList.contains('yc-hidden-by-recorder') || e.matches('[class*="ad" i], [id*="ad" i], [class*="newsletter" i], [class*="popup" i], [class*="floating" i], [class*="sponsor" i]')))
          .map(e => ({tag: e.tagName, cls: String(e.className).slice(0, 70), byRule: e.classList.contains('yc-hidden-by-recorder') ? 'sweep' : 'css', chars: (e.textContent || '').replace(/\s+/g, ' ').trim().length, text: (e.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 90)})).slice(0, 40)).catch(() => null);
      } finally { await recorder.stop(); }
      meta.finishedAt = new Date().toISOString(); meta.sha256 = sha(file); meta.bytes = fs.statSync(file).size;
      console.log(id, meta.bytes, 'bytes', meta.marks.filter(m => m.found).length, 'found', meta.marks.filter(m => m.found === false).map(m => m.text));
    } catch (e) { meta.error = String(e); console.log(id, 'ERROR', String(e).slice(0, 200)); }
    clearInterval(watch); meta.attempt = attempt; meta.windowMinimizedDuringShot = interrupted;
    fs.writeFileSync(path.join(OUT, id + '.json'), JSON.stringify(meta, null, 2) + '\n');
    await browser.close().catch(() => {});
    if (!interrupted && !meta.error) break; console.log(id, 'attempt', attempt, interrupted ? 'window was minimized during the shot' : 'failed', '- repeating');
  }
}
if (require.main === module) main().catch(e => { console.error(e); process.exit(1); });
else module.exports = {SHOTS, LOCATE, tidy, dismiss};
