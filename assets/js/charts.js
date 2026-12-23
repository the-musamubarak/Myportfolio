// Small chart helpers shared by the live dashboards. No outside library.
var Charts = (function () {
  var last = function (list) { return list[list.length - 1]; };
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

  function ticks(min, max) {
    var raw = (max - min) / 4 || 1, p = Math.pow(10, Math.floor(Math.log10(raw)));
    var step = [1, 2, 2.5, 5, 10].map(function (k) { return k * p; }).filter(function (s) { return s >= raw * .999; })[0];
    var out = []; for (var v = Math.floor(min / step) * step; v < max + step * .999; v += step) out.push(+v.toPrecision(10));
    return out;
  }
  // kind: line, bars or stack. series: [{name, color, points, faint}]
  // o.x writes the x labels, o.target draws a dashed goal line, and a point with none: true has no report.
  // o.join draws the line across years with no survey, and marks each survey with a dot.
  function chart(id, kind, series, o) {
    var box = document.getElementById(id), W = Math.max(260, box.clientWidth), H = o.height || 270, T = 14, B = 28, R = 12;
    series = series.filter(function (s) { return s.points.length; });
    var xs = [], ys = [0].concat(o.target ? [o.target.y] : []), named = o.x || String;
    series.forEach(function (s) { s.points.forEach(function (p) { if (xs.indexOf(p.x) < 0) xs.push(p.x); ys.push(p.y); }); });
    xs.sort(function (a, b) { return a - b; });
    var at = function (s, x) { return s.points.filter(function (p) { return p.x === x; })[0]; };
    if (kind === 'stack') xs = xs.filter(function (x) { return series.every(function (s) { return at(s, x); }); });
    var t = o.ticks || ticks(Math.min.apply(null, ys), Math.max.apply(null, ys)), lo = t[0], hi = last(t);
    var L = 14 + 7.6 * Math.max.apply(null, t.map(function (v) { return o.axis(v).length; }));
    var band = (W - L - R) / xs.length, bars = kind !== 'line';
    var x = function (v) { return bars ? L + band * (xs.indexOf(v) + .5) : L + (W - L - R) * (v - xs[0]) / ((last(xs) - xs[0]) || 1); };
    var y = function (v) { return T + (H - T - B) * (hi - v) / (hi - lo); };
    var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, role: 'img', tabindex: 0, 'aria-label': o.label + ' Use the left and right arrow keys to read each ' + (o.x ? 'month.' : o.join ? 'survey.' : 'year.') });
    t.forEach(function (v) {
      svg.append(el('line', { x1: L, x2: W - R, y1: y(v), y2: y(v), class: v === 0 ? 'base' : 'grid' }), el('text', { x: L - 8, y: y(v) + 4, 'text-anchor': 'end' }, o.axis(v)));
    });
    var every = Math.ceil(xs.length / ((W - L) / (o.x ? 96 : 52)));
    var shown = Infinity;
    xs.slice().reverse().forEach(function (v, i) {
      if (o.join ? shown - x(v) < 40 : i % every !== 0) return;
      shown = x(v); svg.append(el('text', { x: Math.min(x(v), W - (o.x ? 34 : 17)), y: H - 7, 'text-anchor': 'middle' }, named(v)));
    });
    var hair = el('line', { y1: T, y2: H - B, class: 'hair', visibility: 'hidden' }); svg.append(hair);
    if (bars) {
      xs.forEach(function (v) {
        var base = 0, w = Math.min(28, band * .72);
        series.forEach(function (s) {
          var p = at(s, v); if (!p || p.none) return;
          var a = y(base + p.y), b = y(base), top = Math.min(a, b), h = Math.abs(a - b);
          svg.append(el('rect', { x: x(v) - w / 2, y: top, width: w, height: Math.max(1, h - (kind === 'stack' ? 2 : 0)), rx: 2, fill: s.color }));
          if (kind === 'stack') base += p.y;
        });
      });
    } else {
      series.slice().sort(function (a, b) { return (b.faint ? 1 : 0) - (a.faint ? 1 : 0); }).forEach(function (s) {
        var d = '', prev = null;
        s.points.forEach(function (p) { d += (prev === p.x - 1 || (o.join && prev != null) ? 'L' : 'M') + x(p.x).toFixed(1) + ' ' + y(p.y).toFixed(1); prev = p.x; });
        if (o.join) s.points.forEach(function (p) { svg.append(el('circle', { cx: x(p.x), cy: y(p.y), r: 3.5, fill: s.color })); });
        var e = last(s.points);
        svg.append(el('path', { d: d, fill: 'none', stroke: s.color, 'stroke-width': s.faint ? 1.5 : 3, 'stroke-linejoin': 'round', opacity: s.faint ? .6 : 1 }),
          el('circle', { cx: x(e.x), cy: y(e.y), r: s.faint ? 3 : 5, fill: s.color }));
      });
    }
    if (o.target) {
      svg.append(el('line', { x1: L, x2: W - R, y1: y(o.target.y), y2: y(o.target.y), class: 'target' }), el('text', { x: L + 6, y: y(o.target.y) + (o.target.below ? 17 : -7), class: 'target-name' }, o.target.name));
    }
    var tip = html('p', null, 'tip'); tip.setAttribute('aria-live', 'polite');
    var now = xs.length - 1;
    function read(i, hover) {
      now = Math.max(0, Math.min(xs.length - 1, i));
      var v = xs[now]; tip.textContent = '';
      tip.append(html('strong', named(v)));
      series.forEach(function (s) {
        var p = at(s, v); if (!p) return;
        var k = html('span'), dot = html('i'); dot.style.background = s.color;
        k.append(dot, (series.length > 1 ? s.name + ' ' : '') + (p.none ? 'no report' : o.value(p.y))); tip.append(k);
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

  return { el: el, html: html, last: last, chart: chart, spark: spark };
})();
