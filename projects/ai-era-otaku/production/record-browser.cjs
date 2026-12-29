// Record our own 1920x1080/60 browser screens of the public source pages and
// remember where each quoted sentence sat on screen (marks: time + line rectangles),
// so the edit can draw its guides on the real text instead of on a guess.
// Usage: node projects/ai-era-otaku/production/record-browser.cjs [shotId ...]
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
const SHOTS = {
  'playforum': {tidy: 'news', aside: true, zoom: 1.6, url: 'https://www.playforum.net/news/articleView.html?idxno=635913', steps: [{hold: 6},
    {find: ['비개발자가 AI 도구를 활용해 게임을 홀로 완성하고'], hold: 8}, {find: ['게임 개발 경험이 없던 1인 개발자의 첫 작품'], hold: 8}]},
  'inven': {tidy: 'news', url: 'https://m.inven.co.kr/webzine/wznews.php?idx=323777', steps: [{hold: 5},
    {find: ['영국에서 컴퓨터공학과에 진학했다가 수업을 따라가지 못해 중퇴했다'], hold: 8}, {find: ['wasd로 움직이는 네모가 있는 게임 만들어줘'], hold: 8},
    {find: ['졸리면 자고, 깨어 있는 시간에는 거의 개발했다'], hold: 8}, {find: ['코드는 사실상 거의 전부 AI가 썼다'], hold: 8}]},
  'hai': {tidy: 'news', url: 'https://hai.stanford.edu/news/inside-the-ai-index-12-takeaways-from-the-2026-report', steps: [{hold: 4},
    {find: ['Employment among software developers aged 22–25 has plummeted nearly 20% since 2024'], hold: 10}]},
  // the same article with its headcount charts by age group in view (the paragraph under them sits low on the screen)
  'haichart': {tidy: 'news', url: 'https://hai.stanford.edu/news/inside-the-ai-index-12-takeaways-from-the-2026-report', steps: [{hold: 2},
    {find: ['Productivity gains from AI are appearing'], y: 930, hold: 15}]},
  'signalfire': {tidy: 'news', decline: [1749, 951],  // the cookie box lives in a frame of its own: its Reject button is pressed by position
    url: 'https://www.signalfire.com/blog/signalfire-state-of-talent-report-2026', steps: [{hold: 4},
    {find: ['down ~76% at early stage startups', '76% at early stage'], hold: 9}]},
  'techexpress': {tidy: 'news', aside: true, url: 'https://thetechnologyexpress.com/salesforce-hired-zero-engineers-in-fiscal-2026-benioff-says/', steps: [{hold: 4},
    {find: ['Salesforce did not hire any new engineers during fiscal year 2026'], hold: 9}]},
  'fortune': {tidy: 'news', url: 'https://fortune.com/2026/04/27/salesforce-ceo-marc-benioff-hiring-1000-new-grads-ai-jobs/', steps: [{hold: 5},
    {find: ['hiring 1,000 new grads to prove it'], hold: 9}]},
  'ieum': {zoom: 1.5, url: 'https://ieumoffice.com/', steps: [{hold: 7}, {scroll: 1400, step: 4}, {hold: 3}]},
  'ieumstory': {url: 'https://ieumoffice.com/story', steps: [{hold: 4},
    {find: ['코딩 강의를 몇 번 듣다가 그만둔 적이'], hold: 8}, {find: ['최종 목표로 잡은 숫자가 3,000건'], hold: 8}]},
  'github': {zoom: 1.5, url: 'https://github.com/pblsketch?tab=repositories', steps: [{hold: 4}, {scroll: 2600, step: 4}, {hold: 3}]},
  // the repositories named in the narration, parked: page 1 (count, classical-literature games), page 2 (lesson tools, worksheet maker)
  'gitgames': {zoom: 1.5, url: 'https://github.com/pblsketch?tab=repositories', steps: [{hold: 9},
    {find: ['고전문학 학습 게임: 이생규장전'], also: ['고전문학 학습 게임: 보길도의 하루', '고등학생용 학습 게임', '고등학생용 고전문학 학습 게임'], hold: 9}]},
  'gittools': {zoom: 1.5, url: 'https://github.com/pblsketch?page=2&tab=repositories', steps: [{hold: 2},
    {find: ['로컬 AI 활동지 생성·편집·검수·내보내기 도구'], also: ['수행평가 채점기준표(루브릭)를 설계·개선하는 교사용 AI 스킬'], hold: 9}]},
  'anthropic': {url: 'https://www.anthropic.com/research/economic-index-march-2026-report', steps: [{hold: 4},
    {find: ['High tenure users are more likely to use Claude to iterate on their work'], hold: 8}, {find: ['long-tenure users are about 5 percentage points more likely to have a successful conversation'], hold: 8}]},
  'tubefilter': {tidy: 'news', aside: true, url: 'https://www.tubefilter.com/2016/03/15/youtube-dating-site-steve-chen/', steps: [{hold: 5},
    {find: ['was meant to be an online dating site'], hold: 9}]},
  'iwata0': {url: 'https://iwataasks.nintendo.com/interviews/wiiu/splatoon/0/0', steps: [{hold: 5},
    {find: ['We had at least seventy ideas.'], hold: 8}, {find: ['There was a white thing and a black thing shaped like blocks of tofu'], hold: 9}]},
  // the picture of that prototype stands right above the quoted sentence: the sentence is parked low, so that the picture is in view
  'iwatatofu': {url: 'https://iwataasks.nintendo.com/interviews/wiiu/splatoon/0/0', steps: [{hold: 2},
    {find: ['There was a white thing and a black thing shaped like blocks of tofu'], y: 790, hold: 10}]},
  'iwata1': {url: 'https://iwataasks.nintendo.com/interviews/wiiu/splatoon/0/1/', steps: [{hold: 3},
    {find: ['I think having that prototype to play was a big factor.'], hold: 9}]},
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
    const b = Array.from(document.querySelectorAll('button, a[role=button]')).find(x => /^(비필수사항 거부|Reject non-essential|Reject all|Reject|모두 거부|Decline|No,? thanks|Not now)$/i.test((x.textContent || '').trim()));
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
// Rectangles of further texts that stand in the same parked view (step.also).
async function also(page, texts, px) { if (!texts) return undefined; const out = []; for (const text of texts) { const lines = await page.evaluate(LOCATE, text); out.push({text, lines: lines ? px(lines) : null}); } return out; }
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
      if (shot.decline) { await page.mouse.click(shot.decline[0] / Z, shot.decline[1] / Z); await sleep(1500); meta.cookies = 'declined (Reject)'; }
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
              const delta = lines[0].y - (step.y || FOCUS_Y) / Z;  // step.y: where the sentence is parked, in video pixels
              if (Math.abs(delta) < 4) break;
              await wheelBy(page, delta, Math.max(6, Math.min(48, Math.round(Math.abs(delta) / 70)))); await sleep(700);
              lines = await page.evaluate(LOCATE, used); if (!lines) break;
            }
            if (!lines) { meta.marks.push({text: used, found: false}); continue; }
            await sleep(600); lines = await page.evaluate(LOCATE, used) || lines; const start = now();
            await page.screenshot({path: path.join(OUT, `${id}-${++n}.png`)}).catch(() => {});
            await sleep(step.hold * 1000);
            const after = await page.evaluate(LOCATE, used) || lines;
            meta.marks.push({text: used, found: true, start, end: now(), lines: px(lines), also: await also(page, step.also, px), stable: JSON.stringify(after) === JSON.stringify(lines), still: `${id}-${n}.png`});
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
