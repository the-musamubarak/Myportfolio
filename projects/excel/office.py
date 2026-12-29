"""Open a finished workbook in LibreOffice, take the dashboard picture and test it.

/usr/bin/python3 office.py africa|food|sales|accounts|project|staff|loans|delivery|school|clinic picture-folder"""
import atexit, csv, datetime as dt, json, os, re, statistics as st, subprocess, sys, tempfile, time
from collections import defaultdict
import uno
from com.sun.star.beans import PropertyValue

which, out = sys.argv[1:3]
NAME = {'africa': 'Africa-Economic-Pulse', 'food': 'Borno-Yobe-Food-Prices', 'sales': 'Retail-Sales-Clean-Up', 'accounts': 'Monthly-Accounts', 'project': 'Project-Monitoring', 'staff': 'Staff-Report', 'loans': 'Loan-Portfolio', 'delivery': 'Delivery-Performance', 'school': 'Student-Results', 'clinic': 'Clinic-Waiting-Times'}[which]
here = os.path.dirname(os.path.abspath(__file__))
path = os.path.normpath(f'{here}/../../assets/excel/{NAME}.xlsx')
P = lambda n, v: PropertyValue(Name=n, Value=v)
tmp, pipe = tempfile.mkdtemp(), f'xl{which}{os.getpid()}'
proc = subprocess.Popen(['soffice', f'-env:UserInstallation=file://{tmp}/p', '--headless', '--norestore', f'--accept=pipe,name={pipe};urp;'], stderr=subprocess.DEVNULL, start_new_session=True)
atexit.register(lambda: proc.poll() is None and os.killpg(proc.pid, 9))       # never leave the program running
ctx = uno.getComponentContext()
res = ctx.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver', ctx)
for _ in range(120):
    try:
        c = res.resolve(f'uno:pipe,name={pipe};urp;StarOffice.ComponentContext'); break
    except Exception:
        time.sleep(.25)
desk = c.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop', c)
doc = desk.loadComponentFromURL(f'file://{path}', '_blank', 0, (P('Hidden', True), P('ReadOnly', True)))
S = doc.Sheets
D, M = S.getByName('Dashboard'), S.getByName('Model')
bad, n = [], 0


def val(sheet, a):
    x = sheet.getCellRangeByName(a)
    if x.getError(): return None
    return x.String if x.FormulaResultType2 == 2 or x.Type.value == 'TEXT' else x.Value


def check(what, got, want, tol=1e-6):
    global n
    n += 1
    same = got == want if isinstance(want, str) or want is None or got is None or isinstance(got, str) else abs(got - want) <= tol * max(1, abs(want))
    if not same: bad.append((what, got, want))


def setcells(**k):
    for a, v in k.items():
        x = D.getCellRangeByName(a)
        if isinstance(v, str): x.String = v
        else: x.Value = v
    doc.calculateAll()
    for r in D.getCellRangeByName('A1:X90').DataArray:       # nothing on the dashboard may show an error
        for v in r:
            if isinstance(v, str) and re.match(r'(#[A-Z]|Err:)', v): bad.append((k, 'error on dashboard', v))


def picture():
    for i in range(D.Charts.Count):
        D.Charts.getByIndex(i).EmbeddedObject.Diagram.MissingValueTreatment = 0       # a gap, as Excel shows it
    f = uno.Any('[]com.sun.star.beans.PropertyValue', (P('PageRange', '1'),))
    doc.storeToURL(f'file://{tmp}/a.pdf', (P('FilterName', 'calc_pdf_Export'), P('FilterData', f)))
    subprocess.run(['pdftoppm', '-r', '170', '-singlefile', '-png', f'{tmp}/a.pdf', f'{out}/{which}'], check=True)


def rows(sheet, last_col):
    s = S.getByName(sheet); cur = s.createCursor(); cur.gotoEndOfUsedArea(False)
    return s.getCellRangeByName(f'A2:{last_col}{cur.RangeAddress.EndRow + 1}').DataArray


