// Runs each query on a fresh copy of the records, away from the page, so nothing can be damaged or frozen.
importScripts('../vendor/sqljs/sql-wasm.js');
var MAX = 1000, ready = Promise.all([
  fetch('../vendor/sqljs/sql-wasm.wasm').then(get('arrayBuffer')), fetch('../data/solar-case.sql').then(get('text'))
]).then(function (f) {
  return initSqlJs({ wasmBinary: f[0] }).then(function (SQL) {
    var db = new SQL.Database(); db.exec(f[1]); var bytes = db.export(); db.close();
    return function () { return new SQL.Database(bytes); };
  });
});
function get(kind) { return function (r) { if (!r.ok) throw new Error(r.status); return r[kind](); }; }
ready.then(function () { postMessage({ ready: true }); }, function () { postMessage({ failed: true }); });
onmessage = function (e) {
  ready.then(function (open) {
    var db = open(), out = { id: e.data.id, cols: [], rows: [], more: false };
    try {
      var all = db.iterateStatements(e.data.sql), step;
      while (!(step = all.next()).done) {
        var st = step.value, rows = [], more = false;
        while (st.step()) { if (rows.length === MAX) { more = true; break; } rows.push(st.get()); }
        if (st.getColumnNames().length) { out.cols = st.getColumnNames(); out.rows = rows; out.more = more; }
      }
    } catch (err) { out.error = err.message; }
    db.close(); postMessage(out);
  }, function () {});
};
