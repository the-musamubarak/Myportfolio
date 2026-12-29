"""Staff report of a made-up company (sample data).
Usage: python staff.py <path to recalc.py> <folder for the test's answers>"""
import json
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pivot
from kit import *

here = Path(__file__).parent
random.seed(4150)
# department, starting staff, yearly chance of leaving, share of women, pay factor, average score out of 5
DEPTS = [('Customer Service', 78, .30, .61, .86, 3.2), ('Finance', 34, .10, .47, 1.12, 4.0), ('Human Resources', 16, .09, .69, 1.0, 4.1), ('Operations', 92, .16, .27, .95, 3.6), ('Sales', 70, .25, .42, 1.0, 3.4), ('Technology', 38, .20, .29, 1.32, 3.7)]
D = [d[0] for d in DEPTS]
LEVELS = [('Junior', 165_000), ('Officer', 285_000), ('Senior', 470_000), ('Manager', 820_000)]
L = [x[0] for x in LEVELS]
WHY = ['Better pay elsewhere', 'Career growth', 'Moved to another city', 'Family reasons', 'Workload', 'Contract ended', 'Dismissed']
WW = {0: (30, 17, 8, 9, 24, 7, 5), 4: (34, 15, 8, 6, 17, 8, 12), 5: (42, 30, 9, 4, 8, 5, 2)}
YEARS = [2022, 2023, 2024, 2025]
END = date(2025, 12, 31)
people = []


def hire(d, start):
    lv = random.choices(range(4), (46, 32, 16, 6))[0]
    woman = random.random() < DEPTS[d][3] * (1.12, 1.03, .85, .62)[lv]
    pay = round(LEVELS[lv][1] * DEPTS[d][4] * random.uniform(.88, 1.14) * (1 if not woman else .965), -3)
    p = [None, d, lv, 'Woman' if woman else 'Man', start, None, None, int(pay), round(min(5, max(1, random.gauss(DEPTS[d][5], .75))), 1)]
    day = start
    while True:                       # new staff leave more often than long-serving staff
        yrs = (day - start).days / 365.25
        chance = DEPTS[d][2] * (1.7 if yrs < 1 else 1.15 if yrs < 2 else .62) * (1.2 if lv == 0 else .75 if lv > 1 else 1) * (.8 if day.year < 2023 else 1.25 if day.year == 2024 else 1) / 12
        day += timedelta(days=30)
        if day > END: break
        if day.year >= 2022 and random.random() < chance:
            p[5] = day; p[6] = random.choices(WHY, WW.get(d, (24, 22, 12, 14, 10, 11, 7)))[0]; break
    people.append(p)


for d, x in enumerate(DEPTS):
    for _ in range(x[1]): hire(d, date(2021, 12, 31) - timedelta(days=int(random.betavariate(1, 2.2) * 9 * 365)))
