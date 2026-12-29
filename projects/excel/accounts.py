"""Monthly accounts of a made-up trading company (sample data).
Usage: python accounts.py <path to recalc.py> <folder for the test's answers>"""
import json
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pivot
from kit import *

here = Path(__file__).parent
random.seed(77)
ACCOUNTS = [(1000, 'Bank', 'Assets'), (1100, 'Owed by customers', 'Assets'), (1200, 'Stock', 'Assets'), (1500, 'Equipment', 'Assets'), (1590, 'Equipment wear to date', 'Assets'),
            (2000, 'Owed to suppliers', 'Liabilities'), (2500, 'Bank loan', 'Liabilities'), (3000, 'Owner\'s capital', 'Equity'), (3100, 'Profit from earlier years', 'Equity'),
            (4000, 'Sales', 'Sales'), (5000, 'Cost of goods sold', 'Cost of goods'), (6000, 'Salaries', 'Running costs'), (6100, 'Rent', 'Running costs'), (6200, 'Fuel and power', 'Running costs'),
            (6300, 'Transport', 'Running costs'), (6400, 'Marketing', 'Running costs'), (6500, 'Repairs', 'Running costs'), (6600, 'Depreciation', 'Running costs'), (7000, 'Loan interest', 'Running costs')]
CODES = [a[0] for a in ACCOUNTS]
CUSTOMERS = ['Sunrise Stores', 'Unity Supermarket', 'Greenfield Mart', 'Hilltop Traders', 'Riverside Shops', 'Corner Point', 'Golden Gate Foods', 'Mainland Wholesale', 'Savannah Retail', 'Palm View Stores']
SLOW = {'Hilltop Traders': 48, 'Corner Point': 62, 'Savannah Retail': 35}
SEASON = [.86, .84, .95, 1.0, 1.02, .93, .9, .95, 1.0, 1.06, 1.18, 1.36]
end = lambda m: (date(2025, m + 1, 1) if m < 12 else date(2026, 1, 1)) - timedelta(days=1)
journal, invoices, no = [], [], [100]


def post(day, text, *lines, ref=None):
    no[0] += 1
    v = ref or f'JV-{no[0]:04d}'
    assert sum(x[1] for x in lines) == 0 and len({x[0] for x in lines}) == len(lines)
    journal.append([v, day, text, lines])


opening = []
for i, (cu, amt, d) in enumerate((('Unity Supermarket', 2100000, date(2024, 12, 9)), ('Hilltop Traders', 1850000, date(2024, 11, 12)), ('Corner Point', 1400000, date(2024, 10, 24)), ('Mainland Wholesale', 2350000, date(2024, 12, 16)), ('Palm View Stores', 1300000, date(2024, 12, 20)))):
    opening.append([f'INV-{2401 + i}', cu, d, amt])
post(date(2024, 12, 31), 'Opening balances', (1000, 18_000_000), (1100, 9_000_000), (1200, 14_000_000), (1500, 12_000_000), (1590, -2_400_000), (2000, -7_000_000), (2500, -10_000_000), (3000, -20_000_000), (3100, -13_600_000), ref='OPEN')
receipts = []


def invoice(ref, cu, d, amt):
    wait = random.randint(12, 33) + (random.randint(SLOW[cu] - 15, SLOW[cu] + 25) if cu in SLOW and random.random() < .75 else 0) + (random.randint(5, 25) if random.random() < .2 else 0)
    paid = d + timedelta(days=wait)
    if paid <= date(2024, 12, 31): paid = date(2025, 1, random.randint(6, 28))
    invoices.append([ref, cu, d, d + timedelta(days=30), amt, paid if paid <= date(2025, 12, 31) else None])
    if paid <= date(2025, 12, 31): receipts.append((paid, ref, cu, amt))


for o in opening: invoice(*o)
k, cogs = 2501, [0] * 13
for m in range(1, 13):
    days = sorted(random.randint(1, end(m).day) for _ in range(random.randint(17, 21)))
    raw_amt = [random.uniform(.5, 1.7) for _ in days]
    total = 29_500_000 * SEASON[m - 1] * random.uniform(.96, 1.04)
    for d, w in zip(days, raw_amt):
        amt = int(round(total * w / sum(raw_amt), -3)); cost = int(round(amt * random.uniform(.655, .70), -3)); cu = random.choice(CUSTOMERS); ref = f'INV-{k}'; k += 1
        cogs[m] += cost
        post(date(2025, m, d), f'Sale to {cu}', (1100, amt), (4000, -amt), (5000, cost), (1200, -cost), ref=ref)
        invoice(ref, cu, date(2025, m, d), amt)
