// Print the sentences of each source page that hold the wanted words, so the recorder can park on the exact text.
// usage: node probe-text.cjs [id ...]
const puppeteer = require('../../../motion-canvas/node_modules/puppeteer'); const path = require('path');
const PAGES = {
  playforum: ['https://www.playforum.net/news/articleView.html?idxno=635913', /18억|20만 장|경험이 없|코딩/],
  inven: ['https://m.inven.co.kr/webzine/wznews.php?idx=323777', /wasd|네모|코딩|졸리|거의 전부|8개월|갈아엎|게임을 좋아/i],
  layerz: ['https://studio.layerz.co.kr/insight/slotbound-202612', /18억|2025년 10월|8개월|체험판|데모|경험이 전혀/],
  hai: ['https://hai.stanford.edu/news/inside-the-ai-index-12-takeaways-from-the-2026-report', /22|entry-level|older/i],
  signalfire: ['https://www.signalfire.com/blog/signalfire-state-of-talent-report-2026', /76%|65%|new grad/i],
  techradar: ['https://www.techradar.com/pro/salesforce-ceo-says-no-plans-to-hire-more-engineers-as-ai-is-doing-a-great-job', /engineer/i],
  techexpress: ['https://thetechnologyexpress.com/salesforce-hired-zero-engineers-in-fiscal-2026-benioff-says/', /zero|no new|engineer/i],
  fortune: ['https://fortune.com/2026/04/27/salesforce-ceo-marc-benioff-hiring-1000-new-grads-ai-jobs/', /1,000|interns/i],
  ieum: ['https://ieumoffice.com/', /다운로드|무료|교사|\d{2,3},\d{3}/],
  ieumstory: ['https://ieumoffice.com/story', /교사|전공|포기|3,000|3천|삼천|코딩|강의/],
  github: ['https://github.com/pblsketch?tab=repositories', /repositories|stars/i],
  asan: ['https://www.asanfocus.co.kr/news/articleView.html?idxno=56781', /교사|전공|다운로드|3천|3000|3,000/],
  anthropic: ['https://www.anthropic.com/research/economic-index-march-2026-report', /six months|6 months|success|percentage point/i],
  digitaltrends: ['https://www.digitaltrends.com/web/youtube-dating-service-co-founder/', /dating|upload/i],
  tubefilter: ['https://www.tubefilter.com/2016/03/15/youtube-dating-site-steve-chen/', /dating|upload/i],
  iwata0: ['https://iwataasks.nintendo.com/interviews/wiiu/splatoon/0/0', /seventy|six months|tofu|block/i],
  iwata1: ['https://iwataasks.nintendo.com/interviews/wiiu/splatoon/0/1/', /so much fun|prototype|core gameplay/i],
  steam: ['https://store.steampowered.com/app/4459590/', /리뷰|평가|옵티마|Optima|AI|출시/i],
};
(async () => {
  const ids = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(PAGES);
  const browser = await puppeteer.launch({headless: false, userDataDir: path.join(process.env.TEMP, 'chrome-probe-' + Date.now()), args: ['--window-size=1280,900', '--window-position=-2600,40', '--lang=ko-KR', '--no-first-run'], defaultViewport: null});
  await Promise.all(ids.map(async id => {
    const [url, re] = PAGES[id], page = await browser.newPage();
    try {
      await page.goto(url, {waitUntil: 'domcontentloaded', timeout: 60000}); await page.waitForNetworkIdle({idleTime: 1000, timeout: 12000}).catch(() => {}); await new Promise(r => setTimeout(r, 1500));
      const t = await page.evaluate(() => document.body.innerText); const rows = t.split(/\n+/).map(x => x.trim()).filter(x => re.test(x)).slice(0, 26);
      console.log(`\n### ${id} | ${await page.title()} | ${t.length} chars\n` + rows.map(x => '- ' + x.slice(0, 330)).join('\n'));
    } catch (e) { console.log(`\n### ${id} ERROR ${String(e).slice(0, 160)}`); }
    await page.close().catch(() => {});
  })); await browser.close();
})();
