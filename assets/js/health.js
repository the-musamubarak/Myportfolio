(function () {
  var root = document.getElementById('health'); if (!root) return;
  var html = Charts.html, chart = Charts.chart, spark = Charts.spark, last = Charts.last;
  var $ = function (id) { return document.getElementById(id); };
  var data = null, open = 'overview', TABS = ['overview', 'malaria', 'vaccines', 'tb', 'covid'];
  var A = 'var(--m1)', B = 'var(--m2)', C = 'var(--m3)', D = 'var(--m4)';

  var num = function (v) { return Math.round(v).toLocaleString('en'); };
  var short = function (v) { return v >= 1e6 ? +(v / 1e6).toFixed(1) + 'm' : v >= 1e4 ? +(v / 1e3).toFixed(0) + 'k' : num(v); };
  var pct = function (v) { return +v.toFixed(1) + '%'; };
  var plain = function (v) { return String(+v.toFixed(1)); };
  var years = function (v) { return v.toFixed(1) + ' years'; };
  var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var month = function (x) { return MONTHS[(x - 1) % 12] + ' ' + Math.floor((x - 1) / 12); };
  var day = function (d) { return new Date(d).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }); };

  // name, unit shown in the table, format, which direction is good
  var FACTS = {
    life: ['Life expectancy at birth', 'years', plain, 1], healthy: ['Years lived in good health', 'years', plain, 1],
    under5: ['Children who die before age 5', 'per 1,000 births', plain, -1], infant: ['Children who die before age 1', 'per 1,000 births', plain, -1],
    newborn: ['Babies who die in the first month', 'per 1,000 births', plain, -1],
    pocket: ['Health costs people pay themselves', '% of health spending', plain, -1], budget: ['Government budget spent on health', '% of budget', plain, 1],
    malariaRate: ['Malaria cases, estimated', 'per 1,000 people at risk', plain, -1], malariaDeathRate: ['Malaria deaths, estimated', 'per 100,000 people', plain, -1],
    malariaConfirmed: ['Malaria cases confirmed by a test', 'cases', num], malariaPresumed: ['Malaria cases treated without a test', 'cases', num],
    nets: ['Mosquito nets given out', 'nets', num],
    measles1: ['Measles vaccine, first dose', '% of children', plain, 1], measles2: ['Measles vaccine, second dose', '% of children', plain, 1],
    dtp1: ['First routine vaccine visit (DTP1)', '% of children', plain, 1], bcg: ['BCG vaccine at birth', '% of children', plain, 1],
    measlesCases: ['Measles cases reported', 'cases', num],
    tbCoverage: ['Tuberculosis cases found and treated', '% of estimated cases', plain, 1], tbFound: ['Tuberculosis cases found', 'people', num], tbEstimate: ['Tuberculosis cases, estimated', 'people', num]
  };

  function get(key, from) {
    var s = data.series[key];
    var list = Object.keys(s).map(function (y) { return { x: +y, y: s[y] }; }).filter(function (p) { return p.x >= (from == null ? +$('since').value : from); });
    // Nigeria had no second measles dose until 2019; zeros before that are not a result.
    return key === 'measles2' ? list.filter(function (p) { return p.y > 0; }) : list;
  }
  var at = function (key, year) { return data.series[key][year]; };
  function months(key) {
    var s = data.covid[key];
    return Object.keys(s).sort().map(function (m) { return { x: +m.slice(0, 4) * 12 + +m.slice(5), y: s[m] || 0, none: s[m] == null }; });
  }

  /* ---------- building blocks ---------- */
  function kpis(id, list) {
    var box = $(id); box.textContent = '';
    list.forEach(function (k) {
      var d = html('div', null, 'kpi');
      d.append(html('h3', k[0]), html('p', k[1], 'big'), html('p', k[2], 'note'));
      if (k[3]) d.append(spark(k[3], 'var(--accent)'));
      box.append(d);
    });
  }
  function since(key, unit) {
    var l = get(key), a = l[0], b = last(l), f = FACTS[key][2];
    return 'In ' + b.x + '. It was ' + f(a.y) + (unit || '') + ' in ' + a.x + '.';
  }
  function said(id, lines) { var u = $(id); u.textContent = ''; lines.forEach(function (t) { u.append(html('li', t)); }); }
  var line = function (key, name, color) { return { name: name, color: color, points: get(key) }; };
  var perc = function (v) { return plain(v) + '%'; };

  /* ---------- pages ---------- */
  var draw = {
    overview: function () {
      var life = get('life'), u5 = get('under5'), pay = get('pocket');
      kpis('k-overview', [
        ['Life expectancy', years(last(life).y), since('life'), life],
        ['Children who die before age 5', plain(last(u5).y) + ' per 1,000', since('under5'), u5],
        ['Health costs people pay themselves', pct(last(pay).y), since('pocket', '%'), pay]
      ]);
      progress();
      chart('c-life', 'line', [line('life', 'Life expectancy', A), line('healthy', 'Years in good health', B)], { axis: plain, value: years, label: 'Life expectancy and years in good health in Nigeria.' });
      chart('c-child', 'line', [line('under5', 'Before age 5', D), line('infant', 'Before age 1', B), line('newborn', 'First month', C)], { axis: plain, value: plain, label: 'Child deaths for every 1,000 births in Nigeria.' });
      chart('c-pocket', 'bars', [line('pocket', 'Paid by patients', B)], { axis: perc, value: pct, ticks: [0, 25, 50, 75, 100], label: 'Share of health costs paid by patients in Nigeria.' });
      chart('c-budget', 'bars', [line('budget', 'Share of budget', A)], { axis: perc, value: pct, ticks: [0, 5, 10, 15, 20], target: { y: 15, name: 'Abuja promise: 15%' }, label: 'Share of the government budget spent on health in Nigeria.' });
    },
    malaria: function () {
      var r = get('malariaRate'), m = get('malariaDeathRate'), all = get('malariaRate', 2000), c = last(get('malariaConfirmed')), p = at('malariaPresumed', c.x), share = c.y / (c.y + p) * 100, n = get('nets');
      kpis('k-malaria', [
        ['Malaria cases, estimated', num(last(r).y) + ' per 1,000', since('malariaRate'), r],
        ['Malaria deaths, estimated', num(last(m).y) + ' per 100,000', since('malariaDeathRate'), m],
        ['Reported cases confirmed by a test', pct(share), num(c.y) + ' of ' + num(c.y + p) + ' reported cases in ' + c.x + '.']
      ]);
      var fall = function (a, b) { var d = (at('malariaRate', b) / at('malariaRate', a) - 1) * 100; return Math.abs(d) < 0.5 ? 'did not change' : (d < 0 ? 'fell ' : 'rose ') + Math.abs(d).toFixed(0) + '%'; };
      var end = last(all).x, y1 = at('malariaConfirmed', 2015), y2 = at('malariaPresumed', 2015);
      said('i-malaria', [
        'The estimated rate of malaria ' + fall(2000, 2015) + ' between 2000 and 2015. From 2015 to ' + end + ' it ' + fall(2015, end) + '.',
        'Testing changed a lot. In 2015, ' + pct(y1 / (y1 + y2) * 100) + ' of reported cases were confirmed by a test. In ' + c.x + ' it was ' + pct(share) + '.'
      ]);
      chart('c-mrate', 'line', [line('malariaRate', 'Cases', D)], { axis: plain, value: function (v) { return num(v) + ' per 1,000 people at risk'; }, label: 'Estimated malaria cases for every 1,000 people at risk.' });
      chart('c-mdeath', 'line', [line('malariaDeathRate', 'Deaths', B)], { axis: plain, value: function (v) { return num(v) + ' per 100,000 people'; }, label: 'Estimated malaria deaths for every 100,000 people.' });
      var from = Math.max(2014, +$('since').value);
      chart('c-mtest', 'stack', [{ name: 'Confirmed', color: A, points: get('malariaConfirmed', from) }, { name: 'Not tested', color: B, points: get('malariaPresumed', from) }], { axis: short, value: short, label: 'Reported malaria cases, confirmed by a test and not tested.' });
      chart('c-nets', 'bars', [{ name: 'Nets', color: C, points: n }], { axis: short, value: short, label: 'Mosquito nets given out each year.' });
    },
    vaccines: function () {
      var one = get('measles1'), two = get('measles2'), cases = get('measlesCases');
      kpis('k-vaccines', [
        ['Measles vaccine, first dose', pct(last(one).y), since('measles1', '%'), one],
        ['Measles vaccine, second dose', pct(last(two).y), since('measles2', '%'), two],
        ['Measles cases reported', num(last(cases).y), since('measlesCases'), cases]
      ]);
      var best = get('measles1', 2000).reduce(function (a, b) { return b.y > a.y ? b : a; }), end = last(one), d = last(get('dtp1'));
      said('i-vaccines', [
        'About ' + Math.round((100 - end.y) / 10) + ' in 10 children missed the first measles dose in ' + end.x + '. To stop outbreaks, about 95% of children need two doses.',
        'The best year since 2000 was ' + best.x + ', when first dose coverage reached ' + pct(best.y) + '.',
        pct(100 - d.y) + ' of children did not get their first routine vaccine visit in ' + d.x + '. They are often called zero-dose children.'
      ]);
      chart('c-mcv', 'line', [line('measles1', 'First dose', A), line('measles2', 'Second dose', B)], { axis: perc, value: pct, ticks: [0, 25, 50, 75, 100], target: { y: 95, name: 'Needed to stop outbreaks: 95%', below: true }, label: 'Children given the measles vaccine.' });
      chart('c-mcases', 'bars', [{ name: 'Cases', color: D, points: cases }], { axis: short, value: num, label: 'Measles cases reported each year.' });
      chart('c-routine', 'line', [line('bcg', 'BCG at birth', C), line('dtp1', 'First routine visit', A), line('measles1', 'Measles, first dose', D)], { axis: perc, value: pct, ticks: [0, 25, 50, 75, 100], label: 'Children given three routine vaccines.' });
    },
    tb: function () {
      var cov = get('tbCoverage'), f = get('tbFound'), e = get('tbEstimate'), miss = f.map(function (p) { return { x: p.x, y: Math.max(0, at('tbEstimate', p.x) - p.y) }; });
      kpis('k-tb', [
        ['Cases found and treated', pct(last(cov).y), since('tbCoverage', '%'), cov],
        ['People found with tuberculosis', num(last(f).y), since('tbFound'), f],
        ['People missed, estimated', num(last(miss).y), 'In ' + last(miss).x + '. It was ' + num(miss[0].y) + ' in ' + miss[0].x + '.', miss]
      ]);
      var x = last(f).x, times = last(f).y / at('tbFound', 2018);
      said('i-tb', [
        'In 2018, about ' + Math.round(at('tbCoverage', 2018)) + '% of people who fell ill were found and treated. By ' + x + ' it was ' + Math.round(last(cov).y) + '%.',
        'Clinics found ' + times.toFixed(1) + ' times as many people in ' + x + ' as in 2018. This does not mean the disease spread. WHO’s estimate of people falling ill rose by only ' + Math.round((at('tbEstimate', x) / at('tbEstimate', 2018) - 1) * 100) + '%, in line with a growing population.'
      ]);
      chart('c-tbgap', 'line', [{ name: 'Estimated to fall ill', color: B, points: e }, { name: 'Found', color: A, points: f }], { axis: short, value: num, height: 330, label: 'People estimated to fall ill with tuberculosis and people found.' });
      chart('c-tbcov', 'bars', [{ name: 'Found and treated', color: A, points: cov }], { axis: perc, value: pct, ticks: [0, 25, 50, 75, 100], label: 'Share of estimated tuberculosis cases found and treated.' });
      chart('c-tbmiss', 'bars', [{ name: 'Missed', color: D, points: miss }], { axis: short, value: num, label: 'People with tuberculosis who were not found, estimated.' });
    },
    covid: function () {
      var c = months('cases'), d = months('deaths'), n = months('countries'), add = function (l) { return l.reduce(function (s, p) { return s + p.y; }, 0); };
      var top = c.reduce(function (a, b) { return b.y > a.y ? b : a; }), peak = n.reduce(function (a, b) { return b.y > a.y ? b : a; });
      kpis('k-covid', [
        ['Cases reported', num(add(c)), 'Since February 2020.'],
        ['Deaths reported', num(add(d)), 'The real number is likely higher.'],
        ['Last figure from Nigeria', day(data.covid.lastReport), 'Nothing newer is in WHO’s file.']
      ]);
      said('i-covid', [
        'Reported cases were highest in ' + month(top.x) + ', at ' + num(top.y) + '.',
        'Low numbers after 2022 do not prove the virus is gone. Far fewer people are tested, and many countries stopped sending figures.',
        num(peak.y) + ' countries and territories sent WHO a case figure in ' + month(peak.x) + '. In ' + month(last(n).x) + ' only ' + num(last(n).y) + ' did.'
      ]);
      chart('c-cases', 'bars', [{ name: 'Cases', color: C, points: c }], { axis: short, value: num, x: month, height: 310, label: 'COVID-19 cases reported in Nigeria each month.' });
      chart('c-deaths', 'bars', [{ name: 'Deaths', color: D, points: d }], { axis: short, value: num, x: month, label: 'COVID-19 deaths reported in Nigeria each month.' });
      chart('c-countries', 'line', [{ name: 'Countries', color: A, points: n }], { axis: plain, value: function (v) { return num(v) + ' countries and territories'; }, x: month, label: 'Countries and territories that sent WHO a COVID-19 case figure each month.' });
    }
  };

  // Compares 2015 with the newest year, so it is a fixed test and does not follow the year menu.
  function progress() {
    var box = $('progress'); box.textContent = '';
    ['tbCoverage', 'measles1', 'dtp1', 'under5', 'life', 'pocket', 'budget', 'malariaRate'].map(function (k) {
      var l = get(k, 2015), a = l[0], b = last(l), change = (b.y / a.y - 1) * 100, good = FACTS[k][3];
      return { k: k, a: a, b: b, change: change, state: Math.abs(change) < 5 ? 'same' : change * good > 0 ? 'better' : 'worse', size: Math.abs(change) };
    }).sort(function (p, q) {
      var o = { better: 0, same: 1, worse: 2 }; return o[p.state] - o[q.state] || q.size - p.size;
    }).forEach(function (r) {
      var li = html('li', null, r.state), f = FACTS[r.k][2], u = /%/.test(FACTS[r.k][1]) ? '%' : '';
      li.append(html('strong', { better: '▲ Better', same: '● Little change', worse: '▼ Worse' }[r.state]), html('span', FACTS[r.k][0]),
        html('span', f(r.a.y) + u + ' to ' + f(r.b.y) + u, 'from-to'), html('small', '2015 to ' + r.b.x));
      box.append(li);
    });
  }

  function table() {
    var b = $('all-figures'); b.textContent = '';
    Object.keys(FACTS).forEach(function (k) {
      var l = get(k, 2000), tr = html('tr'), th = html('th', FACTS[k][0]), f = FACTS[k][2], find = function (y) { var p = l.filter(function (q) { return q.x === y; })[0]; return p ? f(p.y) : 'No figure'; };
      th.scope = 'row'; th.append(html('small', FACTS[k][1])); tr.append(th);
      var now = html('td', f(last(l).y)); now.append(html('small', last(l).x));
      tr.append(html('td', find(2000)), html('td', find(2015)), now); b.append(tr);
    });
  }

  function show(name, focus) {
    open = TABS.indexOf(name) < 0 ? 'overview' : name;
    TABS.forEach(function (t) {
      var on = t === open, tab = $('tab-' + t);
      tab.setAttribute('aria-selected', on); tab.tabIndex = on ? 0 : -1; $('page-' + t).hidden = !on;
      if (on && focus) tab.focus();
      if (on) tab.parentNode.scrollLeft = tab.offsetLeft - 16;
    });
    $('since-box').hidden = open === 'covid';
    if (data) draw[open]();
  }
  function download() {
    var rows = [['measure', 'unit', 'period', 'value']], quote = function (t) { return '"' + t + '"'; };
    Object.keys(FACTS).forEach(function (k) { get(k, 2000).forEach(function (p) { rows.push([quote(FACTS[k][0]), quote(FACTS[k][1]), p.x, p.y]); }); });
    [['cases', 'COVID-19 cases reported'], ['deaths', 'COVID-19 deaths reported']].forEach(function (s) {
      Object.keys(data.covid[s[0]]).forEach(function (m) { var v = data.covid[s[0]][m]; rows.push([quote(s[1]), 'people', m, v == null ? '' : v]); });
    });
    var a = html('a'); a.href = URL.createObjectURL(new Blob([rows.map(function (r) { return r.join(','); }).join('\n')], { type: 'text/csv' }));
    a.download = 'nigeria-health.csv'; a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
  }

  TABS.forEach(function (t, i) {
    var tab = $('tab-' + t);
    tab.onclick = function () { history.replaceState(null, '', '#' + t); show(t); };
    tab.onkeydown = function (e) {
      var step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (!step) return;
      e.preventDefault(); var next = TABS[(i + step + TABS.length) % TABS.length]; history.replaceState(null, '', '#' + next); show(next, true);
    };
  });
  addEventListener('hashchange', function () { var h = location.hash.slice(1); if (TABS.indexOf(h) >= 0) show(h); });
  $('since').onchange = function () { draw[open](); }; $('download').onclick = download;
  var width = innerWidth, wait;
  addEventListener('resize', function () { clearTimeout(wait); wait = setTimeout(function () { if (data && innerWidth !== width) { width = innerWidth; draw[open](); } }, 150); });

  root.hidden = false; $('need-js').remove();
  fetch('assets/data/health.json').then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) {
    data = d; $('status').className = 'live';
    $('status').textContent = 'WHO health figures published ' + day(d.updated) + '. COVID figures published ' + day(d.covid.updated) + '. This page checks for new ones every month.';
    $('board').hidden = false; table(); show(location.hash.slice(1));
  }).catch(function (e) {
    console.error(e);
    $('status').className = 'saved'; $('status').textContent = 'The figures could not be loaded. Check your connection, then reload the page.';
  });
})();
