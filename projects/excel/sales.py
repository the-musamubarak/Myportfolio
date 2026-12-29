"""Retail sales clean-up. The data is made up (sample data). Usage: python sales.py <path to recalc.py> <folder for the test's answers>"""
import json
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pivot
from kit import *

here = Path(__file__).parent
random.seed(2025)
CITIES = ['Abuja', 'Kaduna', 'Kano', 'Lagos', 'Port Harcourt']
REPS = {'Abuja': ['Aisha Bello', 'Daniel Okoro'], 'Kaduna': ['Hauwa Sani', 'Peter Danjuma'], 'Kano': ['Maryam Garba', 'Umar Lawal'], 'Lagos': ['Tolu Adeyemi', 'Chidi Eze'], 'Port Harcourt': ['Ibinabo George', 'Grace Amadi']}
PRODUCTS = [('Blender', 'Kitchen', 28500, 20500, 9), ('Electric kettle', 'Kitchen', 14500, 9800, 10), ('Gas cooker', 'Kitchen', 145000, 118000, 3), ('Microwave', 'Kitchen', 98000, 79000, 4),
            ('Standing fan', 'Cooling', 46000, 34500, 10), ('Air conditioner', 'Cooling', 385000, 322000, 3), ('Refrigerator', 'Cooling', 420000, 356000, 3), ('LED television', 'Electronics', 265000, 221000, 5),
            ('Soundbar', 'Electronics', 72000, 54000, 5), ('Power bank', 'Electronics', 18500, 11800, 13), ('Solar lamp', 'Power', 22000, 14500, 11), ('Inverter battery', 'Power', 310000, 262000, 4)]
CAT = {p[0]: p[1] for p in PRODUCTS}
SEASON = [.85, .8, 1.0, 1.05, 1.0, .9, .85, .9, .95, 1.05, 1.35, 1.6]
WEIGHT = [1.15, .75, .95, 1.5, .8]
TYPOS = [('Abj', 'Abuja'), ('FCT Abuja', 'Abuja'), ('Kd', 'Kaduna'), ('Kaduna State', 'Kaduna'), ('Lagos State', 'Lagos'), ('Lag', 'Lagos'), ('PH', 'Port Harcourt'), ('Port-Harcourt', 'Port Harcourt'),
         ('Blendr', 'Blender'), ('Elect. kettle', 'Electric kettle'), ('Std fan', 'Standing fan'), ('AC', 'Air conditioner'), ('Fridge', 'Refrigerator'), ('LED TV', 'LED television'), ('Powerbank', 'Power bank'), ('Solar lamps', 'Solar lamp'), ('Bank transfer', 'Transfer'), ('POS', 'Card')]
wrong = {}
for a, z in TYPOS:
    wrong.setdefault(z, []).append(a)


def untidy(s):
    k = random.random()
    if k < .10: return s.upper()
    if k < .19: return s.lower()
    if k < .27: return random.choice(['  ', ' ']) + s + ' '
    if k < .35 and s in wrong: return random.choice(wrong[s])
    return s


raw, clean_sales = [], {}
for i in range(1500):
    mth = random.choices(range(1, 13), SEASON)[0]
    day = date(2025, mth, random.randint(1, 28 if mth == 2 else 30 if mth in (4, 6, 9, 11) else 31))
    city = random.choices(CITIES, WEIGHT)[0]
    rep = random.choices(REPS[city], [3, 2])[0]
    p = random.choices(PRODUCTS, [x[4] * (1.8 if x[1] == 'Cooling' and mth in (3, 4, 5) else 1) for x in PRODUCTS])[0]
    raw.append([day, city, rep, p[0], random.choices([1, 2, 3, 4, 6], [60, 22, 9, 6, 3])[0] if p[2] < 90000 else random.choices([1, 2], [92, 8])[0], int(round(p[2] * random.choice([1, 1, 1, .95, .9]), -2)), random.choices(['Transfer', 'Card', 'Cash'], [5, 3, 3])[0]])
