"""Builds the invented records for sql-detective.html and checks that the case has one answer."""
import random, sqlite3, datetime as dt, pathlib
random.seed(41)
OUT = pathlib.Path(__file__).resolve().parents[2] / 'assets/data/solar-case.sql'
STAFF = [(1, 'Grace', 'Manager', '2021-03-01'), (2, 'Daniel', 'Supervisor', '2022-06-13'), (3, 'Ruth', 'Cashier', '2023-01-09'),
         (4, 'Victor', 'Cashier', '2022-10-03'), (5, 'Joy', 'Sales', '2024-02-05'), (6, 'Samuel', 'Storekeeper', '2026-09-21')]
PRODUCTS = [(1, 'Inverter 3kVA', 320000), (2, 'Battery 100Ah', 120000), (3, 'Solar panel 250W', 95000), (4, 'Charge controller', 45000),
            (5, 'Solar lantern', 18000), (6, 'LED bulb pack', 6500), (7, 'Solar fan', 62000), (8, 'Cable roll', 28000)]
PRICE = {p[0]: p[2] for p in PRODUCTS}
FAKE = 10  # four inverters and six batteries make exactly 2,000,000
# Who else was in on each of the ten evenings (Victor is always in).
OTHERS = [[6, 5], [3], [6], [5, 3], [6, 5], [6], [3, 5], [6, 3], [6], [5]]
t = lambda m: f'{m // 60:02d}:{m % 60:02d}'
near = lambda m, s=9: m + random.randint(-s, s)

days = [d for d in (dt.date(2026, 9, 1) + dt.timedelta(n) for n in range(91)) if d.weekday() < 6]
nov = [d for d in days if d.month == 11]
fake_days = sorted(random.sample(nov, FAKE))
shifts, sales, refunds = [], [], []
for d in days:
    active = [s for s in range(1, 7) if d.isoformat() >= STAFF[s - 1][3]]
    if d in fake_days:
        late = [4] + OTHERS[fake_days.index(d)]
        early = [1] + [s for s in (3, 5, 6) if s not in late]
    else:
        late = [2] + random.sample([s for s in active if s in (3, 4, 5, 6)], 2)
        early = [1] + [s for s in active if s > 2 and s not in late]
    for s in early: shifts.append((s, d.isoformat(), near(8 * 60), near(16 * 60 + 15, 12)))
    for s in late: shifts.append((s, d.isoformat(), near(12 * 60 + 30), near(20 * 60 + 40)))
on = lambda s, d, m: any(x[0] == s and x[1] == d and x[2] <= m <= x[3] for x in shifts)
for d in days:
    for m in sorted(random.randint(8 * 60 + 25, 20 * 60 + 15) for _ in range(random.randint(5, 10))):
        who = random.choice([s for s in range(1, 7) if on(s, d.isoformat(), m)])
        p = random.choices(range(1, 9), [2, 5, 7, 8, 14, 16, 6, 8])[0]
        q = 1 if p in (1, 2, 7) else random.randint(1, 4 if p in (5, 6) else 2)
        sales.append([len(sales) + 1, d.isoformat(), t(m), p, q, who, q * PRICE[p]])
used = set()
# Ordinary refunds: small items, approved by someone who was at work.
for month, n in ((9, 5), (10, 6), (11, 5)):
    for s in random.sample([x for x in sales if int(x[1][5:7]) == month and x[3] > 2 and x[6] <= 62000 and x[1][8:] < '24'], n):
        d = min(x for x in days if x > dt.date.fromisoformat(s[1]) + dt.timedelta(random.randint(0, 3)))
        opts = [(b, m) for m in range(9 * 60, 19 * 60, 7) for b in (1, 2) if on(b, d.isoformat(), m)]
        b, m = random.choice(opts); used.add(s[0]); refunds.append((s[0], d.isoformat(), t(m), b, s[6]))
# The ten that never happened.
for i, d in enumerate(fake_days):
    p = 1 if i in (1, 4, 6, 9) else 2
    pool = [x for x in sales if x[3] == p and x[1] < d.isoformat() and x[0] not in used]
    s = pool[-1]; used.add(s[0]); refunds.append((s[0], d.isoformat(), t(random.randint(18 * 60 + 40, 20 * 60 + 20)), 1, s[6]))
refunds.sort(key=lambda r: (r[1], r[2]))
refunds = [(i + 1, *r) for i, r in enumerate(refunds)]
counts = []
for p, *_ in PRODUCTS:
    e = random.randint(9, 60); counts.append((p, e, e - {1: 4, 2: 6}.get(p, 0)))