for d, ref, cu, amt in receipts: post(d, f'Payment from {cu} for {ref}', (1000, amt), (1100, -amt))
owing = [(date(2025, 1, 15), 7_000_000)]
for m in range(1, 13):
    want = int(cogs[m] * random.uniform(.97, 1.06))
    parts = [random.uniform(.7, 1.3) for _ in range(5)]
    for w in parts:
        d = date(2025, m, random.randint(1, end(m).day)); amt = int(round(want * w / sum(parts), -3))
        post(d, 'Goods bought from supplier', (1200, amt), (2000, -amt)); owing.append((d + timedelta(days=random.randint(18, 32)), amt))
    for code, name, base in ((6000, 'Staff salaries', 3_650_000), (6100, 'Shop and store rent', 650_000)):
        post(end(m), name, (code, base + (250_000 if code == 6000 and m >= 7 else 0) + (600_000 if code == 6000 and m == 12 else 0)), (1000, -(base + (250_000 if code == 6000 and m >= 7 else 0) + (600_000 if code == 6000 and m == 12 else 0))))
    for code, name, base, times in ((6200, 'Diesel and electricity', 900_000, 4), (6300, 'Delivery to customers', 720_000, 4), (6400, 'Adverts', 330_000, 1), (6500, 'Repairs', 190_000, 1)):
        for _ in range(times):
            amt = int(round(base / times * random.uniform(.8, 1.25) * (1.25 if code == 6200 and m in (4, 5, 6) else 1) * (2.1 if code == 6500 and m == 8 else 1), -2))
            post(date(2025, m, random.randint(1, end(m).day)), name, (code, amt), (1000, -amt))
    post(end(m), 'Monthly wear of equipment', (6600, 215_000), (1590, -215_000))
    interest = int(round((10_000_000 - 400_000 * (m - 1)) * .24 / 12, -2))
    post(date(2025, m, 25), 'Loan repayment', (2500, 400_000), (7000, interest), (1000, -400_000 - interest))
post(date(2025, 6, 18), 'New delivery motorcycle', (1500, 1_850_000), (1000, -1_850_000))
for d, amt in owing:
    if d <= date(2025, 12, 31): post(d, 'Paid supplier', (2000, amt), (1000, -amt))
journal.sort(key=lambda x: x[1])
truth = {'net': {}, 'invoices': [[r[0], r[1], *(x.isoformat() if x else None for x in r[2:4]), r[4], r[5].isoformat() if r[5] else None] for r in invoices]}
messy = []


def typed_date(d):
    x = random.random()
    return datetime(d.year, d.month, d.day) if x < .6 else d.strftime('%d/%m/%Y') if x < .82 else d.strftime('%Y-%m-%d') if x < .93 else d.strftime('%d %b %Y')


def typed_money(a):
    x = random.random()
    return None if not a else a if x < .72 else f'₦{a:,}' if x < .88 else f'{a:,}'


twice = set(random.sample([x[0] for x in journal if x[0] != 'OPEN'], 6))
extra = 0
for v, d, text, lines in journal:
    block = [[v if random.random() > .05 else v.lower() + ' ', typed_date(d), text if random.random() > .1 else ' ' + text.upper(), c if random.random() > .2 else random.choice([f'{c} ', f'{c}-{dict((a[0], a[1]) for a in ACCOUNTS)[c]}']), typed_money(max(x, 0)), typed_money(max(-x, 0))] for c, x in lines]
    messy += block
    if v in twice: messy += [list(r) for r in block]; extra += len(block)
    for c, x in lines:
        key = f'{c}|{0 if d.year == 2024 else d.month}'; truth['net'][key] = truth['net'].get(key, 0) + x
truth['twice'] = extra
budget = {4000: [round(29_000_000 * s, -5) for s in SEASON], 5000: [round(29_000_000 * s * .67, -5) for s in SEASON], 6000: [3_700_000] * 6 + [3_900_000] * 5 + [4_400_000], 6100: [650_000] * 12, 6200: [900_000] * 12, 6300: [700_000] * 12, 6400: [400_000] * 12, 6500: [200_000] * 12, 6600: [215_000] * 12, 7000: [round((10_000_000 - 400_000 * i) * .02, -3) for i in range(12)]}
N, NI = len(messy) + 1, len(invoices) + 1
CD = lambda c: f"'Clean Data'!${c}$2:${c}${N}"
IV = lambda c: f'Invoices!${c}$2:${c}${NI}'
A0, A1 = 12, 11 + len(ACCOUNTS)
row = {a[0]: A0 + i for i, a in enumerate(ACCOUNTS)}
COLS = [('Raw row', 8, None, '=ROW()'), ('Voucher', 12, None, "=UPPER(TRIM('Raw Data'!A{r}))"), ('Date', 12, 'dd mmm yyyy', '=' + clean_date("'Raw Data'!B{r}")),
        ('Month', 12, None, '=IF(YEAR(C{r})=2024,"00 Opening",TEXT(MONTH(C{r}),"00")&" "&INDEX(Lists!$F$4:$F$15,MONTH(C{r})))'),
        ('Description', 34, None, "=UPPER(LEFT(TRIM('Raw Data'!C{r}),1))&MID(TRIM('Raw Data'!C{r}),2,100)"), ('Code', 8, None, "=VALUE(LEFT(TRIM('Raw Data'!D{r}),4))"),
        ('Account', 24, None, '=INDEX(Lists!$B$4:$B$22,MATCH(F{r},Lists!$A$4:$A$22,0))'), ('Group', 15, None, '=INDEX(Lists!$C$4:$C$22,MATCH(F{r},Lists!$A$4:$A$22,0))'),
        ('Debit', 14, '#,##0;-#,##0;', '=' + clean_number("'Raw Data'!E{r}")), ('Credit', 14, '#,##0;-#,##0;', '=' + clean_number("'Raw Data'!F{r}")),
        ('Status', 13, None, '=IF(COUNTIFS(B$2:B{r},B{r},F$2:F{r},F{r})>1,"Posted twice","Counted")'), ('Net debit', 14, '#,##0;-#,##0;', '=IF(K{r}="Counted",I{r}-J{r},0)')]