def pivots(count):
    """Recalculate each PivotTable from the data and compare with the numbers stored in the cells."""
    s = S.getByName('Pivot Tables'); t = s.DataPilotTables
    check('pivot tables found', t.Count, count)
    for i in range(t.Count):
        a = t.getByIndex(i).OutputRange
        old = s.getCellRangeByPosition(a.StartColumn, a.StartRow, a.EndColumn, a.EndRow).DataArray
        t.getByIndex(i).refresh()
        new = s.getCellRangeByPosition(a.StartColumn, a.StartRow, a.EndColumn, a.EndRow).DataArray
        nums = 0
        for x, y in zip(old, new):
            for p, q in zip(x, y):
                if isinstance(p, float) and p > 0:
                    nums += 1; check(f'pivot {i}', q, p)
        print('   pivot', i + 1, nums, 'numbers compared')


picture()
serial = lambda y, m, d=1: float((dt.date(y, m, d) - dt.date(1899, 12, 30)).days)
if which == 'africa':
    raw = defaultdict(lambda: None)
    for r in rows('Raw Data', 'H'):
        if r[5] != '': raw[r[0], r[2], int(r[4])] = float(r[5])
    code = {r[1]: r[0] for r in rows('Clean Data', 'F')}; reg = {r[1]: r[3] for r in rows('Clean Data', 'F')}
    g = lambda c, k, y: raw[code[c], k, y]
    GDP, PC, GR, INF, UN, EL = 'NY.GDP.MKTP.CD', 'NY.GDP.PCAP.CD', 'NY.GDP.MKTP.KD.ZG', 'FP.CPI.TOTL.ZG', 'SL.UEM.TOTL.ZS', 'EG.ELC.ACCS.ZS'
    cases = [('Nigeria', 2024, 'South Africa'), ('DR Congo', 2025, 'Nigeria'), ('Kenya', 2000, 'Kenya'), ('Angola', 2009, 'Egypt'), ("Côte d'Ivoire", 2011, 'Zambia'), ('Rwanda', 2020, 'Ghana')]
    for who, y, vs in cases:
        setcells(C5=who, K5=y, S5=vs); w = f'{who} {y}'
        for a, k, d in (('B8', GDP, 1e9), ('F8', PC, 1), ('J8', GR, 100), ('N8', INF, 100), ('R8', UN, 100), ('V8', EL, 100)):
            x = g(who, k, y); check(f'{w} {k}', val(D, a), 'n/a' if x is None else x / d, 2e-4 if d == 1e9 else 1e-4)
        order = sorted(code, key=lambda q: -g(q, GDP, y))
        for i, q in enumerate(order): check(f'{w} rank {i}', val(D, f'B{51 + i}'), q)
        check(f'{w} median', val(M, 'E26'), st.median(g(q, GR, y) for q in code) / 100, 1e-4)
        for i, q in enumerate(sorted(code, key=lambda q: -round(g(q, GR, y), 3))[:5]): check(f'{w} fastest {i}', val(M, f'C{69 + i}'), g(q, GR, y) / 100, 1e-4)
        for i in range(26):
            check(f'{w} trend', val(M, f'B{31 + i}'), g(who, PC, 2000 + i), 1e-4); x = g(who, INF, 2000 + i); check(f'{w} inflation {2000 + i}', val(M, f'F{31 + i}'), None if x is None else x / 100, 1e-4)
        for i in range(5):
            r = val(M, f'A{60 + i}'); check(f'{w} {r}', val(M, f'B{60 + i}'), sum(g(q, GDP, y) for q in code if reg[q] == r) / 1e9, 1e-4)
    pivots(2)
