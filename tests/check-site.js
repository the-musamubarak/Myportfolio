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
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); // draws the 3D map without a graphics card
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
      else if (h && file.endsWith('.html')) ok(new RegExp(`(id|data-page)="${h}"`).test(fs.readFileSync(file, 'utf8')), `${f}: missing anchor #${h}`);
    }
  }
  for (const h of ['portfolio', 'resume', 'blog', 'contact', 'about', 'nonsense']) {
    await page.goto('about:blank'); await page.goto(`${base}index.html#${h}`); await page.waitForTimeout(700);
    const s = await page.evaluate(() => ({ y: scrollY, h1: !!document.querySelector('h1')?.offsetHeight }));
    ok(s.h1, `#${h}: blank page`); if (h !== 'nonsense') ok(s.y > 200, `#${h}: does not reach a section`);
  }
  ok(await page.$('form[name=contact][data-netlify=true]'), 'contact form not set up for Netlify');

  // Economy dashboard: complete live data, then each kind of failure. No real services are called.
  const saved = JSON.parse(require('fs').readFileSync('assets/data/economy.json', 'utf8'));
  for (const mode of ['live', 'down', 'partial']) {
    const eco = await browser.newPage({ viewport: { width: 360, height: 800 } }); const errs = []; eco.on('pageerror', e => errs.push(e.message));
    await eco.route('https://api.worldbank.org/**', r => {
      if (mode === 'down') return r.abort();
      const rows = [];
      for (const i in saved.data) for (const c in saved.data[i]) for (const y in saved.data[i][c])
        if (!(mode === 'partial' && c === 'GHA')) rows.push({ indicator: { id: i }, countryiso3code: c, date: y, value: i === 'FP.CPI.TOTL.ZG' && c === 'NGA' && y === '2025' ? 77.7 : saved.data[i][c][y] });
      return r.fulfill({ headers: { 'access-control-allow-origin': '*' }, json: [{ pages: 1, lastupdated: '2027-01-15' }, rows] });
    });
    await eco.route('https://open.er-api.com/**', r => mode === 'down' ? r.abort() : r.fulfill({ headers: { 'access-control-allow-origin': '*' }, json: { rates: saved.rates, time_last_update_unix: 1800000000 } }));
    await eco.goto(base + 'economy-dashboard.html'); await eco.waitForSelector('#board:not([hidden])');
    const kpis = await eco.textContent('#kpis'), status = await eco.textContent('#status');
    ok(kpis.includes('77.7%') === (mode === 'live'), `economy ${mode}: wrong data shown`);
    ok(/copy saved on/.test(status) === (mode !== 'live'), `economy ${mode}: status is misleading: ${status}`);
    if (mode === 'live') for (const c of ['NGA', 'GHA', 'KEN', 'ZAF', 'EGY']) for (const y of ['2000', '2010', '2015', '2020']) {
      await eco.selectOption('#country', c); await eco.selectOption('#since', y);
      const out = await eco.evaluate(() => document.querySelector('#board').innerHTML);
      ok(!/NaN|undefined|Infinity/.test(out) && (out.match(/<svg[^>]*role="img"/g) || []).length === 6, `economy: bad output for ${c} from ${y}`);
    }
    ok(await eco.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `economy ${mode}: scrolls sideways`);
    ok(!errs.length, `economy ${mode}: ${errs}`); await eco.close();
  }

  // Health dashboard: every page, measure and year draws; filters, links, map clicks, pictures and failures behave.
  const states = JSON.parse(fs.readFileSync('assets/data/health-states.json', 'utf8'));
  const bad = () => { const m = document.querySelector('main'); return /NaN|undefined|Infinity/.test(m.innerHTML) || document.documentElement.scrollWidth > innerWidth || [...m.querySelectorAll('.panel')].some(d => d.offsetParent && !d.querySelector('svg, .empty')); };
  await Promise.all([[360, 'flat'], [1440, 'flat']].map(async ([w, view]) => {
    const h = await browser.newPage({ viewport: { width: w, height: 800 } }); const errs = []; h.on('pageerror', e => errs.push(e.message));
    for (const t of ['overview', 'malaria', 'vaccines', 'children', 'mothers', 'water']) {
      await h.goto('about:blank'); await h.goto(`${base}health-dashboard.html#${t}?view=${view}`); await h.waitForSelector('#board:not([hidden])');
      for (const m of await h.$$eval('#measure option', o => o.map(x => x.value))) {
        await h.selectOption('#measure', m); const n = await h.$$eval('#years button', b => b.length); ok(n === Object.keys(states.measures[m].years).length, `health ${m}: wrong years`);
        for (let i = 0; i < n; i++) { await h.click(`#years button:nth-child(${i + 1})`); ok(!await h.evaluate(bad), `health ${t} ${m} year ${i} at ${w}px: bad output`); }
        const y = await h.textContent('#years [aria-pressed=true]'), v = states.measures[m].years[y].v[states.places.indexOf('Kano')];
        await h.selectOption('#place', 'Kano'); ok((await h.textContent('#profile-big')).startsWith(/per 1,000/.test(await h.textContent('#profile-big')) ? String(Math.round(v)) : String(+v.toFixed(1))), `health ${m}: Kano shows the wrong figure`);
        ok(await h.$$eval('#rank li', l => l.length) === 37 && await h.$$eval('#matrix-body tr', l => l.length) === 37, `health ${m}: not all 37 shown`);
        await h.selectOption('#place', 'North West'); ok(await h.$$eval('#rank li', l => l.length) === 7, `health ${m}: zone filter`); await h.selectOption('#place', 'Nigeria');
      }
    }
    for (const t of ['tb', 'covid', 'yearly']) {
      await h.click(`nav [data-page=${t}]`); await h.waitForFunction(t => document.querySelector(`nav [data-page=${t}]`).hasAttribute('aria-current'), t);
      ok(!await h.evaluate(bad), `health ${t} at ${w}px: bad output`); await h.selectOption('#from', '2022'); ok(!await h.evaluate(bad), `health ${t} from 2022: bad output`); await h.selectOption('#to', '2022'); ok(!await h.evaluate(bad), `health ${t} only 2022: bad output`);
    }
    ok(!errs.length, `health ${w}px: ${errs}`); await h.close();
  }));
  const map = await browser.newPage({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' }); const merr = []; map.on('pageerror', e => merr.push(e.message));
  await map.goto(base + 'health-dashboard.html#malaria?place=Kano&vs=Lagos&year=2018'); await map.waitForSelector('#map canvas');
  ok(await map.textContent('#profile-title') === 'Kano' && await map.textContent('#years [aria-pressed=true]') === '2018' && await map.inputValue('#vs') === 'Lagos', 'health: shared link not restored');
  await map.waitForTimeout(500); await map.locator('#map').scrollIntoViewIfNeeded(); const area = await map.locator('#map canvas').boundingBox(); await map.mouse.click(area.x + area.width / 2, area.y + area.height / 2);
  await map.waitForTimeout(300); ok(!['Kano', 'All Nigeria'].includes(await map.textContent('#profile-title')), 'health: clicking the 3D map picks nothing');
  for (const how of ['#snap-all', '#map-card .mini', '#download']) {
    if (how === '#snap-all') await map.click('#snap'); const [d] = await Promise.all([map.waitForEvent('download', { timeout: 30000 }), map.click(how)]);
    ok(fs.statSync(await d.path()).size > 5000, `health: ${how} saved an empty file`);
  }
  ok(!merr.length, `health map: ${merr}`); await map.close();
  const no3d = await browser.newPage(); await no3d.route('**/health-map.js', r => r.abort()); await no3d.goto(base + 'health-dashboard.html'); await no3d.waitForSelector('svg.flat'); ok(await no3d.$$eval('.flat path', p => p.length) === 37, 'health: no flat map when 3D fails'); await no3d.close();
  const lost = await browser.newPage(); await lost.route('**/health-states.json', r => r.abort()); await lost.goto(base + 'health-dashboard.html');
  await lost.waitForSelector('#status.saved'); ok(/could not be loaded/.test(await lost.textContent('#status')), 'health: missing data not explained'); await lost.close();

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

  // SQL case: solved from start to finish, then the ways it can go wrong.
  const sql = await browser.newPage({ viewport: { width: 360, height: 800 }, reducedMotion: 'reduce' }); const serr = []; sql.on('pageerror', e => serr.push(e.message));
  await sql.goto(base + 'sql-detective.html');
  const say = async (n, code, want) => {
    if (code) await sql.fill(`#clue${n} textarea`, code);
    await sql.click(`#clue${n} .run`);
    try { await sql.waitForFunction(([i, w]) => new RegExp(w).test(document.querySelector(`#clue${i} .say`).textContent), [n, want], { timeout: 9000 }); }
    catch (e) { fails.push(`sql case: clue ${n} wanted "${want}", got "${await sql.textContent(`#clue${n} .say`)}"`); }
  };
  ok(await sql.isHidden('#clue2') && await sql.isHidden('#accuse') && await sql.isHidden('#closed'), 'sql case: later parts open too early');
  await say(1, '', 'blank to fill'); await say(1, 'SELECT nope FROM refunds', 'no column called nope'); await say(1, 'SELECT * FROM nope', 'no table called nope');
  await say(1, 'DROP TABLE refunds', 'nothing to show'); await say(1, 'SELECT * FROM refunds', '^26 rows. Not the evidence');
  await say(1, 'WITH RECURSIVE a(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM a) SELECT COUNT(*) FROM a', 'took too long');
  await say(1, 'SELECT * FROM sales a, sales b', 'More than 1,000 rows');
  await say(1, "select sum(amount) from refunds where refunded_on like '2026-11%'", 'the evidence'); // another way to write it
  for (let n = 2; n <= 5; n++) { await sql.click(`#clue${n} .show`); await say(n, '', 'the evidence'); ok(await sql.isVisible(`#clue${n} .receipt`), `sql case: no receipt for clue ${n}`); }
  ok(await sql.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'sql case: scrolls sideways');
  await sql.reload(); ok(await sql.isVisible('#accuse'), 'sql case: progress lost on refresh');
  await sql.click('.names button:text-is("Grace")'); ok(/Not Grace/.test(await sql.textContent('#verdict')) && await sql.isHidden('#closed'), 'sql case: wrong person accepted');
  await sql.click('.names button:text-is("Victor")'); ok(await sql.isVisible('#closed'), 'sql case: right person refused');
  await sql.click('#again'); await sql.waitForLoadState(); await sql.waitForSelector('#skip'); ok(await sql.isHidden('#clue2'), 'sql case: does not start again');
  await sql.click('#skip'); ok(await sql.isVisible('#clue5') && await sql.isVisible('#accuse'), 'sql case: cannot open every clue');
  ok(!serr.length, `sql case: ${serr}`); await sql.close();
  const cut = await browser.newPage(); await cut.route('**/*.wasm', r => r.abort()); await cut.goto(base + 'sql-detective.html'); await cut.click('#clue1 .show'); await cut.click('#clue1 .run');
  await cut.waitForFunction(() => /could not load/.test(document.querySelector('#clue1 .say').textContent), null, { timeout: 9000 }).catch(() => fails.push('sql case: failed load not explained')); await cut.close();

  const toml = fs.readFileSync(path.join(root, 'netlify.toml'), 'utf8');
  for (const o of ['nitda-report', 'uk-accident-report', 'blog-data-analyst']) ok(toml.includes(`/${o}.html`), `no redirect for ${o}.html`);
  ok(!/to = "\/index\.html"\s+status = 200/.test(toml), 'unknown URLs still show the homepage');
  await browser.close(); server.close();
  console.log(fails.length ? `FAIL (${fails.length})\n` + fails.join('\n') : `PASS: ${pages.length} pages`);
  process.exit(fails.length ? 1 : 0);
})();
