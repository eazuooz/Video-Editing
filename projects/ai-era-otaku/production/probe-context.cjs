// Print the text around given words on a page. usage: node probe-context.cjs <url> <word> [word ...]
const puppeteer = require('../../../motion-canvas/node_modules/puppeteer'); const path = require('path');
(async () => { const [url, ...words] = process.argv.slice(2); const b = await puppeteer.launch({headless: false, userDataDir: path.join(process.env.TEMP, 'chrome-ctx-' + Date.now()), args: ['--window-size=1280,900', '--window-position=-2600,40', '--lang=ko-KR', '--no-first-run'], defaultViewport: null}); const p = await b.newPage();
  await p.goto(url, {waitUntil: 'domcontentloaded', timeout: 60000}); await p.waitForNetworkIdle({idleTime: 1000, timeout: 12000}).catch(() => {}); const t = await p.evaluate(() => document.body.innerText);
  for (const w of words) { let i = -1, n = 0; while ((i = t.indexOf(w, i + 1)) >= 0 && n++ < 3) console.log(`[${w}] ...${t.slice(Math.max(0, i - 160), i + 260).replace(/\s+/g, ' ')}...\n`); } await b.close(); })();
