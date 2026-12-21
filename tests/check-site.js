// Run from the repo root: node tests/check-site.js  (needs Playwright)
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..');
const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml' };
const server = http.createServer((q, r) => {
  let p = decodeURIComponent(q.url.split('?')[0]); if (p === '/') p = '/index.html';
  const f = path.join(root, p);
  if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
const fails = []; const ok = (c, m) => { if (!c) fails.push(m); };

(async () => {
  await new Promise(r => server.listen(0, r));
  const base = `http://localhost:${server.address().port}/`;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 360, height: 800 } });
  // Only local files are under test; outside services are not.
  await page.route('**/*', r => /localhost|fonts\.g/.test(r.request().url()) ? r.continue() : r.abort());
  page.on('pageerror', e => fails.push(`script error on ${page.url()}: ${e.message}`));
  const pages = fs.readdirSync(root).filter(f => f.endsWith('.html'));

  for (const f of pages) {
    if (f === 'fitness-dashboard.html') continue; // instant redirect to Power BI
    await page.goto(base + f, { waitUntil: 'load' });
    const d = await page.evaluate(() => ({
      over: document.documentElement.scrollWidth - innerWidth, text: document.body.innerText, title: document.title,
      noAlt: [...document.images].filter(i => !i.hasAttribute('alt')).length,
      refs: [...document.querySelectorAll('a[href],img[src],link[href],script[src]')].map(e => e.href || e.src),
    }));
    ok(d.title, `${f}: no title`);
    ok(d.over <= 0, `${f}: scrolls sideways by ${d.over}px at 360px`);
    ok(!d.noAlt, `${f}: ${d.noAlt} images without alt`);
    for (const bad of ['extracted from NITDA', '4.47B', ...(f === 'index.html' ? ['68+', '98%', 'IBM'] : [])]) ok(!d.text.includes(bad), `${f}: contains "${bad}"`);
    if (/3,000/.test(d.text) && /NITDA/.test(d.text)) ok(/sample data/i.test(d.text), `${f}: NITDA not labelled`);
    if (!['index.html', 'mubarak-travel.html'].includes(f)) ok(d.refs.some(u => /\/(index\.html)?(#.*)?$/.test(u.replace(base, '/'))), `${f}: no link home`);
    for (const u of new Set(d.refs.filter(u => u.startsWith(base)))) {
      const [p, h] = u.slice(base.length).split('#'); const file = path.join(root, decodeURIComponent(p.split('?')[0]) || 'index.html');
      if (!fs.existsSync(file)) fails.push(`${f}: broken link ${p}`);
      else if (h && file.endsWith('.html')) ok(new RegExp(`id="${h}"`).test(fs.readFileSync(file, 'utf8')), `${f}: missing anchor #${h}`);
    }
  }
  for (const h of ['portfolio', 'resume', 'blog', 'contact', 'about', 'nonsense']) {
    await page.goto('about:blank'); await page.goto(`${base}index.html#${h}`); await page.waitForTimeout(700);
    const s = await page.evaluate(() => ({ y: scrollY, h1: !!document.querySelector('h1')?.offsetHeight }));
    ok(s.h1, `#${h}: blank page`); if (h !== 'nonsense') ok(s.y > 200, `#${h}: does not reach a section`);
  }
  ok(await page.$('form[name=contact][data-netlify=true]'), 'contact form not set up for Netlify');

  await page.goto(base + 'food-price-tracker.html'); await page.waitForSelector('#tracker:not([hidden])');
  const rice = await page.textContent('#now'); await page.selectOption('#food', 'Eggs');
  const foods = await page.$$eval('#food option', o => o.map(x => x.value));
  ok(foods.length === 15, 'tracker: expected 15 foods'); ok(await page.textContent('#now') !== rice, 'tracker: price does not change with food');
  for (const f of foods) for (const st of ['Both', 'Borno', 'Yobe']) {
    await page.selectOption('#food', f); await page.selectOption('#state', st);
    const v = await page.evaluate(() => document.querySelector('#tracker').innerText + document.querySelector('#chart .line').getAttribute('d'));
    ok(!/NaN|undefined|Infinity/.test(v) && (await page.$$('#markets tr')).length > 0, `tracker: bad output for ${f}, ${st}`);
  }
  ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'tracker: scrolls sideways once loaded');

  const plain = await browser.newPage({ javaScriptEnabled: false }); await plain.goto(base + 'index.html');
  const t = await plain.textContent('body'); ok(/Acknowledged/.test(t) && /919/.test(t), 'hero chart unlabelled without JavaScript');
  const calm = await browser.newPage({ reducedMotion: 'reduce' }); await calm.goto(base + 'index.html');
  ok(!(await calm.$('.records.is-messy')), 'hero animates with reduced motion');

  const toml = fs.readFileSync(path.join(root, 'netlify.toml'), 'utf8');
  for (const o of ['nitda-report', 'uk-accident-report', 'blog-data-analyst']) ok(toml.includes(`/${o}.html`), `no redirect for ${o}.html`);
  ok(!/to = "\/index\.html"\s+status = 200/.test(toml), 'unknown URLs still show the homepage');
  await browser.close(); server.close();
  console.log(fails.length ? `FAIL (${fails.length})\n` + fails.join('\n') : `PASS: ${pages.length} pages`);
  process.exit(fails.length ? 1 : 0);
})();
