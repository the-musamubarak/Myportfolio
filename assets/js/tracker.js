(function () {
  var app = document.getElementById('tracker'); if (!app) return;
  var $ = function (id) { return document.getElementById(id); };
  var NS = 'http://www.w3.org/2000/svg', W = 760, H = 340, L = 62, R = 16, T = 16, B = 34;
  var naira = function (n) { return '₦' + Math.round(n).toLocaleString('en-NG'); };
  var names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var label = function (m) { return names[+m.slice(5) - 1] + ' ' + m.slice(0, 4); };
  var small = matchMedia('(max-width: 480px)');
  var data, points = [], at = 0;

  function el(tag, attrs, text) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text) e.textContent = text;
    return e;
  }
  function show(i) {
    if (!points.length) return;
    at = Math.max(0, Math.min(points.length - 1, i));
    var p = points[at];
    $('dot').setAttribute('cx', p.x); $('dot').setAttribute('cy', p.y);
    $('hair').setAttribute('x1', p.x); $('hair').setAttribute('x2', p.x);
    $('readout').textContent = label(p.m) + ': ' + naira(p.v);
  }
  function draw() {
    var food = $('food').value, state = $('state').value, f = data.foods[food], line = f.series[state] || [];
    var svg = $('chart'); svg.textContent = ''; points = [];
    var max = Math.max.apply(null, line.map(function (v) { return v || 0; }));
    var step = Math.pow(10, Math.floor(Math.log10(max / 4)));
    step = [1, 2, 2.5, 5, 10].map(function (k) { return k * step; }).filter(function (s) { return max / s <= 5; })[0];
    var top = Math.ceil(max / step) * step, n = data.months.length;
    L = small.matches ? 88 : 62; B = small.matches ? 44 : 34;
    var x = function (i) { return L + i * (W - L - R) / (n - 1); };
    var y = function (v) { return H - B - v / top * (H - T - B); };
    for (var g = 0; g <= top + 1e-6; g += step) {
      svg.append(el('line', { x1: L, x2: W - R, y1: y(g), y2: y(g), class: 'grid' }),
        el('text', { x: L - 8, y: y(g) + 5, 'text-anchor': 'end' }, naira(g)));
    }
    data.months.forEach(function (m, i) { if (m.slice(5) === '01' && (!small.matches || i % 24 === 0)) svg.append(el('text', { x: x(i), y: H - 8, 'text-anchor': 'middle' }, m.slice(0, 4))); });
    var path = '', pen = false;
    line.forEach(function (v, i) {
      if (v == null) { pen = false; return; }          // leave a gap where too few markets reported
      path += (pen ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(v).toFixed(1); pen = true;
      points.push({ x: x(i), y: y(v), v: v, m: data.months[i] });
    });
    svg.append(el('line', { id: 'hair', y1: T, y2: H - B, class: 'hair' }), el('path', { d: path, class: 'line' }), el('circle', { id: 'dot', r: 6 }));
    svg.setAttribute('aria-label', 'Monthly price of ' + food + '. Use the left and right arrow keys to read each month.');

    var last = points[points.length - 1], peak = points.reduce(function (a, b) { return b.v > a.v ? b : a; });
    $('now').textContent = naira(last.v); $('now-label').textContent = 'Typical price per ' + f.unit + ', ' + label(last.m);
    var c = f.change[state];
    $('year').textContent = c != null ? (c === 0 ? 'No change' : (c > 0 ? 'Up ' : 'Down ') + Math.abs(c) + '%') : 'Not known';
    $('peak').textContent = naira(peak.v); $('peak-label').textContent = 'Highest, ' + label(peak.m);
    show(points.length - 1);

    var body = $('markets'); body.textContent = '';
    f.markets.filter(function (m) { return state === 'Both' || m[1] === state; }).forEach(function (m) {
      var tr = document.createElement('tr');
      ['th', 'td', 'td'].forEach(function (t, i) { var c = document.createElement(t); if (!i) c.scope = 'row'; c.textContent = i === 2 ? naira(m[2]) : m[i]; tr.append(c); });
      body.append(tr);
    });
    $('markets-title').textContent = food + ' by market, cheapest first';
  }
  fetch('assets/data/food-prices.json').then(function (r) { if (!r.ok) throw r; return r.json(); }).then(function (d) {
    data = d;
    Object.keys(d.foods).forEach(function (f) { $('food').add(new Option(f, f)); });
    $('food').value = 'Rice (local)';
    app.hidden = false; $('loading').remove(); draw();
    small.addEventListener('change', draw);
    $('food').onchange = $('state').onchange = draw;
    var svg = $('chart');
    svg.addEventListener('pointermove', function (e) {
      var b = svg.getBoundingClientRect(), px = (e.clientX - b.left) / b.width * W, best = 0;
      points.forEach(function (p, i) { if (Math.abs(p.x - px) < Math.abs(points[best].x - px)) best = i; });
      show(best);
    });
    svg.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') show(at - 1); else if (e.key === 'ArrowRight') show(at + 1); else return;
      e.preventDefault();
    });
  }).catch(function () { $('loading').textContent = 'The prices could not be loaded. Refresh the page to try again.'; });
})();
