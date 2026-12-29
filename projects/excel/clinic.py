"""Waiting times at a made-up clinic (sample data).
Usage: python clinic.py <path to recalc.py> <folder for the test's answers>"""
import json
import random
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

import pivot
from kit import *

here, R = Path(__file__).parent, random.Random(808)
# department, share of visits, middle wait in a quiet hour (minutes), minutes with staff
DEP = [('Antenatal', 15, 34, 17), ('Child health', 20, 30, 12), ('Dental', 8, 38, 26), ('Eye clinic', 9, 42, 15), ('General', 36, 36, 11), ('Laboratory', 12, 19, 8)]
DN = [d[0] for d in DEP]
HOURS = list(range(8, 17))
FLOW = dict(zip(HOURS, (22, 24, 18, 12, 8, 6, 6, 5, 3)))
WEEK = (1.42, 1.05, .98, .92, 1.0, .62)
DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
AGE = ['Under 5', '5 to 17', '18 to 39', '40 to 59', '60 and over']
visits, d = [], date(2025, 1, 2)
while d <= date(2025, 12, 31):
    if d.weekday() < 6 and (d.month, d.day) not in ((5, 1), (10, 1), (12, 25), (12, 26)):
        rain = {6: 1.08, 7: 1.22, 8: 1.3, 9: 1.28, 10: 1.12}.get(d.month, .95); n = max(3, round(R.gauss(13.2 * WEEK[d.weekday()] * rain, 2.2)))
        for _ in range(n):
            h = R.choices(HOURS, list(FLOW.values()))[0]; dep = R.choices(range(6), [x[1] for x in DEP])[0]; m = h * 60 + R.randrange(60); busy = .55 + FLOW[h] / 21 * WEEK[d.weekday()] * rain
            wait = int(max(1, DEP[dep][2] * busy * R.lognormvariate(0, .42))); left = R.random() < (.012 if wait < 60 else .05 if wait < 100 else .15)
            stay = int(max(3, R.gauss(DEP[dep][3], DEP[dep][3] * .28))); a = R.choices(range(5), (62, 38, 0, 0, 0) if dep == 1 else (0, 6, 82, 12, 0) if dep == 0 else (3, 14, 36, 28, 19))[0]
            visits.append([None, d, dep, m, None if left else m + wait, None if left else m + wait + stay, a])
    d += timedelta(days=1)
visits.sort(key=lambda r: (r[1], r[3]))
for i, r in enumerate(visits): r[0] = f'V-{i + 1:05d}'
twice = set(R.sample(range(len(visits)), 33)); wrong = set(R.sample([i for i, r in enumerate(visits) if r[4] and r[3] > 540], 11)) - twice
truth = {'visits': [[r[0], r[1].isoformat(), DN[r[2]], r[3], r[4], r[5], AGE[r[6]]] for i, r in enumerate(visits) if i not in wrong], 'twice': len(twice), 'wrong': len(wrong)}
WD = {'ANC': DN[0], 'Ante-natal': DN[0], 'Children': DN[1], 'Paediatrics': DN[1], 'Dentist': DN[2], 'Eye': DN[3], 'Eyes': DN[3], 'GOPD': DN[4], 'General OPD': DN[4], 'Lab': DN[5], 'Lab.': DN[5]}
YEARS = [(0, 4), (5, 17), (18, 39), (40, 59), (60, 86)]


def typed_time(m):
    if m is None: return None
    h, q = divmod(m, 60); x = R.random()
    return time(h, q) if x < .62 else f'{h:02d}:{q:02d}' if x < .8 else f'{h}.{q:02d}' if x < .9 else f'{(h - 1) % 12 + 1}:{q:02d} {"AM" if h < 12 else "PM"}'