elif which == 'food':
    per = {'Rice (local)': 2.7, 'Rice (imported)': 2.8, 'Maize flour': 2.1, 'Sorghum': 2.7, 'Millet': 2.6, 'Beans (white)': 2.5, 'Groundnuts': 2.2, 'Yam': 2.5, 'Onions': .5, 'Tomatoes': .5}
    day = lambda s: (int(s[:4]), int(s[5:7])); al = defaultdict(list)
    for r in csv.DictReader(open(f'{here}/../borno-yobe-food-prices/wfp_food_prices_nga.csv', encoding='utf-8')):
        if r['admin1'] in ('Borno', 'Yobe') and r['pricetype'] == 'Retail' and r['date'] >= '2019' and r['commodity'] in [*per, 'Meat (beef)', 'Meat (goat)', 'Eggs', 'Oil (palm)', 'Oil (vegetable)']:
            al[r['commodity'], day(r['date'])].append((r['admin1'], r['market'], float(r['price']) / per.get(r['commodity'], 1)))
    data = {}
    for k, v in al.items():
        m = st.median(p for *_, p in v)
        data[k] = {(s, q): p for s, q, p in v if m / 3 <= p <= 3 * m}
    med = lambda v: st.median(v) if len(v) >= 4 else None
    def year(f, y, m, s=None):
        a, b = data.get((f, (y, m)), {}), data.get((f, (y - 1, m)), {})
        return med([a[k] / b[k] - 1 for k in a if k in b and (not s or k[0] == s)])
    foods = sorted({k[0] for k in data})
    for f, y, m in (('Rice (local)', 2026, 10), ('Eggs', 2024, 9), ('Yam', 2022, 9), ('Oil (palm)', 2019, 1), ('Tomatoes', 2026, 11), ('Beans (white)', 2025, 6)):
        setcells(C5=f, K5=serial(y, m)); w = f'{f} {y}-{m}'; now = data.get((f, (y, m)), {})
        na = lambda x: 'n/a' if x is None else x
        check(w + ' both', val(D, 'B8'), na(med(list(now.values()))), 1e-4)
        for a, s, e in (('F8', 'Borno', 'E4'), ('J8', 'Yobe', 'E5')):
            check(f'{w} {s}', val(D, a), na(med([p for k, p in now.items() if k[0] == s])), 1e-4); check(f'{w} {s} year', val(M, e), year(f, y, m, s), 1e-3)
        check(w + ' year', val(D, 'N8'), na(year(f, y, m)), 1e-3); check(w + ' markets', val(D, 'V8'), len(now))
        for i, q in enumerate(foods): x = year(q, y, m); check(f'{w} {q}', val(M, f'J{12 + i}'), '' if x is None else x, 1e-3)
        for i in range(95): t = (2019 + i // 12, i % 12 + 1); check(f'{w} {t}', val(M, f'B{12 + i}'), med(list(data.get((f, t), {}).values())), 1e-4)
        ps = sorted(now.values())
        for i in range(min(7, len(ps))): check(f'{w} cheap {i}', val(M, f'K{42 + i}'), ps[i], 1e-4); check(f'{w} dear {i}', val(M, f'Q{42 + i}'), ps[-1 - i], 1e-4)
    pivots(2)
elif which == 'accounts':
    T = json.load(open(f'{out}/accounts-truth.json')); g = lambda c, m: T['net'].get(f'{c}|{m}', 0)
    MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(); codes = sorted({int(k.split('|')[0]) for k in T['net']}); d_ = dt.date.fromisoformat
    for m in range(13): check('balanced', sum(g(c, m) for c in codes), 0)
    for m in (11, 12, 1, 3, 8):
        for show in ('Year to date', 'Month only'):
            setcells(C5=MON[m - 1], K5=show); w = f'{MON[m - 1]} {show}'; ms = range(1, m + 1) if show[0] == 'Y' else [m]
            mv = lambda c: sum(g(c, q) for q in ms); end = lambda c: sum(g(c, q) for q in range(m + 1)); profit = -sum(mv(c) for c in codes if c >= 4000)
            for i, c in enumerate([4000, 5000, None, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 7000]):
                if c: check(f'{w} {c}', val(D, f'G{17 + i}'), -mv(c) if c == 4000 else mv(c))
            check(w + ' profit', val(D, 'G28'), profit); check(w + ' profit card', val(D, 'J8'), profit); check(w + ' bank', val(D, 'N8'), end(1000)); check(w + ' owed', val(D, 'R8'), end(1100))
            check(w + ' assets', val(D, 'G55'), sum(end(c) for c in codes if c < 2000)); check(w + ' debts and capital', val(D, 'G61'), -sum(end(c) for c in codes if 2000 <= c < 4000) - sum(g(c, q) for c in codes if c >= 4000 for q in range(1, m + 1)))
            last = (dt.date(2025 + m // 12, m % 12 + 1, 1) - dt.timedelta(days=1)); age = defaultdict(float); late = defaultdict(float)
            for ref, cu, d, due, amt, paid in T['invoices']:
                if d_(d) <= last and (not paid or d_(paid) > last):
                    n_ = (last - d_(due)).days; age[0 if n_ <= 0 else 1 if n_ <= 30 else 2 if n_ <= 60 else 3 if n_ <= 90 else 4] += amt
                    if n_ > 0: late[cu] += amt
            for i in range(5): check(f'{w} age {i}', val(M, f'D{90 + i}'), age[i])
            for i, (cu, a) in enumerate(sorted(late.items(), key=lambda x: -x[1])[:8]): check(f'{w} late {i}', val(M, f'J{76 + i}'), a)
            for i in range(5): check(f'{w} book check {i}', val(M, f'B{99 + i}'), 'OK')
            for i in range(12): check(f'{w} trend {i}', val(M, f'D{62 + i}'), g(1000, i + 1)); check(f'{w} trend profit {i}', val(M, f'C{62 + i}'), -sum(g(c, i + 1) for c in codes if c >= 4000))
    check('posted twice', val(M, 'B104'), float(T['twice'])); pivots(3)
elif which == 'project':
    T = json.load(open(f'{out}/project-truth.json')); ST = ['Adamawa', 'Borno', 'Yobe']; d_ = dt.date.fromisoformat; qn = lambda s: (d_(s).year - 2025) * 4 + (d_(s).month + 2) // 3
    R = [(*r, qn(r[1])) for r in T['reports']]
    for state, q, act in (('All', 7, 3), ('Borno', 7, 4), ('Yobe', 4, 0), ('Adamawa', 1, 2), ('All', 5, 5), ('Borno', 2, 1)):
        ss = [0, 1, 2] if state == 'All' else [ST.index(state)]; Q = f'{2025 + (q - 1) // 4} Q{(q - 1) % 4 + 1}'
        setcells(C5=state, K5=Q, S5=T['names'][act]); w = f'{state} {Q}'
        X = [r for r in R if r[2] in ss and r[8] <= q]; tg = lambda a, sx, z: sum(sum(t[:z]) for a_, s, t in T['plan'] if a_ == a and s in sx); gt = lambda a, sx, z: sum(r[4] + r[5] for r in R if r[3] == a and r[2] in sx and r[8] <= z)
        for a in range(6):
            check(f'{w} target {a}', val(M, f'G{8 + a}'), tg(a, ss, q)); check(f'{w} reached {a}', val(M, f'H{8 + a}'), gt(a, ss, q)); check(f'{w} whole {a}', val(M, f'K{8 + a}'), tg(a, ss, 8))
            if gt(a, ss, q): check(f'{w} women {a}', val(M, f'J{8 + a}'), sum(r[4] for r in X if r[3] == a) / gt(a, ss, q))
            for s in range(3): t = tg(a, [s], q); check(f'{w} heat {a}{s}', val(M, f'{"BCD"[s]}{47 + a}'), gt(a, [s], q) / t if t else 1)
        for i in range(8): check(f'{w} line {i}', val(M, f'B{28 + i}'), tg(act, ss, i + 1)); check(f'{w} reached line {i}', val(M, f'C{28 + i}'), gt(act, ss, i + 1) if i < q else None)
        for l in range(5): check(f'{w} spent {l}', val(M, f'C{39 + l}'), sum(r[4] for r in T['spend'] if r[2] == l and r[1] in ss and qn(r[0]) <= q)); check(f'{w} budget {l}', val(M, f'B{39 + l}'), sum(sum(t[:q]) for l_, s, t in T['budget'] if l_ == l and s in ss))
        check(w + ' on time', val(D, 'R8'), sum((d_(r[6]) - d_(r[1])).days <= 7 for r in X) / len(X)); check(w + ' checked', val(D, 'V8'), sum(r[7] == 'Yes' for r in X) / len(X)); check(w + ' women', val(D, 'F8'), sum(r[4] for r in X) / sum(r[4] + r[5] for r in X))
        worst = sorted(((gt(a, [s], q) / tg(a, [s], q)) if tg(a, [s], q) else 1) for a in range(6) for s in ss)
        for i in range(5): check(f'{w} worst {i}', val(M, f'P{12 + i}'), worst[i])
        for o in range(4):
            for k, c in enumerate('BC'): v = [r for r in T['survey'] if r[0] == o and r[1] in ss and r[2] == k]; check(f'{w} survey {o}{c}', val(M, f'{c}{56 + o}'), sum(r[4] for r in v) / sum(r[3] for r in v) if k == 0 or q >= 5 else None)
    check('twice', val(M, 'B72'), float(T['twice'])); check('tests', val(M, 'B73'), float(T['tests'])); check('not recognised', val(M, 'B76'), 0.0); pivots(3)
elif which == 'staff':
    T = json.load(open(f'{out}/staff-truth.json')); d_ = dt.date.fromisoformat
    PP = [(p[0], p[1], p[2], p[3], d_(p[4]), d_(p[5]) if p[5] else dt.date(2099, 1, 1), p[6], p[7], p[8]) for p in T['people']]
    for team, y in (('All', 2025), ('Customer Service', 2024), ('Technology', 2022), ('Human Resources', 2023), ('Finance', 2025), ('All', 2022)):
        setcells(C5=team, K5=y); w = f'{team} {y}'; e = dt.date(y, 12, 31); ok = lambda p, t=team: t in ('All', p[1])
        at = lambda day, t=team: [p for p in PP if ok(p, t) and p[4] <= day < p[5]]; lf = lambda yy, t=team: [p for p in PP if ok(p, t) and p[5].year == yy]
        now, gone = at(e), lf(y); check(w + ' staff', val(D, 'B8'), len(now)); turn = lambda t: len(lf(y, t)) / ((len(at(dt.date(y - 1, 12, 31), t)) + len(at(e, t))) / 2)
        check(w + ' turnover', val(D, 'F8'), turn(team)); check(w + ' new', val(D, 'J8'), sum(ok(p) and p[4].year == y for p in PP)); check(w + ' women', val(D, 'N8'), sum(p[3] == 'Woman' for p in now) / len(now)); check(w + ' pay', val(D, 'R8'), st.median(p[7] for p in now)); check(w + ' score', val(D, 'V8'), st.mean(p[8] for p in now if p[8] is not None))
        for i in range(48): z = dt.date(2022 + (i + 1) // 12, (i + 1) % 12 + 1, 1) - dt.timedelta(days=1); check(f'{w} {z}', val(M, f'D{32 + i}'), len(at(z)))
        for i in range(12): check(f'{w} joined {i}', val(M, f'B{82 + i}'), sum(ok(p) and (p[4].year, p[4].month) == (y, i + 1) for p in PP)); check(f'{w} left {i}', val(M, f'C{82 + i}'), sum(p[5].month == i + 1 for p in gone))
        for i in range(8): r = val(M, f'M{33 + i}'); check(f'{w} {r}', val(M, f'N{33 + i}'), sum(p[6] == r for p in gone))
        for i, (a, z) in enumerate(((0, 1), (1, 2), (2, 3), (3, 5), (5, 99))): check(f'{w} stay {i}', val(M, f'Q{33 + i}'), sum(a <= (p[5] - p[4]).days / 365.25 < z for p in gone))
        seen = []
        for i in range(6):
            t = val(M, f'G{46 + i}'); seen.append(val(M, f'K{46 + i}')); n_ = at(e, t)
            for c, v in zip('HIJKLMN', (len(n_), sum(p[1] == t and p[4].year == y for p in PP), len(lf(y, t)), turn(t), sum(p[3] == 'Woman' for p in n_) / len(n_), st.median(p[7] for p in n_), st.mean(p[8] for p in n_ if p[8] is not None))): check(f'{w} {t} {c}', val(M, f'{c}{46 + i}'), v)
        check(w + ' sorted', seen == sorted(seen, reverse=True), True)
        for i, l in enumerate(('Junior', 'Officer', 'Senior', 'Manager')):
            for c, s in (('B', 'Woman'), ('C', 'Man')): v = [p[7] for p in now if p[2] == l and p[3] == s]; check(f'{w} pay {l} {s}', val(M, f'{c}{97 + i}'), st.median(v) if len(v) >= 3 else None)
    check('twice', val(M, 'B110'), float(T['twice'])); check('not recognised', val(M, 'B111'), 0.0); print('   ', [val(M, f'{c}{r}') for r in range(104, 109) for c in 'AB']); pivots(3)
elif which in ('loans', 'delivery', 'school', 'clinic'):
    import office_more
    getattr(office_more, which)(sys.modules['__main__'])
else:
    truth = json.load(open(f'{out}/sales-truth.json'))        # the tidy orders, before the mess was added
    clean = {r[1]: r for r in rows('Clean Data', 'P') if r[11] == 1}
    check('orders', len(clean), len(truth['rows']))
    lst = {}
    for o, d, city, rep, prod, qty, price, pay in truth['rows']:
        r = clean[o]
        for i, x in ((2, serial(*map(int, d.split('-')))), (3, city), (4, rep), (5, prod), (7, float(qty))): check(f'{o} col {i}', r[i], x)
        if r[9] != 'Not recorded': check(f'{o} pay', r[9], pay)
        if abs(r[8] - price) > .5: lst[o] = (r[8], price)
    print('   prices that differ from the tidy original (blank ones use the list price):', len(lst))
    check('only blank prices differ', len(lst) <= truth['blank'], True)
    cost, cat = truth['cost'], truth['cat']; R = list(clean.values())
    for city in ('All', 'Kano', 'Lagos'):
        for k in ('All', 'Power'):
            for mi, me in enumerate(('Net sales', 'Gross profit', 'Units')):
                setcells(C5=city, K5=k, S5=me); w = f'{city} {k} {me}'
                X = [r for r in R if city in ('All', r[3]) and k in ('All', cat[r[5]])]
                f = lambda r: (r[7] * r[8], r[7] * (r[8] - cost[r[5]]), r[7])[mi]
                check(w + ' net', val(D, 'B8'), sum(r[7] * r[8] for r in X)); check(w + ' profit', val(D, 'F8'), sum(r[7] * (r[8] - cost[r[5]]) for r in X)); check(w + ' orders', val(D, 'N8'), float(sum(r[7] > 0 for r in X)))
                for i in range(12):
                    check(f'{w} month {i}', val(M, f'B{12 + i}'), sum(f(r) for r in X if (dt.date(1899, 12, 30) + dt.timedelta(days=r[2])).month == i + 1)); p = val(M, f'P{12 + i}'); check(f'{w} {p}', val(M, f'Q{12 + i}'), sum(f(r) for r in X if r[5] == p))
                q = [val(M, f'Q{12 + i}') for i in range(12)]; check(w + ' sorted', q == sorted(q, reverse=True), True)
                for i in range(10): p = val(M, f'T{12 + i}'); check(f'{w} {p}', val(M, f'V{12 + i}'), sum(r[7] * r[8] for r in X if r[4] == p))
    check('names to check', val(M, 'M46'), 0.0); check('problems', val(M, 'M36'), 48.0); check('tests', val(M, 'M37'), 6.0)
    pivots(3)
print(NAME, n, 'checks,', len(bad), 'wrong')
for b in bad[:12]: print('  ', b)
doc.close(True)
try: desk.terminate()
except Exception: pass
proc.wait(20)
sys.exit(bool(bad))
