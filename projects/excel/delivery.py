"""Delivery performance of a made-up transport company (sample data).
Usage: python delivery.py <path to recalc.py> <folder for the test's answers>"""
import json
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pivot
from kit import *

here, R = Path(__file__).parent, random.Random(5521)
# route, road distance used in the example (km), promised days, chance of being late, share of orders
ROUTES = [('Abuja to Jos', 290, 2, .13, 11), ('Abuja to Kaduna', 190, 1, .10, 16), ('Abuja to Kano', 420, 2, .17, 17), ('Abuja to Lagos', 760, 3, .24, 20), ('Abuja to Maiduguri', 870, 4, .37, 9), ('Abuja to Makurdi', 270, 2, .15, 8), ('Abuja to Port Harcourt', 640, 3, .31, 12), ('Abuja to Yola', 720, 4, .29, 7)]
RN = [r[0] for r in ROUTES]
CAR = [('Company trucks', .85, 1.0), ('Partner A', 1.0, .93), ('Partner B', 1.45, .82), ('Partner C', .95, 1.08)]
CN = [c[0] for c in CAR]
WHY = ['Vehicle breakdown', 'Bad road or weather', 'Late loading', 'Wrong address', 'Customer not available', 'Checkpoint delay']
REFUND = 2500
orders = []
for m in range(1, 13):
    for _ in range(int(R.gauss(178, 9) * (1.22 if m >= 11 else 1) * (1 + m * .008))):
        d = date(2025, m, 1) + timedelta(days=R.randrange(28 if m == 2 else 30))
        while d.weekday() == 6: d += timedelta(days=1)
        if d.month != m: d -= timedelta(days=2)
        rt = R.choices(range(8), [r[4] for r in ROUTES])[0]; c = R.choices(range(4), (42, 24, 22, 12))[0]; kg = round(max(20, R.lognormvariate(5.7, .7)))
        p = ROUTES[rt][3] * CAR[c][1] * (1.55 if m in (7, 8, 9) else 1.3 if m == 12 else .82) * (1.3 if d.weekday() == 4 else 1)
        late = R.choices((1, 2, 3, 4, 5, 7), (42, 26, 14, 9, 6, 3))[0] if R.random() < p else 0
        ret = R.random() < .021 + (.018 if late else 0); promised = d + timedelta(days=ROUTES[rt][2]); done = promised + timedelta(days=late) if late else d + timedelta(days=R.randint(1, ROUTES[rt][2]))
        cost = int(round((9000 + ROUTES[rt][1] * 41 + kg * 14) * CAR[c][2] * R.uniform(.92, 1.09) * (1 + m * .006), -2))
        w = (25, 38 if m in (7, 8, 9) else 14, 24, 11, 14, 9)
        orders.append([None, d, promised, None if ret else done, rt, c, kg, cost, R.choices(range(6), w)[0] if late and not ret else None])