def make(path, cache):
    b = Book(path, 'Monthly accounts 2025 (sample data)', cache)
    F = b.fmt
    ws = b.dashboard('Monthly accounts 2025', 'SAMPLE DATA: a made-up trading company. From raw postings to a profit and loss statement and balance sheet. Naira, before tax.', 68, ('Statements', 'Pivot Tables', 'Clean Data', 'Raw Data', 'Invoices', 'Budget', 'Model', 'Lists'))
    M_, m1 = '₦#,##0.0,,"m";-₦#,##0.0,,"m"', '#,##0.0,,"m";-#,##0.0,,"m"'
    K = '#,##0,;-#,##0,;"-"'
    ws.set_row_pixels(3, 10)
    pm = b.picker(4, 0, 'Month', 'Nov', '=Lists!$F$4:$F$15', tip='Any month of 2025')
    pv = b.picker(4, 2, 'Show', 'Year to date', '=Lists!$H$4:$H$5', tip='One month, or January up to the chosen month')
    ws.set_row_pixels(5, 10)
    tr = lambda c: f'=Model!${c}$62:${c}$73'
    b.kpi(6, 0, 'Sales', '=Model!B36', M_, '=IF(Model!D36>=0,"▲ ","▼ ")&TEXT(ABS(Model!B36/Model!C36-1),"0.0%")&IF(Model!D36>=0," above"," below")&" budget"', tr('B'), TEAL, 'column')
    b.kpi(6, 1, 'Gross margin', '=Model!B38/Model!B36', '0.0%', '="Budget "&TEXT(Model!C38/Model!C36,"0.0%")', tr('G'), AMBER)
    b.kpi(6, 2, 'Net profit', '=Model!B47', M_, '=IF(Model!D47>=0,"▲ ","▼ ")&TEXT(ABS(Model!D47)/1000000,"₦0.0")&"m"&IF(Model!D47>=0," above"," below")&" budget"', tr('C'), VIOLET, 'column')
    b.kpi(6, 3, 'Money in the bank', '=Model!B76', M_, '="Covers "&TEXT(Model!B76/Model!B86,"0.0")&" months of running costs"', tr('E'), BLUE)
    b.kpi(6, 4, 'Owed by customers', '=Model!B77', M_, '=TEXT(Model!B94/Model!B77,"0%")&" of it is late"', tr('F'), PINK)
    b.kpi(6, 5, 'Current ratio', '=Model!B85', '0.0', '="Short-term assets ÷ supplier debts"', tr('H'), GREY)
    ws.set_row_pixels(10, 12)
    b.strip(11, '=Model!B6&": "&IF(Model!B47>=0,"a profit of ","a loss of ")&TEXT(ABS(Model!B47)/1000000,"₦#,##0.0")&"m, but the bank balance "&IF(Model!B87>=0,"rose by ","fell by ")&TEXT(ABS(Model!B87)/1000000,"₦#,##0.0")&"m. "&IF(Model!B78>Model!B90,"More money is tied up in stock","Less money is tied up in stock")&", and customers owe "&IF(Model!B77>=Model!B91,"more","less")&" than at the start."')
    ws.set_row_pixels(12, 12)

    b.panel(13, 28, 0, 2, '="Profit and loss, "&Model!B6', 'In thousands of naira. A plus means better than budget.')
    b.grid(15, 12, [(1, 5, 'Line', lambda i: f'=Model!$A${36 + i}', {}), (6, 7, 'Actual', lambda i: f'=Model!$B${36 + i}', dict(num_format=K, align='right')), (8, 9, 'Budget', lambda i: f'=Model!$C${36 + i}', dict(num_format=K, align='right', font_color=SOFT)),
                    (10, 11, 'Difference', lambda i: f'=Model!$D${36 + i}', dict(num_format='+#,##0,;-#,##0,;"-"', align='right'))], strong=(0, 2, 11))
    b.colour(16, 27, 10, (('>', 499, GOOD), ('<', -499, BAD)))

    _, _, w = b.panel(13, 28, 3, 5, '="Where the sales money went, "&Model!B6', 'Each cost takes a piece of sales. What is left is profit.')
    ch = b.chart('bar', 'stacked')
    ch.add_series({'categories': '=Model!$A$50:$A$60', 'values': '=Model!$B$50:$B$60', 'fill': {'none': True}, 'border': {'none': True}, 'gap': 30})
    for c, colour in (('C', TEAL), ('D', AMBER)):
        ch.add_series({'categories': '=Model!$A$50:$A$60', 'values': f'=Model!${c}$50:${c}$60', 'fill': {'color': colour}, 'gap': 30})
    b.place(ch, 15, 3, w, 272, legend=False, alt='Waterfall chart from sales to net profit', x={'visible': False, 'major_gridlines': {'visible': False}}, y={'reverse': True, 'major_gridlines': {'visible': False}, 'num_font': {'name': FONT, 'size': 9, 'color': INK}})
    ws.set_row_pixels(29, 14)

    _, _, w = b.panel(30, 45, 0, 2, 'Profit is not the same as cash', 'Net profit and the change in the bank balance, month by month')
    ch = b.chart('column')
    for c, colour in (('C', VIOLET), ('D', BLUE)):
        ch.add_series({'categories': tr('A'), 'values': tr(c), 'name': f'=Model!${c}$61', 'fill': {'color': colour}, 'gap': 60, 'overlap': -5})
    b.place(ch, 32, 0, w, 272, alt='Column chart of monthly profit and change in cash', x={'label_position': 'low'}, y={'num_format': m1})
    _, _, w = b.panel(30, 45, 3, 5, '="Unpaid invoices at the end of "&TEXT(Model!B5,"mmmm")', '="Payment is due after 30 days. Total owed: "&TEXT(Model!B77/1000000,"₦#,##0.0")&"m"')
    ch = b.chart('column')
    ch.add_series({'categories': '=Model!$A$90:$A$94', 'values': '=Model!$D$90:$D$94', 'gap': 40, 'fill': {'color': AMBER}, 'data_labels': label(num_format='#,##0.0,,"m"'), 'points': [{'fill': {'color': TEAL}}] + [{'fill': {'color': c}} for c in ('#E3A64A', AMBER, '#C2546B', PINK)]})
    b.place(ch, 32, 3, w, 272, legend=False, alt='Column chart of unpaid invoices by how late they are', x={'num_font': {'name': FONT, 'size': 9, 'color': INK}}, y={'visible': False, 'major_gridlines': {'visible': False}})
    ws.set_row_pixels(46, 14)

    b.panel(47, 61, 0, 1, '="Balance sheet, end of "&TEXT(Model!B5,"mmmm")', 'In thousands of naira')
    b.grid(49, 11, [(1, 5, 'Line', lambda i: f'=Model!$E${76 + i}', {}), (6, 7, 'Amount', lambda i: f'=Model!$F${76 + i}', dict(num_format=K, align='right'))], strong=(4, 10))
    b.panel(47, 61, 2, 3, 'Customers with late invoices', 'Who to call first')
    b.grid(49, 8, [(9, 11, 'Customer', lambda i: f'=Model!$I${76 + i}', {}), (12, 13, 'Late (k)', lambda i: f'=Model!$J${76 + i}', dict(num_format='#,##0,', align='right')), (14, 15, 'Days late', lambda i: f'=Model!$K${76 + i}', dict(num_format='0', align='center'))])
    b.merge(59, 9, 15, 'Days late is for the oldest unpaid invoice.', F(font_size=9, font_color=SOFT, bg_color=CARD, indent=1))
    b.panel(47, 61, 4, 5, 'Do the books agree?', 'Checked every time you change a figure')
    b.grid(49, 5, [(17, 22, 'Check', lambda i: f'=Model!$A${99 + i}', dict(font_size=9)), (23, 23, 'Result', lambda i: f'=Model!$B${99 + i}', dict(bold=True, align='center'))])
    b.colour(50, 54, 23, (('==', '"OK"', GOOD), ('==', '"Look"', BAD)))
    b.merge(56, 17, 23, '=Model!$B$104&" lines were posted twice."', F(bold=True, font_color=INK, bg_color=CARD, indent=1))
    b.merge(57, 17, 23, '="They would have added "&TEXT(Model!$B$105/1000000,"₦0.0")&"m to sales."', F(font_color=INK, bg_color=CARD, indent=1))
    ws.set_row_pixels(62, 14)
    b.panel(63, 66, 0, 5, 'How to read this')
    for i, t in enumerate(('Every posting has two sides, a debit and a credit, that must be equal. That is why the balance sheet always balances.', 'Sales count when the invoice is sent, and cash counts when the customer pays. A profitable company can still run short of money.', 'Budget figures are in the Budget sheet and can be changed. Tax and VAT are left out to keep the example simple.')):
        ws.set_row_pixels(64 + i, 24); b.merge(64 + i, 1, 23, t, F(font_color=INK, bg_color=CARD, indent=1))
    b.merge(68, 1, 23, 'Sample data: the company, customers and figures are invented. By Musa Mubarak Abdulaziz, themusamubarak.name.ng', F(font_size=9, font_color=SOFT, bg_color=BG))

    # ---------- model ----------
    m = b.sheet('Model'); m.set_tab_color(AMBER); m.hide_gridlines(2)
    m.set_column('A:A', 44, F()); m.set_column('B:D', 15, F()); m.set_column('E:E', 26, F()); m.set_column('F:H', 13, F()); m.set_column('I:I', 22, F()); m.set_column('J:T', 13, F())
    head = F(bold=True, font_color='#FFFFFF', bg_color=HEAD, text_wrap=True); f0, f1 = '#,##0;-#,##0;0', '0.0%'
    put = lambda c, v, nf=None: b.put(m, c, v, F(num_format=nf) if nf else F())
    T = lambda c, v: m.write(c, v, head)
    m.write('A1', 'Working sheet behind the dashboard. Change the gold cells on the Dashboard, not this sheet. Debits are plus, credits are minus.', F(bold=True))
    for r, n, v, nf in ((2, 'Month number', f'=MATCH(Dashboard!{pm},Lists!$F$4:$F$15,0)', None), (3, 'First month shown', f'=IF(Dashboard!{pv}="Year to date",1,B2)', None), (4, 'Months shown', '=B2-B3+1', None), (5, 'Last day', '=DATE(2025,B2+1,1)-1', 'dd mmm yyyy'), (6, 'Title', '=IF(OR(B3=B2,B2=1),TEXT(B5,"mmmm yyyy"),"January to "&TEXT(B5,"mmmm yyyy"))', None)):
        m.write(f'A{r}', n, F()); put(f'B{r}', v, nf)
    for c, h in zip('ABCDEFGHIJKLMNOPQRST', ['Account', 'Code', 'Group', 'Shown on dashboard', 'Balance at the end', 'Opening'] + MON + ['Year', None]):
        if h: T(f'{c}11', h)
    mc = 'GHIJKLMNOPQR'
    for i, (code, n, g) in enumerate(ACCOUNTS):
        r = A0 + i
        put(f'A{r}', f'=Lists!B{4 + i}'); put(f'B{r}', f'=Lists!A{4 + i}'); put(f'C{r}', f'=Lists!C{4 + i}')
        put(f'F{r}', f'=SUMIFS({CD("L")},{CD("F")},$B{r},{CD("D")},"00 Opening")', f0)
        for j, c in enumerate(mc): put(f'{c}{r}', f'=SUMIFS({CD("L")},{CD("F")},$B{r},{CD("D")},"{j + 1:02d} {MON[j]}")', f0)
        put(f'S{r}', f'=SUM(G{r}:R{r})', f0)
        put(f'D{r}', f'=SUM(INDEX($G{r}:$R{r},$B$3):INDEX($G{r}:$R{r},$B$2))', f0); put(f'E{r}', f'=F{r}+SUM($G{r}:INDEX($G{r}:$R{r},$B$2))', f0)
    m.write(f'A{A1 + 1}', 'Total (must be 0)', F(bold=True))
    for c in 'DEF' + mc + 'S': put(f'{c}{A1 + 1}', f'=SUM({c}{A0}:{c}{A1})', f0)
    for c, h in zip('ABCD', ('Profit and loss', 'Actual', 'Budget', 'Difference (plus is better)')): T(f'{c}35', h)
    lines = [('Sales', 4000), ('Cost of goods sold', 5000), ('Gross profit', None)] + [(a[1], a[0]) for a in ACCOUNTS if a[0] >= 6000] + [('Net profit', None)]
    bud = lambda code: f'SUM(INDEX(Budget!$C${4 + list(budget).index(code)}:$N${4 + list(budget).index(code)},$B$3):INDEX(Budget!$C${4 + list(budget).index(code)}:$N${4 + list(budget).index(code)},$B$2))'
    for i, (n, code) in enumerate(lines):
        r = 36 + i
        m.write(f'A{r}', n, F(bold=code is None))
        for c, src in (('B', f'={"-" if code == 4000 else ""}D{row[code]}' if code else None), ('C', '=' + bud(code) if code else None)):
            put(f'{c}{r}', src or (f'={c}36-{c}37' if r == 38 else f'={c}38-SUM({c}39:{c}46)'), f0)
        put(f'D{r}', f'=B{r}-C{r}' if n in ('Sales', 'Gross profit', 'Net profit') else f'=C{r}-B{r}', f0)
    for c, h in zip('ABCD', ('Sales to profit chart', 'Hidden base', 'Sales and profit', 'Costs')): T(f'{c}49', h)
    steps = [36, 37] + list(range(39, 48))
    for i, s in enumerate(steps):
        r = 50 + i
        put(f'A{r}', f'=A{s}&"  "&TEXT(B{s}/1000000,"0.0")&"m"')
        put(f'B{r}', '=0' if i in (0, 10) else f'=MAX(0,B{r - 1}+C{r - 1}-D{r})' if i == 1 else f'=MAX(0,B{r - 1}-D{r})', f0)
        put(f'C{r}', f'=MAX(0,B{s})' if i in (0, 10) else '=0', f0); put(f'D{r}', '=0' if i in (0, 10) else f'=B{s}', f0)
    for c, h in zip('ABCDEFGH', ('Month', 'Sales', 'Net profit', 'Change in cash', 'Bank', 'Owed by customers', 'Gross margin', 'Current ratio')): T(f'{c}61', h)
    bal = lambda code, c: f'SUM($F${row[code]}:{c}${row[code]})'
    for j, c in enumerate(mc):
        r = 62 + j
        m.write(f'A{r}', MON[j], F())
        for col, v, nf in (('B', f'=-{c}{row[4000]}', f0), ('C', f'=-SUM({c}{row[4000]}:{c}{row[7000]})', f0), ('D', f'={c}{row[1000]}', f0), ('E', '=' + bal(1000, c), f0), ('F', '=' + bal(1100, c), f0),
                           ('G', f'=(B{r}-{c}{row[5000]})/B{r}', f1), ('H', f'=({bal(1000, c)}+{bal(1100, c)}+{bal(1200, c)})/-{bal(2000, c)}', '0.0')): put(f'{col}{r}', v, nf)
    T('A75', 'At the end of the chosen month'); T('B75', 'Amount'); T('E75', 'Balance sheet'); T('F75', 'Amount'); T('I75', 'Late customers'); T('J75', 'Late'); T('K75', 'Days late')
    for r, n, v, nf in ((76, 'Bank', f'=E{row[1000]}', f0), (77, 'Owed by customers', f'=E{row[1100]}', f0), (78, 'Stock', f'=E{row[1200]}', f0), (79, 'Equipment after wear', f'=E{row[1500]}+E{row[1590]}', f0), (80, 'Owed to suppliers', f'=-E{row[2000]}', f0), (81, 'Bank loan', f'=-E{row[2500]}', f0),
                        (82, "Owner's capital", f'=-E{row[3000]}', f0), (83, 'Profit from earlier years', f'=-E{row[3100]}', f0), (84, 'Profit this year', f'=-SUM(E{row[4000]}:E{row[7000]})', f0), (85, 'Current ratio', '=(B76+B77+B78)/B80', '0.00'), (86, 'Running costs a month', '=SUM(B39:B45)/B4', f0), (87, 'Change in bank balance', f'=D{row[1000]}', f0)):
        m.write(f'A{r}', n, F()); put(f'B{r}', v, nf)
    for i, (n, v) in enumerate((('Bank', '=B76'), ('Owed by customers', '=B77'), ('Stock', '=B78'), ('Equipment after wear', '=B79'), ('Total assets', '=SUM(F76:F79)'), ('Owed to suppliers', '=B80'), ('Bank loan', '=B81'), ("Owner's capital", '=B82'), ('Profit from earlier years', '=B83'), ('Profit this year', '=B84'), ('Total debts and capital', '=SUM(F81:F85)'))):
        m.write(f'E{76 + i}', n, F()); put(f'F{76 + i}', v, f0)
    # Unpaid invoices. B90, B91 hold stock and customer debts at the start of the period, for the headline.
    T('A89', 'Unpaid invoices'); T('B89', 'Helper'); T('D89', 'Amount')
    for i, (n, q) in enumerate((('Not due yet', '"Not due yet"'), ('1-30 days late', '"1-30 days late"'), ('31-60 days late', '"31-60 days late"'), ('61-90 days late', '"61-90 days late"'), ('Over 90 days', '"Over 90 days"'))):
        m.write(f'A{90 + i}', n, F()); put(f'D{90 + i}', f'=SUMIFS({IV("G")},{IV("I")},A{90 + i})', f0)
    put('B90', f'=E{row[1200]}-D{row[1200]}', f0); put('B91', f'=E{row[1100]}-D{row[1100]}', f0); put('B94', '=SUM(D91:D94)', f0)
    m.write('C90', 'Stock at the start', F(font_size=8)); m.write('C91', 'Customer debts at the start', F(font_size=8)); m.write('C94', 'Late in total', F(font_size=8))
    T('M75', 'Customer'); T('N75', 'Late'); T('O75', 'Sort key'); T('P75', 'Oldest')
    for i, cu in enumerate(CUSTOMERS):
        r = 76 + i
        m.write(f'M{r}', cu, F()); put(f'N{r}', f'=SUMIFS({IV("G")},{IV("B")},M{r},{IV("H")},">0")', f0); put(f'O{r}', f'=N{r}-ROW()/10000')
        b.put(m, f'P{r}', f'=MAX(({IV("B")}=M{r})*({IV("G")}>0)*{IV("H")})', F(), array=True)
    for i in range(8):
        r = 76 + i; k = f'MATCH(LARGE($O$76:$O$85,{i + 1}),$O$76:$O$85,0)'
        put(f'I{r}', f'=IF(INDEX($N$76:$N$85,{k})=0,"",INDEX($M$76:$M$85,{k}))'); put(f'J{r}', f'=IF(I{r}="","",INDEX($N$76:$N$85,{k}))', f0); put(f'K{r}', f'=IF(I{r}="","",INDEX($P$76:$P$85,{k}))')
    T('A98', 'Checks'); T('B98', 'Result'); T('C98', 'Difference')
    for i, (n, d) in enumerate((('Debits equal credits', f'=SUMIFS({CD("I")},{CD("K")},"Counted")-SUMIFS({CD("J")},{CD("K")},"Counted")'), ('Balance sheet balances', '=F80-F86'), ('Invoices match the accounts', f'=SUM({IV("G")})-B77'),
                                ('Cash flow explains the bank', '=Statements!O43'), ('Every account is recognised', f'=SUMPRODUCT(--ISERROR({CD("G")}))'))):
        r = 99 + i
        m.write(f'A{r}', n, F()); put(f'C{r}', d, f0); put(f'B{r}', f'=IF(ABS(C{r})<1,"OK","Look")')
    m.write('A104', 'Lines posted twice', F()); put('B104', f'=COUNTIF({CD("K")},"Posted twice")'); m.write('A105', 'Sales in those lines', F()); put('B105', f'=SUMIFS({CD("J")},{CD("K")},"Posted twice",{CD("F")},4000)', f0)

    # ---------- statements ----------
    s = b.sheet('Statements'); s.set_tab_color(TEAL); s.hide_gridlines(2); s.set_column('A:A', 34, F()); s.set_column('B:O', 13, F()); s.freeze_panes(3, 1)
    s.write('A1', 'Financial statements 2025 (naira, sample data)', F(bold=True, font_size=16)); sp = lambda r, c, v, bold=False, **k: b.put(s, (r - 1, c), v, F(num_format='#,##0;(#,##0);-', bold=bold, **({'top': 1} if bold else {}), **k))
    def header(r, t, last): [s.write(r - 1, c, h, head) for c, h in enumerate([t] + MON + ['Year', last] if last else [t] + MON + ['Year'])]
    header(3, 'Profit and loss', None)
    pl = [('Sales', 4000), ('Cost of goods sold', 5000), ('Gross profit', None)] + [(a[1], a[0]) for a in ACCOUNTS if a[0] >= 6000] + [('Net profit', None)]
    L = xl_rowcol_to_cell
    for i, (n, code) in enumerate(pl):
        r = 4 + i; s.write(r - 1, 0, n, F(bold=code is None, **({'top': 1} if code is None else {})))
        for j in range(13):
            c = xl_col(1 + j); src = (mc + 'S')[j]
            sp(r, 1 + j, f'={"-" if code == 4000 else ""}Model!{src}{row[code]}' if code else f'={c}4-{c}5' if r == 6 else f'={c}6-SUM({c}7:{c}14)', code is None)
    header(18, 'Balance sheet at month end', None); s.write(17, 13, 'Opening', head)
    bs = [('Bank', '', 1000), ('Owed by customers', '', 1100), ('Stock', '', 1200), ('Equipment after wear', '', (1500, 1590)), ('Total assets', 'SUM({c}19:{c}22)', None), ('Owed to suppliers', '-', 2000), ('Bank loan', '-', 2500), ("Owner's capital", '-', 3000), ('Profit from earlier years', '-', 3100), ('Profit this year', 'P', None), ('Total debts and capital', 'SUM({c}24:{c}28)', None), ('Difference (must be 0)', '{c}23-{c}29', None)]
    for i, (n, k, code) in enumerate(bs):
        r = 19 + i; tot = n.startswith(('Total', 'Diff')); s.write(r - 1, 0, n, F(bold=tot, **({'top': 1} if tot else {})))
        for j in range(13):
            c = xl_col(1 + j); u = mc[j] if j < 12 else 'F'
            if k == 'P': v = f'=-SUM(Model!$F${row[4000]}:{u}${row[7000]})'
            elif code: v = '=' + '+'.join(f'SUM(Model!$F${row[q]}:{u}${row[q]})' for q in (code if isinstance(code, tuple) else (code,))); v = v if k != '-' else '=-' + v[1:]
            else: v = '=' + k.replace('{c}', c)
            sp(r, 1 + j, v, tot)
    header(33, 'Cash flow', 'Check')
    cf = [('Net profit', '={c}15'), ('Add back wear of equipment', '={c}13'), ('Change in customer debts', '={p}20-{c}20'), ('Change in stock', '={p}21-{c}21'), ('Change in supplier debts', '={c}24-{p}24'), ('Equipment bought', f'=-Model!{{m}}{row[1500]}'), ('Loan repaid', f'=-Model!{{m}}{row[2500]}'), ('Change in cash', '=SUM({c}34:{c}40)'), ('Change in the bank account', f'=Model!{{m}}{row[1000]}'), ('Difference (must be 0)', '={c}41-{c}42')]
    for i, (n, v) in enumerate(cf):
        r = 34 + i; tot = i in (7, 9); s.write(r - 1, 0, n, F(bold=tot, **({'top': 1} if tot else {})))
        for j in range(12): sp(r, 1 + j, v.replace('{c}', xl_col(1 + j)).replace('{p}', xl_col(j) if j else 'N').replace('{m}', mc[j]), tot)
        if i < 9: sp(r, 13, f'=SUM(B{r}:M{r})', tot)
    sp(43, 13, '=N41-N42', True); b.put(s, 'O43', '=SUMPRODUCT(ABS(B43:M43))', F(num_format='#,##0'))

    # ---------- the other sheets ----------
    df = frame(cache, [c[0] for c in COLS], len(messy))
    pivots = [{'title': 'Movement on each account by month (debit plus, credit minus)', 'at': 'A8', 'row': 'Account', 'col': 'Month', 'page': 'Group', 'data': [('Net movement', 'Net debit', 'sum', 3)]},
              {'title': 'Postings by group', 'at': 'Q8', 'row': 'Group', 'data': [('Lines', 'Voucher', 'count', 3), ('Total movement', 'Net debit', 'sum', 3)]},
              {'title': 'Counted and set aside', 'at': 'U8', 'row': 'Status', 'data': [('Lines ', 'Voucher', 'count', 3), ('Debit total', 'Debit', 'sum', 3), ('Credit total', 'Credit', 'sum', 3)]}]
    pivot.write_sheet(b, df, pivots, BLUE)
    b.table('Clean Data', COLS, [[None] * len(COLS)] * len(messy), 'tblJournal', TEAL)
    rs = b.table('Raw Data', [('Voucher', 12, None, None), ('Date', 14, None, None), ('Description', 40, None, None), ('Account code', 28, None, None), ('Debit', 16, None, None), ('Credit', 16, None, None)], [[None if isinstance(x, datetime) else x for x in r] for r in messy], 'tblRaw')
    for i, r in enumerate(messy, 1):
        if isinstance(r[1], datetime): rs.write_datetime(i, 1, r[1], F(num_format='dd/mm/yyyy'))
    dd = lambda d: datetime(d.year, d.month, d.day) if d else None
    iv = b.table('Invoices', [('Invoice', 12, None, None), ('Customer', 22, None, None), ('Date', 13, 'dd mmm yyyy', None), ('Due', 13, 'dd mmm yyyy', '=C{r}+30'), ('Amount', 14, '#,##0', None), ('Paid on', 13, 'dd mmm yyyy', None),
                              ('Open at month end', 14, '#,##0;-#,##0;"-"', '=IF(AND(C{r}<=Model!$B$5,OR(F{r}="",F{r}>Model!$B$5)),E{r},0)'), ('Days late', 10, '0;-0;"-"', '=IF(G{r}>0,MAX(0,Model!$B$5-D{r}),0)'),
                              ('Age', 16, None, '=IF(G{r}=0,"Closed",IF(H{r}=0,"Not due yet",IF(H{r}<=30,"1-30 days late",IF(H{r}<=60,"31-60 days late",IF(H{r}<=90,"61-90 days late","Over 90 days")))))')],
                 [[r[0], r[1], None, None, r[4], None, None, None, None] for r in invoices], 'tblInvoices', BLUE)
    for i, r in enumerate(invoices, 1):
        for c, x in ((2, r[2]), (5, r[5])):
            if x: iv.write_datetime(i, c, dd(x), F(num_format='dd mmm yyyy'))
    g = b.sheet('Budget'); g.set_tab_color(GREY); g.hide_gridlines(2); g.set_column('A:A', 9, F()); g.set_column('B:B', 24, F()); g.set_column('C:N', 13, F())
    g.write('A1', 'Budget for 2025 (naira). Change the blue figures to set a new budget.', F(bold=True))
    for c, h in enumerate(['Code', 'Account'] + MON): g.write(2, c, h, head)
    names = {a[0]: a[1] for a in ACCOUNTS}
    for i, (code, v) in enumerate(budget.items()):
        g.write(3 + i, 0, code, F()); g.write(3 + i, 1, names[code], F())
        for j, x in enumerate(v): g.write(3 + i, 2 + j, x, F(num_format='#,##0', font_color='#0000FF'))
    l = b.sheet('Lists'); l.set_tab_color(GREY); l.hide_gridlines(2); l.set_column('A:A', 8, F()); l.set_column('B:B', 26, F()); l.set_column('C:H', 15, F()); l.write('A1', 'Chart of accounts and drop-down choices', F(bold=True))
    for c, h, v in (('A', 'Code', CODES), ('B', 'Account', [a[1] for a in ACCOUNTS]), ('C', 'Group', [a[2] for a in ACCOUNTS]), ('F', 'Month', MON), ('H', 'Show', ['Month only', 'Year to date'])):
        l.write(f'{c}3', h, head); [l.write(f'{c}{4 + i}', x, F()) for i, x in enumerate(v)]
    b.notes('Cleaning Log', 'Cleaning log', [('p', 'Every row of Clean Data is a formula on the same row of Raw Data. The counts are live.'), ('head', ['Step', 'Rows', 'Problem', 'Column', 'How it was fixed'])] + [('row', [i, *x]) for i, x in enumerate((
        ('=Model!B104', 'The same voucher posted twice', 'Status', 'COUNTIFS finds a voucher and account seen before. The repeat is kept in view but not counted.'), (f"=SUMPRODUCT(--ISTEXT('Raw Data'!$B$2:$B${N}))", 'Dates stored as text', 'Date', 'DATE with LEFT, MID and RIGHT rebuilds a real date, day first.'),
        (f"=SUMPRODUCT(--ISTEXT('Raw Data'!$D$2:$D${N}))", 'Account codes typed with a name or a space', 'Code', 'LEFT takes the four digits and VALUE makes them a number.'), (f"=SUMPRODUCT(--((ISTEXT('Raw Data'!$E$2:$E${N})+ISTEXT('Raw Data'!$F$2:$F${N}))>0))", 'Amounts stored as text', 'Debit, Credit', 'SUBSTITUTE removes the naira sign and commas, and VALUE makes a number.'),
        (f"=SUMPRODUCT(--NOT(EXACT('Raw Data'!$A$2:$A${N},{CD('B')})))", 'Voucher numbers in small letters or with spaces', 'Voucher', 'TRIM and UPPER.')), 1)], widths=(6, 8, 46, 16, 80))
    b.save()
    return df, pivots, ('Date',)


def xl_col(c):
    return xl_rowcol_to_cell(0, c)[:-1]


if __name__ == '__main__':
    t = truth['net']; g = lambda c, m: t.get(f'{c}|{m}', 0); cash = 0
    print('month profit/cash (m):', [(round(-sum(g(c, m) for c in CODES if c >= 4000) / 1e6, 1), round(sum(g(1000, q) for q in range(m + 1)) / 1e6, 1)) for m in range(1, 13)], len(messy), 'lines')
    json.dump(truth, open(sys.argv[2] + '/accounts-truth.json', 'w'))
    build(make, str(here.parent.parent / 'assets/excel/Monthly-Accounts.xlsx'), sys.argv[1])