raw.sort(key=lambda r: r[0])
rows = []
for i, r in enumerate(raw):
    rows.append([f'SO-{25001 + i}'] + r)
for r in random.sample(rows, 45):                                    # goods brought back
    rows.append([r[0] + '-R', min(r[1] + timedelta(days=random.randint(1, 9)), date(2025, 12, 31)), *r[2:5], -1, r[6], r[7]])
for i in range(6):
    rows.append([f'TEST-{i + 1}', date(2025, 1 + i, 3), 'Lagos', 'Chidi Eze', 'Blender', 1, 100, 'Cash'])
messy = []
for o, day, city, rep, prod, qty, price, pay in rows:
    k = random.random()
    d = datetime(day.year, day.month, day.day) if k < .55 else day.strftime('%d/%m/%Y') if k < .8 else day.strftime('%Y-%m-%d') if k < .92 else day.strftime('%d %b %Y')
    k = random.random()
    q = qty if k < .85 else f'{qty} pcs' if k < .95 else str(qty)
    k = random.random()
    pr = price if k < .7 else f'₦{price:,}' if k < .86 else f'{price:,} NGN' if k < .95 else f' {price}'
    if not o.startswith('TEST'):
        k = random.random()
        if k < .012: pr = None
        elif k < .018: pr = price * 10
    messy.append([o if random.random() > .06 else o.lower() + ' ', d, untidy(city), untidy(rep), untidy(prod), q, pr, None if random.random() < .03 else untidy(pay)])
for r in random.sample(messy[:1545], 48):                            # the same order typed in twice
    messy.insert(random.randint(messy.index(r) + 1, min(messy.index(r) + 40, len(messy))), list(r))
N = len(messy) + 1
CD = lambda col: f"'Clean Data'!${col}$2:${col}${N}"
RW = lambda col: f"'Raw Data'!${col}$2:${col}${N}"
CATS = ['Cooling', 'Electronics', 'Kitchen', 'Power']
TARGET = {'Abuja': 12, 'Kaduna': 8, 'Kano': 10, 'Lagos': 17, 'Port Harcourt': 8.5}
REPLIST = [(r, c) for c in CITIES for r in REPS[c]]
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
fix = lambda t, lst: f'IFERROR(INDEX({lst},MATCH({t},{lst},0)),IFERROR(INDEX(Lists!$K$4:$K$21,MATCH({t},Lists!$J$4:$J$21,0)),"CHECK"))'
T = lambda col: f"TRIM('Raw Data'!{col}{{r}})"
L = {'prod': 'Lists!$A$4:$A$15', 'city': 'Lists!$F$4:$F$8', 'rep': 'Lists!$H$4:$H$13'}
listp = f'INDEX(Lists!$C$4:$C$15,MATCH(F{{r}},{L["prod"]},0))'
typed = "IF(ISNUMBER('Raw Data'!G{r}),'Raw Data'!G{r},VALUE(TRIM(SUBSTITUTE(SUBSTITUTE(SUBSTITUTE('Raw Data'!G{r},\"₦\",\"\"),\"NGN\",\"\"),\",\",\"\"))))"
dt_ = T('B')
COLS = [('Raw row', 8, None, '=ROW()'),
        ('Order ID', 13, None, f'=UPPER({T("A")})'),
        ('Date', 12, 'dd mmm yyyy', f"=IF(ISNUMBER('Raw Data'!B{{r}}),'Raw Data'!B{{r}},IF(MID({dt_},5,1)=\"-\",DATE(LEFT({dt_},4),MID({dt_},6,2),RIGHT({dt_},2)),IF(MID({dt_},3,1)=\"/\",DATE(RIGHT({dt_},4),MID({dt_},4,2),LEFT({dt_},2)),DATE(RIGHT({dt_},4),MATCH(MID({dt_},4,3),Lists!$M$4:$M$15,0),LEFT({dt_},2)))))"),
        ('City', 14, None, '=' + fix(T('C'), L['city'])), ('Sales rep', 16, None, '=' + fix(T('D'), L['rep'])), ('Product', 17, None, '=' + fix(T('E'), L['prod'])),
        ('Category', 12, None, f'=INDEX(Lists!$B$4:$B$15,MATCH(F{{r}},{L["prod"]},0))'),
        ('Quantity', 9, None, "=VALUE(TRIM(SUBSTITUTE('Raw Data'!F{r},\"pcs\",\"\")))"),
        ('Unit price', 11, '#,##0', f"=IF(TRIM('Raw Data'!G{{r}})=\"\",{listp},IF({typed}>5*{listp},{typed}/10,{typed}))"),
        ('Payment', 12, None, "=IF(TRIM('Raw Data'!H{r})=\"\",\"Not recorded\"," + fix(T('H'), 'Lists!$O$4:$O$6') + ')'),
        ('Status', 11, None, '=IF(LEFT(B{r},4)="TEST","Test order",IF(COUNTIF(B$2:B{r},B{r})>1,"Duplicate",IF(H{r}<0,"Return","Sale")))'),
        ('Counted', 9, None, '=IF(OR(K{r}="Sale",K{r}="Return"),1,0)'),
        ('Net sales', 13, '#,##0', '=L{r}*H{r}*I{r}'), ('Gross profit', 13, '#,##0', f'=M{{r}}-L{{r}}*H{{r}}*INDEX(Lists!$D$4:$D$15,MATCH(F{{r}},{L["prod"]},0))'), ('Units', 8, None, '=L{r}*H{r}'), ('Month', 8, None, '=TEXT(MONTH(C{r}),"00")&" "&INDEX(Lists!$M$4:$M$15,MONTH(C{r}))')]


