// Read-only diagnosis: after the recorder's clean-up and a wheel scroll, report which ancestor of a sentence is not displayed and why.
const path = require('path'); const puppeteer = require(path.join(__dirname, '../../../motion-canvas/node_modules/puppeteer'));
const {SHOTS, tidy, dismiss} = require('./record-browser.cjs'); const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const [id, ...texts] = process.argv.slice(2); const shot = SHOTS[id]; const Z = shot.zoom || 2;
  const browser = await puppeteer.launch({headless: false, userDataDir: path.join(process.env.TEMP, 'chrome-probe-' + Date.now()), args: [`--window-size=${1920 / Z},${1080 / Z + 100}`, '--window-position=-2600,40', '--lang=ko-KR', '--no-first-run', '--hide-scrollbars', `--force-device-scale-factor=${Z}`], defaultViewport: {width: 1920 / Z, height: 1080 / Z, deviceScaleFactor: 0}});
  const page = await browser.newPage(); await page.goto(shot.url, {waitUntil: 'domcontentloaded', timeout: 90000}); await page.waitForNetworkIdle({idleTime: 1200, timeout: 20000}).catch(() => {}); await sleep(2500);
  await dismiss(page); await sleep(1200); if (shot.tidy) { await tidy(page, shot.tidy); await sleep(1500); }
  const report = async label => { for (const text of texts) { const out = await page.evaluate(t => {
      const norm = s => s.replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"').toLowerCase(); const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
      while ((n = w.nextNode())) { if (!norm(n.data).includes(norm(t)) || /^(SCRIPT|STYLE)$/.test(n.parentElement.tagName)) continue; const chain = [];
        for (let e = n.parentElement; e && e !== document.body; e = e.parentElement) { const st = getComputedStyle(e); const r = e.getBoundingClientRect(); if (st.display === 'none' || e.classList.contains('yc-hidden-by-recorder') || st.position === 'sticky' || st.position === 'fixed') chain.push(e.tagName + '.' + String(e.className).slice(0, 80) + '#' + e.id + ' display=' + st.display + ' pos=' + st.position + ' top=' + Math.round(r.top) + ' h=' + Math.round(r.height)); }
        return {rectTop: Math.round(n.parentElement.getBoundingClientRect().top), chain}; } return null; }, text); console.log(label, '|', text.slice(0, 30), '|', JSON.stringify(out)); } };
  await report('before scroll'); await page.mouse.move(480, 280);
  for (let i = 0; i < 40; i++) { await page.mouse.wheel({deltaY: 24}); await sleep(16); } await sleep(1500); await report('after 960 wheel');
  for (let i = 0; i < 30; i++) { await page.mouse.wheel({deltaY: 24}); await sleep(16); } await sleep(1500); await report('after 1680 wheel');
  await browser.close();
})().catch(e => { console.error(String(e)); process.exit(1); });
