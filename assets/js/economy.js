(function () {
  var root = document.getElementById('economy'); if (!root) return;
  var WORLD_BANK = 'https://api.worldbank.org/v2/country/NGA;GHA;KEN;ZAF;EGY/indicator/{codes}?source=2&format=json&per_page=5000&date=2000:2035';
  var RATES = 'https://open.er-api.com/v6/latest/USD';
  var COUNTRIES = {
    NGA: { name: 'Nigeria', money: 'NGN', word: 'naira', color: 'var(--m1)' },
    GHA: { name: 'Ghana', money: 'GHS', word: 'cedi', color: 'var(--m2)' },
    KEN: { name: 'Kenya', money: 'KES', word: 'shilling', color: 'var(--m3)' },
    ZAF: { name: 'South Africa', money: 'ZAR', word: 'rand', color: 'var(--m4)' },
    EGY: { name: 'Egypt', money: 'EGP', word: 'pound', color: 'var(--m5)' }
  };
  var pct = function (v) { return v.toFixed(1) + '%'; };
  var usd = function (v) { return '$' + (Math.abs(v) >= 1e9 ? (v / 1e9).toFixed(1) + 'bn' : Math.round(v).toLocaleString('en')); };
  var rate = function (v) { return v.toLocaleString('en', { maximumFractionDigits: v < 100 ? 2 : 0 }); };
  var INDICATORS = {
    'FP.CPI.TOTL.ZG': ['Inflation', pct],
    'NY.GDP.MKTP.KD.ZG': ['Economic growth', pct],
    'NY.GDP.MKTP.CD': ['Size of economy (US dollars)', usd],
    'NY.GDP.MKTP.KD': ['Size of economy (2015 US dollars)', usd],
    'NY.GDP.PCAP.KD': ['Output per person (2015 US dollars)', usd],
    'PA.NUS.FCRF': ['Local currency per US dollar', rate],
    'FI.RES.TOTL.CD': ['Foreign reserves', usd],
    'BX.TRF.PWKR.CD.DT': ['Money sent home from abroad', usd],
    'NV.AGR.TOTL.ZS': ['Farming, share of economy', pct],
    'NV.IND.TOTL.ZS': ['Industry, share of economy', pct],
    'NV.SRV.TOTL.ZS': ['Services, share of economy', pct],
    'EG.ELC.ACCS.ZS': ['People with electricity', pct],
    'IT.NET.USER.ZS': ['People using the internet', pct]
  };
  var $ = function (id) { return document.getElementById(id); };
  var state = null;

  function el(tag, attrs, text) {
    var e = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  }
  function html(tag, text, cls) {
    var e = document.createElement(tag);
    if (text != null) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  }

  /* ---------- data ---------- */
  function points(code, c, from) {
    var years = (state.data[code] || {})[c] || {};
    return Object.keys(years).map(Number).filter(function (y) { return y >= (from || 0); }).sort(function (a, b) { return a - b; })
      .map(function (y) { return { x: y, y: years[y] }; });
  }
  var last = function (list) { return list[list.length - 1]; };

  function getJSON(url) {
    var stop = new AbortController(), timer = setTimeout(function () { stop.abort(); }, 12000);
    return fetch(url, { signal: stop.signal }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .finally(function () { clearTimeout(timer); });
  }
  function readBank(reply) {
    var data = {};
    if (!reply[1] || reply[0].pages > 1) throw new Error('unexpected reply');
    reply[1].forEach(function (r) {
      if (r.value == null) return;
      var a = data[r.indicator.id] = data[r.indicator.id] || {};
      (a[r.countryiso3code] = a[r.countryiso3code] || {})[r.date] = r.value;
    });
    // Use the live reply only if it is complete, so charts never mix or miss countries.
    Object.keys(INDICATORS).forEach(function (code) {
      Object.keys(COUNTRIES).forEach(function (c) { if (!data[code] || !data[code][c]) throw new Error('missing ' + code + ' ' + c); });
    });
    return { data: data, updated: reply[0].lastupdated };
  }
  function readRates(reply) {
    var rates = {};
    Object.keys(COUNTRIES).forEach(function (c) {
      var m = COUNTRIES[c].money, v = reply.rates[m];
      if (!(v > 0)) throw new Error('missing ' + m);
      rates[m] = v;
    });
    return { rates: rates, ratesTime: reply.time_last_update_unix };
  }
  function load() {
    $('refresh').disabled = true; $('status').textContent = 'Getting the latest figures…';
    var bank = getJSON(WORLD_BANK.replace('{codes}', Object.keys(INDICATORS).join(';'))).then(readBank).catch(function () { return null; });
    var fx = getJSON(RATES).then(readRates).catch(function () { return null; });
    return Promise.all([bank, fx]).then(function (r) {
      if (r[0] && r[1]) return [r[0], r[1], null];
      return getJSON('assets/data/economy.json').then(function (s) { return [r[0], r[1], s]; });
    }).then(function (r) {
      var b = r[0] || r[2], f = r[1] || r[2];
      state = { data: b.data, updated: b.updated, rates: f.rates, ratesTime: f.ratesTime, liveBank: !!r[0], liveRates: !!r[1] };
      var day = function (d) { return new Date(d).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }); };
      $('status').textContent = (state.liveBank ? 'Live: World Bank figures, last updated ' + day(state.updated) : 'World Bank could not be reached. Showing a copy saved on ' + day(r[2].saved)) + '. ' +
        (state.liveRates ? 'Live: exchange rates from ' + day(state.ratesTime * 1000) : 'Exchange rates could not be reached. Showing rates from ' + day(state.ratesTime * 1000)) + '.';
      $('status').className = state.liveBank && state.liveRates ? 'live' : 'saved';
      $('board').hidden = false; draw();
    }).catch(function () {
      $('status').className = 'saved';
      $('status').textContent = 'The figures could not be loaded. Check your connection, then select Refresh.';
    }).finally(function () { $('refresh').disabled = false; });
  }

  /* ---------- charts ---------- */
  function ticks(min, max) {
    var raw = (max - min) / 4 || 1, p = Math.pow(10, Math.floor(Math.log10(raw)));
    var step = [1, 2, 2.5, 5, 10].map(function (k) { return k * p; }).filter(function (s) { return s >= raw * .999; })[0];
    var out = []; for (var v = Math.floor(min / step) * step; v < max + step * .999; v += step) out.push(+v.toPrecision(10));
    return out;
  }
  // kind: line, bars or stack. series: [{name, color, points, faint}]
  function chart(id, kind, series, o) {
    var box = $(id), W = Math.max(260, box.clientWidth), H = o.height || 270, T = 14, B = 28, R = 12;
    series = series.filter(function (s) { return s.points.length; });
    var xs = [], ys = [0];
    series.forEach(function (s) { s.points.forEach(function (p) { if (xs.indexOf(p.x) < 0) xs.push(p.x); ys.push(p.y); }); });
    xs.sort(function (a, b) { return a - b; });
    var at = function (s, x) { return s.points.filter(function (p) { return p.x === x; })[0]; };
    if (kind === 'stack') xs = xs.filter(function (x) { return series.every(function (s) { return at(s, x); }); });
    var t = o.ticks || ticks(Math.min.apply(null, ys), Math.max.apply(null, ys)), lo = t[0], hi = last(t);
    var L = 14 + 7.6 * Math.max.apply(null, t.map(function (v) { return o.axis(v).length; }));
    var band = (W - L - R) / xs.length, bars = kind !== 'line';
    var x = function (v) { return bars ? L + band * (xs.indexOf(v) + .5) : L + (W - L - R) * (v - xs[0]) / ((last(xs) - xs[0]) || 1); };
    var y = function (v) { return T + (H - T - B) * (hi - v) / (hi - lo); };
    var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, role: 'img', tabindex: 0, 'aria-label': o.label + ' Use the left and right arrow keys to read each year.' });
    t.forEach(function (v) {
      svg.append(el('line', { x1: L, x2: W - R, y1: y(v), y2: y(v), class: v === 0 ? 'base' : 'grid' }), el('text', { x: L - 8, y: y(v) + 4, 'text-anchor': 'end' }, o.axis(v)));
    });
    var every = Math.ceil(xs.length / ((W - L) / 52));
    xs.forEach(function (v, i) { if ((xs.length - 1 - i) % every === 0) svg.append(el('text', { x: Math.min(x(v), W - 17), y: H - 7, 'text-anchor': 'middle' }, v)); });
    var hair = el('line', { y1: T, y2: H - B, class: 'hair', visibility: 'hidden' }); svg.append(hair);
    if (bars) {
      xs.forEach(function (v) {
        var base = 0, w = Math.min(28, band * .72);
        series.forEach(function (s) {
          var p = at(s, v), a = y(base + p.y), b = y(base), top = Math.min(a, b), h = Math.abs(a - b);
          svg.append(el('rect', { x: x(v) - w / 2, y: top, width: w, height: Math.max(1, h - (kind === 'stack' ? 2 : 0)), rx: 2, fill: s.color }));
          if (kind === 'stack') base += p.y;
        });
      });
    } else {
      series.slice().sort(function (a, b) { return (b.faint ? 1 : 0) - (a.faint ? 1 : 0); }).forEach(function (s) {
        var d = '', prev = null;
        s.points.forEach(function (p) { d += (prev === p.x - 1 ? 'L' : 'M') + x(p.x).toFixed(1) + ' ' + y(p.y).toFixed(1); prev = p.x; });
        var e = last(s.points);
        svg.append(el('path', { d: d, fill: 'none', stroke: s.color, 'stroke-width': s.faint ? 1.5 : 3, 'stroke-linejoin': 'round', opacity: s.faint ? .6 : 1 }),
          el('circle', { cx: x(e.x), cy: y(e.y), r: s.faint ? 3 : 5, fill: s.color }));
      });
    }
    var tip = html('p', null, 'tip'); tip.setAttribute('aria-live', 'polite');
    var now = xs.length - 1;
    function read(i, hover) {
      now = Math.max(0, Math.min(xs.length - 1, i));
      var v = xs[now]; tip.textContent = '';
      tip.append(html('strong', v));
      series.forEach(function (s) {
        var p = at(s, v); if (!p) return;
        var k = html('span'), dot = html('i'); dot.style.background = s.color;
        k.append(dot, (series.length > 1 ? s.name + ' ' : '') + o.value(p.y)); tip.append(k);
      });
      hair.setAttribute('x1', x(v)); hair.setAttribute('x2', x(v)); hair.setAttribute('visibility', hover ? 'visible' : 'hidden');
    }
    svg.addEventListener('pointermove', function (e) {
      var px = (e.clientX - svg.getBoundingClientRect().left) / svg.getBoundingClientRect().width * W, best = 0;
      xs.forEach(function (v, i) { if (Math.abs(x(v) - px) < Math.abs(x(xs[best]) - px)) best = i; });
      read(best, true);
    });
    svg.addEventListener('pointerleave', function () { read(xs.length - 1); });
    svg.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
      e.preventDefault(); read(now + (e.key === 'ArrowLeft' ? -1 : 1), true);
    });
    box.textContent = ''; box.append(tip, svg); read(xs.length - 1);
  }
  function spark(list, color) {
    var s = el('svg', { viewBox: '0 0 100 28', class: 'spark', preserveAspectRatio: 'none', 'aria-hidden': 'true' });
    var v = list.map(function (p) { return p.y; }), lo = Math.min.apply(null, v), hi = Math.max.apply(null, v);
    s.append(el('polyline', { fill: 'none', stroke: color, 'stroke-width': 2, 'vector-effect': 'non-scaling-stroke',
      points: list.map(function (p, i) { return (i * 100 / (list.length - 1 || 1)).toFixed(1) + ',' + (26 - 24 * (p.y - lo) / (hi - lo || 1)).toFixed(1); }).join(' ') }));
    return s;
  }

  /* ---------- page ---------- */
  function kpi(name, value, note, list, color) {
    var d = html('div', null, 'kpi');
    d.append(html('h2', name), html('p', value, 'big'), html('p', note, 'note'), spark(list, color));
    $('kpis').append(d);
  }
  function change(list, points100) {
    var a = list[list.length - 2], b = last(list); if (!a) return String(b.x);
    var d = points100 ? b.y - a.y : (b.y / a.y - 1) * 100, n = Math.abs(d).toFixed(1);
    return b.x + (n === '0.0' ? ', unchanged from ' : (d > 0 ? ', up ' : ', down ') + n + (points100 ? (n === '1.0' ? ' point' : ' points') : '%') + ' from ') + a.x;
  }
  function draw() {
    var c = $('country').value, from = +$('since').value, C = COUNTRIES[c], col = C.color;
    var get = function (code) { return points(code, c, from); };
    var infl = get('FP.CPI.TOTL.ZG'), grow = get('NY.GDP.MKTP.KD.ZG'), cd = get('NY.GDP.MKTP.CD'), kd = get('NY.GDP.MKTP.KD'), fx = get('PA.NUS.FCRF');
    var today = state.rates[C.money], avg = last(fx), diff = (avg.y / today - 1) * 100;

    $('kpis').textContent = '';
    kpi('Inflation', pct(last(infl).y), change(infl, true), infl, col);
    kpi('Economic growth', pct(last(grow).y), change(grow, true), grow, col);
    kpi('Size of economy', usd(last(cd).y), change(cd), cd, col);
    kpi(C.money + ' per US dollar', rate(today), (state.liveRates ? 'Latest rate, ' : 'Saved rate, ') + (Math.abs(diff) < .5 ? 'about the same as' : Math.abs(diff).toFixed(0) + '% ' + (diff > 0 ? 'stronger' : 'weaker') + ' than') + ' the ' + avg.x + ' average', fx, col);
    var res = get('FI.RES.TOTL.CD'), rem = get('BX.TRF.PWKR.CD.DT');
    kpi('Foreign reserves', usd(last(res).y), change(res), res, col);
    kpi('Money sent home from abroad', usd(last(rem).y), change(rem), rem, col);

    // Sentences are worked out from the data, so they stay right when it changes.
    var S = $('insights'); S.textContent = '';
    var end = Math.min(last(cd).x, last(kd).x), v = function (l, x) { return l.filter(function (p) { return p.x === x; })[0].y; };
    var move = function (n) { return Math.abs(n) < .5 ? 'did not change' : (n > 0 ? 'grew ' : 'shrank ') + Math.abs(n).toFixed(0) + '%'; };
    S.append(html('li', 'From ' + cd[0].x + ' to ' + end + ', ' + C.name + '’s economy ' + move((v(kd, end) / kd[0].y - 1) * 100) + ' after removing price changes. Measured in US dollars, it ' + move((v(cd, end) / cd[0].y - 1) * 100) + '.'));
    var peak = infl.reduce(function (a, b) { return b.y > a.y ? b : a; }), li = last(infl);
    var rank = Object.keys(COUNTRIES).map(function (k) { return ((state.data['FP.CPI.TOTL.ZG'][k]) || {})[li.x]; }).filter(function (n) { return n > li.y; }).length;
    S.append(html('li', 'Inflation was ' + pct(li.y) + ' in ' + li.x + ', ' + ['the highest', 'second highest', 'third highest', 'fourth highest', 'the lowest'][rank] + ' of these five countries. ' + (peak.x === li.x ? 'That is the highest in this period.' : 'Its highest in this period was ' + pct(peak.y) + ' in ' + peak.x + '.')));
    var lost = (1 - fx[0].y / avg.y) * 100;
    S.append(html('li', 'The ' + C.word + (lost > 0 ? ' lost ' : ' gained ') + Math.abs(lost).toFixed(0) + '% of its value against the US dollar between ' + fx[0].x + ' and ' + avg.x + '.'));

    var index = function (l) { return l.map(function (p) { return { x: p.x, y: p.y / l[0].y * 100 }; }); };
    var whole = function (n) { return String(Math.round(n * 100) / 100); }, perc = function (n) { return whole(n) + '%'; };
    $('size-note').textContent = cd[0].x + ' = 100. The gap between the lines comes from prices and the exchange rate, not from how much was produced.';
    chart('c-size', 'line', [{ name: 'Production, prices removed', color: 'var(--m1)', points: index(kd) }, { name: 'In US dollars', color: 'var(--m2)', points: index(cd) }], { axis: whole, value: function (n) { return n.toFixed(0); }, height: 310, label: 'Size of the economy of ' + C.name + ' by two measures.' });
    chart('c-inflation', 'line', Object.keys(COUNTRIES).map(function (k) { return { name: COUNTRIES[k].name, color: COUNTRIES[k].color, faint: k !== c, points: points('FP.CPI.TOTL.ZG', k, from) }; }), { axis: perc, value: pct, label: 'Yearly inflation in five countries.' });
    chart('c-growth', 'bars', [{ name: 'Growth', color: col, points: grow }], { axis: perc, value: pct, label: 'Yearly economic growth in ' + C.name + '.' });
    chart('c-rate', 'line', [{ name: C.money, color: col, points: fx }], { axis: rate, value: function (n) { return rate(n) + ' ' + C.money + ' per US dollar'; }, label: 'Average exchange rate of the ' + C.word + ' each year.' });
    chart('c-sectors', 'stack', [{ name: 'Farming', color: 'var(--m1)', points: get('NV.AGR.TOTL.ZS') }, { name: 'Industry', color: 'var(--m2)', points: get('NV.IND.TOTL.ZS') }, { name: 'Services', color: 'var(--m3)', points: get('NV.SRV.TOTL.ZS') }], { ticks: [0, 25, 50, 75, 100], axis: perc, value: pct, label: 'Share of the economy from farming, industry and services in ' + C.name + '.' });
    chart('c-access', 'line', [{ name: 'Electricity', color: 'var(--m2)', points: get('EG.ELC.ACCS.ZS') }, { name: 'Internet', color: 'var(--m3)', points: get('IT.NET.USER.ZS') }], { ticks: [0, 25, 50, 75, 100], axis: perc, value: pct, label: 'Share of people with electricity and using the internet in ' + C.name + '.' });
    ranking(); table();
  }
  function ranking() {
    var code = $('metric').value, fmt = INDICATORS[code][1], keys = Object.keys(COUNTRIES), box = $('c-rank'); box.textContent = '';
    var year = Math.min.apply(null, keys.map(function (k) { return last(points(code, k)).x; }));
    var rows = keys.map(function (k) { return { k: k, v: state.data[code][k][year] }; }).filter(function (r) { return r.v != null; }).sort(function (a, b) { return b.v - a.v; });
    var max = Math.max.apply(null, rows.map(function (r) { return Math.abs(r.v); }));
    box.append(html('p', year, 'tip'));
    rows.forEach(function (r) {
      var d = html('div', null, 'rank' + (r.k === $('country').value ? ' on' : '')), t = html('span', null, 'track'), b = html('i');
      b.style.width = Math.max(1, Math.abs(r.v) / max * 100) + '%'; b.style.background = COUNTRIES[r.k].color;
      t.append(b); d.append(html('span', COUNTRIES[r.k].name), t, html('strong', fmt(r.v))); box.append(d);
    });
  }
  function table() {
    var b = $('all-figures'); b.textContent = '';
    Object.keys(INDICATORS).forEach(function (code) {
      var tr = html('tr'), th = html('th', INDICATORS[code][0]); th.scope = 'row'; tr.append(th);
      Object.keys(COUNTRIES).forEach(function (k) {
        var p = last(points(code, k)), td = html('td', INDICATORS[code][1](p.y)); td.append(html('small', p.x)); tr.append(td);
      });
      b.append(tr);
    });
  }
  function download() {
    var rows = [['country', 'indicator', 'code', 'year', 'value']];
    Object.keys(COUNTRIES).forEach(function (k) {
      Object.keys(INDICATORS).forEach(function (code) {
        points(code, k, +$('since').value).forEach(function (p) { rows.push([COUNTRIES[k].name, '"' + INDICATORS[code][0] + '"', code, p.x, p.y]); });
      });
    });
    var a = html('a'); a.href = URL.createObjectURL(new Blob([rows.map(function (r) { return r.join(','); }).join('\n')], { type: 'text/csv' }));
    a.download = 'african-economies.csv'; a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
  }

  Object.keys(COUNTRIES).forEach(function (k) { $('country').add(new Option(COUNTRIES[k].name, k)); });
  ['NY.GDP.PCAP.KD', 'FP.CPI.TOTL.ZG', 'NY.GDP.MKTP.KD.ZG', 'NY.GDP.MKTP.CD', 'FI.RES.TOTL.CD', 'BX.TRF.PWKR.CD.DT', 'EG.ELC.ACCS.ZS', 'IT.NET.USER.ZS'].forEach(function (k) { $('metric').add(new Option(INDICATORS[k][0], k)); });
  $('country').onchange = $('since').onchange = draw; $('metric').onchange = ranking;
  $('refresh').onclick = load; $('download').onclick = download;
  var width = innerWidth, wait;
  addEventListener('resize', function () { clearTimeout(wait); wait = setTimeout(function () { if (state && innerWidth !== width) { width = innerWidth; draw(); } }, 150); });
  root.hidden = false; $('need-js').remove(); load();
})();
