// List the media that OpenAI's two announcement pages load (video elements, iframes,
// media network responses) and save each page's visible text for quote checks.
// Usage: node projects/gpt-ada-game-dev-claims/production/probe-media.cjs
const puppeteer = require('../../../motion-canvas/node_modules/puppeteer');
const fs = require('fs'), path = require('path');
const P = path.resolve(__dirname, '..'); const OUT = path.join(P, 'production/local/probe'); fs.mkdirSync(OUT, {recursive: true});
const sleep = ms => new Promise(r => setTimeout(r, ms));
const PAGES = {voyager: 'https://openai.com/ko-KR/index/voyager/', gamedev: 'https://openai.com/ko-KR/index/next-generation-game-development/'};
(async () => {
  const browser = await puppeteer.launch({headless: false, userDataDir: path.join(process.env.TEMP, 'chrome-probe'), args: ['--window-size=1920,1180', '--lang=ko-KR', '--no-first-run'], defaultViewport: {width: 1920, height: 1080}});
  for (const [id, url] of Object.entries(PAGES)) {
    const page = await browser.newPage(); const net = [];
    page.on('response', r => { const u = r.url(), t = (r.headers()['content-type'] || ''); if (/video|mpegurl|dash/i.test(t) || /\.(mp4|m3u8|webm|mov)(\?|$)/i.test(u) || /vimeo|mux\.com|cloudflarestream/i.test(u)) net.push({url: u, type: t, status: r.status(), length: r.headers()['content-length'] || null}); });
    await page.goto(url, {waitUntil: 'domcontentloaded', timeout: 90000}); await sleep(6000);
    const title = await page.title(); const blocked = /just a moment|attention required|verify you are human/i.test(title);
    if (!blocked) {
      await page.evaluate(() => { const b = Array.from(document.querySelectorAll('button')).find(x => /비필수사항 거부|Reject non-essential/i.test(x.textContent || '')); if (b) b.click(); });
      const h = await page.evaluate(() => document.body.scrollHeight);
      for (let y = 0; y < h; y += 500) { await page.evaluate(v => window.scrollTo(0, v), y); await sleep(700); }
      await sleep(3000);
    }
    const dom = await page.evaluate(() => ({
      videos: Array.from(document.querySelectorAll('video')).map(v => { const r = v.getBoundingClientRect(); return {src: v.currentSrc || v.src || null, sources: Array.from(v.querySelectorAll('source')).map(s => s.src), poster: v.poster || null, duration: v.duration || null, w: v.videoWidth, h: v.videoHeight, top: Math.round(r.top + window.scrollY), near: (v.closest('figure, section, div')?.innerText || '').slice(0, 80)}; }),
      iframes: Array.from(document.querySelectorAll('iframe')).map(f => f.src),
      links: Array.from(document.querySelectorAll('a[href]')).map(a => a.href).filter(h => /youtube|youtu\.be|vimeo|github|higgsfield|download|\.zip|\.dmg/i.test(h)),
      text: document.querySelector('main')?.innerText || document.body.innerText, height: document.body.scrollHeight}));
    fs.writeFileSync(path.join(OUT, id + '.txt'), dom.text, 'utf8'); delete dom.text;
    fs.writeFileSync(path.join(OUT, id + '.json'), JSON.stringify({url, title, blocked, ...dom, network: net}, null, 2), 'utf8');
    console.log(id, title, 'blocked', blocked, 'videos', dom.videos.length, 'net', net.length, 'height', dom.height);
    await page.close();
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