messy = []
for i, r in enumerate(visits):
    seen = r[3] - R.randint(5, 50) if i in wrong else r[4]
    q = [r[0] if R.random() > .05 else r[0].lower(), typed_date(r[1], R), typed_name(DN[r[2]], WD, R), typed_time(r[3]), typed_time(seen), typed_time(r[5]), R.randint(*YEARS[r[6]])]
    messy.append(q)
    if i in twice: messy.append(list(q))
N = len(messy) + 1
CD = lambda c: f"'Clean Data'!${c}$2:${c}${N}"
RW = lambda c: f"'Raw Data'!${c}$2:${c}${N}"
tm = lambda ref: f"IF({ref}=\"\",\"\",IF(ISNUMBER({ref}),{ref},TIMEVALUE(SUBSTITUTE(TRIM({ref}),\".\",\":\"))))"
COLS = [('Raw row', 8, None, '=ROW()'), ('Visit', 11, None, "=UPPER(TRIM('Raw Data'!A{r}))"), ('Date', 12, 'dd mmm yyyy', '=' + clean_date("'Raw Data'!B{r}")), ('Month', 9, None, '=TEXT(MONTH(C{r}),"00")&" "&INDEX(Lists!$E$4:$E$15,MONTH(C{r}))'), ('Day', 7, None, '=INDEX(Lists!$F$4:$F$10,WEEKDAY(C{r},2))'), ('Department', 15, None, '=' + clean_name("'Raw Data'!C{r}", 'Lists!$A$4:$A$9', f'Lists!$B$4:$B${3 + len(WD)}', f'Lists!$C$4:$C${3 + len(WD)}')),
        ('Arrived', 9, 'hh:mm', '=' + tm("'Raw Data'!D{r}")), ('Seen', 9, 'hh:mm', '=' + tm("'Raw Data'!E{r}")), ('Left', 9, 'hh:mm', '=' + tm("'Raw Data'!F{r}")), ('Hour', 7, '0', '=INT(ROUND(G{r}*1440,0)/60)'), ('Status', 15, None, '=IF(COUNTIF(B$2:B{r},B{r})>1,"Entered twice",IF(H{r}="","Left unseen",IF(H{r}<G{r},"Check times","Seen")))'),
        ('Wait (minutes)', 9, '0', '=IF(K{r}="Seen",ROUND((H{r}-G{r})*1440,0),"")'), ('With staff (minutes)', 9, '0', '=IF(K{r}="Seen",ROUND((I{r}-H{r})*1440,0),"")'), ('Counted', 9, '0', '=IF(OR(K{r}="Seen",K{r}="Left unseen"),1,0)'), ('In time', 8, '0', '=IF(L{r}="",0,IF(L{r}<=Lists!$K$4,1,0))'), ('Age group', 12, None, "=LOOKUP('Raw Data'!G{r},Lists!$H$4:$H$8,Lists!$G$4:$G$8)")]