def make(path, cache):
    b = Book(path, 'Retail sales 2025 (sample data)', cache)
    F = b.fmt
    ws = b.dashboard('Retail sales 2025', 'SAMPLE DATA: a made-up home appliance shop in five Nigerian cities. A messy sales file, cleaned with formulas.', 67)
    M_ = '₦#,##0.0,,"m"'
    ws.set_row_pixels(3, 10)
    pc = b.picker(4, 0, 'City', 'All', '=Lists!$Q$4:$Q$9', tip='One city, or All')
    pk = b.picker(4, 2, 'Category', 'All', '=Lists!$R$4:$R$8', tip='One category, or All')
    ps = b.picker(4, 4, 'Show', 'Net sales', '=Lists!$S$4:$S$6', tip='What the charts measure')
    ws.set_row_pixels(5, 10)
    tr = lambda col: f'=Model!${col}$12:${col}$23'
    b.kpi(6, 0, 'Net sales', '=Model!C24', M_, '=IF(ISNUMBER(Model!B8),IF(Model!C24>=Model!B8,"▲ ","▼ ")&TEXT(ABS(Model!C24/Model!B8-1),"0.0%")&IF(Model!C24>=Model!B8," above"," below")&" target","Targets are set by city only")', tr('C'), TEAL)
    b.kpi(6, 1, 'Gross profit', '=Model!D24', M_, '="After the cost of the goods"', tr('D'), AMBER)
    b.kpi(6, 2, 'Profit margin', '=Model!H24', '0.0%', '="Gross profit as a share of sales"', tr('H'), BLUE)
    b.kpi(6, 3, 'Orders', '=Model!E24', '#,##0', '="Busiest month: "&INDEX(Model!A12:A23,MATCH(MAX(Model!E12:E23),Model!E12:E23,0))', tr('E'), GREY, 'column')
    b.kpi(6, 4, 'Average order', '=Model!I24', '₦#,##0', '="Sales before returns, per order"', tr('I'), VIOLET)
    b.kpi(6, 5, 'Orders returned', '=Model!J24', '0.0%', '=Model!F24&" returns in the year"', tr('F'), PINK, 'column')
    ws.set_row_pixels(10, 12)
    share = 'TEXT(MAX(Model!$N$12:$N$23)/SUM(Model!$N$12:$N$23),"0%")'
    b.strip(11, f'=TEXT(DATE(2025,MATCH(MAX(Model!B12:B23),Model!B12:B23,0),1),"mmmm")&" was the best month for "&LOWER(Model!$B$4)&". The top product was the "&LOWER(Model!$P$12)&", with "&{share}&" of the total. "&IF(Model!$B$2="*","The top city was "&INDEX(Model!$L$27:$L$31,MATCH(MAX(Model!$M$27:$M$31),Model!$M$27:$M$31,0))&".","Showing "&Model!$B$2&" only.")')
    ws.set_row_pixels(12, 12)

    nf = '[>=1000000]#,##0.0,,"m";[>=1000]#,##0,"k";#,##0'
    _, _, w = b.panel(13, 28, 0, 3, '=Model!$B$4&" each month"', '=IF(ISNUMBER(Model!$B$8),"Dashed line: monthly target","Targets exist only for net sales across all categories")')
    ch = b.chart('column')
    ch.add_series({'categories': tr('A'), 'values': tr('B'), 'name': '=Model!$B$4', 'fill': {'color': TEAL}, 'gap': 45})
    ln = b.chart('line')
    ln.add_series({'categories': tr('A'), 'values': tr('G'), 'name': 'Target', 'line': {'color': GOLD, 'width': 2, 'dash_type': 'dash'}})
    ch.combine(ln)
    b.place(ch, 15, 0, w, 272, alt='Column chart by month with the target', y={'num_format': nf, 'min': 0})

    b.panel(13, 28, 4, 5, 'What was wrong with the file', '="Problems found in "&TEXT(Model!$D$2,"#,##0")&" typed rows, all fixed or set aside"')
    for i in range(9):
        r = 16 + i
        b.merge(r, 17, 20, f'=Model!$L${36 + i}', F(font_color=INK, bg_color=CARD, indent=1))
        b.merge(r, 21, 22, f'=Model!$M${36 + i}', F(font_color=CARD, bg_color=CARD, num_format=';;;'))
        b.merge(r, 23, 23, f'=Model!$M${36 + i}', F(font_color=INK, bg_color=CARD, bold=True, num_format='#,##0', align='center'))
    ws.conditional_format(16, 21, 24, 21, {'type': 'data_bar', 'bar_color': AMBER, 'bar_solid': True, 'bar_only': True, 'min_type': 'num', 'min_value': 0, 'bar_border_color': AMBER})
    b.merge(26, 17, 23, '="Rows used: "&TEXT(SUM(\'Clean Data\'!L2:L%d),"#,##0")&". Set aside: "&TEXT(Model!$M$36+Model!$M$37,"#,##0")&"."' % N, F(font_color=GOLD, bold=True, bg_color=CARD, indent=1))
    ws.set_row_pixels(29, 14)

    _, _, w = b.panel(30, 46, 0, 2, '=Model!$B$4&" by product"', 'Sorted from highest to lowest')
    ch = b.chart('bar')
    ch.add_series({'categories': '=Model!$P$12:$P$23', 'values': '=Model!$Q$12:$Q$23', 'fill': {'color': TEAL}, 'gap': 35, 'data_labels': label(num_format=nf)})
    b.place(ch, 32, 0, w, 296, legend=False, alt='Bar chart by product', x={'visible': False, 'major_gridlines': {'visible': False}}, y={'reverse': True, 'major_gridlines': {'visible': False}, 'num_font': {'name': FONT, 'size': 9, 'color': INK}})
    _, _, w = b.panel(30, 46, 3, 5, '=Model!$B$4&" by city"', 'All five cities, even when one is chosen above')
    ch = b.chart('column', 'stacked')
    for i, c in enumerate((TEAL, AMBER, BLUE, PINK)):
        col = 'NOPQ'[i]
        ch.add_series({'categories': '=Model!$L$27:$L$31', 'values': f'=Model!${col}$27:${col}$31', 'name': f'=Model!${col}$26', 'fill': {'color': c}, 'border': {'color': CARD, 'width': 1.5}, 'gap': 55})
    b.place(ch, 32, 3, w, 296, alt='Stacked column chart by city and category', y={'num_format': nf})
    ws.set_row_pixels(47, 14)

    b.panel(48, 60, 0, 5, 'Sales team', '="Ranked by "&LOWER(Model!$B$4)&". People outside the chosen city show a dash."')
    for c1, c2, h, col, k in ((1, 1, '#', 'S', dict(align='center', font_color=SOFT)), (2, 4, 'Name', 'T', dict(bold=True)), (5, 7, 'City', 'U', {}), (9, 11, 'Net sales', 'V', dict(num_format='₦#,##0.0,,"m";-₦#,##0.0,,"m";"-"', align='center')),
                              (13, 15, 'Gross profit', 'W', dict(num_format='₦#,##0.0,,"m";-₦#,##0.0,,"m";"-"', align='center')), (17, 19, 'Margin', 'X', dict(num_format='0.0%;-0.0%;"-"', align='center')), (21, 23, 'Orders', 'Y', dict(num_format='#,##0;;"-"', align='center'))):
        b.merge(50, c1, c2, h, F(bold=True, font_size=9, font_color=SOFT, bg_color=CARD, bottom=1, bottom_color=LINE, align=k.get('align', 'left')))
        for i in range(10):
            b.merge(51 + i, c1, c2, f'=Model!${col}${12 + i}', F(**{'font_color': INK, 'bg_color': CARD, **k}))
    for c, hi in ((9, '#1B6F78'), (13, '#8A5A10'), (17, '#2B62A8'), (21, '#44557A')):
        ws.conditional_format(51, c, 60, c, {'type': '2_color_scale', 'min_color': CARD, 'max_color': hi})
    ws.set_row_pixels(61, 14)
    b.panel(62, 65, 0, 5, 'How it was cleaned')
    for i, t in enumerate(('Every row of Clean Data is a formula on the matching row of Raw Data, so the original file is never changed and each fix can be checked.', 'Test orders and orders typed twice are marked and left out of every total. Returns are kept and taken off sales.')):
        ws.set_row_pixels(63 + i, 26)
        b.merge(63 + i, 1, 23, t, F(font_color=INK, bg_color=CARD, indent=1))
    ws.set_row_pixels(65, 8)
    b.merge(67, 1, 23, 'Sample data: the shop, people and figures are invented. By Musa Mubarak Abdulaziz, themusamubarak.name.ng', F(font_size=9, font_color=SOFT, bg_color=BG))

    # ---------- pivot tables, then data ----------
    df = frame(cache, [c[0] for c in COLS], len(messy))
    pivots = [{'title': 'Net sales by city and category (naira)', 'at': 'A8', 'row': 'City', 'col': 'Category', 'page': 'Payment', 'data': [('Total net sales', 'Net sales', 'sum', 3)]},
              {'title': 'Results month by month (naira)', 'at': 'H8', 'row': 'Month', 'data': [('Net sales ', 'Net sales', 'sum', 3), ('Gross profit ', 'Gross profit', 'sum', 3), ('Units sold', 'Units', 'sum', 3)]},
              {'title': 'What happened to each row', 'at': 'M8', 'row': 'Status', 'data': [('Rows', 'Order ID', 'count', 3), ('Value (naira)', 'Net sales', 'sum', 3)]}]
    pivot.write_sheet(b, df, pivots, BLUE)
    b.table('Clean Data', COLS, [[None] * len(COLS)] * len(messy), 'tblSales', TEAL)
    rs = b.table('Raw Data', [('Order ID', 14, None, None), ('Order date', 14, None, None), ('City', 16, None, None), ('Sales rep', 18, None, None), ('Product', 20, None, None), ('Qty', 9, None, None), ('Unit price', 14, None, None), ('Payment', 15, None, None)],
                 [[None if isinstance(x, datetime) else x for x in r] for r in messy], 'tblRaw')
    for i, r in enumerate(messy, 1):
        if isinstance(r[1], datetime):
            rs.write_datetime(i, 1, r[1], F(num_format='dd/mm/yyyy'))

    # ---------- model ----------
    m = b.sheet('Model')
    m.set_tab_color(AMBER); m.hide_gridlines(2)
    m.set_column('A:J', 13, F()); m.set_column('K:K', 3); m.set_column('L:L', 34, F()); m.set_column('M:Y', 14, F())
    head = F(bold=True, font_color='#FFFFFF', bg_color=CARD, text_wrap=True)
    m.write('A1', 'Working sheet behind the dashboard. Change the gold cells on the Dashboard, not this sheet.', F(bold=True))
    f0, f1 = '#,##0', '0.0%'
    put = lambda c, v, nf=None: b.put(m, c, v, F(num_format=nf) if nf else F())
    for c, v in (('A2', 'City filter'), ('A3', 'Category filter'), ('A4', 'Measure'), ('A5', 'Measure column'), ('A8', 'Target, full year'), ('C2', 'Rows typed')):
        m.write(c, v, F())
    put('B2', f'=IF(Dashboard!{pc}="All","*",Dashboard!{pc})'); put('B3', f'=IF(Dashboard!{pk}="All","*",Dashboard!{pk})'); put('B4', f'=Dashboard!{ps}'); put('B5', '=MATCH(B4,{"Net sales","Gross profit","Units"},0)')
    put('D2', f'=COUNTA({RW("A")})', f0)
    put('B8', '=IF(AND(B4="Net sales",B3="*"),SUM(G12:G23),NA())', f0)
    me = f"INDEX('Clean Data'!$M$2:$O${N},0,$B$5)"
    flt = f'{CD("D")},$B$2,{CD("G")},$B$3'
    for c, h in enumerate(['Month', 'Measure', 'Net sales', 'Gross profit', 'Orders', 'Returns', 'Target', 'Margin', 'Average order', 'Return rate', None, 'Product', 'Sort key', 'Measure', 'Place', 'Sorted', 'Sorted measure', None, 'Place', 'Sales rep', 'City', 'Net sales', 'Gross profit', 'Margin', 'Orders']):
        if h: m.write(10, c, h, head)
    m.write('Z11', 'Sort key', head)
    for i in range(12):
        r = 12 + i
        m.write(f'A{r}', MON[i], F())
        k = f'{CD("P")},"{i + 1:02d} {MON[i]}"'
        put(f'B{r}', f'=SUMIFS({me},{flt},{k})', f0); put(f'C{r}', f'=SUMIFS({CD("M")},{flt},{k})', f0); put(f'D{r}', f'=SUMIFS({CD("N")},{flt},{k})', f0)
        put(f'E{r}', f'=COUNTIFS({flt},{k},{CD("K")},"Sale")'); put(f'F{r}', f'=COUNTIFS({flt},{k},{CD("K")},"Return")')
        put(f'G{r}', f'=IF(AND($B$4="Net sales",$B$3="*"),SUMIFS(INDEX(Lists!$V$4:$AG$8,0,{i + 1}),Lists!$U$4:$U$8,$B$2),NA())', f0)
        gross = f'SUMIFS({CD("M")},{flt},{k},{CD("K")},"Sale")'
        put(f'H{r}', f'=IF(C{r}=0,0,D{r}/C{r})', f1); put(f'I{r}', f'=IF(E{r}=0,0,{gross}/E{r})', f0); put(f'J{r}', f'=IF(E{r}=0,0,F{r}/E{r})', f1)
        put(f'L{r}', f'=Lists!A{4 + i}'); put(f'N{r}', f'=SUMIFS({me},{flt},{CD("F")},L{r})', f0); put(f'M{r}', f'=N{r}-ROW()/10000'); put(f'O{r}', i + 1)
        put(f'P{r}', f'=INDEX($L$12:$L$23,MATCH(LARGE($M$12:$M$23,O{r}),$M$12:$M$23,0))'); put(f'Q{r}', f'=INDEX($N$12:$N$23,MATCH(P{r},$L$12:$L$23,0))', f0)
    m.write('A24', 'Year', F(bold=True))
    for c in 'BCDEF': put(f'{c}24', f'=SUM({c}12:{c}23)', f0)
    put('H24', '=IF(C24=0,0,D24/C24)', f1); put('I24', f'=IF(E24=0,0,SUMIFS({CD("M")},{flt},{CD("K")},"Sale")/E24)', f0); put('J24', '=IF(E24=0,0,F24/E24)', f1)
    for c, h in enumerate(['City', 'Measure'] + CATS): m.write(25, 11 + c, h, head)
    for i, c in enumerate(CITIES):
        r = 27 + i
        m.write(f'L{r}', c, F()); put(f'M{r}', f'=SUM(N{r}:Q{r})', f0)
        for col in 'NOPQ':
            put(f'{col}{r}', f'=IF(OR($B$3="*",$B$3={col}$26),SUMIFS({me},{CD("D")},$L{r},{CD("G")},{col}$26),0)', f0)
    # Reps: totals in AA:AD, then sorted into S:Y
    for c, h in zip(('AB', 'AC', 'AD', 'AE', 'AF'), ('Sales rep', 'City', 'Net sales', 'Gross profit', 'Orders')): m.write(f'{c}11', h, head)
    for i, (n, c) in enumerate(REPLIST):
        r = 12 + i
        m.write(f'AB{r}', n, F()); m.write(f'AC{r}', c, F())
        put(f'AD{r}', f'=SUMIFS({CD("M")},{flt},{CD("E")},AB{r})', f0); put(f'AE{r}', f'=SUMIFS({CD("N")},{flt},{CD("E")},AB{r})', f0); put(f'AF{r}', f'=COUNTIFS({flt},{CD("E")},AB{r},{CD("K")},"Sale")')
        put(f'Z{r}', f'=SUMIFS({me},{flt},{CD("E")},AB{r})-ROW()/10000')
        put(f'S{r}', i + 1); row = f'MATCH(LARGE($Z$12:$Z$21,S{r}),$Z$12:$Z$21,0)'
        for col, s, nf_ in (('T', 'AB', None), ('U', 'AC', None), ('V', 'AD', f0), ('W', 'AE', f0), ('Y', 'AF', None)):
            put(f'{col}{r}', f'=INDEX(${s}$12:${s}$21,{row})', nf_)
        put(f'X{r}', f'=IF(V{r}=0,0,W{r}/V{r})', f1)
    m.write('L35', 'Problem', head); m.write('M35', 'Rows', head)
    diff = lambda a, z: f'=SUMPRODUCT(--NOT(EXACT({RW(a)},{CD(z)})))'
    for i, (h, v) in enumerate((('Orders typed in twice', f'=COUNTIF({CD("K")},"Duplicate")'), ('Test orders', f'=COUNTIF({CD("K")},"Test order")'), ('Dates stored as text', f'=SUMPRODUCT(--ISTEXT({RW("B")}))'), ('City names written differently', diff('C', 'D')),
                                ('Staff names written differently', diff('D', 'E')), ('Product names written differently', diff('E', 'F')), ('Prices or amounts stored as text', f'=SUMPRODUCT(--((ISTEXT({RW("F")})+ISTEXT({RW("G")}))>0))'),
                                ('Prices missing or ten times too high', f'=COUNTBLANK({RW("G")})+SUMPRODUCT(--(IF(ISNUMBER({RW("G")}),{RW("G")},0)>5*{CD("I")}))'), ('Payment method missing', f'=COUNTBLANK({RW("H")})'))):
        m.write(35 + i, 11, h, F())
        b.put(m, (35 + i, 12), v, F(num_format=f0), array='IF(ISNUMBER' in v)
    m.write('L46', 'Names that still need checking (should be 0)', F()); put('M46', f'=COUNTIF({CD("D")},"CHECK")+COUNTIF({CD("E")},"CHECK")+COUNTIF({CD("F")},"CHECK")+COUNTIF({CD("J")},"CHECK")')

    # ---------- lists ----------
    l = b.sheet('Lists')
    l.set_tab_color(GREY); l.hide_gridlines(2)
    l.set_column('A:A', 18, F()); l.set_column('B:S', 14, F()); l.set_column('T:T', 3); l.set_column('U:AG', 13, F())
    l.write('A1', 'Correct names, prices, targets and known misspellings. Add a new misspelling to the Typed column and the clean data fixes itself.', F(bold=True))
    def col(c, title, items, nf=None):
        l.write(f'{c}3', title, head)
        for i, x in enumerate(items): l.write(f'{c}{4 + i}', x, F(num_format=nf, font_color='#0000FF') if nf else F())
    col('A', 'Product', [p[0] for p in PRODUCTS]); col('B', 'Category', [p[1] for p in PRODUCTS]); col('C', 'List price', [p[2] for p in PRODUCTS], f0); col('D', 'Cost', [p[3] for p in PRODUCTS], f0)
    col('F', 'City', CITIES); col('H', 'Sales rep', [r for r, _ in REPLIST]); col('J', 'Typed', [a for a, _ in TYPOS]); col('K', 'Correct', [z for _, z in TYPOS]); col('M', 'Month', MON); col('O', 'Payment', ['Card', 'Cash', 'Transfer'])
    col('Q', 'City choices', ['All'] + CITIES); col('R', 'Category choices', ['All'] + CATS); col('S', 'Measures', ['Net sales', 'Gross profit', 'Units'])
    l.write('U2', 'Monthly sales target (naira). Change the blue figures to set new targets.', F(italic=True)); l.write('U3', 'City', head)
    for j, h in enumerate(MON): l.write(2, 21 + j, h, head)
    for i, c in enumerate(CITIES):
        l.write(3 + i, 20, c, F())
        for j in range(12): l.write(3 + i, 21 + j, round(TARGET[c] * SEASON[j] * 1e6 * SCALE, -5), F(num_format=f0, font_color='#0000FF'))
    b.notes('Cleaning Log', 'Cleaning log', [('p', 'Each fix is a formula in Clean Data. The counts are live, from the Model sheet.'), ('head', ['Step', 'Rows', 'Problem', 'Column', 'How it was fixed'])] + [('row', [i, f'=Model!M{35 + i}', *x]) for i, x in enumerate((
        ('The same order typed in more than once', 'Status', 'COUNTIF counts the order number down the sheet. The second time is marked Duplicate and left out.'), ('Test orders left in the file', 'Status', 'Order numbers that start with TEST are marked and left out.'),
        ('Dates typed as text in three styles', 'Date', 'DATE with LEFT, MID and RIGHT rebuilds a real date, day first.'), ('Cities with capitals, spaces or short forms', 'City', 'TRIM, then MATCH against the correct list, then against known misspellings.'), ('Staff names with capitals or spaces', 'Sales rep', 'TRIM and MATCH against the staff list.'),
        ('Products misspelt or shortened', 'Product', 'TRIM and MATCH against the product list, then known misspellings.'), ('Amounts typed as text, such as ₦12,500 or 2 pcs', 'Quantity, Unit price', 'SUBSTITUTE removes the symbols and VALUE makes a number.'),
        ('Prices missing, or with an extra zero', 'Unit price', 'A missing price uses the list price. A price over 5 times the list price is divided by 10.'), ('Payment method left blank', 'Payment', 'Shown as Not recorded. It is not guessed.')), 1)], widths=(6, 8, 48, 20, 80))
    b.save()
    return df, pivots, ('Date',)


SCALE = 1.0
if __name__ == '__main__':
    tot = sum(r[5] * r[6] for r in rows if not r[0].startswith('TEST'))
    SCALE = tot * 1.03 / (sum(TARGET.values()) * sum(SEASON) * 1e6)
    print('true net sales', tot, 'rows', len(messy))
    json.dump({'rows': [[r[0], r[1].isoformat(), *r[2:]] for r in rows if not r[0].startswith('TEST')], 'cost': {p[0]: p[3] for p in PRODUCTS}, 'cat': CAT, 'blank': sum(1 for r in messy if r[6] is None)}, open(sys.argv[2] + '/sales-truth.json', 'w'))
    build(make, str(here.parent.parent / 'assets/excel/Retail-Sales-Clean-Up.xlsx'), sys.argv[1])
