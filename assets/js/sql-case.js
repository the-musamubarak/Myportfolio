(function () {
  var NEED = 5, LIMIT = 4000, SAVE = 'sql-case';
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var clues = $$('.clue'), accuse = $('#accuse'), closed = $('#closed'), solved = [], openAll = false;
  var has = function (row, a, b) { return row.indexOf(a) > -1 && (b === undefined || row.indexOf(b) > -1); };
  var LATE = [15, 16, 17, 19, 20, 21, 22, 23, 24, 26];

  // Any query that finds the evidence counts, however it is written.
  var CASE = [
    { answer: 'SELECT substr(refunded_on, 1, 7) AS month,\n       SUM(amount) AS total_refunded\nFROM refunds\nGROUP BY month;',
      hint: 'You want the total of the amount column. The example above adds up a column in exactly this way.',
      check: function (r) { return r.length <= 4 && r.some(function (x) { return has(x, 2199500); }); },
      near: 'Not the evidence yet. You need one row for each month, with the total amount refunded.' },
    { answer: "SELECT staff.name,\n       SUM(refunds.amount) AS total_approved\nFROM refunds\nJOIN staff ON staff.id = refunds.approved_by\nWHERE refunds.refunded_on >= '2026-11-01'\nGROUP BY staff.name;",
      hint: 'Peek at the refunds table. One of its columns holds the number of the person who approved the refund.',
      check: function (r) { return r.length <= 6 && r.some(function (x) { return has(x, 'Grace', 2143500); }); },
      near: 'Not the evidence yet. You need each person’s name beside the total they approved in November.' },
    { answer: 'SELECT products.name,\n       stock_counts.expected,\n       stock_counts.counted\nFROM stock_counts\nJOIN products ON products.id = stock_counts.product_id\nWHERE stock_counts.counted < stock_counts.expected;',
      hint: 'Keep only the rows where the number counted is smaller than the number expected.',
      check: function (r) { return r.length === 2 && r.some(function (x) { return has(x, 'Inverter 3kVA'); }) && r.some(function (x) { return has(x, 'Battery 100Ah'); }); },
      near: 'Not the evidence yet. You need the names of only those products with fewer on the shelf than expected.' },
    { answer: 'SELECT refunds.id, refunds.refunded_on,\n       refunds.refunded_at, shifts.clock_out\nFROM refunds\nJOIN shifts ON shifts.staff_id = refunds.approved_by\n  AND shifts.work_date = refunds.refunded_on\nWHERE refunds.refunded_at > shifts.clock_out;',
      hint: 'Compare two times: when the refund was made, and when the person clocked out. Later times are bigger.',
      check: function (r) { return r.length === 10 && LATE.every(function (id) { return r.some(function (x) { return has(x, id); }); }); },
      near: 'Not the evidence yet. You need the refunds made after the person who approved them had clocked out. Include the refund id.' },
    { answer: 'SELECT staff.name,\n       COUNT(*) AS times_there\nFROM late_refunds\nJOIN shifts ON shifts.work_date = late_refunds.refunded_on\n  AND late_refunds.refunded_at\n      BETWEEN shifts.clock_in AND shifts.clock_out\nJOIN staff ON staff.id = shifts.staff_id\nGROUP BY staff.name\nORDER BY times_there DESC;',
      hint: 'Each row is one person at work during one late refund. Count the rows for each person.',
      check: function (r) { return r.length <= 6 && r.some(function (x) { return has(x, 'Victor', 10); }); },
      near: 'Not the evidence yet. You need each person’s name and how many of the ten late refunds they were there for.' }
  ];
  // What the case file says about each person after a clue is solved.
  var NOTES = { 2: { Grace: 'Login approved most refunds', Daniel: 'Login approved one small refund' }, 4: { Grace: 'Had gone home all 10 times' },
    5: { Grace: 'There 0 of 10 times', Daniel: 'There 0 of 10 times', Victor: 'There 10 of 10 times', Samuel: 'There 6 of 10 times', Joy: 'There 5 of 10 times', Ruth: 'There 4 of 10 times' } };
  var WRONG = {
    Grace: 'Not Grace. The login was Grace’s, but Grace had clocked out before every one of the ten refunds.',
    Daniel: 'Not Daniel. Daniel was not at work for any of the ten refunds.',
    Samuel: 'Not Samuel. Being the newest person is not evidence, and Samuel was only there for 6 of the 10.',
    Joy: 'Not Joy. Joy was there for 5 of the 10, so someone else made the rest.',
    Ruth: 'Not Ruth. Ruth was there for 4 of the 10, so someone else made the rest.' };

  /* The database */
  var worker, jobs = {}, next = 0, broken = false, isReady = false;
  function start() {
    if (worker || broken) return;
    isReady = false; worker = new Worker('assets/js/sql-worker.js');
    worker.onmessage = function (e) {
      var m = e.data;
      if (m.ready) { isReady = true; Object.keys(jobs).forEach(function (k) { clock(jobs[k]); }); return; }
      if (m.failed) return fail();
      var j = jobs[m.id]; if (!j) return;
      clearTimeout(j.timer); delete jobs[m.id]; j.done(m);
    };
    worker.onerror = fail;
  }
  function fail() {
    broken = true; if (worker) worker.terminate();
    Object.keys(jobs).forEach(function (k) { clearTimeout(jobs[k].timer); jobs[k].done({ error: 'offline' }); }); jobs = {};
  }
  function clock(j) {
    j.timer = setTimeout(function () {
      worker.terminate(); worker = null; var waiting = jobs; jobs = {};
      Object.keys(waiting).forEach(function (k) { waiting[k].done({ error: 'slow' }); }); start();
    }, LIMIT);
  }
  function ask(sql, done) {
    if (broken) return done({ error: 'offline' });
    start(); var id = ++next; jobs[id] = { done: done }; if (isReady) clock(jobs[id]); worker.postMessage({ id: id, sql: sql });
  }
  function explain(m, sql) {
    var x;
    if (m === 'offline') return 'The editor could not load. Check your connection and refresh the page. You can still read the case with “Open every clue”.';
    if (m === 'slow') return 'That query took too long, so I stopped it. Check that every JOIN has an ON.';
    if (/____/.test(sql)) return 'There is still a blank to fill. Replace ____ with your own SQL.';
    if ((x = m.match(/no such column: (.+)/))) return 'There is no column called ' + x[1] + '. Peek at a table to see its columns. Words need single quotes, like \'Grace\'.';
    if ((x = m.match(/no such table: (.+)/))) return 'There is no table called ' + x[1] + '. The tables are listed above the editor.';
    if ((x = m.match(/near "(.+)": syntax error/))) return 'SQL could not read this near “' + x[1] + '”. Look for a missing comma or a misspelt word just before it.';
    if (/ambiguous column name: (.+)/.test(m)) return 'More than one table has the column ' + m.split(': ')[1] + '. Put the table name first, like refunds.amount.';
    if (/incomplete input/.test(m)) return 'The query stops too early. Check that every bracket and quote is closed.';
    return 'SQL says: ' + m;
  }

  /* Results */
  var el = function (tag, text, cls) { var n = document.createElement(tag); if (text !== undefined) n.textContent = text; if (cls) n.className = cls; return n; };
  function table(m, label) {
    var box = el('div', undefined, 'rows-box'), t = el('table'), h = el('tr'), body = el('tbody');
    box.tabIndex = 0; box.setAttribute('role', 'region'); box.setAttribute('aria-label', label);
    var money = m.cols.map(function (c) { return /amount|total|price|sum/i.test(c); });
    var num = m.cols.map(function (_, i) { return m.rows.every(function (r) { return typeof r[i] === 'number'; }); });
    m.cols.forEach(function (c, i) { var th = el('th', c, num[i] ? 'n' : ''); th.scope = 'col'; h.appendChild(th); });
    m.rows.slice(0, 50).forEach(function (r) {
      var tr = el('tr'); r.forEach(function (v, i) { tr.appendChild(el('td', v === null ? 'NULL' : typeof v === 'number' && money[i] ? v.toLocaleString('en-NG') : v, num[i] ? 'n' : '')); }); body.appendChild(tr);
    });
    var head = el('thead'); head.appendChild(h); t.appendChild(head); t.appendChild(body); box.appendChild(t); return box;
  }
  function count(m) { var n = m.rows.length; return m.more ? 'More than 1,000 rows. These are the first 50.' : n > 50 ? n + ' rows. These are the first 50.' : n === 1 ? '1 row.' : n + ' rows.'; }

  /* Colours in the editor */
  var WORDS = /^(select|from|where|join|left|inner|on|and|or|not|in|is|null|as|group|by|order|having|limit|between|like|distinct|desc|asc|case|when|then|else|end|with|union|all|over|partition)$/i;
  function paint(code) {
    return code.replace(/('[^'\n]*'?)|(--[^\n]*)|(____)|([a-z_][\w]*)(?=(\s*\()?)|(\d+)|[&<>]/gi, function (m, str, note, blank, word, call, n) {
      var safe = m.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
      var c = str ? 'str' : note ? 'note' : blank ? 'blank' : word ? (WORDS.test(word) ? 'key' : call ? 'fn' : '') : n ? 'num' : '';
      return c ? '<i class="' + c + '">' + safe + '</i>' : safe;
    });
  }
  $$('code.sql').forEach(function (c) { c.innerHTML = paint(c.textContent); });

  clues.forEach(function (clue, i) {
    var input = $('textarea', clue), ink = $('.ink', clue), say = $('.say', clue), out = $('.out', clue), run = $('.run', clue), spec = CASE[i], turn = 0;
    var first = input.value;
    function draw() { ink.innerHTML = paint(input.value) + '\n'; input.style.height = 'auto'; input.style.height = ink.offsetHeight + 'px'; }
    clue.draw = draw;
    input.addEventListener('input', draw); addEventListener('resize', draw); draw();
    function tell(text, kind) { say.textContent = text; say.className = 'say ' + (kind || ''); }
    function go(sql, peek) {
      var me = ++turn; run.disabled = true; tell(isReady ? 'Running…' : 'Opening the shop’s records…');
      ask(sql, function (m) {
        if (me !== turn) return;
        run.disabled = false; out.textContent = '';
        if (m.error) return tell(explain(m.error, sql), 'bad');
        if (!m.cols.length) return tell('That ran, but it has nothing to show. Start your query with SELECT.');
        out.appendChild(table(m, peek ? 'First rows of ' + peek : 'Query result'));
        if (peek) return tell('The first 5 rows of ' + peek + '.');
        if (spec.check(m.rows)) { tell(count(m) + ' That’s the evidence.', 'good'); solve(i, true); }
        else tell(count(m) + ' ' + (solved[i] ? 'You have already solved this clue, so explore as much as you like.' : spec.near));
      });
    }
    run.addEventListener('click', function () { go(input.value); });
    input.addEventListener('keydown', function (e) { if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') { e.preventDefault(); if (!run.disabled) go(input.value); } });
    $$('.peek button', clue).forEach(function (b) { b.addEventListener('click', function () { go('SELECT * FROM ' + b.textContent + ' LIMIT 5', b.textContent); }); });
    $('.hint', clue).addEventListener('click', function () { tell(spec.hint, 'tip'); });
    $('.show', clue).addEventListener('click', function () { input.value = spec.answer; draw(); tell('Here is one way to write it. Read it, then press Run query.', 'tip'); run.focus({ preventScroll: true }); });
    $('.reset', clue).addEventListener('click', function () { turn++; run.disabled = false; input.value = first; draw(); out.textContent = ''; tell(''); });
  });

  /* Moving through the case */
  function file() {
    var got = {}, n = 0;
    CASE.forEach(function (_, i) { if (solved[i]) { n++; var add = NOTES[i + 1] || {}; for (var k in add) got[k] = add[k]; } });
    $('#count').textContent = n + ' of ' + NEED + ' clues solved';
    $('#meter').style.transform = 'scaleX(' + n / NEED + ')';
    $$('#people li').forEach(function (li) { var name = li.dataset.name; $('span', li).textContent = got[name] || $('span', li).dataset.role; li.classList.toggle('noted', !!got[name]); });
  }
  function show() {
    var upto = 0; while (solved[upto]) upto++;
    clues.forEach(function (c, i) { var was = c.hidden; c.hidden = !openAll && i > upto; if (was && !c.hidden) c.draw(); $('.receipt', c).hidden = !solved[i]; });
    accuse.hidden = !openAll && upto < NEED; $('#skip').hidden = openAll || upto >= NEED;
    $('#locked').hidden = !accuse.hidden; file();
  }
  function keep() { try { localStorage.setItem(SAVE, JSON.stringify(solved.map(Boolean))); } catch (e) {} }
  function solve(i, fresh) {
    if (solved[i]) return;
    solved[i] = true; if (fresh) { $('.receipt', clues[i]).classList.add('print'); keep(); } show();
  }
  $('#skip').addEventListener('click', function () { openAll = true; show(); clues[1].scrollIntoView(); });
  var tried = $('#verdict');
  $$('#accuse .names button').forEach(function (b) {
    b.addEventListener('click', function () {
      var name = b.textContent;
      if (WRONG[name]) { b.disabled = true; tried.textContent = WRONG[name]; tried.className = 'say bad'; return; }
      tried.textContent = 'Yes. Victor was the only person there all ten times.'; tried.className = 'say good';
      closed.hidden = false; $('.receipt', closed).classList.add('print');
      closed.scrollIntoView({ behavior: calm ? 'auto' : 'smooth' });
    });
  });
  $('#again').addEventListener('click', function () { try { localStorage.removeItem(SAVE); } catch (e) {} scrollTo(0, 0); location.reload(); });

  try { (JSON.parse(localStorage.getItem(SAVE)) || []).slice(0, NEED).forEach(function (s, i) { if (s) solved[i] = true; }); } catch (e) {}
  closed.hidden = true; $('#file').hidden = false; $('#skip').hidden = false; show();
  if (window.IntersectionObserver) { var io = new IntersectionObserver(function (en) { if (en.some(function (e) { return e.isIntersecting; })) { io.disconnect(); start(); } }, { rootMargin: '600px' }); io.observe(clues[0]); }
  if (document.fonts) document.fonts.ready.then(function () { clues.forEach(function (c) { if (!c.hidden) c.draw(); }); });
})();