orders.sort(key=lambda r: r[1])
for i, r in enumerate(orders): r[0] = f'DL-{i + 1:05d}'
twice, wrong = set(R.sample(range(len(orders)), 27)), set(R.sample([i for i, r in enumerate(orders) if r[3]], 9)); wrong -= twice
blank = set(R.sample([i for i, r in enumerate(orders) if r[8] is not None], 21)); truth = {'orders': [[r[0], *(x.isoformat() if x else None for x in r[1:4]), RN[r[4]], CN[r[5]], r[6], r[7], None if r[8] is None else 'Not recorded' if i in blank else WHY[r[8]]] for i, r in enumerate(orders) if i not in wrong], 'km': {r[0]: r[1] for r in ROUTES}, 'refund': REFUND, 'twice': len(twice), 'wrong': len(wrong)}
WR = {'ABJ-LOS': RN[3], 'Abuja-Lagos': RN[3], 'Abuja - Kano': RN[2], 'Abuja-Kano': RN[2], 'Abuja-Kaduna': RN[1], 'Abj to Kaduna': RN[1], 'Abuja-Jos': RN[0], 'Abuja-Maiduguri': RN[4], 'Abuja to MDG': RN[4], 'Abuja-PH': RN[6], 'Abuja to PHC': RN[6], 'Abuja-Yola': RN[7], 'Abuja-Makurdi': RN[5]}
WC = {'Own truck': CN[0], 'Company truck': CN[0], 'PartnerA': CN[1], 'Partner-A': CN[1], 'PartnerB': CN[2], 'Partner-B': CN[2], 'PartnerC': CN[3]}
messy = []
for i, r in enumerate(orders):
    done = r[1] - timedelta(days=R.randint(1, 4)) if i in wrong else r[3]
    q = [r[0] if R.random() > .05 else r[0].lower(), typed_date(r[1], R), typed_date(r[2], R), 'Returned' if done is None else typed_date(done, R), typed_name(RN[r[4]], WR, R), typed_name(CN[r[5]], WC, R), r[6] if R.random() > .12 else f'{r[6]} kg', r[7] if (x := R.random()) < .75 else f'₦{r[7]:,}' if x < .9 else f'{r[7]:,}', None if r[8] is None or i in blank else WHY[r[8]]]
    messy.append(q)
    if i in twice: messy.append(list(q))
N = len(messy) + 1
CD = lambda c: f"'Clean Data'!${c}$2:${c}${N}"
RW = lambda c: f"'Raw Data'!${c}$2:${c}${N}"
DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
COLS = [('Raw row', 8, None, '=ROW()'), ('Order', 12, None, "=UPPER(TRIM('Raw Data'!A{r}))"), ('Sent', 12, 'dd mmm yyyy', '=' + clean_date("'Raw Data'!B{r}")), ('Promised', 12, 'dd mmm yyyy', '=' + clean_date("'Raw Data'!C{r}")), ('Arrived', 12, 'dd mmm yyyy', "=IF('Raw Data'!D{r}=\"Returned\",\"\"," + clean_date("'Raw Data'!D{r}") + ')'),
        ('Route', 24, None, '=' + clean_name("'Raw Data'!E{r}", 'Lists!$A$4:$A$11', f'Lists!$E$4:$E${3 + len(WR)}', f'Lists!$F$4:$F${3 + len(WR)}')), ('Carrier', 16, None, '=' + clean_name("'Raw Data'!F{r}", 'Lists!$C$4:$C$7', f'Lists!$H$4:$H${3 + len(WC)}', f'Lists!$I$4:$I${3 + len(WC)}')),
        ('Month', 9, None, '=TEXT(MONTH(C{r}),"00")&" "&INDEX(Lists!$K$4:$K$15,MONTH(C{r}))'), ('Quarter', 9, None, '="Q"&ROUNDUP(MONTH(C{r})/3,0)'), ('Day sent', 9, None, '=INDEX(Lists!$L$4:$L$10,WEEKDAY(C{r},2))'), ('Weight (kg)', 9, '#,##0', "=IF(ISNUMBER('Raw Data'!G{r}),'Raw Data'!G{r},VALUE(TRIM(SUBSTITUTE('Raw Data'!G{r},\"kg\",\"\"))))"), ('Cost', 11, '#,##0', '=' + clean_number("'Raw Data'!H{r}")),
        ('Status', 13, None, '=IF(COUNTIF(B$2:B{r},B{r})>1,"Entered twice",IF(E{r}="","Returned",IF(E{r}<C{r},"Check dates","Delivered")))'), ('Days late', 9, '0', '=IF(M{r}="Delivered",MAX(0,E{r}-D{r}),0)'), ('On time', 8, '0', '=IF(AND(M{r}="Delivered",N{r}=0),1,0)'), ('Reason', 22, None, "=IF(N{r}=0,\"\",IF('Raw Data'!I{r}=\"\",\"Not recorded\",'Raw Data'!I{r}))"),
        ('Counted', 9, '0', '=IF(OR(M{r}="Delivered",M{r}="Returned"),1,0)'), ('Counted cost', 11, '#,##0', '=L{r}*Q{r}'), ('Refund', 10, '#,##0', '=N{r}*Lists!$N$4'), ('Km', 8, '#,##0', '=IF(Q{r}=1,INDEX(Lists!$B$4:$B$11,MATCH(F{r},Lists!$A$4:$A$11,0)),0)')]