sql = '''CREATE TABLE staff (id INTEGER PRIMARY KEY, name TEXT, role TEXT, started_on TEXT);
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
CREATE TABLE sales (id INTEGER PRIMARY KEY, sold_on TEXT, sold_at TEXT, product_id INTEGER, quantity INTEGER, staff_id INTEGER, amount INTEGER);
CREATE TABLE refunds (id INTEGER PRIMARY KEY, sale_id INTEGER, refunded_on TEXT, refunded_at TEXT, approved_by INTEGER, amount INTEGER);
CREATE TABLE shifts (staff_id INTEGER, work_date TEXT, clock_in TEXT, clock_out TEXT);
CREATE TABLE stock_counts (product_id INTEGER, expected INTEGER, counted INTEGER);
'''
q = lambda v: "'" + v + "'" if isinstance(v, str) else str(v)
for name, rows in (('staff', STAFF), ('products', PRODUCTS), ('sales', sales), ('refunds', refunds),
                   ('shifts', [(a, b, t(c), t(e)) for a, b, c, e in shifts]), ('stock_counts', counts)):
    sql += f'INSERT INTO {name} VALUES\n' + ',\n'.join('(' + ','.join(map(q, r)) + ')' for r in rows) + ';\n'
sql += '''CREATE VIEW late_refunds AS SELECT r.* FROM refunds r JOIN shifts s ON s.staff_id = r.approved_by AND s.work_date = r.refunded_on WHERE r.refunded_at > s.clock_out;
'''
OUT.write_text(sql)

db = sqlite3.connect(':memory:'); db.executescript(sql); ask = lambda s: db.execute(s).fetchall()
months = ask("SELECT substr(refunded_on,1,7), COUNT(*), SUM(amount) FROM refunds GROUP BY 1")
people = ask("SELECT s.name, COUNT(*), SUM(r.amount) FROM refunds r JOIN staff s ON s.id=r.approved_by WHERE refunded_on>='2026-11-01' GROUP BY 1")
gaps = ask("SELECT p.name, expected-counted FROM stock_counts c JOIN products p ON p.id=c.product_id WHERE counted<expected")
late = ask("SELECT COUNT(*), SUM(amount), MIN(refunded_at), GROUP_CONCAT(id) FROM late_refunds")
there = ask("SELECT st.name, COUNT(*) n FROM late_refunds r JOIN shifts s ON s.work_date=r.refunded_on AND r.refunded_at BETWEEN s.clock_in AND s.clock_out JOIN staff st ON st.id=s.staff_id GROUP BY 1 ORDER BY 2 DESC")
sold = ask("SELECT SUM(amount) FROM sales WHERE sold_on LIKE '2026-11%'")[0][0]
real = months[2][2] - 2000000
assert late[0][:2] == (FAKE, 2000000)
assert there[0] == ('Victor', 10) and there[1][1] <= 6 and 'Grace' not in dict(there) and 'Daniel' not in dict(there)
assert sorted(gaps) == [('Battery 100Ah', 6), ('Inverter 3kVA', 4)]
assert ask("SELECT p.name, COUNT(*) FROM late_refunds r JOIN sales s ON s.id=r.sale_id JOIN products p ON p.id=s.product_id GROUP BY 1") == [('Battery 100Ah', 6), ('Inverter 3kVA', 4)]
assert not ask("SELECT 1 FROM refunds r LEFT JOIN shifts s ON s.staff_id=r.approved_by AND s.work_date=r.refunded_on WHERE s.staff_id IS NULL")
assert not ask("SELECT 1 FROM refunds r LEFT JOIN shifts s ON s.staff_id=r.approved_by AND s.work_date=r.refunded_on WHERE r.refunded_at < s.clock_in")
assert not ask("SELECT 1 FROM refunds r JOIN sales s ON s.id=r.sale_id WHERE r.refunded_on<s.sold_on OR (r.refunded_on=s.sold_on AND r.refunded_at<=s.sold_at) OR r.amount<>s.amount")
assert len({r[1] for r in refunds}) == len(refunds)
print('sales', len(sales), 'shifts', len(shifts), 'refunds', len(refunds), OUT.stat().st_size, 'bytes')
print(months, people, gaps, late, there, sep='\n')
print('November sales', sold, 'ordinary refunds', real, 'expected', sold - real, 'bank', sold - real - 2000000)
