"""Monitoring tracker of a made-up NGO project (sample data).
Usage: python project.py <path to recalc.py> <folder for the test's answers>"""
import json
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pivot
from kit import *

here = Path(__file__).parent
random.seed(2026)
STATES = ['Adamawa', 'Borno', 'Yobe']
# activity, target for the whole project, average people per report, share of women, how well it is going in each state
ACTS = [('People trained in farming', 9000, 34, .47, (1.02, .95, .97)), ('People given seed kits', 12000, 52, .44, (1.05, .84, 1.0)), ('People in savings groups', 6000, 24, .71, (1.08, .98, 1.04)),
        ('Young people trained in a trade', 2400, 16, .38, (.86, .55, .72)), ('Start-up grants paid', 1500, 10, .52, (.8, .48, .66)), ('People at nutrition sessions', 15000, 46, .83, (1.12, 1.03, .93))]
NAMES = [a[0] for a in ACTS]
SHARE = (.34, .38, .28)
Q = [f'{y} Q{q}' for y in (2025, 2026) for q in (1, 2, 3, 4)]
CURVE = {0: (.04, .12, .16, .13, .14, .17, .14, .10), 1: (.02, .20, .20, .08, .06, .24, .15, .05), 2: (.05, .10, .13, .15, .16, .16, .14, .11), 3: (0, .06, .12, .16, .18, .18, .17, .13), 4: (0, .02, .08, .14, .19, .21, .20, .16), 5: (.05, .12, .14, .14, .14, .14, .14, .13)}
LAST = 7                      # quarters with data: up to 2026 Q3
plan = {(a, s): [round(ACTS[a][1] * SHARE[s] * x / 10) * 10 for x in CURVE[a]] for a in range(6) for s in range(3)}
LINES = [('Staff', 96e6, (1, 1, 1, 1, 1, 1, 1, 1), 1.01), ('Seeds and grants', 142e6, CURVE[1], .86), ('Training', 58e6, CURVE[0], .97), ('Transport', 34e6, (1, 1.2, 1.2, 1, 1, 1.2, 1.2, 1), 1.17), ('Monitoring', 20e6, (2, 1, 1, 1, 2, 1, 1, 2), .92)]
budget = {(l, s): [round(b * SHARE[s] * x / sum(c), -4) for x in c] for l, (n, b, c, _) in enumerate(LINES) for s in range(3)}
qdays = lambda q: ((d := date(2025 + q // 4, q % 4 * 3 + 1, 1)), ((date(2025 + (q + 1) // 4, (q + 1) % 4 * 3 + 1, 1)) - d).days)
reports, spend = [], []
for (a, s), t in plan.items():
    for q in range(LAST):
        want = int(t[q] * ACTS[a][4][s] * random.uniform(.93, 1.07) * (.8 if q == 6 and s == 1 else 1))
        while want > 0:
            n = min(want, max(3, int(random.gauss(ACTS[a][2], ACTS[a][2] * .28)))); want -= n
            d0, days = qdays(q); d = d0 + timedelta(days=random.randrange(days))
            w = sum(random.random() < ACTS[a][3] for _ in range(n))
            lag = random.choice((1, 2, 2, 3, 4, 5, 6, 7)) + (random.randint(4, 20) if random.random() < (.13, .34, .2)[s] else 0)
            reports.append([None, d, s, a, w, n - w, d + timedelta(days=lag), 'Yes' if random.random() < (.93, .78, .88)[s] else 'No'])
reports.sort(key=lambda r: r[6])
for i, r in enumerate(reports, 1): r[0] = f'RPT-{i:04d}'
WORDS = {0: ('Field staff salaries', 'Office staff salaries'), 1: ('Seed kits', 'Start-up grants', 'Fertiliser'), 2: ('Hall and meals', 'Trainers', 'Training materials'), 3: ('Vehicle hire', 'Fuel', 'Repairs'), 4: ('Survey team', 'Phones for data collection', 'Field visits')}
for (l, s), t in budget.items():
    for q in range(LAST):
        k = 3 if l == 0 else random.randint(3, 6); w = [random.uniform(.6, 1.4) for _ in range(k)]; total = t[q] * LINES[l][3] * random.uniform(.92, 1.08) * (.85 if l == 1 and s == 1 else 1)
        for x in w:
            d0, days = qdays(q); spend.append([d0 + timedelta(days=random.randrange(days)), s, l, random.choice(WORDS[l]), int(round(total * x / sum(w), -2))])
spend.sort(key=lambda r: r[0])
OUT = [('Families who eat three meals a day', .34, .55, .47), ('Families with some savings', .22, .50, .43), ('Families with a second income', .29, .45, .33), ('Women who help decide how money is spent', .41, .60, .54)]
survey = []
for o, (n, a, target, mid) in enumerate(OUT):
    for s in range(3):
        for rnd, p in enumerate((a, mid)):
            asked = (410, 460, 330)[s] - rnd * random.randint(5, 30); survey.append([o, s, rnd, asked, round(asked * (p + (.04, -.05, .02)[s] + random.uniform(-.015, .015)))])
truth = {'plan': [[a, s, t] for (a, s), t in plan.items()], 'budget': [[l, s, t] for (l, s), t in budget.items()], 'reports': [[r[0], r[1].isoformat(), *r[2:6], r[6].isoformat(), r[7]] for r in reports],
         'spend': [[r[0].isoformat(), *r[1:]] for r in spend], 'survey': survey, 'names': NAMES, 'lines': [x[0] for x in LINES]}

BADSTATE = {'Bornu': 'Borno', 'Borno state': 'Borno', 'Adamwa': 'Adamawa', 'ADM': 'Adamawa', 'Yobe State': 'Yobe', 'Yobbe': 'Yobe'}
BADACT = {'Farming training': 0, 'Farmer training': 0, 'Seed kit': 1, 'Seeds distribution': 1, 'Savings group': 2, 'VSLA members': 2, 'Vocational training': 3, 'Youth trade training': 3, 'Grants': 4, 'Startup grant': 4, 'Nutrition session': 5, 'Nutrition talk': 5}


def typed_date(d):
    x = random.random()
    return datetime(d.year, d.month, d.day) if x < .62 else d.strftime('%d/%m/%Y') if x < .84 else d.strftime('%Y-%m-%d') if x < .94 else d.strftime('%d %b %Y')


def typed_name(s, known):
    x = random.random()
    return s if x < .78 else random.choice([f' {s}', f'{s} ', s.upper(), s.lower()]) if x < .9 or not known else random.choice(known)


messy, twice, tests = [], set(random.sample(range(len(reports)), 31)), 0
for i, (no, d, s, a, w, m, sent, ok) in enumerate(reports):
    r = [no if random.random() > .06 else no.lower().replace('-', ' - ', 1) if random.random() < .5 else f' {no}', typed_date(d), typed_name(STATES[s], [k for k, v in BADSTATE.items() if v == STATES[s]]), typed_name(NAMES[a], [k for k, v in BADACT.items() if v == a]),
         w if random.random() > .07 else f'{w} women', m if random.random() > .07 else f'{m} men', typed_date(sent), ok if random.random() > .25 else {'Yes': random.choice(('Y', 'yes ', 'YES')), 'No': random.choice(('N', 'no', None))}[ok]]
    messy.append(r)
    if i in twice: messy.append(list(r))
    if i % 211 == 100:
        messy.append([f'TEST-{i}', typed_date(d), STATES[s], NAMES[a], 999, 999, typed_date(sent), 'No']); tests += 1
truth['twice'], truth['tests'] = len(twice), tests
N, NS, NU = len(messy) + 1, len(spend) + 1, len(survey) + 1
CD = lambda c: f"'Clean Data'!${c}$2:${c}${N}"
SP = lambda c: f'Spending!${c}$2:${c}${NS}'
SV = lambda c: f'Surveys!${c}$2:${c}${NU}'
num = lambda ref, w: f'IF(TRIM({ref})="",0,VALUE(TRIM(SUBSTITUTE({ref},"{w}",""))))'
nb, na = len(BADSTATE), len(BADACT)
no_ = "SUBSTITUTE(UPPER(TRIM('Raw Data'!A{r}))," + '" ","")'
COLS = [('Raw row', 8, None, '=ROW()'), ('Report', 12, None, '=' + no_), ('Date', 12, 'dd mmm yyyy', '=' + clean_date("'Raw Data'!B{r}")), ('Quarter', 10, None, '=YEAR(C{r})&" Q"&ROUNDUP(MONTH(C{r})/3,0)'),
        ('State', 12, None, '=' + clean_name("'Raw Data'!C{r}", 'Lists!$A$4:$A$6', f'Lists!$E$4:$E${3 + nb}', f'Lists!$F$4:$F${3 + nb}')), ('Activity', 32, None, '=' + clean_name("'Raw Data'!D{r}", 'Lists!$B$4:$B$9', f'Lists!$H$4:$H${3 + na}', f'Lists!$I$4:$I${3 + na}')),
        ('Women', 9, '#,##0', '=' + num("'Raw Data'!E{r}", 'women')), ('Men', 9, '#,##0', '=' + num("'Raw Data'!F{r}", 'men')), ('People', 9, '#,##0', '=G{r}+H{r}'), ('Sent on', 12, 'dd mmm yyyy', '=' + clean_date("'Raw Data'!G{r}")),
        ('Days to send', 9, '0', '=J{r}-C{r}'), ('Checked', 10, None, "=IF(UPPER(LEFT(TRIM('Raw Data'!H{r}),1))=\"Y\",\"Yes\",\"No\")"),
        ('Status', 13, None, '=IF(LEFT(B{r},4)="TEST","Test",IF(COUNTIF(B$2:B{r},B{r})>1,"Sent twice","Counted"))'), ('Counted people', 11, '#,##0', '=IF(M{r}="Counted",I{r},0)'), ('Quarter number', 9, '0', '=(YEAR(C{r})-2025)*4+ROUNDUP(MONTH(C{r})/3,0)')]


def make(path, cache):
    b = Book(path, 'Project monitoring tracker (sample data)', cache); F = b.fmt
    ws = b.dashboard('Project monitoring tracker', 'SAMPLE DATA: a made-up two-year livelihoods project in north-east Nigeria. Targets, people reached, spending and results.', 77, ('Pivot Tables', 'Clean Data', 'Raw Data', 'Targets and Budget', 'Spending', 'Surveys', 'Model', 'Lists'))
    MN = '₦#,##0.0,,"m"'
    ws.set_row_pixels(3, 10)
    ps = b.picker(4, 0, 'State', 'All', '=Lists!$K$4:$K$7', tip='One state, or All')
    pq = b.picker(4, 2, 'Up to', '2026 Q3', '=Lists!$C$4:$C$10', tip='Figures run from the start of the project to the end of this quarter')
    pa = b.picker(4, 4, 'Activity', 'Young people trained in a trade', '=Lists!$B$4:$B$9', tip='Changes the "Target against people reached" chart')
    ws.set_row_pixels(5, 10)
    tr = lambda c: f'=Model!${c}$28:${c}$34'
    b.kpi(6, 0, 'Activities on track', '=Model!B16', '0" of 6"', '=Model!B17&" to watch, "&Model!B18&" behind"', tr('G'), TEAL, 'column')
    b.kpi(6, 1, 'Women and girls', '=Model!B19', '0%', '="of "&TEXT(Model!B20,"#,##0")&" people counted"', tr('H'), VIOLET)
    b.kpi(6, 2, 'Money spent', '=Model!B21', MN, '=TEXT(Model!B21/Model!B22,"0%")&" of the plan to date"', tr('I'), AMBER, 'column')
    b.kpi(6, 3, 'Time used', '=Model!B3/8', '0%', '=TEXT(Model!B21/Model!B23,"0%")&" of the full budget used"', tr('E'), GREY)
    b.kpi(6, 4, 'Reports sent on time', '=Model!B24', '0%', '="Within 7 days of the activity"', tr('J'), BLUE)
    b.kpi(6, 5, 'Reports checked', '=Model!B25', '0%', '="By a second member of staff"', tr('K'), PINK)
    ws.set_row_pixels(10, 12)
    b.strip(11, '=IF(Model!B4="*","All three states",Model!B5)&", up to "&Model!B2&": "&Model!B16&" of 6 activities are on track. "&IF(Model!P12<0.9,"Furthest behind: "&LOWER(Model!M12)&IF(Model!B4="*"," in "&Model!N12,"")&", at "&TEXT(Model!P12,"0%")&" of the target to date.","Nothing is behind its target.")')
    ws.set_row_pixels(12, 12)

    b.panel(13, 22, 0, 5, 'Progress on each activity', 'On track: at least 90% of the target to date. Watch: 70% to 89%. Behind: below 70%.')
    P, I = dict(num_format='0%', align='right'), dict(num_format='#,##0', align='right')
    m = lambda c: (lambda i: f'=Model!${c}${8 + i}')
    b.grid(15, 6, [(1, 5, 'Activity', m('F'), {}), (6, 8, 'Target to date', m('G'), I), (9, 10, 'People reached', m('H'), dict(num_format='#,##0', align='center', bold=True)), (11, 15, 'Share of target', m('I'), dict(num_format='0%', align='left', font_color=INK, bold=True)), (16, 17, 'Women', m('J'), P), (18, 19, 'Whole project', m('K'), I), (20, 21, 'Done', m('L'), P), (22, 23, 'Status', lambda i: f'=IF(Model!$I${8 + i}>=0.9,"On track",IF(Model!$I${8 + i}>=0.7,"Watch","Behind"))', dict(bold=True, align='center'))])
    ws.conditional_format(16, 11, 21, 11, {'type': 'data_bar', 'bar_solid': True, 'bar_color': '#A9CBEA', 'min_type': 'num', 'min_value': 0, 'max_type': 'num', 'max_value': 1.25, 'data_bar_2010': True, 'bar_border_color': '#A9CBEA'})
    b.colour(16, 21, 22, (('==', '"On track"', GOOD), ('==', '"Watch"', WARN), ('==', '"Behind"', BAD)))
    for r in range(16, 22): ws.set_row_pixels(r, 26)
    ws.set_row_pixels(23, 14)

    _, _, w = b.panel(24, 39, 0, 2, '=Dashboard!' + pa + '&": target against people reached"', 'Running totals. The target line runs to the end of the project.')
    ch = b.chart('line')
    ch.add_series({'categories': '=Model!$A$28:$A$35', 'values': '=Model!$B$28:$B$35', 'name': 'Target', 'line': {'color': GREY, 'width': 2.25, 'dash_type': 'dash'}})
    ch.add_series({'categories': '=Model!$A$28:$A$35', 'values': '=Model!$C$28:$C$35', 'name': 'People reached', 'line': {'color': TEAL, 'width': 3}, 'marker': {'type': 'circle', 'size': 6, 'fill': {'color': TEAL}, 'border': {'color': CARD}}})
    b.place(ch, 26, 0, w, 272, alt='Line chart of the running target and people reached', y={'num_format': '#,##0', 'min': 0})
    _, _, w = b.panel(24, 39, 3, 5, '="Spending against plan, up to "&Model!B2', 'Millions of naira')
    ch = b.chart('bar')
    for c, colour, n in (('B', '#C3CEDC', 'Plan to date'), ('C', AMBER, 'Spent')):
        ch.add_series({'categories': '=Model!$A$39:$A$43', 'values': f'=Model!${c}$39:${c}$43', 'name': n, 'fill': {'color': colour}, 'gap': 45, 'overlap': 0, 'data_labels': label(num_format='#,##0.0,,"m"')})
    b.place(ch, 26, 3, w, 272, alt='Bar chart of planned and actual spending by budget line', x={'visible': False, 'major_gridlines': {'visible': False}}, y={'reverse': True, 'major_gridlines': {'visible': False}, 'num_font': {'name': FONT, 'size': 9, 'color': INK}})
    ws.set_row_pixels(40, 14)

    b.panel(41, 50, 0, 2, 'Share of target by state', 'Each state against its own target to date')
    b.grid(43, 6, [(1, 6, 'Activity', lambda i: f'=Model!$F${8 + i}', {}), (7, 8, 'Adamawa', lambda i: f'=Model!$B${47 + i}', dict(num_format='0%', align='center', bold=True)), (9, 10, 'Borno', lambda i: f'=Model!$C${47 + i}', dict(num_format='0%', align='center', bold=True)), (11, 11, 'Yobe', lambda i: f'=Model!$D${47 + i}', dict(num_format='0%', align='center', bold=True))])
    for col in (7, 9, 11):
        for how, v, bg, fg in (('<', .7, '#F8D3DF', BAD), ('<', .9, '#FCE8C4', WARN), ('>=', .9, '#D0ECE3', GOOD)): ws.conditional_format(44, col, 49, col + (col < 11), {'type': 'cell', 'criteria': how, 'value': v, 'stop_if_true': True, 'format': b.wb.add_format({'bg_color': bg, 'font_color': fg})}) if col == 11 else ws.conditional_format(44, col, 49, col + 1, {'type': 'formula', 'criteria': f'=${"HJ"[col == 9]}45{how}{v}', 'stop_if_true': True, 'format': b.wb.add_format({'bg_color': bg, 'font_color': fg})})
    b.panel(41, 50, 3, 5, 'Look at these first', 'The five activities furthest behind their targets to date, by state')
    b.grid(43, 5, [(13, 17, 'Activity', lambda i: f'=Model!$M${12 + i}', {}), (18, 19, 'State', lambda i: f'=Model!$N${12 + i}', {}), (20, 21, 'People short', lambda i: f'=Model!$O${12 + i}', I), (22, 23, 'Share of target', lambda i: f'=Model!$P${12 + i}', dict(bold=True, **P))])
    b.colour(44, 48, 22, (('<', .7, BAD), ('<', .9, WARN)))
    for r in range(44, 50): ws.set_row_pixels(r, 24)
    ws.set_row_pixels(51, 14)

    _, _, w = b.panel(52, 66, 0, 2, 'Is life changing for families?', '=IF(Model!B3>=5,"Share of families in the start and middle surveys, with the target for 2026","The middle survey was done in early 2026, so choose 2026 Q1 or later to see it")')
    ch = b.chart('bar')
    for c, colour, n in (('B', '#C3CEDC', 'Start, January 2025'), ('C', TEAL, 'Middle, March 2026'), ('D', AMBER, 'Target')):
        ch.add_series({'categories': '=Model!$A$56:$A$59', 'values': f'=Model!${c}$56:${c}$59', 'name': n, 'fill': {'color': colour}, 'gap': 45, 'data_labels': label(num_format='0%')})
    b.place(ch, 54, 0, w, 252, alt='Bar chart of survey results against target', x={'visible': False, 'major_gridlines': {'visible': False}, 'min': 0}, y={'reverse': True, 'major_gridlines': {'visible': False}, 'num_font': {'name': FONT, 'size': 9, 'color': INK}})
    _, _, w = b.panel(52, 66, 3, 5, 'Women and men in each activity', 'Share of the people reached to date')
    ch = b.chart('bar', 'percent_stacked')
    for c, colour, n in (('B', VIOLET, 'Women'), ('C', '#C3CEDC', 'Men')):
        ch.add_series({'categories': '=Model!$A$63:$A$68', 'values': f'=Model!${c}$63:${c}$68', 'name': n, 'fill': {'color': colour}, 'gap': 45, 'data_labels': label('#FFFFFF' if c == 'B' else INK, num_format='0%', position='center')})
    b.place(ch, 54, 3, w, 252, alt='Stacked bars of women and men by activity', x={'visible': False, 'major_gridlines': {'visible': False}}, y={'reverse': True, 'major_gridlines': {'visible': False}, 'num_font': {'name': FONT, 'size': 9, 'color': INK}})
    ws.set_row_pixels(67, 14)
    b.panel(68, 75, 0, 2, 'How good is the data?', 'From the raw reports sent by field staff')
    for i in range(5): b.merge(70 + i, 1, 9, f'=Model!$A${72 + i}', F(font_color=INK, bg_color=CARD, indent=1)); b.merge(70 + i, 10, 11, f'=Model!$B${72 + i}', F(bold=True, font_color=INK, bg_color=CARD, align='right', num_format='#,##0', indent=1))
    b.panel(68, 75, 3, 5, 'How to read this')
    for i, t in enumerate(('One person can join more than one activity, so the total is not a count of different people.', 'Reports that were sent twice and test entries are left out of every figure.', 'Surveys show whether families changed. They do not prove the project caused it.', 'Targets and budgets are in the Targets and Budget sheet, and can be changed.')): b.merge(70 + i, 13, 23, t, F(font_color=INK, bg_color=CARD, indent=1, font_size=9))
    b.merge(77, 1, 23, 'Sample data: the project, reports and spending are invented. By Musa Mubarak Abdulaziz, themusamubarak.name.ng', F(font_size=9, font_color=SOFT, bg_color=BG))

    # ---------- model ----------
    M = b.sheet('Model'); M.set_tab_color(AMBER); M.hide_gridlines(2); M.set_column('A:A', 42, F()); M.set_column('B:E', 14, F()); M.set_column('F:F', 32, F()); M.set_column('G:L', 13, F()); M.set_column('M:M', 32, F()); M.set_column('N:W', 13, F())
    head = F(bold=True, font_color='#FFFFFF', bg_color=HEAD, text_wrap=True); f0, f1 = '#,##0', '0.0%'
    put = lambda c, v, nf=None: b.put(M, c, v, F(num_format=nf) if nf else F()); T = lambda c, v: M.write(c, v, head)
    M.write('A1', 'Working sheet behind the dashboard. Change the gold cells on the Dashboard, not this sheet.', F(bold=True))
    PR = "'Targets and Budget'!"
    tgt = lambda act, st, q0='$B$3': f"SUMPRODUCT(({PR}$A$5:$A$22={act})*(({st}=\"*\")+({PR}$B$5:$B$22={st})>0)*({PR}$C$3:$J$3<={q0})*{PR}$C$5:$J$22)"
    bud = lambda line, st, q0='$B$3': f"SUMPRODUCT(({PR}$A$27:$A$41={line})*(({st}=\"*\")+({PR}$B$27:$B$41={st})>0)*({PR}$C$3:$J$3<={q0})*{PR}$C$27:$J$41)"
    got = lambda act, st, q0='$B$3', col='N': f'SUMIFS({CD(col)},{CD("M")},"Counted",{CD("F")},{act},{CD("E")},{st},{CD("O")},"<="&{q0})'
    for r, n, v in ((2, 'Up to', f'=Dashboard!{pq}'), (3, 'Quarter number', '=MATCH(B2,Lists!$C$4:$C$11,0)'), (4, 'State (a star means all)', f'=IF(Dashboard!{ps}="All","*",Dashboard!{ps})'), (5, 'State shown', f'=Dashboard!{ps}'), (6, 'Activity in the chart', f'=Dashboard!{pa}')): M.write(f'A{r}', n, F()); put(f'B{r}', v)
    for c, h in zip('FGHIJKL', ('Activity', 'Target to date', 'Reached', 'Share', 'Women', 'Whole project', 'Done')): T(f'{c}7', h)
    for i in range(6):
        r = 8 + i
        put(f'F{r}', f'=Lists!B{4 + i}'); put(f'G{r}', '=' + tgt(f'F{r}', '$B$4'), f0); put(f'H{r}', '=' + got(f'F{r}', '$B$4'), f0); put(f'I{r}', f'=IF(G{r}=0,1,H{r}/G{r})', f1)
        put(f'J{r}', f'=IF(H{r}=0,0,{got(f"F{r}", "$B$4", col="G")}/H{r})', f1); put(f'K{r}', '=' + tgt(f'F{r}', '$B$4', '8'), f0); put(f'L{r}', f'=H{r}/K{r}', f1)
    base = f'COUNTIFS({CD("M")},"Counted",{CD("E")},$B$4,{CD("O")},"<="&$B$3'
    for r, n, v, nf in ((16, 'On track', '=COUNTIF(I8:I13,">=0.9")', None), (17, 'Watch', '=6-B16-B18', None), (18, 'Behind', '=COUNTIF(I8:I13,"<0.7")', None), (19, 'Women', f'={got("\"*\"", "$B$4", col="G")}/B20', f1), (20, 'People counted', '=SUM(H8:H13)', f0),
                        (21, 'Spent', '=SUM(C39:C43)', f0), (22, 'Plan to date', '=SUM(B39:B43)', f0), (23, 'Full budget', '=SUM(D39:D43)', f0), (24, 'On time', f'={base},{CD("K")},"<=7")/{base})', f1), (25, 'Checked', f'={base},{CD("L")},"Yes")/{base})', f1)): M.write(f'A{r}', n, F()); put(f'B{r}', v, nf)
    for c, h in zip('ABCDEFGHIJK', ('Quarter', 'Target', 'Reached', 'Number', 'Budget used', '', 'On track', 'Women', 'Spent', 'On time', 'Checked')):
        if h: T(f'{c}27', h)
    for i in range(8):
        r = 28 + i; put(f'A{r}', f'=Lists!C{4 + i}'); put(f'D{r}', i + 1); put(f'B{r}', '=' + tgt('$B$6', '$B$4', f'D{r}'), f0); put(f'C{r}', f'=IF(D{r}>$B$3,NA(),{got("$B$6", "$B$4", f"D{r}")})', f0)
        if i < 7:
            one = f'COUNTIFS({CD("M")},"Counted",{CD("E")},$B$4,{CD("O")},D{r}'
            put(f'G{r}', '=' + '+'.join(f'({got(f"$F${8 + a}", "$B$4", f"$D{r}")}>=0.9*{tgt(f"$F${8 + a}", "$B$4", f"$D{r}")})' for a in range(6)))
            put(f'H{r}', f'=SUMIFS({CD("G")},{CD("M")},"Counted",{CD("E")},$B$4,{CD("O")},D{r})/SUMIFS({CD("N")},{CD("E")},$B$4,{CD("O")},D{r})', f1); put(f'I{r}', f'=SUMIFS({SP("E")},{SP("B")},$B$4,{SP("F")},D{r})', f0)
            put(f'E{r}', f'=SUM(I$28:I{r})/$B$23', f1); put(f'J{r}', f'={one},{CD("K")},"<=7")/{one})', f1); put(f'K{r}', f'={one},{CD("L")},"Yes")/{one})', f1)
    for c, h in zip('ABCD', ('Budget line', 'Plan to date', 'Spent', 'Full budget')): T(f'{c}38', h)
    for i in range(5):
        r = 39 + i; put(f'A{r}', f'=Lists!D{4 + i}'); put(f'B{r}', '=' + bud(f'A{r}', '$B$4'), f0); put(f'C{r}', f'=SUMIFS({SP("E")},{SP("C")},A{r},{SP("B")},$B$4,{SP("F")},"<="&$B$3)', f0); put(f'D{r}', '=' + bud(f'A{r}', '$B$4', '8'), f0)
    for c, h in zip('ABCD', ['Share of target'] + STATES): T(f'{c}46', h)
    for c, h in zip('RSTUV', ('Activity', 'State', 'Short by', 'Share', 'Sort key')): T(f'{c}11', h)
    for i in range(6):
        r = 47 + i; put(f'A{r}', f'=F{8 + i}')
        for j, c in enumerate('BCD'):
            k = 12 + i * 3 + j; g, t = got(f'$A{r}', f'{c}$46'), tgt(f'$A{r}', f'{c}$46')
            put(f'{c}{r}', f'=IF({t}=0,1,{g}/{t})', f1)
            put(f'R{k}', f'=$A{r}'); put(f'S{k}', f'={c}$46'); put(f'T{k}', f'=MAX(0,{t}-{g})', f0); put(f'U{k}', f'={c}{r}', f1); put(f'V{k}', f'=IF(OR($B$4="*",$B$4=S{k}),U{k},9)+ROW()/10000000')
    for c, h in zip('MNOP', ('Furthest behind', 'State', 'Short by', 'Share')): T(f'{c}11', h)
    for i in range(5):
        r = 12 + i; k = f'MATCH(SMALL($V$12:$V$29,{i + 1}),$V$12:$V$29,0)'
        for c, s, nf in (('M', 'R', None), ('N', 'S', None), ('O', 'T', f0), ('P', 'U', f1)): put(f'{c}{r}', f'=INDEX(${s}$12:${s}$29,{k})', nf)
    for c, h in zip('ABCD', ('Survey result', 'Start', 'Middle', 'Target')): T(f'{c}55', h)
    for i, o in enumerate(OUT):
        r = 56 + i; put(f'A{r}', f'=Lists!M{4 + i}'); put(f'D{r}', f'=Lists!N{4 + i}', f1)
        for c, rn in (('B', 'Start'), ('C', 'Middle')):
            v = f'SUMIFS({SV("E")},{SV("A")},$A{r},{SV("B")},$B$4,{SV("C")},"{rn}")/SUMIFS({SV("D")},{SV("A")},$A{r},{SV("B")},$B$4,{SV("C")},"{rn}")'
            put(f'{c}{r}', '=' + v if c == 'B' else f'=IF($B$3>=5,{v},NA())', f1)
    for c, h in zip('ABC', ('Activity', 'Women', 'Men')): T(f'{c}62', h)
    for i in range(6): r = 63 + i; put(f'A{r}', f'=F{8 + i}'); put(f'B{r}', f'=J{8 + i}', f1); put(f'C{r}', f'=IF(H{8 + i}=0,0,1-B{r})', f1)
    T('A71', 'Problems in the raw reports'); T('B71', 'Rows')
    raw = lambda c: f"'Raw Data'!${c}$2:${c}${N}"
    probs = [('Reports sent twice', f'=COUNTIF({CD("M")},"Sent twice")'), ('Test entries', f'=COUNTIF({CD("M")},"Test")'), ('State or activity typed differently', f'=SUMPRODUCT(--((NOT(EXACT({raw("C")},{CD("E")}))+NOT(EXACT({raw("D")},{CD("F")})))>0))'), ('Dates stored as text', f'=SUMPRODUCT(--((ISTEXT({raw("B")})+ISTEXT({raw("G")}))>0))'), ('Names still not recognised', f'=COUNTIF({CD("E")},"CHECK")+COUNTIF({CD("F")},"CHECK")')]
    for i, (n, v) in enumerate(probs): M.write(f'A{72 + i}', n, F()); put(f'B{72 + i}', v, f0)

    # ---------- the other sheets ----------
    df = frame(cache, [c[0] for c in COLS], len(messy))
    pivots = [{'title': 'People reached by activity and quarter', 'at': 'A8', 'row': 'Activity', 'col': 'Quarter', 'page': 'State', 'data': [('Total people', 'Counted people', 'sum', 3)]},
              {'title': 'Reports from each state', 'at': 'K8', 'row': 'State', 'data': [('Reports', 'Report', 'count', 3), ('People ', 'Counted people', 'sum', 3), ('Average days to send', 'Days to send', 'average', 2)]},
              {'title': 'Counted and set aside', 'at': 'P8', 'row': 'Status', 'data': [('Reports ', 'Report', 'count', 3)]}]
    pivot.write_sheet(b, df, pivots, BLUE)
    b.table('Clean Data', COLS, [[None] * len(COLS)] * len(messy), 'tblReports', TEAL)
    rs = b.table('Raw Data', [('Report no', 14, None, None), ('Activity date', 14, None, None), ('State', 16, None, None), ('Activity', 34, None, None), ('Women', 12, None, None), ('Men', 12, None, None), ('Date sent', 14, None, None), ('Checked?', 10, None, None)], [[None if isinstance(x, datetime) else x for x in r] for r in messy], 'tblRaw')
    for i, r in enumerate(messy, 1):
        for c in (1, 6):
            if isinstance(r[c], datetime): rs.write_datetime(i, c, r[c], F(num_format='dd/mm/yyyy'))
    t = b.sheet('Targets and Budget'); t.set_tab_color(VIOLET); t.hide_gridlines(2); t.set_column('A:A', 34, F()); t.set_column('B:B', 12, F()); t.set_column('C:K', 13, F())
    t.write('A1', 'Targets and budget for each quarter. Change the blue figures to set a new plan.', F(bold=True)); t.write('B3', 'Quarter', F(font_color='#5B6B85')); [t.write(2, 2 + i, i + 1, F(font_color='#5B6B85')) for i in range(8)]
    for top, name, data, names in ((4, 'People to reach', plan, NAMES), (26, 'Budget (naira)', budget, [x[0] for x in LINES])):
        for c, h in enumerate([name, 'State'] + Q + ['Total']): t.write(top - 1, c, h, head)
        for i, ((a, s), v) in enumerate(data.items()):
            r = top + i; t.write(r, 0, names[a], F()); t.write(r, 1, STATES[s], F()); [t.write(r, 2 + j, x, F(num_format='#,##0', font_color='#0000FF')) for j, x in enumerate(v)]; b.put(t, (r, 10), f'=SUM(C{r + 1}:J{r + 1})', F(num_format='#,##0', bold=True))
    s_ = b.table('Spending', [('Date', 13, 'dd mmm yyyy', None), ('State', 12, None, None), ('Budget line', 20, None, None), ('Paid for', 30, None, None), ('Amount', 14, '#,##0', None), ('Quarter number', 10, '0', '=(YEAR(A{r})-2025)*4+ROUNDUP(MONTH(A{r})/3,0)')], [[None, STATES[r[1]], LINES[r[2]][0], r[3], r[4], None] for r in spend], 'tblSpending', AMBER)
    for i, r in enumerate(spend, 1): s_.write_datetime(i, 0, datetime(r[0].year, r[0].month, r[0].day), F(num_format='dd mmm yyyy'))
    b.table('Surveys', [('Question', 42, None, None), ('State', 12, None, None), ('Survey', 12, None, None), ('Families asked', 12, '#,##0', None), ('Said yes', 12, '#,##0', None), ('Share', 10, '0%', '=E{r}/D{r}')], [[OUT[o][0], STATES[s], ('Start', 'Middle')[k], n, y, None] for o, s, k, n, y in survey], 'tblSurveys', BLUE)
    l = b.sheet('Lists'); l.set_tab_color(GREY); l.hide_gridlines(2); l.write('A1', 'Correct names, drop-down choices and known misspellings. Add a misspelling here and Clean Data corrects it.', F(bold=True))
    for c, w in zip('ABCDEFGHIJKLMN', (12, 32, 12, 18, 16, 14, 3, 24, 32, 3, 12, 3, 42, 10)): l.set_column(f'{c}:{c}', w, F())
    for c, h, v in (('A', 'State', STATES), ('B', 'Activity', NAMES), ('C', 'Quarter', Q), ('D', 'Budget line', [x[0] for x in LINES]), ('E', 'State as typed', list(BADSTATE)), ('F', 'Correct state', list(BADSTATE.values())), ('H', 'Activity as typed', list(BADACT)), ('I', 'Correct activity', [NAMES[x] for x in BADACT.values()]), ('K', 'State choice', ['All'] + STATES), ('M', 'Survey question', [o[0] for o in OUT]), ('N', 'Target', [o[2] for o in OUT])):
        l.write(f'{c}3', h, head); [l.write(f'{c}{4 + i}', x, F(num_format='0%') if h == 'Target' else F()) for i, x in enumerate(v)]
    b.notes('Cleaning Log', 'Cleaning log', [('p', 'Every row of Clean Data is a formula on the same row of Raw Data. The counts are live.'), ('head', ['Step', 'Rows', 'Problem', 'Column', 'How it was fixed']),
        ('row', [1, '=Model!B72', 'The same report sent twice', 'Status', 'COUNTIF finds a report number seen before. The repeat stays in view but is not counted.']), ('row', [2, '=Model!B73', 'Test entries with 999 people', 'Status', 'Report numbers that start with TEST are marked and not counted.']),
        ('row', [3, '=Model!B74', 'States and activities typed in different ways', 'State, Activity', 'TRIM removes spaces. INDEX and MATCH find the correct name, or look up the misspelling in Lists.']), ('row', [4, '=Model!B75', 'Dates stored as text', 'Date, Sent on', 'DATE with LEFT, MID and RIGHT rebuilds a real date, day first.']),
        ('row', [5, f'=SUMPRODUCT(--((ISTEXT({raw("E")})+ISTEXT({raw("F")}))>0))', 'Numbers typed with words, such as "18 women"', 'Women, Men', 'SUBSTITUTE removes the word and VALUE makes a number.']), ('row', [6, f'=SUMPRODUCT(--NOT(EXACT({raw("H")},{CD("L")})))', 'Yes and No typed in different ways', 'Checked', 'The first letter decides. A blank counts as No.'])], widths=(6, 8, 46, 18, 80))
    b.save()
    return df, pivots, ('Date', 'Sent on')


if __name__ == '__main__':
    print(len(messy), 'rows;', [f'{sum(r[4] + r[5] for r in reports if r[3] == a) / sum(sum(plan[a, s][:7]) for s in range(3)):.0%}' for a in range(6)])
    json.dump(truth, open(sys.argv[2] + '/project-truth.json', 'w'))
    build(make, str(here.parent.parent / 'assets/excel/Project-Monitoring.xlsx'), sys.argv[1])
