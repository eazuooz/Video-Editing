// Print the context around a pattern in a page's visible text (read-only; no interaction).
const path = require('path'); const puppeteer = require(path.join(__dirname, '../../../motion-canvas/node_modules/puppeteer'));
(async () => {
  const [url, pattern] = process.argv.slice(2); const re = new RegExp(pattern, 'gi');
  const browser = await puppeteer.launch({headless: false, userDataDir: path.join(process.env.TEMP, 'chrome-probe-' + Date.now()), args: ['--window-size=1000,700', '--lang=ko-KR', '--no-first-run'], defaultViewport: {width: 960, height: 540}});
  const page = await browser.newPage(); await page.goto(url, {waitUntil: 'domcontentloaded', timeout: 90000}); await new Promise(r => setTimeout(r, 6000));
  const text = await page.evaluate(() => document.body.innerText); console.log('title', await page.title(), 'chars', text.length);
  let m; let n = 0; while ((m = re.exec(text)) && n++ < 8) console.log(JSON.stringify(text.slice(Math.max(0, m.index - 160), m.index + 200)));
  await browser.close();
})().catch(e => { console.error(String(e)); process.exit(1); });