month = lambda i: date(2022 + i // 12, i % 12 + 1, 1)
for i in range(48):
    for d, x in enumerate(DEPTS):
        now = sum(p[1] == d and p[4] < month(i) and (p[5] is None or p[5] >= month(i)) for p in people)
        want = x[1] * (1 + .055 * i / 12) * (1.12 if d == 5 else 1)
        for _ in range(max(0, round((want - now) * random.uniform(.3, .75)))): hire(d, month(i) + timedelta(days=random.choice((0, 3, 7, 14, 14, 21))))
people.sort(key=lambda p: p[4])
for i, p in enumerate(people, 1): p[0] = f'ST-{i:04d}'
truth = {'people': [[p[0], D[p[1]], L[p[2]], p[3], p[4].isoformat(), p[5].isoformat() if p[5] else None, p[6], p[7], p[8]] for p in people]}
BADD = {'Cust. Service': 0, 'Customer care': 0, 'Finance dept': 1, 'Accounts': 1, 'HR': 2, 'Human Resource': 2, 'Ops': 3, 'Operation': 3, 'Sales team': 4, 'Sale': 4, 'IT': 5, 'Tech': 5}


def typed_date(d):
    if not d: return None
    x = random.random()
    return datetime(d.year, d.month, d.day) if x < .6 else d.strftime('%d/%m/%Y') if x < .84 else d.strftime('%Y-%m-%d') if x < .94 else d.strftime('%d %b %Y')


messy, twice, noreason = [], set(random.sample(range(len(people)), 17)), 0
for i, (no, d, lv, sex, s, e, why, pay, score) in enumerate(people):
    x = random.random(); known = [k for k, v in BADD.items() if v == d]
    dep = D[d] if x < .74 else random.choice([D[d].upper(), D[d].lower(), D[d] + ' ']) if x < .86 else random.choice(known)
    if e and random.random() < .05: why = None; noreason += 1
    r = [no if random.random() > .05 else no.lower(), dep, L[lv] if random.random() > .12 else random.choice([L[lv].lower(), f' {L[lv]}']), random.choice({'Woman': ('F', 'F', 'F', 'Female', 'female', 'f'), 'Man': ('M', 'M', 'M', 'Male', 'male', 'm')}[sex]),
         typed_date(s), typed_date(e), why if not why or random.random() > .15 else why.lower(), pay if random.random() < .74 else f'₦{pay:,}' if random.random() < .6 else f'{pay:,}', score if random.random() > .06 else None]
    if r[8] is None: truth['people'][i][8] = None
    truth['people'][i][6] = why or ('Not recorded' if e else None)
    messy.append(r)
    if i in twice: messy.append(list(r))
random.shuffle(messy)
truth['twice'], truth['noreason'] = len(twice), noreason
N = len(messy) + 1
CD = lambda c: f"'Clean Data'!${c}$2:${c}${N}"
RW = lambda c: f"'Raw Data'!${c}$2:${c}${N}"
nb = len(BADD)
COLS = [('Raw row', 8, None, '=ROW()'), ('Staff ID', 11, None, "=UPPER(TRIM('Raw Data'!A{r}))"), ('Department', 20, None, '=' + clean_name("'Raw Data'!B{r}", 'Lists!$A$4:$A$9', f'Lists!$C$4:$C${3 + nb}', f'Lists!$D$4:$D${3 + nb}')),
        ('Level', 11, None, "=IFERROR(INDEX(Lists!$F$4:$F$7,MATCH(TRIM('Raw Data'!C{r}),Lists!$F$4:$F$7,0)),\"CHECK\")"), ('Sex', 9, None, "=IF(UPPER(LEFT(TRIM('Raw Data'!D{r}),1))=\"F\",\"Woman\",\"Man\")"),
        ('Started', 13, 'dd mmm yyyy', '=' + clean_date("'Raw Data'!E{r}")), ('Left', 13, 'dd mmm yyyy', '=' + clean_date("'Raw Data'!F{r}")),
        ('Reason', 24, None, "=IF(G{r}=\"\",\"\",IF(TRIM('Raw Data'!G{r})=\"\",\"Not recorded\",IFERROR(INDEX(Lists!$H$4:$H$11,MATCH(TRIM('Raw Data'!G{r}),Lists!$H$4:$H$11,0)),\"CHECK\")))"),
        ('Monthly pay', 13, '#,##0', '=' + clean_number("'Raw Data'!H{r}")), ('Score', 8, '0.0', "=IF('Raw Data'!I{r}=\"\",\"\",'Raw Data'!I{r})"),
        ('Status', 13, None, '=IF(COUNTIF(B$2:B{r},B{r})>1,"Entered twice",IF(G{r}="","Working","Left"))'), ('Counted', 9, '0', '=IF(K{r}="Entered twice",0,1)'),
        ('Last day', 12, '0', '=IF(G{r}="",99999,G{r})'), ('Years worked', 9, '0.0', '=(IF(G{r}="",DATE(2025,12,31),G{r})-F{r})/365.25'), ('Year left', 9, None, '=IF(G{r}="","Still here",TEXT(YEAR(G{r}),"0"))')]


def make(path, cache):
    b = Book(path, 'Staff report (sample data)', cache); F = b.fmt
    ws = b.dashboard('Staff report', 'SAMPLE DATA: a made-up Nigerian company, 2022 to 2025. Who works here, who leaves, and why.', 77)
    ws.set_row_pixels(3, 10)
    pd_ = b.picker(4, 0, 'Team', 'All', '=Lists!$J$4:$J$10', tip='One department, or All')
    py = b.picker(4, 2, 'Year', 2025, '=Lists!$K$4:$K$7', tip='2022 to 2025')
    ws.set_row_pixels(5, 10)
    tr = lambda c: f'=Model!${c}$32:${c}$79'; yr = lambda c: f'=Model!${c}$24:${c}$27'
    b.kpi(6, 0, 'Staff at year end', '=Model!B7', '#,##0', '=TEXT(Model!B7-Model!B6,"+0;-0;0")&" in the year"', tr('D'), TEAL)
    b.kpi(6, 1, 'Staff turnover', '=Model!B11', '0.0%', '=Model!B9&" people left"', yr('D'), AMBER, 'column')
    b.kpi(6, 2, 'New staff', '=Model!B8', '#,##0', '=TEXT(IF(Model!B8=0,0,Model!B12/Model!B8),"0%")&" of them left within the year"', yr('B'), BLUE, 'column')
    b.kpi(6, 3, 'Women', '=Model!B13', '0%', '=TEXT(Model!B14,"0%")&" of managers"', yr('F'), PINK)
    b.kpi(6, 4, 'Middle monthly pay', '=Model!B15', '₦#,##0', '="Half earn more, half earn less"', yr('G'), VIOLET, 'column')
    b.kpi(6, 5, 'Staff survey score', '=Model!B16', '0.0" / 5"', '="From "&Model!B17&" answers"', yr('H'), GREY, 'column')
    ws.set_row_pixels(10, 12)
    b.strip(11, '=IF(Model!B3="*","The company",Model!B2)&" lost "&Model!B9&" people in "&Model!B4&IF(Model!B4>2022,", "&IF(Model!B9>Model!B10,"more than the ",IF(Model!B9<Model!B10,"fewer than the ","the same as the "))&Model!B10&" who left in "&(Model!B4-1),"")&". "&IF(Model!B9=0,"","Most common reason: "&LOWER(Model!M33)&". "&TEXT(Model!B18,"0%")&" had worked here for less than two years.")')
    ws.set_row_pixels(12, 12)
    off = {'visible': False, 'major_gridlines': {'visible': False}}
    names = {'reverse': True, 'major_gridlines': {'visible': False}, 'num_font': {'name': FONT, 'size': 9, 'color': INK}}

    _, _, w = b.panel(13, 28, 0, 2, 'Number of staff', '=IF(Model!B3="*","All departments",Model!B2)&", at the end of each month"')
    ch = b.chart('area'); ch.add_series({'categories': tr('A'), 'values': tr('D'), 'fill': {'color': TEAL, 'transparency': 72}, 'line': {'color': TEAL, 'width': 2.5}})
    b.place(ch, 15, 0, w, 272, legend=False, alt='Area chart of staff numbers by month', x=time_axis(), y={'num_format': '#,##0', 'min': 0})
    _, _, w = b.panel(13, 28, 3, 5, '="Who joined and who left in "&Model!B4', 'Month by month')
    ch = b.chart('column')
    for c, colour, n in (('B', BLUE, 'Joined'), ('C', AMBER, 'Left')): ch.add_series({'categories': '=Model!$A$82:$A$93', 'values': f'=Model!${c}$82:${c}$93', 'name': n, 'fill': {'color': colour}, 'gap': 60, 'overlap': -5})
    b.place(ch, 15, 3, w, 272, alt='Column chart of staff joining and leaving', y={'num_format': '0'})
    ws.set_row_pixels(29, 14)

    _, _, w = b.panel(30, 45, 0, 1, '="Turnover by department, "&Model!B4', 'People who left, as a share of average staff')
    ch = b.chart('bar'); ch.add_series({'categories': '=Model!$G$33:$G$38', 'values': '=Model!$H$33:$H$38', 'fill': {'color': AMBER}, 'gap': 45, 'data_labels': label(num_format='0%')})
    b.place(ch, 32, 0, w, 272, legend=False, alt='Bar chart of turnover by department', x={**off, 'min': 0}, y=names)
    _, _, w = b.panel(30, 45, 2, 3, '="Why people left in "&Model!B4', 'Main reason given in the exit interview')
    ch = b.chart('bar'); ch.add_series({'categories': '=Model!$M$33:$M$40', 'values': '=Model!$N$33:$N$40', 'fill': {'color': TEAL}, 'gap': 45, 'data_labels': label(num_format='0;;')})
    b.place(ch, 32, 2, w, 272, legend=False, alt='Bar chart of reasons for leaving', x={**off, 'min': 0}, y=names)
    _, _, w = b.panel(30, 45, 4, 5, '="How long they had stayed, "&Model!B4', 'Years worked before leaving')
    ch = b.chart('column'); ch.add_series({'categories': '=Model!$P$33:$P$37', 'values': '=Model!$Q$33:$Q$37', 'fill': {'color': VIOLET}, 'gap': 40, 'data_labels': label(num_format='0')})
    b.place(ch, 32, 4, w, 272, legend=False, alt='Column chart of time worked before leaving', x={'num_font': {'name': FONT, 'size': 9, 'color': INK}}, y=off)
    ws.set_row_pixels(46, 14)

    b.panel(47, 56, 0, 5, '="Department by department, "&Model!B4', 'Always shows the whole company. The highest turnover is first.')
    m = lambda c: (lambda i: f'=Model!${c}${46 + i}'); R = lambda f: dict(num_format=f, align='center')
    b.grid(49, 7, [(1, 4, 'Department', m('G'), {}), (5, 6, 'Staff', m('H'), R('#,##0')), (7, 8, 'Joined', m('I'), R('0')), (9, 10, 'Left', m('J'), R('0')), (11, 15, 'Turnover', m('K'), dict(num_format='0%', align='left')), (16, 18, 'Women', m('L'), R('0%')), (19, 21, 'Middle pay', m('M'), R('₦#,##0')), (22, 23, 'Score', m('N'), R('0.0'))], strong=(6,))
    ws.conditional_format(50, 11, 55, 11, {'type': 'data_bar', 'bar_solid': True, 'bar_color': '#7A5410', 'bar_border_color': '#7A5410', 'min_type': 'num', 'min_value': 0, 'max_type': 'num', 'max_value': .6, 'data_bar_2010': True})
    for r in range(50, 57): ws.set_row_pixels(r, 25)
    ws.set_row_pixels(57, 14)

    _, _, w = b.panel(58, 73, 0, 2, 'Middle pay of women and men at the same level', '="Staff at the end of "&Model!B4&". Blank where there are fewer than 3 people."')
    ch = b.chart('column')
    for c, colour, n in (('B', PINK, 'Women'), ('C', VIOLET, 'Men')): ch.add_series({'categories': '=Model!$A$97:$A$100', 'values': f'=Model!${c}$97:${c}$100', 'name': n, 'fill': {'color': colour}, 'gap': 60, 'overlap': -5, 'data_labels': label(num_format='#,##0,"k"')})
    b.place(ch, 60, 0, w, 272, alt='Column chart of middle pay for women and men by level', x={'num_font': {'name': FONT, 'size': 9, 'color': INK}}, y=off)
    b.panel(58, 73, 3, 5, 'What the data shows, 2022 to 2025', 'These points are about the whole company and do not change with the drop-downs.')
    for i in range(5):
        t = F(bold=True, font_color='#FFC857', bg_color=CARD, indent=1); r = 60 + i * 2 + (i > 0) * 0
        b.merge(r, 13, 23, f'=Model!$A${104 + i}', t); b.merge(r + 1, 13, 23, f'=Model!$B${104 + i}', F(font_color=INK, bg_color=CARD, indent=1, font_size=9))
    b.merge(71, 13, 23, '=Model!$B$110&" people were entered twice in the raw list. They are counted once."', F(font_size=9, font_color=SOFT, bg_color=CARD, indent=1))
    ws.set_row_pixels(74, 14)
    b.merge(75, 1, 23, 'Turnover = people who left ÷ average of staff at the start and end of the year. Middle pay is the median. Staff are shown by ID only, never by name.', F(font_size=9, font_color=SOFT, bg_color=BG))
    b.merge(76, 1, 23, 'Sample data: the company and its staff are invented. By Musa Mubarak Abdulaziz, themusamubarak.name.ng', F(font_size=9, font_color=SOFT, bg_color=BG))

    # ---------- model ----------
    M = b.sheet('Model'); M.set_tab_color(AMBER); M.hide_gridlines(2); M.set_column('A:A', 36, F()); M.set_column('B:F', 13, F()); M.set_column('G:G', 22, F()); M.set_column('H:L', 13, F()); M.set_column('M:M', 24, F()); M.set_column('N:Z', 13, F())
    head = F(bold=True, font_color='#FFFFFF', bg_color=HEAD, text_wrap=True); f1 = '0.0%'
    put = lambda c, v, nf=None, a=False: b.put(M, c, v, F(num_format=nf) if nf else F(), a); T = lambda c, v: M.write(c, v, head)
    M.write('A1', 'Working sheet behind the dashboard. Change the gold cells on the Dashboard, not this sheet.', F(bold=True))
    at = lambda day, dep='$B$3', x='': f'COUNTIFS({CD("L")},1,{CD("C")},{dep},{CD("F")},"<="&{day},{CD("M")},">"&{day}{x})'
    join = lambda a, z, dep='$B$3', x='': f'COUNTIFS({CD("L")},1,{CD("C")},{dep},{CD("F")},">="&{a},{CD("F")},"<="&{z}{x})'
    left = lambda a, z, dep='$B$3', x='': f'COUNTIFS({CD("L")},1,{CD("C")},{dep},{CD("M")},">="&{a},{CD("M")},"<="&{z}{x})'
    here_ = lambda day, dep: f'({CD("L")}=1)*(({dep}="*")+({CD("C")}={dep})>0)*({CD("F")}<={day})*({CD("M")}>{day})'
    med = lambda col, day, dep, x='': f'=IFERROR(MEDIAN(IF({here_(day, dep)}{x}*ISNUMBER({CD(col)}),{CD(col)})),"")'
    avg = lambda day, dep: f'=IFERROR(AVERAGEIFS({CD("J")},{CD("L")},1,{CD("C")},{dep},{CD("F")},"<="&{day},{CD("M")},">"&{day}),"")'
    J1, D31, P31 = 'DATE($B$4,1,1)', 'DATE($B$4,12,31)', 'DATE($B$4-1,12,31)'
    wom, mgr = f',{CD("E")},"Woman"', f',{CD("D")},"Manager"'
    for r, n, v, nf in ((2, 'Department shown', f'=Dashboard!{pd_}', None), (3, 'Department (a star means all)', '=IF(B2="All","*",B2)', None), (4, 'Year', f'=Dashboard!{py}', None), (6, 'Staff at the start', '=' + at(P31), None), (7, 'Staff at the end', '=' + at(D31), None), (8, 'Joined', '=' + join(J1, D31), None), (9, 'Left', '=' + left(J1, D31), None),
                        (10, 'Left the year before', '=' + left('DATE($B$4-1,1,1)', P31), None), (11, 'Turnover', '=B9/AVERAGE(B6,B7)', f1), (12, 'Joined and left in the same year', '=' + left(J1, D31, x=f',{CD("F")},">="&{J1}'), None), (13, 'Women', f'={at(D31, x=wom)}/B7', f1), (14, 'Women among managers', f'=IFERROR({at(D31, x=wom + mgr)}/{at(D31, x=mgr)},0)', f1),
                        (17, 'Survey answers', '=' + at(D31, x=f',{CD("J")},">0"'), None), (18, 'Left within two years', f'=IF(B9=0,0,{left(J1, D31, x="," + CD("N") + "," + chr(34) + "<2" + chr(34))}/B9)', f1)): M.write(f'A{r}', n, F()); put(f'B{r}', v, nf)
    M.write('A15', 'Middle pay', F()); put('B15', med('I', D31, '$B$3'), '#,##0', True); M.write('A16', 'Average score', F()); put('B16', avg(D31, '$B$3'), '0.00')
    for c, h in zip('ABCDEFGH', ('Year', 'Joined', 'Left', 'Turnover', 'Staff', 'Women', 'Middle pay', 'Score')): T(f'{c}23', h)
    for i, y in enumerate(YEARS):
        r = 24 + i; a, z = f'DATE($A{r},1,1)', f'DATE($A{r},12,31)'
        put(f'A{r}', y); put(f'B{r}', '=' + join(a, z)); put(f'C{r}', '=' + left(a, z)); put(f'E{r}', '=' + at(z)); put(f'D{r}', f'=C{r}/AVERAGE({at(f"DATE($A{r}-1,12,31)")},E{r})', f1); put(f'F{r}', f'={at(z, x=wom)}/E{r}', f1); put(f'G{r}', med('I', z, '$B$3'), '#,##0', True); put(f'H{r}', avg(z, '$B$3'), '0.00')
    for c, h in zip('ABCD', ('Month end', '', '', 'Staff')):
        if h: T(f'{c}31', h)
    for i in range(48): r = 32 + i; put(f'A{r}', f'=DATE(2022,{i + 2},1)-1', 'mmm yyyy'); put(f'D{r}', '=' + at(f'$A{r}'))
    for c, h in zip('ABC', ('Month', 'Joined', 'Left')): T(f'{c}81', h)
    for i in range(12): r = 82 + i; M.write(f'A{r}', MON[i], F()); a, z = f'DATE($B$4,{i + 1},1)', f'DATE($B$4,{i + 2},1)-1'; put(f'B{r}', '=' + join(a, z)); put(f'C{r}', '=' + left(a, z))
    # departments: worked out in rows 60 to 65, then sorted for the chart (33 to 38) and the table (46 to 52)
    for c, h in zip('GHIJKLMNO', ('Department', 'Staff', 'Joined', 'Left', 'Turnover', 'Women', 'Middle pay', 'Score', 'Sort key')): T(f'{c}59', h); T(f'{c}45', h) if c != 'O' else None
    def dep_row(r, dep):
        put(f'H{r}', '=' + at(D31, dep)); put(f'I{r}', '=' + join(J1, D31, dep)); put(f'J{r}', '=' + left(J1, D31, dep)); put(f'K{r}', f'=J{r}/AVERAGE({at(P31, dep)},H{r})', f1); put(f'L{r}', f'={at(D31, dep, wom)}/H{r}', f1); put(f'M{r}', med('I', D31, dep), '#,##0', True); put(f'N{r}', avg(D31, dep), '0.00')
    for i in range(6): r = 60 + i; put(f'G{r}', f'=Lists!A{4 + i}'); dep_row(r, f'$G{r}'); put(f'O{r}', f'=K{r}-ROW()/10000000')
    T('G32', 'Department'); T('H32', 'Turnover')
    for i in range(6):
        k = f'MATCH(LARGE($O$60:$O$65,{i + 1}),$O$60:$O$65,0)'
        for c, nf in zip('GHIJKLMN', (None, None, None, None, f1, f1, '#,##0', '0.00')): put(f'{c}{46 + i}', f'=INDEX({c}$60:{c}$65,{k})', nf)
        put(f'G{33 + i}', f'=G{46 + i}'); put(f'H{33 + i}', f'=K{46 + i}', f1)
    M.write('G52', 'Whole company', F(bold=True)); M.write('P52', '*', F()); dep_row(52, '$P$52')
    for c, h in zip('MNPQSTU', ('Reason', 'People', 'Years worked', 'People', 'Reason', 'People', 'Sort key')): T(f'{c}32', h)
    for i in range(8):
        r = 33 + i; put(f'S{r}', f'=Lists!H{4 + i}'); put(f'T{r}', '=' + left(J1, D31, x=f',{CD("H")},$S{r}')); put(f'U{r}', f'=T{r}-ROW()/1000')
        k = f'MATCH(LARGE($U$33:$U$40,{i + 1}),$U$33:$U$40,0)'; put(f'M{r}', f'=INDEX($S$33:$S$40,{k})'); put(f'N{r}', f'=INDEX($T$33:$T$40,{k})')
    for i, (n, a, z) in enumerate((('Under 1', 0, 1), ('1 to 2', 1, 2), ('2 to 3', 2, 3), ('3 to 5', 3, 5), ('Over 5', 5, 99))): M.write(f'P{33 + i}', n, F()); put(f'Q{33 + i}', '=' + left(J1, D31, x=f',{CD("N")},">={a}",{CD("N")},"<{z}"'))
    for c, h in zip('ABCDE', ('Middle pay by level', 'Women', 'Men', 'Women (n)', 'Men (n)')): T(f'{c}96', h)
    for i in range(4):
        r = 97 + i; put(f'A{r}', f'=Lists!F{4 + i}')
        for c, n, s in (('B', 'D', 'Woman'), ('C', 'E', 'Man')):
            put(f'{n}{r}', '=' + at(D31, x=f',{CD("D")},$A{r},{CD("E")},"{s}"')); x = f'*({CD("D")}=$A{r})*({CD("E")}="{s}")'
            put(f'{c}{r}', f'=IF({n}{r}<3,NA(),MEDIAN(IF({here_(D31, "$B$3")}{x},{CD("I")})))', '#,##0', True)
    T('A103', 'Findings for the whole company'); T('B103', 'Text')
    M.set_column('W:Z', 13, F()); a4, z4 = 'DATE(2022,1,1)', 'DATE(2025,12,31)'; al = lambda x='': left(a4, z4, '"*"', x)
    # turnover for each department over four years = leavers / average staff / 4
    T('W59', 'Four-year turnover'); T('X59', 'Left for pay')
    for i in range(6): r = 60 + i; put(f'W{r}', f'={left(a4, z4, f"$G{r}")}/AVERAGE({",".join(at(f"DATE({y},12,31)", f"$G{r}") for y in range(2021, 2026))})/4', f1)
    ty = lambda y: f'{left(f"DATE({y},1,1)", f"DATE({y},12,31)", chr(34) + "*" + chr(34))}/AVERAGE({at(f"DATE({y - 1},12,31)", chr(34) + "*" + chr(34))},{at(f"DATE({y},12,31)", chr(34) + "*" + chr(34))})'
    for i, y in enumerate(YEARS): put(f'Y{60 + i}', y); put(f'Z{60 + i}', '=' + ty(y), f1)
    T('Y59', 'Year'); T('Z59', 'Company turnover')
    reason = lambda x: f',{CD("H")},"{x}"'
    fs = [('="Turnover was highest in "&INDEX(Y60:Y63,MATCH(MAX(Z60:Z63),Z60:Z63,0))&"."', '="It was "&TEXT(MAX(Z60:Z63),"0%")&" that year, against "&TEXT(Z63,"0%")&" in 2025."'),
          ('=INDEX(G60:G65,MATCH(MAX(W60:W65),W60:W65,0))&" has the highest turnover."', '="About "&TEXT(MAX(W60:W65),"0%")&" leave each year. The lowest is "&INDEX(G60:G65,MATCH(MIN(W60:W65),W60:W65,0))&", at "&TEXT(MIN(W60:W65),"0%")&"."'),
          ('Most people who leave do so early.', f'=TEXT({al("," + CD("N") + "," + chr(34) + "<2" + chr(34))}/{al()},"0%")&" of those who left had worked here for less than two years."'),
          ('Pay is the reason given most often.', f'=TEXT({al(reason(WHY[0]))}/{al()},"0%")&" left for better pay, and "&TEXT({al(reason(WHY[1]))}/{al()},"0%")&" for career growth."'),
          ('Women are fewer at the top.', f'="At the end of 2025 women were "&TEXT({at(z4, chr(34) + "*" + chr(34), wom)}/{at(z4, chr(34) + "*" + chr(34))},"0%")&" of staff but "&TEXT({at(z4, chr(34) + "*" + chr(34), wom + mgr)}/{at(z4, chr(34) + "*" + chr(34), mgr)},"0%")&" of managers."')]
    for i, (t, v) in enumerate(fs): put(f'A{104 + i}', t); put(f'B{104 + i}', v)
    M.write('A110', 'Entered twice', F()); put('B110', f'=COUNTIF({CD("K")},"Entered twice")'); M.write('A111', 'Names not recognised', F()); put('B111', f'=COUNTIF({CD("C")},"CHECK")+COUNTIF({CD("D")},"CHECK")+COUNTIF({CD("H")},"CHECK")')

    # ---------- the other sheets ----------
    df = frame(cache, [c[0] for c in COLS], len(messy))
    pivots = [{'title': 'People who left, by department and year', 'at': 'A8', 'row': 'Department', 'col': 'Year left', 'page': 'Level', 'data': [('People', 'Counted', 'sum', 3)]},
              {'title': 'Reasons for leaving', 'at': 'I8', 'row': 'Reason', 'data': [('People ', 'Counted', 'sum', 3), ('Average years worked', 'Years worked', 'average', 2)]},
              {'title': 'Pay and survey score by level', 'at': 'M8', 'row': 'Level', 'data': [('Staff records', 'Staff ID', 'count', 3), ('Average pay', 'Monthly pay', 'average', 3), ('Highest pay', 'Monthly pay', 'max', 3)]}]
    if df is not None: df['Reason'] = df['Reason'].fillna('')
    pivot.write_sheet(b, df, pivots, BLUE)
    b.table('Clean Data', COLS, [[None] * len(COLS)] * len(messy), 'tblStaff', TEAL)
    rs = b.table('Raw Data', [('Staff no', 12, None, None), ('Dept', 22, None, None), ('Grade', 12, None, None), ('Gender', 10, None, None), ('Start date', 14, None, None), ('Leave date', 14, None, None), ('Reason for leaving', 26, None, None), ('Salary per month', 16, None, None), ('Survey score', 10, None, None)], [[None if isinstance(x, datetime) else x for x in r] for r in messy], 'tblRaw')
    for i, r in enumerate(messy, 1):
        for c in (4, 5):
            if isinstance(r[c], datetime): rs.write_datetime(i, c, r[c], F(num_format='dd/mm/yyyy'))
    l = b.sheet('Lists'); l.set_tab_color(GREY); l.hide_gridlines(2); l.write('A1', 'Correct names, drop-down choices and known misspellings. Add a misspelling here and Clean Data corrects it.', F(bold=True))
    for c, w in zip('ABCDEFGHIJK', (20, 3, 20, 20, 3, 12, 3, 24, 3, 20, 8)): l.set_column(f'{c}:{c}', w, F())
    for c, h, v in (('A', 'Department', D), ('C', 'Department as typed', list(BADD)), ('D', 'Correct department', [D[x] for x in BADD.values()]), ('F', 'Level', L), ('H', 'Reason', WHY + ['Not recorded']), ('J', 'Department choice', ['All'] + D), ('K', 'Year', YEARS)):
        l.write(f'{c}3', h, head); [l.write(f'{c}{4 + i}', x, F()) for i, x in enumerate(v)]
    diff = lambda a, c: f'=SUMPRODUCT(--NOT(EXACT({RW(a)},{CD(c)})))'
    b.notes('Cleaning Log', 'Cleaning log', [('p', 'Every row of Clean Data is a formula on the same row of Raw Data. The counts are live.'), ('head', ['Step', 'Rows', 'Problem', 'Column', 'How it was fixed'])] + [('row', [i, *x]) for i, x in enumerate((
        ('=Model!B110', 'The same person entered twice', 'Status, Counted', 'COUNTIF finds a staff number seen before. The repeat stays in view but counts as 0.'), (diff('B', 'C'), 'Department names typed in different ways', 'Department', 'TRIM removes spaces. INDEX and MATCH find the correct name, or look up the misspelling in Lists.'),
        (f'=SUMPRODUCT(--((ISTEXT({RW("E")})+ISTEXT({RW("F")}))>0))', 'Dates stored as text', 'Started, Left', 'DATE with LEFT, MID and RIGHT rebuilds a real date, day first.'), (f'=SUMPRODUCT(--ISTEXT({RW("H")}))', 'Pay stored as text', 'Monthly pay', 'SUBSTITUTE removes the naira sign and commas, and VALUE makes a number.'),
        (f'=COUNTIF({CD("H")},"Not recorded")', 'No reason for leaving', 'Reason', 'Shown as "Not recorded". It was not guessed.'), (f'=SUMPRODUCT(--({RW("I")}=""))', 'No survey score', 'Score', 'Left blank, so averages use real answers only.')), 1)], widths=(6, 8, 42, 18, 80))
    b.save()
    return df, pivots, ('Started', 'Left')


if __name__ == '__main__':
    print(len(people), 'people,', len(messy), 'rows;', sum(p[5] is None for p in people), 'still working')
    json.dump(truth, open(sys.argv[2] + '/staff-truth.json', 'w'))
    build(make, str(here.parent.parent / 'assets/excel/Staff-Report.xlsx'), sys.argv[1])