def make(path, cache):
    b = Book(path, 'Clinic waiting times 2025 (sample data)', cache); F = b.fmt
    ws = b.dashboard('Clinic waiting times 2025', 'SAMPLE DATA: a made-up clinic. When is it busiest, and how long do people wait?', 78); ws.set_row_pixels(3, 10)
    pd_ = b.picker(4, 0, 'Clinic', 'All', '=Lists!$L$4:$L$10', tip='One department, or All'); pm = b.picker(4, 2, 'Month', 'All', '=Lists!$M$4:$M$16', tip='One month of 2025, or All'); ws.set_row_pixels(5, 10); tr = lambda c: f'=Model!${c}$24:${c}$35'
    b.kpi(6, 0, 'Middle waiting time', '=Model!B7', '0" min"', '="Half waited longer than this"', tr('C'), TEAL)
    b.kpi(6, 1, 'Seen within target', '=Model!B8', '0%', '="Target: "&Lists!K4&" minutes or less"', tr('D'), BLUE)
    b.kpi(6, 2, 'Longest waits', '=Model!B9', '0" min"', '="1 in 10 waited this long or more"', tr('E'), PINK)
    b.kpi(6, 3, 'Visits', '=Model!B10', '#,##0', '=TEXT(Model!B11,"0")&" on an average open day"', tr('B'), AMBER, 'column')
    b.kpi(6, 4, 'Left without being seen', '=Model!B12', '0.0%', '=Model!B13&" people"', tr('F'), PINK, 'column')
    b.kpi(6, 5, 'Middle time with staff', '=Model!B14', '0" min"', '="After the wait"', tr('G'), GREY)
    ws.set_row_pixels(10, 12)
    b.strip(11, '="The busiest time is "&Model!B16&" at "&Model!B17&":00, with "&TEXT(Model!B15,"0.0")&" arrivals in the hour. People who came before 11:00 waited "&TEXT(Model!B18,"0")&" minutes, and those who came from 13:00 waited "&TEXT(Model!B19,"0")&"."'); ws.set_row_pixels(12, 12)
    off = {'visible': False, 'major_gridlines': {'visible': False}}; ink = {'num_font': {'name': FONT, 'size': 9, 'color': INK}}; names = {'reverse': True, 'major_gridlines': {'visible': False}, **ink}
    b.panel(13, 23, 0, 3, 'When do people arrive?', 'Average number of arrivals in each hour. A darker cell means a busier hour.')
    hs = [(3, 3), (4, 5), (6, 6), (7, 7), (8, 9), (10, 10), (11, 11), (12, 13), (14, 15)]
    b.grid(15, 6, [(1, 2, 'Day', lambda i: f'=Model!$A${40 + i}', dict(bold=True))] + [(a, z, f'{HOURS[j]:02d}:00', (lambda j: lambda i: f'=Model!${"BCDEFGHIJ"[j]}${40 + i}')(j), dict(num_format='0.0', align='center')) for j, (a, z) in enumerate(hs)])
    for a, z in hs:
        ref = xl_rowcol_to_cell(16, a, False, True)
        for t, bg, fg in ((.8, '#0B5A6B', '#FFFFFF'), (.6, '#2E8CA0', '#FFFFFF'), (.4, '#86C3CF', INK), (.2, '#C4E3E8', INK), (-1, '#EAF5F7', INK)): ws.conditional_format(16, a, 21, z, {'type': 'formula', 'criteria': f'={ref}>={t}*Model!$B$15', 'stop_if_true': True, 'format': b.wb.add_format({'bg_color': bg, 'font_color': fg})})
    for r in range(16, 22): ws.set_row_pixels(r, 36)
    _, _, w = b.panel(13, 23, 4, 5, 'How long do people wait?', 'Number of patients by waiting time, in minutes')
    ch = b.chart('column'); ch.add_series({'categories': '=Model!$M$40:$M$45', 'values': '=Model!$N$40:$N$45', 'gap': 30, 'data_labels': label(num_format='#,##0'), 'points': [{'fill': {'color': c}} for c in (TEAL, TEAL, TEAL, AMBER, AMBER, PINK)]}); b.place(ch, 15, 4, w, 258, legend=False, alt='Column chart of patients by waiting time', x=ink, y=off); ws.set_row_pixels(24, 14)
    _, _, w = b.panel(25, 40, 0, 2, 'Waiting time by hour of arrival', 'Middle wait in minutes, for patients who arrived in that hour')
    ch = b.chart('column'); ch.add_series({'categories': '=Model!$B$49:$J$49', 'values': '=Model!$B$50:$J$50', 'fill': {'color': TEAL}, 'gap': 40, 'data_labels': label(num_format='0')}); b.place(ch, 27, 0, w, 272, legend=False, alt='Column chart of middle waiting time by hour of arrival', x=ink, y=off)
    _, _, w = b.panel(25, 40, 3, 5, 'Do busier months mean longer waits?', 'Visits on an average open day, and the middle wait in minutes, month by month')
    for c, colour, kind, at, al in (('H', AMBER, 'column', 27, 'visits a day'), ('C', TEAL, 'line', 34, 'middle wait')):
        ch = b.chart(kind); ch.add_series({'categories': tr('A'), 'values': tr(c), 'name': 'Visits a day' if c == 'H' else 'Middle wait (minutes)', **({'fill': {'color': colour}, 'gap': 45} if kind == 'column' else {'line': {'color': colour, 'width': 2.75}, 'marker': {'type': 'circle', 'size': 5, 'fill': {'color': colour}, 'border': {'color': CARD}}}), 'data_labels': label(num_format='0', position='outside_end' if kind == 'column' else 'above')})
        b.place(ch, at, 3, w, 136, alt=f'Chart of {al} by month', y={**off, 'min': 0})
    ws.set_row_pixels(41, 14)
    b.panel(42, 52, 0, 5, 'Department by department', 'Longest middle wait first. Follows the month you choose.'); m = lambda c: (lambda i: f'=Model!${c}${24 + i}'); I = lambda f: dict(num_format=f, align='center')
    b.grid(44, 7, [(1, 3, 'Department', m('L'), {}), (4, 6, 'Visits', m('M'), I('#,##0')), (7, 11, 'Middle wait (minutes)', m('N'), dict(num_format='0', align='left', bold=True)), (12, 14, '1 in 10 waited', m('O'), I('0" min"')), (15, 17, 'Within target', m('P'), I('0%')), (18, 20, 'With staff', m('Q'), I('0" min"')), (21, 23, 'Left unseen', m('R'), I('0.0%'))], strong=(6,)); b.bars(45, 50, 7, '#A5D8E2', 80); [ws.set_row_pixels(r, 25) for r in range(45, 52)]; ws.set_row_pixels(53, 14)
    _, _, w = b.panel(54, 69, 0, 2, 'Do long waits make people leave?', 'Share who left without being seen, by the hour they arrived')
    ch = b.chart('column'); ch.add_series({'categories': '=Model!$B$49:$J$49', 'values': '=Model!$B$51:$J$51', 'fill': {'color': PINK}, 'gap': 40, 'data_labels': label(num_format='0.0%')}); b.place(ch, 56, 0, w, 272, legend=False, alt='Column chart of the share who left unseen by hour', x=ink, y={**off, 'min': 0})
    b.panel(54, 69, 3, 5, 'What if some patients came later?', 'A simple test using your chosen clinic and month')
    for i, (t, c, nf) in enumerate((('Share of 08:00 to 10:59 arrivals moved to the afternoon', 'Lists!K5', '0%'), ('Visits moved', 'Model!B55', '#,##0'), ('Average wait now', 'Model!B56', '0.0" min"'), ('Average wait after the change', 'Model!B57', '0.0" min"'), ('Waiting saved in total', 'Model!B58', '#,##0" hours"'))): b.merge(56 + i, 13, 20, t, F(font_color=INK, bg_color=CARD, indent=1)); b.merge(56 + i, 21, 23, '=' + c, F(font_color=INK, bg_color=CARD, bold=True, num_format=nf, align='right', indent=1))
    b.words(62, 13, 23, ['It assumes the moved patients wait as long as afternoon patients do now, and nobody', 'else’s wait changes. Real results would differ, so test it for a few weeks first.', '', 'Middle means the median. Half waited less and half waited more.', '=Model!B60&" visits were entered twice and "&Model!B61&" were seen before they arrived."', 'They are marked in Clean Data and left out. Patients are shown by visit number only.'])
    b.merge(71, 1, 23, 'Sample data: the clinic and its visits are invented. By Musa Mubarak Abdulaziz, themusamubarak.name.ng', F(font_size=9, font_color=SOFT, bg_color=BG)); ws.print_area(0, 0, 71, 24)

    put, T, rank = b.model(A=34, L=16, M=14); f0, f1 = '#,##0', '0.0%'; M = b.sheet('Model'); M.set_column('T:AC', 13, F())
    dp, mo = f'{CD("F")},$B$4', f'{CD("D")},$B$5'; ok = f'{CD("N")},1'
    pick = lambda *x: '(' + ')*('.join((f'{CD("K")}="Seen"', *x)) + ')'; D_, M_ = f'(($B$4="*")+({CD("F")}=$B$4))>0', f'(($B$5="*")+({CD("D")}=$B$5))>0'
    def stat(cell, how, *x, col='L'): put(cell, f'=IFERROR({how.format(f"IF({pick(*x)},{CD(col)})")},NA())', '0.0', True)
    MED, P90 = 'MEDIAN({})', 'PERCENTILE({},0.9)'; seen = lambda x: f'COUNTIFS({CD("K")},"Seen",{x})'
    gone = lambda x: f'=IFERROR(COUNTIFS({CD("K")},"Left unseen",{x})/COUNTIFS({ok},{x}),0)'; intime = lambda x: f'=IFERROR(SUMIFS({CD("O")},{x})/{seen(x)},0)'; sel = f'{dp},{mo}'
    for r, n, v, nf in ((4, 'Department (a star means all)', f'=IF(Dashboard!{pd_}="All","*",Dashboard!{pd_})', None), (5, 'Month', f'=IF(Dashboard!{pm}="All","*",TEXT(MATCH(Dashboard!{pm},Lists!E4:E15,0),"00")&" "&Dashboard!{pm})', None), (7, 'Middle wait', None, None), (8, 'Seen within target', intime(sel), f1), (9, 'One in ten waited', None, None), (10, 'Visits', f'=COUNTIFS({ok},{sel})', f0), (11, 'Visits on an open day', '=B10/IF(B5="*",SUM(I24:I35),INDEX(I24:I35,VALUE(LEFT(B5,2))))', '0.0'), (12, 'Left unseen', gone(sel), f1), (13, 'People who left', f'=COUNTIFS({CD("K")},"Left unseen",{sel})', None), (14, 'Middle time with staff', None, None),
                        (15, 'Busiest hour, arrivals', '=MAX(B40:J45)', '0.00'), (16, 'Busiest day', '=INDEX({"Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"},INT(B20/100))', None), (17, 'Busiest time', '=TEXT(MOD(B20,100),"00")', None), (18, 'Middle wait before 11:00', None, None), (19, 'Middle wait from 13:00', None, None)):
        put(f'A{r}', n)
        if v: put(f'B{r}', v, nf)
    put('A20', 'Busiest day and hour, as one number'); put('B20', '=MIN(IF(B40:J45=B15,(ROW(B40:J45)-39)*100+B39:J39))', None, True)
    stat('B7', MED, D_, M_); stat('B9', P90, D_, M_); stat('B14', MED, D_, M_, col='M'); stat('B18', MED, D_, M_, f'{CD("J")}<11'); stat('B19', MED, D_, M_, f'{CD("J")}>=13')
    T('A23', 'Month', 'Visits', 'Middle wait', 'Within target', '1 in 10', 'Left unseen', 'With staff', 'Visits a day', 'Open days')
    for i in range(12):
        r = 24 + i; k = f'{i + 1:02d} {MON[i]}'; x = f'{dp},{CD("D")},"{k}"'; q = f'{CD("D")}="{k}"'; put(f'A{r}', MON[i]); put(f'B{r}', f'=COUNTIFS({ok},{x})'); stat(f'C{r}', MED, D_, q); put(f'D{r}', intime(x), f1); stat(f'E{r}', P90, D_, q); put(f'F{r}', gone(x), f1); stat(f'G{r}', MED, D_, q, col='M'); put(f'H{r}', f'=B{r}/I{r}', '0.0')
        put(f'I{r}', f'=SUMPRODUCT((FREQUENCY(IF(({q})*({CD("N")}=1),{CD("C")}),{CD("C")})>0)*1)', None, True)
    T('L23', 'Department', 'Visits', 'Middle wait', '1 in 10', 'Within target', 'With staff', 'Left unseen'); T('T23', 'Department', 'Visits', 'Middle wait', '1 in 10', 'Within target', 'With staff', 'Left unseen', 'Sort key')
    def dep(r, c, name, x, *q): put(f'{c[0]}{r}', name); put(f'{c[1]}{r}', f'=COUNTIFS({ok},{x})', f0); stat(f'{c[2]}{r}', MED, *q); stat(f'{c[3]}{r}', P90, *q); put(f'{c[4]}{r}', intime(x), f1); stat(f'{c[5]}{r}', MED, *q, col='M'); put(f'{c[6]}{r}', gone(x), f1)
    for i in range(6): r = 24 + i; dep(r, 'TUVWXYZ', f'=Lists!A{4 + i}', f'{CD("F")},$T{r},{mo}', M_, f'{CD("F")}=$T{r}'); put(f'AA{r}', f'=V{r}-ROW()/100000')
    rank(24, 6, ('AA', 24, 29), (('T', 'L', None), ('U', 'M', f0), ('V', 'N', '0.0'), ('W', 'O', '0.0'), ('X', 'P', f1), ('Y', 'Q', '0.0'), ('Z', 'R', f1))); dep(30, 'LMNOPQR', 'Whole clinic', mo, M_)
    T('A39', 'Arrivals in the hour'); T('A49', 'Hour of arrival')
    for j, h in enumerate(HOURS):
        c = 'BCDEFGHIJ'[j]; b.put(M, f'{c}39', h, F(bold=True, font_color='#FFFFFF', bg_color=HEAD)); b.put(M, f'{c}49', f'{h:02d}:00', F(bold=True, font_color='#FFFFFF', bg_color=HEAD))
        for i in range(6): put(f'{c}{40 + i}', f'=COUNTIFS({ok},{sel},{CD("E")},$A{40 + i},{CD("J")},{c}$39)/$K{40 + i}', '0.00')
        x = f'{sel},{CD("J")},{c}$39'; stat(f'{c}50', MED, D_, M_, f'{CD("J")}={c}$39'); put(f'{c}51', gone(x), f1); put(f'{c}52', f'=IFERROR(AVERAGEIFS({CD("L")},{x}),0)', '0.0'); put(f'{c}53', f'={seen(x)}')
    T('K39', 'Open days')
    for i, d_ in enumerate(DAYS): put(f'A{40 + i}', d_); put(f'K{40 + i}', f'=SUMPRODUCT((FREQUENCY(IF(({CD("E")}=$A{40 + i})*({M_})*({CD("N")}=1),{CD("C")}),{CD("C")})>0)*1)', None, True)
    for r, n in ((50, 'Middle wait'), (51, 'Left unseen'), (52, 'Average wait'), (53, 'Patients seen')): put(f'A{r}', n)
    T('M39', 'Wait', 'Patients')
    for i, (n, a, z) in enumerate((('0 to 15', 0, 15), ('16 to 30', 16, 30), ('31 to 60', 31, 60), ('61 to 90', 61, 90), ('91 to 120', 91, 120), ('Over 120', 121, 9999))): put(f'M{40 + i}', n); put(f'N{40 + i}', f'=COUNTIFS({sel},{CD("L")},">={a}",{CD("L")},"<={z}")')
    for r, n, v, nf in ((55, 'Visits moved', '=ROUND(SUM(B53:D53)*Lists!K5,0)', f0), (56, 'Average wait now', '=SUMPRODUCT(B52:J52,B53:J53)/SUM(B53:J53)', '0.0'), (57, 'Average wait after', '=B56-B55*(SUMPRODUCT(B52:D52,B53:D53)/SUM(B53:D53)-SUMPRODUCT(G52:J52,G53:J53)/SUM(G53:J53))/SUM(B53:J53)', '0.0'), (58, 'Hours saved', '=(B56-B57)*SUM(B53:J53)/60', f0), (60, 'Entered twice', f'=COUNTIF({CD("K")},"Entered twice")', None), (61, 'Seen before they arrived', f'=COUNTIF({CD("K")},"Check times")', None)): put(f'A{r}', n); put(f'B{r}', v, nf)
    df = frame(cache, [x[0] for x in COLS], len(messy))
    pivots = [{'title': 'Visits by department and day', 'at': 'A8', 'row': 'Department', 'col': 'Day', 'page': 'Month', 'data': [('Number of visits', 'Counted', 'sum', 3)]}, {'title': 'Waiting time by hour of arrival', 'at': 'J8', 'row': 'Hour', 'data': [('Visits', 'Counted', 'sum', 3), ('Average wait', 'Wait (minutes)', 'average', 2), ('Longest wait', 'Wait (minutes)', 'max', 3)]}, {'title': 'Visits by age group', 'at': 'O8', 'row': 'Age group', 'data': [('Visits ', 'Counted', 'sum', 3), ('Average wait ', 'Wait (minutes)', 'average', 2)]}]
    pivot.write_sheet(b, df, pivots, BLUE); b.table('Clean Data', COLS, [[None] * len(COLS)] * len(messy), 'tblVisits', TEAL)
    b.raw([('Visit no', 12), ('Date', 14), ('Department', 16), ('Time in', 11), ('Time seen', 11), ('Time out', 11), ('Age', 8)], messy)
    b.lists('Correct names and choices. Change the blue cells to test another target or another share of patients.', [('A', 15, 'Department', DN, None), ('B', 18, 'Department as typed', list(WD), None), ('C', 18, 'Correct department', list(WD.values()), None), ('E', 8, 'Month', MON, None), ('F', 8, 'Day', DAYS + ['Sun'], None), ('G', 13, 'Age group', AGE, None), ('H', 10, 'From this age', [y[0] for y in YEARS], None), ('J', 40, 'Setting', ['Target wait (minutes)', 'Share of morning patients to move'], None), ('K', 10, 'Value', [], None), ('L', 16, 'Department choice', ['All'] + DN, None), ('M', 12, 'Month choice', ['All'] + MON, None)])
    L_ = b.sheet('Lists'); L_.write('K4', 60, F(font_color='#0000FF')); L_.write('K5', .2, F(num_format='0%', font_color='#0000FF'))
    b.log([('=Model!B60', 'The same visit entered twice', 'Status', 'COUNTIF finds a visit number seen before. The repeat stays in view but is not counted.'), ('=Model!B61', 'Seen before they arrived', 'Status', 'Marked "Check times" and not counted, because the right time is not known.'), (f'=COUNTIF({CD("K")},"Left unseen")', 'No time seen', 'Status', 'These patients left without being seen. They count as visits but have no waiting time.'), (f'=SUMPRODUCT(--NOT(EXACT({RW("C")},{CD("F")})))', 'Departments typed in different ways', 'Department', 'TRIM removes spaces. INDEX and MATCH find the correct name, or look up the short form in Lists.'), (f'=SUMPRODUCT(--ISTEXT({RW("B")}))', 'Dates stored as text', 'Date', 'DATE with LEFT, MID and RIGHT rebuilds a real date, day first.'), (f'=SUMPRODUCT(--((ISTEXT({RW("D")})+ISTEXT({RW("E")})+ISTEXT({RW("F")}))>0))', 'Times stored as text, such as 9.15 or 9:15 AM', 'Arrived, Seen, Left', 'SUBSTITUTE changes the dot to a colon and TIMEVALUE makes a real time.')])
    b.save(); return df, pivots, ('Date',)


if __name__ == '__main__':
    print(len(visits), 'visits,', len(messy), 'rows'); json.dump(truth, open(sys.argv[2] + '/clinic-truth.json', 'w'))
    build(make, str(here.parent.parent / 'assets/excel/Clinic-Waiting-Times.xlsx'), sys.argv[1])