def make(path, cache):
    b = Book(path, 'Delivery performance 2025 (sample data)', cache); F = b.fmt
    ws = b.dashboard('Delivery performance 2025', 'SAMPLE DATA: a made-up transport company sending goods from Abuja. Which routes are late, and what does that cost?', 78)
    ws.set_row_pixels(3, 10)
    pr = b.picker(4, 0, 'Route', 'All', '=Lists!$O$4:$O$12', tip='One route, or All'); pc = b.picker(4, 2, 'Carrier', 'All', '=Lists!$P$4:$P$8', tip='Who carried the goods, or All'); pq = b.picker(4, 4, 'Quarter', 'All', '=Lists!$Q$4:$Q$8', tip='One quarter of 2025, or All')
    ws.set_row_pixels(5, 10); tr = lambda c: f'=Model!${c}$24:${c}$35'
    b.kpi(6, 0, 'Delivered on time', '=Model!B9', '0.0%', '="Target "&TEXT(Lists!N5,"0%")', tr('D'), TEAL)
    b.kpi(6, 1, 'Orders sent', '=Model!B7', '#,##0', '=TEXT(Model!B8,"#,##0")&" delivered"', tr('B'), AMBER, 'column')
    b.kpi(6, 2, 'Average delay', '=Model!B11', '0.0" days"', '="For the "&TEXT(Model!B10,"#,##0")&" late deliveries"', tr('E'), VIOLET, 'column')
    b.kpi(6, 3, 'Cost of a delivery', '=Model!B12', '₦#,##0', '=TEXT(Model!B13,"₦#,##0")&" for each km"', tr('F'), BLUE)
    b.kpi(6, 4, 'Refunds for lateness', '=Model!B14', '₦#,##0.0,,"m"', '=TEXT(Lists!N4,"₦#,##0")&" for each day late"', tr('G'), PINK, 'column')
    b.kpi(6, 5, 'Sent back', '=Model!B15', '0.0%', '=Model!B16&" orders were returned"', tr('H'), GREY, 'column')
    ws.set_row_pixels(10, 12)
    b.strip(11, '=TEXT(Model!B9,"0%")&" arrived on time, "&IF(Model!B9>=Lists!N5,"which meets","against")&" a target of "&TEXT(Lists!N5,"0%")&". "&IF(Model!B4="*","The weakest route was "&Model!K24&", at "&TEXT(Model!M24,"0%")&". ","")&IF(Model!T24=0,"","The most common reason for delay was "&LOWER(Model!S24)&".")'); ws.set_row_pixels(12, 12)
    off = {'visible': False, 'major_gridlines': {'visible': False}}; ink = {'num_font': {'name': FONT, 'size': 9, 'color': INK}}; names = {'reverse': True, 'major_gridlines': {'visible': False}, **ink}
    _, _, w = b.panel(13, 28, 0, 3, 'On time, month by month', 'Share of deliveries that arrived by the promised day')
    ch = b.chart('line'); ch.add_series({'categories': tr('A'), 'values': tr('C'), 'name': 'Target', 'line': {'color': GREY, 'width': 2, 'dash_type': 'dash'}}); ch.add_series({'categories': tr('A'), 'values': tr('D'), 'name': 'On time', 'line': {'color': TEAL, 'width': 3}, 'marker': {'type': 'circle', 'size': 6, 'fill': {'color': TEAL}, 'border': {'color': CARD}}})
    b.place(ch, 15, 0, w, 272, alt='Line chart of the share on time each month against the target', y={'num_format': '0%', 'max': 1})
    _, _, w = b.panel(13, 28, 4, 5, 'Which day to send?', 'Share on time, by the day the goods left')
    ch = b.chart('column'); ch.add_series({'categories': '=Model!$G$41:$G$46', 'values': '=Model!$H$41:$H$46', 'fill': {'color': AMBER}, 'gap': 45, 'data_labels': label(num_format='0%')})
    b.place(ch, 15, 4, w, 272, legend=False, alt='Column chart of the share on time by day sent', x=ink, y={**off, 'min': 0, 'max': 1}); ws.set_row_pixels(29, 14)
    b.panel(30, 41, 0, 5, 'Every route, weakest first', 'Follows the carrier and quarter you choose')
    m = lambda c: (lambda i: f'=Model!${c}${24 + i}'); I = lambda f: dict(num_format=f, align='center')
    b.grid(32, 8, [(1, 5, 'Route', m('K'), {}), (6, 8, 'Orders', m('L'), I('#,##0')), (9, 13, 'On time', m('M'), dict(num_format='0%', align='left', bold=True)), (14, 16, 'Average delay (days)', m('N'), I('0.0')), (17, 19, 'Cost for each km', m('O'), I('₦#,##0')), (20, 21, 'Refunds', m('P'), I('₦#,##0,"k"')), (22, 23, 'Sent back', m('Q'), I('0.0%'))])
    b.bars(33, 40, 9, '#F3BE93', 1.0); [ws.set_row_pixels(r, 25) for r in range(33, 41)]; ws.set_row_pixels(42, 14)
    _, _, w = b.panel(43, 58, 0, 2, 'Why deliveries were late', 'Number of late deliveries. The share adds up from the top.')
    ch = b.chart('bar'); ch.add_series({'categories': '=Model!$U$24:$U$30', 'values': '=Model!$T$24:$T$30', 'fill': {'color': TEAL}, 'gap': 40, 'data_labels': label(num_format='#,##0')})
    b.place(ch, 45, 0, w, 272, legend=False, alt='Bar chart of reasons for delay', x={**off, 'min': 0}, y=names)
    _, _, w = b.panel(43, 58, 3, 5, 'Is a cheaper carrier worth it?', 'Follows the route and quarter you choose')
    b.grid(45, 4, [(13, 15, 'Carrier', lambda i: f'=Model!$A${41 + i}', {}), (16, 17, 'Orders', lambda i: f'=Model!$B${41 + i}', I('#,##0')), (18, 19, 'On time', lambda i: f'=Model!$C${41 + i}', dict(bold=True, **I('0%'))), (20, 21, 'Per km', lambda i: f'=Model!$D${41 + i}', I('₦#,##0')), (22, 23, 'With refunds', lambda i: f'=Model!$E${41 + i}', dict(bold=True, **I('₦#,##0')))])
    b.words(51, 13, 23, ['"With refunds" adds the money paid back for late deliveries to the cost of each km.', '="Cheapest for each km: "&INDEX(Model!A41:A44,MATCH(MIN(Model!D41:D44),Model!D41:D44,0))&". Most often on time: "&INDEX(Model!A41:A44,MATCH(MAX(Model!C41:C44),Model!C41:C44,0))&"."', 'A late delivery can also lose a customer, which this cost does not include.'], 10); ws.set_row_pixels(59, 14)
    _, _, w = b.panel(60, 75, 0, 2, 'Longer routes and late deliveries', 'Each dot is a route')
    ch = b.chart('scatter')
    for i, r in enumerate(RN): ch.add_series({'name': r[9:], 'categories': f'=Model!$AE${24 + i}', 'values': f'=Model!$Z${24 + i}', 'marker': {'type': 'circle', 'size': 10, 'fill': {'color': TEAL}, 'border': {'color': CARD}}, 'data_labels': {'series_name': True, 'position': 'below' if r[9:] in ('Makurdi', 'Yola') else 'above', 'font': {'name': FONT, 'size': 9, 'color': INK}}})
    b.place(ch, 62, 0, w, 272, legend=False, alt='Scatter chart of distance and share on time for each route', x={'num_format': '#,##0', 'name': 'Distance (km)', 'name_font': {'name': FONT, 'size': 9, 'color': SOFT, 'bold': False}, 'min': 0, 'max': 1000, 'major_gridlines': {'visible': False}}, y={'num_format': '0%', 'max': 1})
    b.panel(60, 75, 3, 5, 'How to read this', 'What was counted, and what was assumed')
    b.words(62, 13, 23, ['On time means the goods arrived on or before the promised day.', 'Orders that were sent back are left out of the on-time share and shown on their own.', 'Refunds use one example rate for each day late. Change it, and the target, in Lists.', 'Distances are rounded figures used for this example.', '', '=Model!B18&" orders were entered twice and "&Model!B19&" arrived before they were sent."', 'All of them are marked in Clean Data and left out of every figure.'], 10)
    b.merge(78, 1, 23, 'Sample data: the company, orders and costs are invented. By Musa Mubarak Abdulaziz, themusamubarak.name.ng', F(font_size=9, font_color=SOFT, bg_color=BG))

    put, T, rank = b.model(A=28, K=24, S=24, U=34, V=16, X=24); f0, f1 = '#,##0', '0.0%'
    rt, ca, qu = f'{CD("F")},$B$4', f'{CD("G")},$B$5', f'{CD("I")},$B$6'; dv = f'{CD("M")},"Delivered"'; ok = f'{CD("Q")},1'; sel = f'{rt},{ca},{qu}'
    def block(r, x, cols):      # cols: which column gets which figure
        n, d = f'COUNTIFS({ok},{x})', f'COUNTIFS({dv},{x})'; ref, cost, km, late = (f'SUMIFS({CD(c)},{x})' for c in 'SRTN')
        v = {'orders': (f'={n}', f0), 'on': (f'=IF({d}=0,NA(),SUMIFS({CD("O")},{x})/{d})', f1), 'delay': (f'=IFERROR({late}/COUNTIFS({CD("N")},">0",{x}),0)', '0.00'), 'cost': (f'=IFERROR({cost}/{n},0)', f0), 'km': (f'=IFERROR({cost}/{km},0)', '#,##0.0'), 'all': (f'=IFERROR(({cost}+{ref})/{km},0)', '#,##0.0'), 'refund': (f'={ref}', f0), 'back': (f'=IFERROR(COUNTIFS({CD("M")},"Returned",{x})/{n},0)', f1)}
        for c, k in cols.items(): put(f'{c}{r}', *v[k])
    for r, n, v, nf in ((4, 'Route (a star means all)', f'=IF(Dashboard!{pr}="All","*",Dashboard!{pr})', None), (5, 'Carrier', f'=IF(Dashboard!{pc}="All","*",Dashboard!{pc})', None), (6, 'Quarter', f'=IF(Dashboard!{pq}="All","*",Dashboard!{pq})', None), (7, 'Orders sent', None, None), (8, 'Delivered', f'=COUNTIFS({dv},{sel})', f0), (9, 'On time', None, None), (10, 'Late', f'=COUNTIFS({CD("N")},">0",{sel})', f0), (11, 'Average delay', None, None), (12, 'Cost of a delivery', None, None), (13, 'Cost for each km', None, None), (14, 'Refunds', None, None), (15, 'Sent back', None, None), (16, 'Returned', f'=COUNTIFS({CD("M")},"Returned",{sel})', f0), (18, 'Entered twice', f'=COUNTIF({CD("M")},"Entered twice")', None), (19, 'Dates that cannot be right', f'=COUNTIF({CD("M")},"Check dates")', None)):
        put(f'A{r}', n)
        if v: put(f'B{r}', v, nf)
    for r, k in ((7, 'orders'), (9, 'on'), (11, 'delay'), (12, 'cost'), (13, 'km'), (14, 'refund'), (15, 'back')): block(r, sel, {'B': k})
    T('A23', 'Month', 'Orders', 'Target', 'On time', 'Average delay', 'Cost', 'Refunds', 'Sent back')
    for i in range(12): put(f'A{24 + i}', MON[i]); put(f'C{24 + i}', '=Lists!$N$5', f1); block(24 + i, f'{rt},{ca},{qu},{CD("H")},"{i + 1:02d} {MON[i]}"', {'B': 'orders', 'D': 'on', 'E': 'delay', 'F': 'cost', 'G': 'refund', 'H': 'back'})
    T('J23', 'Km', 'Route', 'Orders', 'On time', 'Average delay', 'Cost for each km', 'Refunds', 'Sent back'); T('X23', 'Route', 'Orders', 'On time'); T('X39', 'Routes, before sorting'); T('X40', 'Route', 'Orders', 'On time')
    M = b.sheet('Model'); M.set_column('X:AF', 14, F()); T('X23', 'Route', 'Orders', 'On time', 'Delay', 'Per km', 'Refunds', 'Sent back', 'Km', 'Sort key')
    for i in range(8):
        r = 24 + i; put(f'X{r}', f'=Lists!A{4 + i}'); block(r, f'{CD("F")},$X{r},{ca},{qu}', {'Y': 'orders', 'Z': 'on', 'AA': 'delay', 'AB': 'km', 'AC': 'refund', 'AD': 'back'}); put(f'AE{r}', f'=Lists!B{4 + i}'); put(f'AF{r}', f'=IFERROR(Z{r},9)+ROW()/10000000')
    rank(24, 8, ('AF', 24, 31), (('X', 'K', None), ('Y', 'L', f0), ('Z', 'M', f1), ('AA', 'N', '0.00'), ('AB', 'O', '#,##0.0'), ('AC', 'P', f0), ('AD', 'Q', f1), ('AE', 'J', None)), big=False)
    T('S23', 'Reason', 'Late deliveries', 'Label for the chart'); T('S39', 'Reason', 'Late', 'Sort key')
    for i in range(7): r = 40 + i; put(f'S{r}', f'=Lists!R{4 + i}'); put(f'T{r}', f'=COUNTIFS({CD("P")},S{r},{sel})'); put(f'U{r}', f'=T{r}-ROW()/1000')
    rank(24, 7, ('U', 40, 46), (('S', 'S', None), ('T', 'T', None)))
    for i in range(7): put(f'U{24 + i}', f'=S{24 + i}&IF($B$10=0,"","  ("&TEXT(SUM(T$24:T{24 + i})/$B$10,"0%")&")")')
    T('A40', 'Carrier', 'Orders', 'On time', 'Cost for each km', 'With refunds'); T('G40', 'Day sent', 'On time')
    for i in range(4): put(f'A{41 + i}', f'=Lists!C{4 + i}'); block(41 + i, f'{rt},{CD("G")},$A{41 + i},{qu}', {'B': 'orders', 'C': 'on', 'D': 'km', 'E': 'all'})
    for i, d in enumerate(DAYS): put(f'G{41 + i}', d); block(41 + i, f'{sel},{CD("J")},$G{41 + i}', {'H': 'on'})
    df = frame(cache, [x[0] for x in COLS], len(messy))
    pivots = [{'title': 'Orders by route and what happened', 'at': 'A8', 'row': 'Route', 'col': 'Status', 'page': 'Carrier', 'data': [('Number', 'Order', 'count', 3)]}, {'title': 'Cost and refunds by carrier', 'at': 'H8', 'row': 'Carrier', 'data': [('Orders', 'Counted', 'sum', 3), ('Total cost', 'Counted cost', 'sum', 3), ('Refunds', 'Refund', 'sum', 3)]}, {'title': 'Reasons for delay', 'at': 'M8', 'row': 'Reason', 'data': [('Orders ', 'Counted', 'sum', 3), ('Days lost', 'Days late', 'sum', 3)]}]
    if df is not None: df['Reason'] = df['Reason'].fillna('')
    pivot.write_sheet(b, df, pivots, BLUE); b.table('Clean Data', COLS, [[None] * len(COLS)] * len(messy), 'tblDeliveries', TEAL)
    b.raw([('Order no', 12), ('Date sent', 14), ('Promised', 14), ('Arrived', 14), ('Route', 24), ('Carrier', 16), ('Weight', 12), ('Cost', 14), ('Reason if late', 24)], messy)
    b.lists('Correct names, distances and choices. Change the blue cells to test another refund or target.', [('A', 24, 'Route', RN, None), ('B', 8, 'Km', [r[1] for r in ROUTES], '#,##0'), ('C', 16, 'Carrier', CN, None), ('E', 18, 'Route as typed', list(WR), None), ('F', 24, 'Correct route', list(WR.values()), None), ('H', 16, 'Carrier as typed', list(WC), None), ('I', 16, 'Correct carrier', list(WC.values()), None), ('K', 8, 'Month', MON, None), ('L', 8, 'Day', DAYS + ['Sun'], None), ('M', 26, 'Setting', ['Refund for each day late', 'On-time target'], None), ('N', 12, 'Value', [], None), ('O', 24, 'Route choice', ['All'] + RN, None), ('P', 16, 'Carrier choice', ['All'] + CN, None), ('Q', 10, 'Quarter', ['All', 'Q1', 'Q2', 'Q3', 'Q4'], None), ('R', 24, 'Reason', WHY + ['Not recorded'], None)])
    L_ = b.sheet('Lists'); L_.write('N4', REFUND, F(num_format='₦#,##0', font_color='#0000FF')); L_.write('N5', .9, F(num_format='0%', font_color='#0000FF'))
    diff = lambda a, z: f'=SUMPRODUCT(--NOT(EXACT({RW(a)},{CD(z)})))'
    b.log([('=Model!B18', 'The same order entered twice', 'Status', 'COUNTIF finds an order number seen before. The repeat stays in view but is not counted.'), ('=Model!B19', 'Arrived before it was sent', 'Status', 'Marked "Check dates" and not counted, because the right date is not known.'), (diff('E', 'F'), 'Routes typed in different ways', 'Route', 'TRIM removes spaces. INDEX and MATCH find the correct name, or look up the misspelling in Lists.'), (diff('F', 'G'), 'Carriers typed in different ways', 'Carrier', 'The same method, with its own list.'),
           (f'=SUMPRODUCT(--((ISTEXT({RW("B")})+ISTEXT({RW("C")})+ISTEXT({RW("D")})*({RW("D")}<>"Returned"))>0))', 'Dates stored as text', 'Sent, Promised, Arrived', 'DATE with LEFT, MID and RIGHT rebuilds a real date, day first.'), (f'=COUNTIF({CD("P")},"Not recorded")', 'Late, with no reason given', 'Reason', 'Shown as "Not recorded". It was not guessed.'), (f'=SUMPRODUCT(--((ISTEXT({RW("G")})+ISTEXT({RW("H")}))>0))', 'Weights and costs stored as text', 'Weight, Cost', 'SUBSTITUTE removes "kg", the naira sign and commas, and VALUE makes a number.')])
    b.save(); return df, pivots, ('Sent', 'Promised', 'Arrived')


if __name__ == '__main__':
    print(len(orders), 'orders,', len(messy), 'rows'); json.dump(truth, open(sys.argv[2] + '/delivery-truth.json', 'w'))
    build(make, str(here.parent.parent / 'assets/excel/Delivery-Performance.xlsx'), sys.argv[1])
