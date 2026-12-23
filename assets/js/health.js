(function () {
  var app = document.getElementById('health'); if (!app) return;
  var html = Charts.html, el = Charts.el, chart = Charts.chart, last = Charts.last;
  var $ = function (id) { return document.getElementById(id); };
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var GREEN = '#2e8b45', TEAL = '#1f6f8b', PURPLE = '#8e3fc0', ORANGE = '#d9771a', GREY = '#7b8a82';
  var SLOTS = [GREEN, TEAL, PURPLE, ORANGE];
  var GOOD = ['#e3f3e6', '#a9d9b3', '#5fb475', '#2e8b45', '#14532d'], BAD = ['#fdeadb', '#f8c79f', '#ec965a', '#cc5f1f', '#7f2d08'];
  var data, who, shapes, map3d = null, flat = null, timer = null;

  /* ---------- what is measured ---------- */
  var pct = function (v) { return +v.toFixed(1) + '%'; }, per = function (v) { return num(v) + ' per 1,000'; };
  function num(v) { return Math.round(v).toLocaleString('en'); }
  var short = function (v) { return v >= 1e6 ? +(v / 1e6).toFixed(1) + 'm' : v >= 1e4 ? +(v / 1e3).toFixed(0) + 'k' : num(v); };
  var plain = function (v) { return String(+v.toFixed(1)); };
  // name, longer explanation, format, +1 when a high figure is good, icon
  var M = {
    malaria: ['Children with malaria', 'Children aged 6 months to 5 years whose blood test found malaria', pct, -1, 'bug'],
    netUse: ['Children sleeping under a net', 'Children under 5 who slept under a treated mosquito net the night before', pct, 1, 'bed'],
    netOwn: ['Homes with a mosquito net', 'Homes that own at least one treated mosquito net', pct, 1, 'house'],
    netAccess: ['People with enough nets', 'People who could sleep under a treated net if each net covered two people', pct, 1, 'shield'],
    fullVaccine: ['Children fully vaccinated', 'Children aged 1 who had all 8 basic vaccine doses', pct, 1, 'shield-check'],
    noVaccine: ['Children with no vaccines', 'Children aged 1 who had none of the basic vaccines', pct, -1, 'x'],
    measles: ['Measles vaccine', 'Children aged 1 who had the measles vaccine', pct, 1, 'syringe'],
    bcg: ['BCG vaccine', 'Children aged 1 who had the BCG vaccine, which protects against tuberculosis', pct, 1, 'syringe'],
    dpt1: ['DPT vaccine, first dose', 'Children aged 1 who had one dose against diphtheria, whooping cough and tetanus', pct, 1, 'syringe'],
    dpt3: ['DPT vaccine, all 3 doses', 'Children aged 1 who had three doses against diphtheria, whooping cough and tetanus', pct, 1, 'syringe'],
    polio3: ['Polio vaccine, 3 doses', 'Children aged 1 who had three polio doses', pct, 1, 'syringe'],
    under5: ['Deaths before age 5', 'Deaths for every 1,000 births, over the ten years before each survey', per, -1, 'baby'],
    infant: ['Deaths before age 1', 'Deaths for every 1,000 births, over the ten years before each survey', per, -1, 'baby'],
    newborn: ['Deaths in the first month', 'Deaths for every 1,000 births, over the ten years before each survey', per, -1, 'baby'],
    stunted: ['Children too short for their age', 'Children under 5 who are stunted, a sign of long-term poor nutrition', pct, -1, 'ruler'],
    wasted: ['Children too thin for their height', 'Children under 5 who are wasted, a sign of recent poor nutrition', pct, -1, 'scan-heart'],
    anaemia: ['Children with anaemia', 'Children aged 6 months to 5 years with too little iron-rich blood', pct, -1, 'activity'],
    clinicVisits: ['4 or more pregnancy check-ups', 'Women with a recent birth who had at least four check-ups', pct, 1, 'calendar'],
    facilityBirth: ['Births in a health facility', 'Recent births that took place in a clinic or hospital', pct, 1, 'hospital'],
    skilledBirth: ['Births with a skilled helper', 'Recent births helped by a doctor, nurse or midwife', pct, 1, 'stethoscope'],
    noInsurance: ['Women with no health insurance', 'Women aged 15 to 49 with no health insurance', pct, -1, 'wallet'],
    water: ['People with a safer water source', 'People using an improved source, such as a pipe, borehole or protected well', pct, 1, 'droplets'],
    toilet: ['People with a basic toilet', 'People with an improved toilet that is not shared with other homes', pct, 1, 'toilet'],
    toiletNone: ['People with no toilet', 'People who use the open air', pct, -1, 'circle-help'],
    handwash: ['Homes with soap and water', 'People with a place at home to wash hands with soap and water', pct, 1, 'hand']
  };
  var STATE_PAGES = {
    overview: ['Overview', ['fullVaccine', 'under5', 'malaria', 'stunted', 'facilityBirth', 'netUse', 'water', 'noInsurance']],
    malaria: ['Malaria', ['malaria', 'netUse', 'netOwn', 'netAccess']],
    vaccines: ['Vaccines', ['fullVaccine', 'noVaccine', 'measles', 'dpt3', 'dpt1', 'bcg', 'polio3']],
    children: ['Child health', ['under5', 'newborn', 'stunted', 'anaemia', 'wasted', 'infant']],
    mothers: ['Mothers and birth', ['clinicVisits', 'facilityBirth', 'skilledBirth', 'noInsurance']],
    water: ['Water and toilets', ['water', 'toilet', 'toiletNone', 'handwash']]
  };
  // Parts of a whole for the ring chart: [title, note, [[name, colour, how to get it]]]
  var RINGS = {
    vaccines: ['How protected are children?', 'Children aged 1, by vaccines received', [['All basic vaccines', GREEN, 'fullVaccine'], ['Some', ORANGE, null], ['None', PURPLE, 'noVaccine']]],
    malaria: ['Malaria test results', 'Children aged 6 months to 5 years', [['Malaria found', ORANGE, 'malaria'], ['Not found', GREEN, null]]],
    children: ['How serious is anaemia?', 'Children aged 6 months to 5 years', [['None', GREEN, null], ['Mild', TEAL, 'anaemiaMild'], ['Moderate', ORANGE, 'anaemiaModerate'], ['Severe', PURPLE, 'anaemiaSevere']]],
    mothers: ['Where are babies born?', 'Recent births', [['Clinic or hospital', GREEN, 'facilityBirth'], ['Home or elsewhere', ORANGE, null]]],
    water: ['What toilets do people use?', 'Share of people', [['Basic', GREEN, 'toilet'], ['Shared', TEAL, 'toiletShared'], ['Unimproved', ORANGE, 'toiletPoor'], ['None', PURPLE, 'toiletNone']]]
  };
  RINGS.overview = RINGS.vaccines;
  // Names used in the downloaded file for the WHO figures.
  var WHO_NAMES = {
    life: 'Life expectancy, years', healthy: 'Years lived in good health', under5: 'Deaths before age 5 per 1,000 births', infant: 'Deaths before age 1 per 1,000 births', newborn: 'Deaths in the first month per 1,000 births',
    pocket: 'Health spending paid by patients, %', budget: 'Government budget spent on health, %', malariaRate: 'Malaria cases per 1,000 at risk, estimated', malariaDeathRate: 'Malaria deaths per 100,000, estimated',
    malariaConfirmed: 'Malaria cases confirmed by a test', malariaPresumed: 'Malaria cases not tested', nets: 'Mosquito nets given out', measles1: 'Measles vaccine first dose, %', measles2: 'Measles vaccine second dose, %',
    dtp1: 'DTP vaccine first dose, %', bcg: 'BCG vaccine, %', measlesCases: 'Measles cases reported', tbCoverage: 'Tuberculosis cases found and treated, %', tbFound: 'Tuberculosis cases found', tbEstimate: 'Tuberculosis cases, estimated'
  };
  var NATIONAL = { tb: ['Tuberculosis', 2000], covid: ['COVID-19', 2020], yearly: ['Year by year', 2000] };

  /* ---------- choices, kept in the address so a view can be shared ---------- */
  var S = { page: 'overview', place: 'Nigeria', vs: '', m: 'fullVaccine', year: 0, from: 0, to: 0, sort: 'high', view: '3d', col: '', dir: 1 };
  function readLink() {
    var h = location.hash.slice(1).split('?'), q = new URLSearchParams(h[1] || '');
    S.page = STATE_PAGES[h[0]] || NATIONAL[h[0]] ? h[0] : 'overview';
    S.place = data.places.indexOf(q.get('place')) >= 0 ? q.get('place') : 'Nigeria';
    S.vs = data.places.indexOf(q.get('vs')) >= 0 ? q.get('vs') : '';
    if (S.vs === S.place) S.vs = '';
    var list = STATE_PAGES[S.page] && STATE_PAGES[S.page][1]; S.m = list ? (list.indexOf(q.get('m')) >= 0 ? q.get('m') : list[0]) : S.m;
    S.year = +q.get('year') || 0; S.from = +q.get('from') || 0; S.to = +q.get('to') || 0; S.view = q.get('view') === 'flat' ? 'flat' : S.view;
  }
  function writeLink() {
    var q = new URLSearchParams();
    if (STATE_PAGES[S.page]) {
      if (S.place !== 'Nigeria') q.set('place', S.place); if (S.vs) q.set('vs', S.vs);
      if (S.m !== STATE_PAGES[S.page][1][0]) q.set('m', S.m); if (S.year !== last(years(S.m))) q.set('year', S.year); if (S.view === 'flat') q.set('view', 'flat');
    } else { if (S.from !== NATIONAL[S.page][1]) q.set('from', S.from); if (S.to !== lastYear()) q.set('to', S.to); }
    history.replaceState(null, '', '#' + S.page + (String(q) ? '?' + q : ''));
  }

  /* ---------- reading the survey data ---------- */
  var years = function (m) { return Object.keys(data.measures[m].years).map(Number); };
  var index = function (place) { return data.places.indexOf(place); };
  function value(m, place, year) { var y = data.measures[m].years[year]; return y ? y.v[index(place)] : null; }
  function few(m, place, year) { return data.measures[m].years[year].few.indexOf(index(place)) >= 0; }
  function upTo(m, year) { var l = years(m).filter(function (y) { return y <= year; }); return l.length ? last(l) : years(m)[0]; }
  function series(m, place) { return years(m).map(function (y) { return { x: y, y: value(m, place, y) }; }); }
  var states = function () { return data.places.slice(7); };
  var isZone = function (p) { return !!data.zones[p]; };
  var zoneOf = function (s) { return Object.keys(data.zones).filter(function (z) { return data.zones[z].indexOf(s) >= 0; })[0]; };
  var inView = function () { return isZone(S.place) ? data.zones[S.place] : states(); };
  function range(m) { var all = []; years(m).forEach(function (y) { all = all.concat(data.measures[m].years[y].v.slice(7)); }); return [Math.min.apply(null, all), Math.max.apply(null, all)]; }
  function mix(ramp, t) {
    var k = Math.max(0, Math.min(.9999, t)) * (ramp.length - 1), i = Math.floor(k), f = k - i;
    var a = parseInt(ramp[i].slice(1), 16), b = parseInt(ramp[i + 1].slice(1), 16), out = [16, 8, 0].map(function (s) { return Math.round((a >> s & 255) + ((b >> s & 255) - (a >> s & 255)) * f); });
    return '#' + out.map(function (c) { return c.toString(16).padStart(2, '0'); }).join('');
  }
  var ramp = function (m) { return M[m][3] > 0 ? GOOD : BAD; };
  function shade(m, v) { var r = range(m); return mix(ramp(m), (v - r[0]) / (r[1] - r[0] || 1)); }
  var points = function (m, d) { return +Math.abs(d).toFixed(1) + (M[m][2] === pct ? ' points' : ''); };
  // Differences below 1 are treated as no clear change, because surveys ask only a sample of homes.
  function clear(m, d) { return Math.abs(d) < 1 ? 0 : better(m, d); }
  function better(m, d) { return Math.abs(d) < .05 ? 0 : d * M[m][3] > 0 ? 1 : -1; }
  function order(m, year, list) { return list.map(function (s) { return { s: s, v: value(m, s, year) }; }).sort(function (a, b) { return (b.v - a.v) * M[m][3] || a.s.localeCompare(b.s); }); }

  // Names every state that shares the first or last place.
  function named(l, v) { var n = l.filter(function (s) { return s.v === v; }).map(function (s) { return s.s; }); return n.length > 3 ? n.length + ' states' : n.length > 1 ? n.slice(0, -1).join(', ') + ' and ' + last(n) : n[0]; }

  /* ---------- small parts ---------- */
  function icon(name) { var s = el('svg', { class: 'icon', 'aria-hidden': 'true' }), u = el('use', {}); u.setAttribute('href', '#i-' + name); s.append(u); return s; }
  function spark(list, color) {
    var s = Charts.spark(list, color), p = s.firstChild.cloneNode(), pts = p.getAttribute('points');
    p.setAttribute('points', '0,28 ' + pts + ' 100,28'); p.setAttribute('fill', color); p.setAttribute('fill-opacity', '.1'); p.setAttribute('stroke', 'none'); s.prepend(p); return s;
  }
  function say(id, lines) { var u = $(id); u.textContent = ''; lines.filter(Boolean).forEach(function (t) { u.append(html('li', t)); }); }
  function note(text) { var t = $('toast'); t.textContent = text; t.hidden = false; clearTimeout(note.t); note.t = setTimeout(function () { t.hidden = true; }, 4500); }
  function kpi(o) {
    var b = html(o.pick ? 'button' : 'div', null, 'kpi'); if (o.pick) { b.type = 'button'; b.onclick = o.pick; b.setAttribute('aria-pressed', !!o.on); }
    b.style.setProperty('--c', o.color);
    var top = html('span', null, 'kpi-top'), chip = html('span', null, 'chip'); chip.append(icon(o.icon)); top.append(chip, html('span', o.name, 'kpi-name'));
    b.append(top, html('span', o.value, 'big'));
    if (o.change) b.append(html('span', o.change[0], 'delta ' + o.change[1]));
    b.append(html('span', o.note, 'note')); if (o.list && o.list.length > 1) b.append(spark(o.list, o.color));
    return b;
  }
  function ring(id, parts, middle, under) {
    var box = $(id), svg = el('svg', { viewBox: '0 0 120 120', class: 'ring', 'aria-hidden': 'true' }), R = 46, C = 2 * Math.PI * R, start = 0, total = parts.reduce(function (s, p) { return s + p[2]; }, 0);
    box.textContent = '';
    parts.forEach(function (p) {
      var len = p[2] / total * C; if (len > .5) svg.append(el('circle', { cx: 60, cy: 60, r: R, fill: 'none', stroke: p[1], 'stroke-width': 16, 'stroke-dasharray': Math.max(.5, len - 2) + ' ' + C, 'stroke-dashoffset': -start, transform: 'rotate(-90 60 60)' }));
      start += len;
    });
    svg.append(el('text', { x: 60, y: 62, 'text-anchor': 'middle', class: 'ring-big' }, middle), el('text', { x: 60, y: 76, 'text-anchor': 'middle' }, under));
    var key = html('ul', null, 'key');
    parts.forEach(function (p) { var li = html('li'), dot = html('i'); dot.style.background = p[1]; li.append(dot, html('span', p[0]), html('strong', pct(p[2]))); key.append(li); });
    box.append(svg, key);
  }

  /* ---------- filters ---------- */
  function fill(select, groups, now) {
    select.textContent = '';
    groups.forEach(function (g) {
      var to = select; if (g[0]) { to = html('optgroup'); to.label = g[0]; select.append(to); }
      g[1].forEach(function (o) { var x = html('option', o[1]); x.value = o[0]; if (String(o[0]) === String(now)) x.selected = true; to.append(x); });
    });
  }
  var same = function (l) { return l.map(function (x) { return [x, x]; }); };
  function filters() {
    var st = !!STATE_PAGES[S.page];
    document.querySelectorAll('[data-for]').forEach(function (e) { e.hidden = (e.dataset.for === 'state') !== st; });
    if (!st) {
      var a = NATIONAL[S.page][1], z = lastYear(), l = []; for (var y = a; y <= z; y++) l.push(y);
      if (l.indexOf(S.from) < 0) S.from = a; if (l.indexOf(S.to) < 0) S.to = z;
      fill($('from'), [['', same(l.filter(function (y) { return y <= S.to; }))]], S.from); fill($('to'), [['', same(l.filter(function (y) { return y >= S.from; }))]], S.to); return;
    }
    fill($('place'), [['', [['Nigeria', 'All Nigeria']]], ['Zones', same(Object.keys(data.zones))], ['States', same(states())]], S.place);
    fill($('vs'), [['', [['', 'Nobody']]], ['Zones', same(Object.keys(data.zones).filter(function (p) { return p !== S.place; }))], ['States', same(states().filter(function (p) { return p !== S.place; }))]], S.vs);
    fill($('measure'), [['', STATE_PAGES[S.page][1].map(function (m) { return [m, M[m][0]]; })]], S.m);
    var box = $('years'); box.textContent = '';
    years(S.m).forEach(function (y) { var b = html('button', y); b.type = 'button'; b.setAttribute('aria-pressed', y === S.year); b.onclick = function () { stop(); set({ year: y }); }; box.append(b); });
  }

  /* ---------- pages with states ---------- */
  function drawState() {
    var m = S.m, y = S.year, f = M[m][2], place = S.place, list = STATE_PAGES[S.page][1], first = years(m)[0];
    $('sub').textContent = M[m][1] + '. ' + (place === 'Nigeria' ? 'All Nigeria' : place) + ', ' + y + '.';

    var box = $('kpis'); box.textContent = '';
    list.slice(0, S.page === 'overview' ? 8 : 4).forEach(function (k, i) {
      var ky = upTo(k, y), all = years(k), was = all[all.indexOf(ky) - 1], v = value(k, place, ky), d = was ? v - value(k, place, was) : null, b = d == null ? 0 : clear(k, d);
      box.append(kpi({
        name: M[k][0], value: M[k][2](v) + (few(k, place, ky) ? '*' : ''), icon: M[k][4], color: SLOTS[i % 4], on: k === m, note: 'In ' + ky,
        change: d == null ? null : [b ? (d > 0 ? '▲ ' : '▼ ') + points(k, d) + ' since ' + was : 'Little change since ' + was, b > 0 ? 'good' : b < 0 ? 'bad' : 'same'],
        list: series(k, place).filter(function (p) { return p.x <= ky; }), pick: function () { set({ m: k }); }
      }));
    });

    drawMap(); profile(); rank(); zones(); matrix();
    var lines = [{ name: place, color: GREEN, points: series(m, place) }];
    if (S.vs) lines.push({ name: S.vs, color: PURPLE, points: series(m, S.vs) });
    if (place !== 'Nigeria') lines.push({ name: 'Nigeria', color: GREY, points: series(m, 'Nigeria'), faint: true });
    $('trend-title').textContent = M[m][0] + ' over time';
    chart('trend', 'line', lines, { axis: f === pct ? function (v) { return plain(v) + '%'; } : plain, value: f, join: true, height: 300, label: M[m][0] + ' in each survey.' });

    var o = order(m, y, states()), n = value(m, 'Nigeria', y), n0 = value(m, 'Nigeria', first), out = [];
    out.push(named(o, o[0].v) + ' had the best figure in ' + y + ' (' + f(o[0].v) + '). ' + named(o, last(o).v) + ' had the worst (' + f(last(o).v) + ').');
    if (y !== first) {
      out.push('Nigeria went from ' + f(n0) + ' in ' + first + ' to ' + f(n) + ' in ' + y + '. That is ' + ({ '1': 'better', '-1': 'worse', '0': 'little change' }[clear(m, n - n0)]) + '.');
      var ch = states().map(function (s) { return { s: s, a: value(m, s, first), b: value(m, s, y) }; }).sort(function (p, q) { return ((q.b - q.a) - (p.b - p.a)) * M[m][3]; }), up = ch[0], dn = last(ch);
      if (better(m, up.b - up.a) > 0) out.push(up.s + ' improved the most since ' + first + ': ' + f(up.a) + ' to ' + f(up.b) + '.');
      if (better(m, dn.b - dn.a) < 0) out.push(dn.s + ' slipped the most since ' + first + ': ' + f(dn.a) + ' to ' + f(dn.b) + '.');
    }
    say('stands-out', out);
    var r = RINGS[S.page], ry = upTo(r[2].filter(function (p) { return p[2]; })[0][2], y), used = 0;
    var parts = r[2].map(function (p) { var v = p[2] ? value(p[2], place, ry) : null; used += v || 0; return [p[0], p[1], v]; });
    parts.forEach(function (p) { if (p[2] == null) p[2] = Math.max(0, 100 - used); });
    $('ring-title').textContent = r[0]; $('ring-note').textContent = r[1] + '. ' + place + ', ' + ry + '.'; ring('ring', parts, Math.round(parts[0][2]) + '%', '');
  }

  function profile() {
    var m = S.m, y = S.year, f = M[m][2], p = S.place, v = value(m, p, y), box = $('facts'), rows = [];
    $('profile-title').textContent = p === 'Nigeria' ? 'All Nigeria' : p; $('profile-big').textContent = f(v) + (few(m, p, y) ? '*' : '');
    $('profile-note').textContent = M[m][0] + ', ' + y;
    if (p === 'Nigeria') {
      var o = order(m, y, states()); $('profile-note').textContent += '. Click a state on the map to see its figures.';
      rows = [['Best', named(o, o[0].v) + ', ' + f(o[0].v)], ['Worst', named(o, last(o).v) + ', ' + f(last(o).v)], ['States better than Nigeria', o.filter(function (s) { return better(m, s.v - v) > 0; }).length + ' of 37']];
    } else {
      var n = value(m, 'Nigeria', y), d = v - n, b = better(m, d);
      if (!isZone(p)) { rows.push(['Zone', zoneOf(p)]); rows.push(['Rank, best first', 1 + states().filter(function (s) { return better(m, value(m, s, y) - v) > 0; }).length + ' of 37']); }
      else rows.push(['States in this zone', data.zones[p].length]);
      rows.push(['Nigeria', f(n)], ['Against Nigeria', b ? points(m, d) + (d > 0 ? ' higher' : ' lower') + (b > 0 ? ', better' : ', worse') : 'About the same']);
    }
    if (S.vs) rows.push([S.vs, f(value(m, S.vs, y))]);
    box.textContent = ''; rows.forEach(function (r) { var d = html('div'); d.append(html('dt', r[0]), html('dd', r[1])); box.append(d); });
    $('few').hidden = !(few(m, p, y));
  }

  function rank() {
    var m = S.m, y = S.year, top = range(m)[1] || 1, list = inView().map(function (s) { return { s: s, v: value(m, s, y) }; }).sort(function (a, b) { return S.sort === 'name' ? a.s.localeCompare(b.s) : S.sort === 'high' ? b.v - a.v : a.v - b.v; });
    var n = value(m, 'Nigeria', y), box = $('rank'); box.textContent = ''; $('rank-title').textContent = isZone(S.place) ? 'States in ' + S.place : 'All 37 compared';
    $('rank-note').textContent = 'In ' + y + '. The dark line is Nigeria, ' + M[m][2](n) + '.';
    list.forEach(function (r) {
      var li = html('li'), b = html('button'), bar = html('span', null, 'bar'), fillBar = html('i'), mark = html('b'); b.type = 'button';
      fillBar.style.width = r.v / top * 100 + '%'; fillBar.style.background = shade(m, r.v); mark.style.left = n / top * 100 + '%'; bar.append(fillBar, mark);
      b.append(html('span', r.s), html('strong', M[m][2](r.v).replace(' per 1,000', '') + (few(m, r.s, y) ? '*' : '')), bar); b.setAttribute('aria-pressed', r.s === S.place); b.onclick = function () { pick(r.s); }; li.append(b); box.append(li);
    });
  }

  function zones() {
    var m = S.m, y = S.year, a = years(m)[0], box = $('zones'), top = 0, names = ['Nigeria'].concat(Object.keys(data.zones)), f = M[m][2]; box.textContent = '';
    names.forEach(function (z) { top = Math.max(top, value(m, z, a), value(m, z, y)); });
    $('zones-note').textContent = a === y ? M[m][0] + ', ' + y + '.' : M[m][0] + '. The pale dot is ' + a + ', the dark dot is ' + y + '.';
    names.forEach(function (z) {
      var p = value(m, z, a), q = value(m, z, y), b = clear(m, q - p), li = html('li', null, b > 0 ? 'good' : b < 0 ? 'bad' : ''), t = html('span', null, 'track'), l = html('i'), d1 = html('b'), d2 = html('b', null, 'now');
      l.style.left = Math.min(p, q) / top * 100 + '%'; l.style.width = Math.abs(p - q) / top * 100 + '%'; d1.style.left = p / top * 100 + '%'; d2.style.left = q / top * 100 + '%';
      t.append(l, d1, d2); li.append(html('span', z), html('strong', a === y ? f(q) : f(p).replace(' per 1,000', '') + ' to ' + f(q).replace(' per 1,000', '')), t); box.append(li);
    });
  }

  function matrix() {
    var list = STATE_PAGES[S.page][1], head = $('matrix-head'), body = $('matrix-body'), y = S.year, col = list.indexOf(S.col) >= 0 ? S.col : ''; head.textContent = body.textContent = '';
    var cell = function (key, label, sub) {
      var th = html('th'), b = html('button', label); th.scope = 'col'; b.type = 'button'; if (sub) b.append(html('small', sub));
      if (key === col) th.setAttribute('aria-sort', S.dir > 0 ? 'ascending' : 'descending');
      b.onclick = function () { S.dir = S.col === key ? -S.dir : key ? -1 : 1; S.col = key; matrix(); }; th.append(b); head.append(th);
    };
    cell('', 'State'); list.forEach(function (k) { cell(k, M[k][0], upTo(k, y)); });
    inView().slice().sort(function (a, b) { return col ? (value(col, a, upTo(col, y)) - value(col, b, upTo(col, y))) * S.dir : a.localeCompare(b) * S.dir; }).forEach(function (s) {
      var tr = html('tr'), th = html('th'), b = html('button', s); th.scope = 'row'; b.type = 'button'; b.onclick = function () { pick(s); }; th.append(b); tr.append(th); if (s === S.place) tr.className = 'on';
      list.forEach(function (k) {
        var ky = upTo(k, y), v = value(k, s, ky), r = range(k), t = (v - r[0]) / (r[1] - r[0] || 1), td = html('td', M[k][2](v).replace(' per 1,000', '') + (few(k, s, ky) ? '*' : ''));
        td.style.background = mix(ramp(k), t); td.style.color = t > .62 ? '#fff' : '#12261b'; tr.append(td);
      });
      body.append(tr);
    });
  }

  /* ---------- map ---------- */
  function drawMap() {
    var m = S.m, y = S.year, r = range(m), looks = {}, show = inView();
    states().forEach(function (s) { var v = value(m, s, y), out = show.indexOf(s) < 0; looks[s] = { color: out ? '#d5ddd8' : shade(m, v), height: out ? 0 : (v - r[0]) / (r[1] - r[0] || 1), faint: out }; });
    $('map-title').textContent = M[m][0] + ' by state, ' + y; $('low').textContent = M[m][2](r[0]); $('high').textContent = M[m][2](r[1]);
    $('scale').style.background = 'linear-gradient(90deg,' + ramp(m).join(',') + ')';
    $('map-note').textContent = (S.view === '3d' ? 'Taller and darker means a higher figure' : 'Darker means a higher figure') + (M[m][3] > 0 ? ', which is good here.' : ', which is bad here.');
    $('view-3d').setAttribute('aria-pressed', S.view === '3d'); $('view-flat').setAttribute('aria-pressed', S.view === 'flat');
    document.querySelectorAll('.only3d').forEach(function (e) { e.hidden = S.view !== '3d'; });
    if (S.view === 'flat') { if (map3d) { map3d.destroy(); map3d = null; } drawFlat(looks); return; }
    if (map3d) return map3d.update(looks, S.place);
    if (drawMap.wait) return; drawMap.wait = true;
    import('./health-map.js').then(function (lib) {
      drawMap.wait = false; if (S.view !== '3d' || !STATE_PAGES[S.page]) return;
      if (flat) { flat.remove(); flat = null; }
      map3d = lib.createMap($('map'), shapes, { pick: pick, still: calm, calm: calm, label: function (s) { return s + ' ' + M[S.m][2](value(S.m, s, S.year)); } }); drawMap();
    }).catch(function (e) {
      console.warn('3D map not available', e); drawMap.wait = false; $('map').textContent = ''; S.view = 'flat'; $('view-3d').disabled = true; drawMap(); note('This device cannot show the 3D map, so here is the flat one.');
    });
  }
  function drawFlat(looks) {
    if (!flat) {
      flat = el('svg', { viewBox: '-5 -4.3 10.2 8.4', class: 'flat', role: 'img' });
      Object.keys(shapes).forEach(function (s) {
        var d = shapes[s].map(function (p) { return p.map(function (r) { return 'M' + r.map(function (c) { return ((c[0] - 8.67) * .835).toFixed(3) + ' ' + (-(c[1] - 9.08) * .85).toFixed(3); }).join('L') + 'Z'; }).join(''); }).join('');
        var p = el('path', { d: d, 'data-state': s }); p.append(el('title', {})); p.addEventListener('click', function () { pick(s); }); flat.append(p);
      });
      $('map').append(flat);
    }
    flat.setAttribute('aria-label', $('map-title').textContent + '. Use the Place menu to choose a state.');
    [].forEach.call(flat.querySelectorAll('path'), function (p) {
      var s = p.dataset.state; p.setAttribute('fill', looks[s].color); p.setAttribute('class', s === S.place ? 'on' : ''); p.firstChild.textContent = s + ' ' + M[S.m][2](value(S.m, s, S.year)); if (s === S.place) flat.append(p);
    });
  }

  /* ---------- pages for Nigeria only ---------- */
  var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var month = function (x) { return MONTHS[(x - 1) % 12] + ' ' + Math.floor((x - 1) / 12); };
  var day = function (d) { return new Date(d).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }); };
  function lastYear() { return S.page === 'covid' ? +last(Object.keys(who.covid.cases)).slice(0, 4) : +last(Object.keys(who.series.tbFound)); }
  function whoSeries(key) {
    return Object.keys(who.series[key]).map(function (y) { return { x: +y, y: who.series[key][y] }; }).filter(function (p) { return p.x >= S.from && p.x <= S.to && !(key === 'measles2' && !p.y); });
  }
  function months(key) {
    return Object.keys(who.covid[key]).sort().filter(function (k) { return +k.slice(0, 4) >= S.from && +k.slice(0, 4) <= S.to; }).map(function (k) { return { x: +k.slice(0, 4) * 12 + +k.slice(5), y: who.covid[key][k] || 0, none: who.covid[key][k] == null }; });
  }
  function panel(title, text, wide) {
    var id = 'n' + $('national').children.length, s = html('section', null, 'card' + (wide ? ' wide' : '')), h = html('div', null, 'card-head'), t = html('div'); t.append(html('h3', title), html('p', text)); h.append(t); s.append(h); var d = html('div', null, 'panel'); d.id = id; s.append(d); $('national').append(s); return id;
  }
  function plot(title, text, kind, sets, o, wide) {
    sets = sets.filter(function (s) { return s.points.length; }); var id = panel(title, text, wide);
    if (!sets.length) { $(id).append(html('p', 'No figures for these years. Choose a wider range.', 'empty')); return; }
    o.label = title + '. ' + text; o.height = wide ? 320 : 270; chart(id, kind, sets, o);
  }
  function whoKpi(name, key, f, good, ic, color, list) {
    var l = list || whoSeries(key); if (!l.length) return kpi({ name: name, value: 'No figure', icon: ic, color: color, note: 'Not in these years' });
    var a = l[0], b = last(l), d = b.y - a.y;
    return kpi({ name: name, value: f(b.y), icon: ic, color: color, note: 'In ' + b.x, list: l, change: a === b ? null : [(d > 0 ? '▲ from ' : d < 0 ? '▼ from ' : 'Same as ') + f(a.y) + ' in ' + a.x, d * good > 0 ? 'good' : d * good < 0 ? 'bad' : 'same'] });
  }
  function drawNational() {
    var box = $('kpis'); box.textContent = ''; $('national').textContent = '';
    var perc = { axis: function (v) { return plain(v) + '%'; }, value: pct, ticks: [0, 25, 50, 75, 100] }, big = { axis: short, value: num };
    var opt = function (base, extra) { return Object.assign({}, base, extra); }, W = whoSeries, out = [];
    if (S.page === 'tb') {
      $('sub').textContent = 'How many people fall ill with tuberculosis in Nigeria, and how many are found and treated.';
      var est = {}; W('tbEstimate').forEach(function (p) { est[p.x] = p.y; });
      var miss = W('tbFound').filter(function (p) { return est[p.x]; }).map(function (p) { return { x: p.x, y: Math.max(0, est[p.x] - p.y) }; });
      box.append(whoKpi('Cases found and treated', 'tbCoverage', pct, 1, 'shield-check', GREEN), whoKpi('People found', 'tbFound', num, 1, 'stethoscope', TEAL), whoKpi('People who fell ill, estimated', 'tbEstimate', num, -1, 'activity', PURPLE), whoKpi('People missed, estimated', '', num, -1, 'circle-help', ORANGE, miss));
      plot('Are more people being found?', 'People who fall ill each year, and how many are found.', 'line', [{ name: 'Estimated to fall ill', color: ORANGE, points: W('tbEstimate') }, { name: 'Found', color: GREEN, points: W('tbFound') }], opt(big), true);
      plot('Found and treated', 'Share of estimated cases.', 'bars', [{ name: 'Found and treated', color: GREEN, points: W('tbCoverage') }], opt(perc));
      plot('Still missed', 'People who fell ill but were not found, estimated.', 'bars', [{ name: 'Missed', color: ORANGE, points: miss }], opt(big));
      var c = W('tbCoverage'), f = W('tbFound'), e = W('tbEstimate');
      if (c.length > 1) out = ['In ' + c[0].x + ', ' + pct(c[0].y) + ' of people who fell ill were found and treated. In ' + last(c).x + ' it was ' + pct(last(c).y) + '.',
        'Clinics found ' + (last(f).y / f[0].y).toFixed(1) + ' times as many people in ' + last(f).x + ' as in ' + f[0].x + '. The estimate of people falling ill was ' + (last(e).y / e[0].y).toFixed(1) + ' times as high.', 'More cases found is mostly good news here. It means fewer sick people are missed.'];
    } else if (S.page === 'covid') {
      $('sub').textContent = 'COVID-19 cases and deaths that Nigeria reported to the World Health Organization.';
      var cs = months('cases'), d = months('deaths'), n = months('countries'), add = function (l) { return l.reduce(function (s, p) { return s + p.y; }, 0); }, top = cs.reduce(function (a, b) { return b.y > a.y ? b : a; }), span = S.from === S.to ? 'In ' + S.from : S.from + ' to ' + S.to;
      var most = n.reduce(function (a, b) { return b.y > a.y ? b : a; });
      box.append(kpi({ name: 'Cases reported', value: num(add(cs)), icon: 'virus', color: GREEN, note: span, list: cs }), kpi({ name: 'Deaths reported', value: num(add(d)), icon: 'heart-pulse', color: PURPLE, note: span + '. The real number is likely higher.', list: d }), kpi({ name: 'Worst month', value: top.y ? month(top.x) : 'None', icon: 'calendar', color: ORANGE, note: num(top.y) + ' cases' }), kpi({ name: 'Last figure from Nigeria', value: day(who.covid.lastReport).replace(/(\w{3})\w* (\d+)$/, '$1 $2'), icon: 'info', color: TEAL, note: 'Nothing newer is in WHO’s file.' }));
      plot('Cases each month', 'Cases reported in Nigeria. A gap means no figure was sent.', 'bars', [{ name: 'Cases', color: GREEN, points: cs }], opt(big, { x: month }), true);
      plot('Deaths each month', 'Deaths reported in Nigeria.', 'bars', [{ name: 'Deaths', color: PURPLE, points: d }], opt(big, { x: month }));
      plot('Who still reports?', 'Countries and territories that sent WHO a case figure, zero included.', 'line', [{ name: 'Countries', color: TEAL, points: n }], { axis: plain, value: function (v) { return num(v) + ' countries and territories'; }, x: month });
      out = ['Low numbers after 2022 do not prove the virus is gone. Far fewer people are tested, and many countries stopped sending figures.', num(most.y) + ' countries and territories sent a case figure in ' + month(most.x) + '. In ' + month(last(n).x) + ' it was ' + num(last(n).y) + '.'];
    } else {
      $('sub').textContent = 'World Health Organization figures for Nigeria as a whole, one for each year.';
      box.append(whoKpi('Life expectancy', 'life', function (v) { return v.toFixed(1) + ' years'; }, 1, 'heart-pulse', GREEN), whoKpi('Deaths before age 5', 'under5', per, -1, 'baby', TEAL), whoKpi('Malaria cases, estimated', 'malariaRate', per, -1, 'bug', PURPLE), whoKpi('Health costs people pay themselves', 'pocket', pct, -1, 'wallet', ORANGE));
      plot('How long people live', 'Life expectancy at birth, and years lived in good health.', 'line', [{ name: 'Life expectancy', color: GREEN, points: W('life') }, { name: 'In good health', color: ORANGE, points: W('healthy') }], { axis: plain, value: function (v) { return v.toFixed(1) + ' years'; } });
      plot('Child deaths', 'For every 1,000 births.', 'line', [{ name: 'Before age 5', color: PURPLE, points: W('under5') }, { name: 'Before age 1', color: ORANGE, points: W('infant') }, { name: 'First month', color: TEAL, points: W('newborn') }], { axis: plain, value: plain });
      plot('Malaria cases', 'Estimated, for every 1,000 people at risk.', 'line', [{ name: 'Cases', color: PURPLE, points: W('malariaRate') }], { axis: plain, value: per });
      plot('Malaria deaths', 'Estimated, for every 100,000 people.', 'line', [{ name: 'Deaths', color: ORANGE, points: W('malariaDeathRate') }], { axis: plain, value: function (v) { return num(v) + ' per 100,000'; } });
      var late = function (p) { return p.x >= 2014; };
      plot('Was it really malaria?', 'Reported cases, by whether a test confirmed them. From 2014.', 'stack', [{ name: 'Confirmed', color: GREEN, points: W('malariaConfirmed').filter(late) }, { name: 'Not tested', color: ORANGE, points: W('malariaPresumed').filter(late) }], { axis: short, value: short });
      plot('Mosquito nets given out', 'Each year.', 'bars', [{ name: 'Nets', color: TEAL, points: W('nets') }], { axis: short, value: short });
      plot('Measles vaccine', 'Share of children, WHO estimate. The second dose began in 2019.', 'line', [{ name: 'First dose', color: GREEN, points: W('measles1') }, { name: 'Second dose', color: ORANGE, points: W('measles2') }], opt(perc, { target: { y: 95, name: 'Needed to stop outbreaks: 95%', below: true } }));
      plot('Measles cases', 'Reported each year. Many are never reported.', 'bars', [{ name: 'Cases', color: PURPLE, points: W('measlesCases') }], opt(big));
      plot('What patients pay', 'Share of all health spending paid directly by patients.', 'bars', [{ name: 'Paid by patients', color: ORANGE, points: W('pocket') }], opt(perc));
      plot('What the government spends', 'Share of the government budget spent on health.', 'bars', [{ name: 'Share of budget', color: GREEN, points: W('budget') }], opt(perc, { ticks: [0, 5, 10, 15, 20], target: { y: 15, name: 'Abuja promise: 15%' } }));
      var g = W('life'), mr = W('malariaRate'); if (g.length > 1 && mr.length > 1) out = ['Life expectancy went from ' + g[0].y.toFixed(1) + ' years in ' + g[0].x + ' to ' + last(g).y.toFixed(1) + ' in ' + last(g).x + '.', 'The estimated malaria rate went from ' + num(mr[0].y) + ' per 1,000 people at risk in ' + mr[0].x + ' to ' + num(last(mr).y) + ' in ' + last(mr).x + '.'];
    }
    say('national-says', out); $('national-out').hidden = !out.length;
  }

  /* ---------- changing the view ---------- */
  function draw() {
    var st = STATE_PAGES[S.page];
    if (st) { var l = years(S.m), want = S.year; S.year = want && l.indexOf(want) < 0 ? upTo(S.m, want) : want || last(l); if (want && want !== S.year) note('There is no ' + want + ' survey figure for this measure. Showing ' + S.year + '.'); }
    filters(); $('topic').textContent = (st || NATIONAL[S.page])[0];
    document.querySelectorAll('nav [data-page]').forEach(function (a) { var on = a.dataset.page === S.page; if (on) { a.setAttribute('aria-current', 'page'); if (a.parentNode.scrollWidth > a.parentNode.clientWidth) a.parentNode.scrollLeft = a.offsetLeft - 20; } else a.removeAttribute('aria-current'); });
    $('kpis').className = S.page === 'overview' ? 'kpis' : 'kpis four';
    if (!st && map3d) { map3d.destroy(); map3d = null; }
    writeLink(); if (st) drawState(); else drawNational();
  }
  function set(change) { Object.assign(S, change); if (S.vs === S.place) S.vs = ''; draw(); }
  function pick(s) { set({ place: S.place === s ? 'Nigeria' : s }); }
  function stop() { clearInterval(timer); timer = null; $('play').setAttribute('aria-label', 'Play the years'); $('play').firstElementChild.firstChild.setAttribute('href', '#i-play'); }
  function play() {
    if (timer) return stop(); var l = years(S.m), i = S.year === last(l) ? 0 : l.indexOf(S.year) + 1;
    $('play').setAttribute('aria-label', 'Stop'); $('play').firstElementChild.firstChild.setAttribute('href', '#i-pause');
    var go = function () { set({ year: l[i++] }); if (i >= l.length) stop(); }; timer = setInterval(go, 1600); go();
  }

  /* ---------- tools ---------- */
  function save(blob, name) { var a = html('a'); a.href = URL.createObjectURL(blob); a.download = name; a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000); }
  var fileName = function () { return 'nigeria-health-' + [S.page].concat(STATE_PAGES[S.page] ? [S.place, S.year] : [S.from, S.to]).join('-').toLowerCase().replace(/\s+/g, '-'); };
  function csv() {
    var rows = [], q = function (t) { return '"' + t + '"'; };
    if (STATE_PAGES[S.page]) {
      rows.push(['place', 'measure', 'unit', 'survey_year', 'value', 'fewer_than_50_asked']);
      STATE_PAGES[S.page][1].forEach(function (m) { years(m).forEach(function (y) { data.places.forEach(function (p) { rows.push([q(p), q(M[m][0]), q(M[m][2] === pct ? '%' : 'per 1,000 births'), y, value(m, p, y), few(m, p, y) ? 'yes' : 'no']); }); }); });
      rows.push([q('Source: The DHS Program, through the Humanitarian Data Exchange, CC BY-ND 4.0')]);
    } else {
      rows.push(['place', 'measure', 'period', 'value']); var keys = S.page === 'tb' ? ['tbCoverage', 'tbFound', 'tbEstimate'] : S.page === 'yearly' ? Object.keys(who.series).filter(function (k) { return k.slice(0, 2) !== 'tb'; }) : [];
      keys.forEach(function (k) { whoSeries(k).forEach(function (p) { rows.push(['Nigeria', q(WHO_NAMES[k]), p.x, p.y]); }); });
      if (S.page === 'covid') ['cases', 'deaths'].forEach(function (k) { months(k).forEach(function (p) { rows.push(['Nigeria', 'covid_' + k, q(month(p.x)), p.none ? '' : p.y]); }); });
      rows.push([q('Source: World Health Organization')]);
    }
    save(new Blob([rows.map(function (r) { return r.join(','); }).join('\n')], { type: 'text/csv' }), fileName() + '.csv'); note('Data saved as a CSV file.');
  }
  function place() { return (S.place === 'Nigeria' ? 'All Nigeria' : S.place) + ', ' + S.year + '.'; }
  // Takes a picture of the whole dashboard, or of one card.
  function snap(node) {
    if (map3d) map3d.ready(); stop(); note('Taking the picture. This can take a few seconds.');
    return import('../vendor/html-to-image.min.js').then(function (lib) {
      app.classList.add('snapping'); node.classList.add('snapped');
      if (node !== $('main')) node.append(html('p', 'Musa Mubarak Abdulaziz, themusamubarak.name.ng. ' + place() + ' Data: The DHS Program.', 'credit'));
      if (map3d) map3d.ready();
      return new Promise(function (r) { setTimeout(r, 60); }).then(function () {
        return lib.toBlob(node, { pixelRatio: node === $('main') ? 1.5 : 2, backgroundColor: node === $('main') ? '#f4f8f5' : undefined, filter: function (e) { return !(e.dataset && 'nosnap' in e.dataset); } });
      });
    }).then(function (b) { if (!b) throw new Error('empty picture'); return b; }).finally(function () { app.classList.remove('snapping'); node.classList.remove('snapped'); var c = node.querySelector('.credit'); if (c) c.remove(); });
  }
  var failed = function (e) { console.error(e); note('The picture could not be made. Use your device’s own screenshot instead.'); };
  function savePicture(node, name) { return snap(node).then(function (b) { save(b, name + '.png'); note('Picture saved to your downloads.'); }).catch(failed); }
  document.querySelectorAll('.card[id]').forEach(function (c) {
    if (c.id === 'national-out') return; var b = html('button', null, 'mini'); b.type = 'button'; b.dataset.nosnap = ''; b.setAttribute('aria-label', 'Save this card as a picture'); b.title = 'Save this card as a picture'; b.append(icon('camera')); b.onclick = function () { savePicture(c, fileName() + '-' + c.id); }; c.querySelector('.card-head').append(b);
  });
  var menu = $('snap-menu'), camera = $('snap');
  function openMenu(on) { menu.hidden = !on; camera.setAttribute('aria-expanded', on); if (on) menu.querySelector('button:not([hidden])').focus(); }
  camera.onclick = function () { openMenu(menu.hidden); };
  document.addEventListener('click', function (e) { if (!menu.hidden && !e.target.closest('.snap-box')) openMenu(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !menu.hidden) { openMenu(false); camera.focus(); } });
  $('snap-all').onclick = function () { openMenu(false); savePicture($('main'), fileName()); };
  $('snap-copy').onclick = function () {
    openMenu(false); var p = snap($('main'));
    navigator.clipboard.write([new ClipboardItem({ 'image/png': p })]).then(function () { note('Picture copied. Paste it anywhere.'); }).catch(failed);
  };
  $('snap-copy').hidden = !(window.ClipboardItem && navigator.clipboard && navigator.clipboard.write);
  $('snap-share').hidden = !(navigator.canShare && navigator.canShare({ files: [new File([''], 'a.png', { type: 'image/png' })] }));
  $('snap-share').onclick = function () {
    openMenu(false); snap($('main')).then(function (b) { return navigator.share({ files: [new File([b], fileName() + '.png', { type: 'image/png' })], title: document.title, url: location.href }); }).catch(function (e) { if (e.name !== 'AbortError') failed(e); });
  };
  $('snap-print').onclick = function () { openMenu(false); if (map3d) map3d.ready(); print(); };
  $('download').onclick = csv;
  $('link').onclick = function () { var done = function () { note('Link copied. It opens this exact view.'); }; if (navigator.clipboard) navigator.clipboard.writeText(location.href).then(done, function () { note('Copy the address at the top of your browser. It opens this exact view.'); }); else note('Copy the address at the top of your browser. It opens this exact view.'); };
  $('full').onclick = function () { if (document.fullscreenElement) document.exitFullscreen(); else app.requestFullscreen(); }; $('full').hidden = !app.requestFullscreen;
  $('reset').onclick = function () { stop(); var st = STATE_PAGES[S.page]; if (map3d) map3d.home(); set(st ? { place: 'Nigeria', vs: '', m: st[1][0], year: 0, sort: 'high', col: '', dir: 1 } : { from: 0, to: 0 }); };
  $('play').onclick = play; $('sort').onchange = function () { S.sort = this.value; rank(); };
  ['place', 'vs'].forEach(function (k) { $(k).onchange = function () { var c = {}; c[k] = this.value; set(c); }; });
  $('measure').onchange = function () { stop(); set({ m: this.value }); };
  ['from', 'to'].forEach(function (k) { $(k).onchange = function () { var c = {}; c[k] = +this.value; set(c); }; });
  $('view-3d').onclick = function () { set({ view: '3d' }); }; $('view-flat').onclick = function () { set({ view: 'flat' }); };
  $('closer').onclick = function () { map3d && map3d.zoom(1.25); }; $('further').onclick = function () { map3d && map3d.zoom(.8); }; $('turn').onclick = function () { map3d && map3d.home(); };
  addEventListener('hashchange', function () { stop(); readLink(); draw(); scrollTo(0, 0); });
  var width = innerWidth, wait; addEventListener('resize', function () { clearTimeout(wait); wait = setTimeout(function () { if (data && innerWidth !== width) { width = innerWidth; draw(); } }, 180); });

  var load = function (f) { return fetch('assets/data/' + f).then(function (r) { if (!r.ok) throw new Error(f + ' ' + r.status); return r.json(); }); };
  $('need-js').remove();
  Promise.all(['health-states.json', 'health.json', 'nigeria-states.json'].map(load)).then(function (d) {
    data = d[0]; who = d[1]; shapes = d[2]; $('board').hidden = false; $('status').className = 'live';
    $('status').textContent = 'State figures updated ' + day(data.updated) + '. WHO figures updated ' + day(who.updated) + '. Checked for new ones every month.';
    readLink(); draw();
  }).catch(function (e) { console.error(e); $('status').className = 'saved'; $('status').textContent = 'The figures could not be loaded. Check your connection, then reload the page.'; });
})();
