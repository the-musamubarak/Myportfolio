"""Student results of a made-up secondary school (sample data).
Usage: python school.py <path to recalc.py> <folder for the test's answers>"""
import json
import random
import sys
from pathlib import Path

import pivot
from kit import *

here, R = Path(__file__).parent, random.Random(313)
CL = ['JSS 1', 'JSS 2', 'JSS 3', 'SS 1', 'SS 2', 'SS 3']
SUB = [('Basic Science', 56), ('Civic Education', 64), ('Computer Studies', 61), ('English', 58), ('Hausa', 66), ('Mathematics', 49)]
SN = [s[0] for s in SUB]
TERM = ['First', 'Second', 'Third']
OPEN = (64, 60, 58)
PER = 28
students, scores, attend = [], [], []
for c in range(6):
    for i in range(PER):
        no = f'SCH-{c + 1}{i + 1:02d}'; ability = R.gauss(0, 9); care = min(.99, max(.55, R.gauss(.905 + ability * .003, .06))); lean = [R.gauss(0, 5) for _ in SUB]; students.append((no, c)); growth = R.gauss(1.4, 2.2)
        for t in range(3):
            share = min(1, max(.4, care + R.gauss(0, .035) - (.10 if R.random() < .05 else 0))); present = round(OPEN[t] * share); attend.append((no, c, t, OPEN[t], present))
            for s, (n, base) in enumerate(SUB):
                x = base + ability + lean[s] + growth * t + (share - .9) * 62 + (-5 if s == 5 and c == 3 else 0) + (2.5 if c == 5 else 0) + R.gauss(0, 4.5); x = min(97, max(12, x)); test = min(40, max(3, round(x * .4 + R.gauss(1.2, 2)))); exam = min(60, max(4, round(x * .6 + R.gauss(-1, 3)))); scores.append([no, c, s, t, test, None if R.random() < .012 else exam])
twice = set(R.sample(range(len(scores)), 41)); wrong = set(R.sample([i for i, r in enumerate(scores) if r[5]], 8)) - twice
truth = {'scores': [[r[0], CL[r[1]], SN[r[2]], TERM[r[3]], r[4], r[5]] for i, r in enumerate(scores) if i not in wrong], 'attend': [[a, CL[c], TERM[t], o, p] for a, c, t, o, p in attend], 'twice': len(twice), 'wrong': len(wrong)}
WS = {'Maths': SN[5], 'Math': SN[5], 'Mathematic': SN[5], 'English Lang.': SN[3], 'Eng': SN[3], 'Computer': SN[2], 'ICT': SN[2], 'Civic': SN[1], 'Civic Edu': SN[1], 'B. Science': SN[0], 'Basic Sci': SN[0], 'Hausa Lang.': SN[4]}
messy = []
for i, (no, c, s, t, test, exam) in enumerate(scores):
    q = [no if R.random() > .05 else no.lower() + ' ', CL[c] if (x := R.random()) < .8 else CL[c].replace(' ', '') if x < .92 else CL[c].lower(), typed_name(SN[s], WS, R), TERM[t] if (x := R.random()) < .8 else {'First': '1st', 'Second': '2nd', 'Third': '3rd'}[TERM[t]] if x < .92 else TERM[t] + ' term', test if R.random() > .08 else f'{test}/40', R.randint(61, 99) if i in wrong else ('Absent' if R.random() < .6 else None) if exam is None else exam if R.random() > .08 else f'{exam}/60']
    messy.append(q)
    if i in twice: messy.append(list(q))
R.shuffle(messy)
N, NA_, NS = len(messy) + 1, len(attend) + 1, len(students) + 3
CD = lambda c: f"'Clean Data'!${c}$2:${c}${N}"
RW = lambda c: f"'Raw Data'!${c}$2:${c}${N}"
AT = lambda c: f'Attendance!${c}$2:${c}${NA_}'
ST = lambda c: f'Students!${c}$4:${c}${NS}'
GR = [('F9', 0), ('E8', 40), ('D7', 45), ('C6', 50), ('C5', 55), ('C4', 60), ('B3', 65), ('B2', 70), ('A1', 75)]
mark = lambda ref, top: f"IF(OR(TRIM({ref})=\"\",TRIM({ref})=\"Absent\"),\"\",IF(ISNUMBER({ref}),{ref},VALUE(SUBSTITUTE({ref},\"/{top}\",\"\"))))"
COLS = [('Raw row', 8, None, '=ROW()'), ('Student', 11, None, "=UPPER(TRIM('Raw Data'!A{r}))"), ('Class', 9, None, "=SUBSTITUTE(SUBSTITUTE(UPPER(SUBSTITUTE('Raw Data'!B{r},\" \",\"\")),\"JSS\",\"JSS \"),\"SS\",IF(LEFT(UPPER('Raw Data'!B{r}),1)=\"J\",\"SS\",\"SS \"))"), ('Subject', 18, None, '=' + clean_name("'Raw Data'!C{r}", 'Lists!$A$4:$A$9', f'Lists!$C$4:$C${3 + len(WS)}', f'Lists!$D$4:$D${3 + len(WS)}')),
        ('Term', 9, None, "=IF(OR(LEFT('Raw Data'!D{r},1)=\"1\",LEFT('Raw Data'!D{r},1)=\"F\"),\"First\",IF(OR(LEFT('Raw Data'!D{r},1)=\"2\",LEFT('Raw Data'!D{r},1)=\"S\"),\"Second\",\"Third\"))"), ('Test (40)', 9, '0', '=' + mark("'Raw Data'!E{r}", 40)), ('Exam (60)', 9, '0', '=' + mark("'Raw Data'!F{r}", 60)),
        ('Status', 14, None, '=IF(COUNTIFS(B$2:B{r},B{r},D$2:D{r},D{r},E$2:E{r},E{r})>1,"Entered twice",IF(OR(F{r}="",G{r}=""),"No exam mark",IF(OR(F{r}>40,G{r}>60),"Check mark","Counted")))'), ('Score', 8, '0', '=IF(H{r}="Counted",F{r}+G{r},"")'), ('Grade', 8, None, '=IF(I{r}="","",LOOKUP(I{r},Lists!$G$4:$G$12,Lists!$F$4:$F$12))'), ('Counted', 9, '0', '=IF(H{r}="Counted",1,0)'), ('Passed', 8, '0', '=IF(I{r}="",0,IF(I{r}>=Lists!$I$4,1,0))')]


def make(path, cache):
    b = Book(path, 'Student results (sample data)', cache); F = b.fmt
    ws = b.dashboard('Student results 2025/2026', 'SAMPLE DATA: a made-up secondary school. Which students and subjects need help early?', 79, ('Pivot Tables', 'Clean Data', 'Raw Data', 'Attendance', 'Students', 'Model', 'Lists'))
    ws.set_row_pixels(3, 10)
    pc = b.picker(4, 0, 'Class', 'All', '=Lists!$K$4:$K$10', tip='One class, or All'); pt = b.picker(4, 2, 'Term', 'Third', '=Lists!$L$4:$L$6', tip='First, Second or Third'); ps = b.picker(4, 4, 'Student', students[89][0], f'=Students!$A$4:$A${NS}', tip='Shows one report card at the bottom')
    ws.set_row_pixels(5, 10); tr = lambda c: f'=Model!${c}$20:${c}$22'
    b.kpi(6, 0, 'Average score', '=Model!B7', '0.0', '=IF(Model!B5=1,"The first term of the year",TEXT(Model!B7-INDEX(Model!B20:B22,Model!B5-1),"+0.0;-0.0")&" on last term")', tr('B'), TEAL, 'column')
    b.kpi(6, 1, 'Passed', '=Model!B8', '0%', '="Scores of "&Lists!I4&" or more"', tr('C'), BLUE, 'column')
    b.kpi(6, 2, 'Students who need help', '=Model!B9', '0', '="Out of "&Model!B10&" students"', tr('D'), PINK, 'column')
    b.kpi(6, 3, 'Attendance', '=Model!B11', '0.0%', '=Model!B12&" students came less than 80%"', tr('E'), VIOLET, 'column')
    b.kpi(6, 4, 'Top grades (A1 to B3)', '=Model!B13', '0%', '="Scores of 65 or more"', tr('F'), AMBER, 'column')
    b.kpi(6, 5, 'Weakest subject', '=Model!K27', '@', '="Average score "&TEXT(Model!L27,"0.0")', tr('G'), GREY, 'column')
    ws.set_row_pixels(10, 12)
    b.strip(11, '=IF(Model!B4="*","The whole school",Model!B4)&", "&LOWER(Model!B3)&" term: "&Model!B9&" of "&Model!B10&" students need help. The weakest subject is "&IF(OR(Model!K27="English",Model!K27="Hausa"),Model!K27,LOWER(Model!K27))&". Students present less than 80% of the time average "&TEXT(Model!B14,"0")&", the rest "&TEXT(Model!B15,"0")&"."'); ws.set_row_pixels(12, 12)
    off = {'visible': False, 'major_gridlines': {'visible': False}}; ink = {'num_font': {'name': FONT, 'size': 9, 'color': INK}}; names = {'reverse': True, 'major_gridlines': {'visible': False}, **ink}
    _, _, w = b.panel(13, 28, 0, 1, 'Average score by subject', 'Weakest first')
    ch = b.chart('bar'); ch.add_series({'categories': '=Model!$K$27:$K$32', 'values': '=Model!$L$27:$L$32', 'fill': {'color': TEAL}, 'gap': 45, 'data_labels': label(num_format='0.0')}); b.place(ch, 15, 0, w, 272, legend=False, alt='Bar chart of average score by subject', x={**off, 'min': 0}, y=names)
    _, _, w = b.panel(13, 28, 2, 3, 'How the grades are spread', 'Number of results at each grade')
    ch = b.chart('column'); ch.add_series({'categories': '=Model!$A$38:$A$46', 'values': '=Model!$B$38:$B$46', 'gap': 25, 'data_labels': label(num_format='#,##0'), 'points': [{'fill': {'color': c}} for c in [BLUE] * 3 + [VIOLET] * 3 + [AMBER] * 2 + [PINK]]}); b.place(ch, 15, 2, w, 272, legend=False, alt='Column chart of the number of results at each grade', x=ink, y=off)
    _, _, w = b.panel(13, 28, 4, 5, 'Attendance and results', '="Each dot is a student. The link is "&IF(Model!B16>=0.6,"strong",IF(Model!B16>=0.3,"moderate","weak"))&" (correlation "&TEXT(Model!B16,"0.00")&")."')
    ch = b.chart('scatter'); ch.add_series({'categories': f'=Students!$H$4:$H${NS}', 'values': f'=Students!$I$4:$I${NS}', 'marker': {'type': 'circle', 'size': 5, 'fill': {'color': TEAL, 'transparency': 35}, 'border': {'none': True}}, 'trendline': {'type': 'linear', 'line': {'color': AMBER, 'width': 2}}})
    b.place(ch, 15, 4, w, 272, legend=False, alt='Scatter chart of attendance and average score', x={'num_format': '0%', 'min': .6, 'max': 1, 'major_gridlines': {'visible': False}, 'name': 'Days present', 'name_font': {'name': FONT, 'size': 9, 'color': SOFT, 'bold': False}}, y={'num_format': '0', 'min': 20, 'max': 100}); ws.set_row_pixels(29, 14)
    b.panel(30, 41, 0, 2, 'Average score, class by class', 'The whole school in the chosen term'); hs = [(4, 5), (6, 6), (7, 7), (8, 9), (10, 10), (11, 11)]
    b.grid(32, 6, [(1, 3, 'Class', lambda i: f'=Model!$A${50 + i}', {})] + [(a, z, ('Science', 'Civic', 'Computer', 'English', 'Hausa', 'Maths')[j], (lambda j: lambda i: f'=Model!${"BCDEFG"[j]}${50 + i}')(j), dict(num_format='0', align='center', bold=True)) for j, (a, z) in enumerate(hs)])
    b.heat(33, 38, hs, (('<', 49.5, '#F8D3DF', BAD), ('<', 59.5, '#FCE8C4', WARN), ('>=', 59.5, '#D0ECE3', GOOD))); [ws.set_row_pixels(r, 30) for r in range(33, 41)]; b.words(40, 1, 11, ['Red is below 50, gold is 50 to 59 and green is 60 or more.'])
    b.panel(30, 41, 3, 5, 'Students to help first', '="Average below "&Lists!I4&", or three or more subjects failed"'); m = lambda c: (lambda i: f'=Model!${c}${27 + i}'); C_ = lambda f: dict(num_format=f, align='center')
    b.grid(32, 8, [(13, 15, 'Student', m('P'), dict(bold=True)), (16, 17, 'Class', m('Q'), {}), (18, 19, 'Average', m('R'), C_('0.0')), (20, 21, 'Failed', m('S'), C_('0')), (22, 23, 'Attendance', m('T'), C_('0%'))]); b.colour(33, 40, 22, (('==', '""', INK), ('<', .8, BAD))); ws.set_row_pixels(42, 14)
    _, _, w = b.panel(43, 58, 0, 3, '="Report card: "&Model!B24&", "&Model!B25', '="Score by subject in the "&LOWER(Model!B3)&" term, next to the class average"')
    ch = b.chart('column')
    for c, colour, n in (('E', '#C9C1DD', 'Class average'), ('F', TEAL, 'Student')): ch.add_series({'categories': '=Model!$D$27:$D$32', 'values': f'=Model!${c}$27:${c}$32', 'name': n, 'fill': {'color': colour}, 'gap': 60, 'overlap': -5, 'data_labels': label(num_format='0')})
    b.place(ch, 45, 0, w, 312, alt='Column chart of one student against the class average', x=ink, y={**off, 'min': 0, 'max': 100})
    b.panel(43, 58, 4, 5, 'The student at a glance', 'Place in class counts every student with a score')
    for i, (t, c, nf) in enumerate((('Average score', 'B27', '0.0'), ('Place in class', 'B28', '@'), ('Subjects failed', 'B29', '0'), ('Attendance', 'B30', '0%'), ('Change since first term', 'B31', '+0.0;-0.0;0.0'), ('Best subject', 'B32', '@'), ('Needs help?', 'B33', '@'))): b.merge(45 + i, 17, 20, t, F(font_color=INK, bg_color=CARD, indent=1)); b.merge(45 + i, 21, 23, f'=Model!{c}', F(font_color=INK, bg_color=CARD, bold=True, num_format=nf, align='right', indent=1)); ws.set_row_pixels(45 + i, 26)
    ws.set_row_pixels(59, 14)
    _, _, w = b.panel(60, 75, 0, 2, 'Is each class improving?', 'Average score in each term')
    ch = b.chart('column')
    for c, colour, n in (('B', '#C9C1DD', 'First'), ('C', AMBER, 'Second'), ('D', TEAL, 'Third')): ch.add_series({'categories': '=Model!$A$60:$A$65', 'values': f'=Model!${c}$60:${c}$65', 'name': n + ' term', 'fill': {'color': colour}, 'gap': 60, 'overlap': -5})
    b.place(ch, 62, 0, w, 272, alt='Column chart of average score by class and term', x=ink, y={'num_format': '0', 'min': 0})
    b.panel(60, 75, 3, 5, 'How to read this', 'What was counted, and what to be careful about')
    b.words(62, 13, 23, ['A score is the class test (40 marks) plus the exam (60 marks).', 'Grades follow the WAEC scale, from A1 (75 and over) to F9 (below 40).', 'A pass here is 50, which is grade C6. Change it in Lists.', 'A missing exam mark is left out. It is not counted as zero.', 'Attendance and scores move together. That does not prove one causes the other.', 'Students are shown by number only, never by name.', '', '=Model!B68&" results were entered twice, "&Model!B69&" marks were above the maximum"', '="and "&Model!B70&" exam marks were missing. None of them is counted."'], 10)
    b.merge(78, 1, 23, 'Sample data: the school, students and scores are invented. By Musa Mubarak Abdulaziz, themusamubarak.name.ng', F(font_size=9, font_color=SOFT, bg_color=BG))

    put, T, rank = b.model(A=30, D=18, K=18, N=18); f1 = '0.0%'; tm = f'{CD("E")},$B$3'; cl = f'{CD("C")},$B$4'; av = lambda *x: f'=IFERROR(AVERAGEIFS({CD("I")},{",".join(x)}),NA())'; on = f'{CD("K")},1'
    passed = lambda x: f'=SUMIFS({CD("L")},{x})/COUNTIFS({on},{x})'; topg = lambda x: f'=COUNTIFS({CD("I")},">=65",{x})/COUNTIFS({on},{x})'; come = lambda t: f'=SUMIFS({AT("E")},{AT("C")},{t},{AT("B")},$B$4)/SUMIFS({AT("D")},{AT("C")},{t},{AT("B")},$B$4)'
    shown = f'{ST("B")},$B$4'
    for r, n, v, nf in ((3, 'Term', f'=Dashboard!{pt}', None), (4, 'Class (a star means all)', f'=IF(Dashboard!{pc}="All","*",Dashboard!{pc})', None), (5, 'Term number', '=MATCH(B3,Lists!L4:L6,0)', None), (7, 'Average score', av(tm, cl), '0.0'), (8, 'Passed', passed(f'{tm},{cl}'), f1), (9, 'Need help', f'=COUNTIFS({shown},{ST("F")},"Yes")', None), (10, 'Students', f'=COUNTIFS({shown})', None), (11, 'Attendance', come('$B$3'), f1), (12, 'Came less than 80%', f'=COUNTIFS({shown},{ST("E")},"<0.8")', None), (13, 'Top grades', topg(f'{tm},{cl}'), f1),
                        (14, 'Average if under 80%', f'=IFERROR(AVERAGEIFS({ST("C")},{shown},{ST("E")},"<0.8"),0)', '0.0'), (15, 'Average of the rest', f'=IFERROR(AVERAGEIFS({ST("C")},{shown},{ST("E")},">=0.8"),0)', '0.0')): put(f'A{r}', n); put(f'B{r}', v, nf)
    put('A16', 'Correlation'); show = f'((($B$4="*")+({ST("B")}=$B$4))>0)'; put('B16', f'=CORREL(IF({show},{ST("E")}),IF({show},{ST("C")}))', '0.00', True)
    T('A19', 'Term', 'Average', 'Passed', 'Need help', 'Attendance', 'Top grades', 'Weakest subject')
    for i, t in enumerate(TERM):
        r = 20 + i; put(f'A{r}', t); x = f'{CD("E")},$A{r},{cl}'; put(f'B{r}', av(x), '0.0'); put(f'C{r}', passed(x), f1); put(f'D{r}', f'=COUNTIFS({shown},{ST("LMN"[i])},"Yes")'); put(f'E{r}', come(f'$A{r}'), f1); put(f'F{r}', topg(x), f1); put(f'G{r}', av(f'{x},{CD("D")},$K$27'), '0.0')
    me = f'MATCH($B$24,{ST("A")},0)'; one = lambda c: f'=INDEX({ST(c)},{me})'
    for r, n, v, nf in ((24, 'Student', f'=Dashboard!{ps}', None), (25, 'Class', one('B'), None), (27, 'Average', one('C'), '0.0'), (28, 'Place in class', f'=(COUNTIFS({ST("B")},B25,{ST("C")},">"&B27)+1)&" of "&COUNTIF({ST("B")},B25)', None), (29, 'Failed', one('D'), None), (30, 'Attendance', one('E'), '0%'), (31, 'Change since first term', f'=B27-AVERAGEIFS({CD("I")},{CD("B")},B24,{CD("E")},"First")', '0.0'), (32, 'Best subject', '=INDEX(D27:D32,MATCH(MAX(G27:G32),G27:G32,0))', None), (33, 'Needs help', one('F'), None)): put(f'A{r}', n); put(f'B{r}', v, nf)
    T('D26', 'Subject', 'Class average', 'Student', 'For the maximum'); T('K26', 'Subject', 'Average'); T('N26', 'Subject', 'Average, sort key'); T('P26', 'Student', 'Class', 'Average', 'Failed', 'Attendance')
    for i in range(6):
        r = 27 + i; put(f'D{r}', f'=Lists!A{4 + i}'); put(f'E{r}', av(f'{tm},{CD("C")},$B$25,{CD("D")},$D{r}'), '0.0'); put(f'F{r}', av(f'{tm},{CD("B")},$B$24,{CD("D")},$D{r}'), '0.0'); put(f'G{r}', f'=IFERROR(F{r},0)'); put(f'N{r}', f'=Lists!A{4 + i}'); put(f'O{r}', f'=AVERAGEIFS({CD("I")},{tm},{cl},{CD("D")},$N{r})+ROW()/10000000', '0.0')
    rank(27, 6, ('O', 27, 32), (('N', 'K', None), ('O', 'L', '0.0')), big=False)
    for i in range(8):
        r = 27 + i; k = f'MATCH(SMALL({ST("G")},{i + 1}),{ST("G")},0)'
        for to, s, nf in (('P', 'A', None), ('Q', 'B', None), ('R', 'C', '0.0'), ('S', 'D', None), ('T', 'E', f1)): put(f'{to}{r}', f'=IF({i + 1}>$B$9,"",INDEX({ST(s)},{k}))', nf)
    T('A37', 'Grade', 'Results')
    for i in range(9): r = 38 + i; put(f'A{r}', f'=Lists!F{12 - i}'); put(f'B{r}', f'=COUNTIFS({CD("J")},A{r},{tm},{cl})')
    T('A49', 'Class', *SN); T('A59', 'Class', *TERM)
    for i in range(6):
        for r in (50 + i, 60 + i): put(f'A{r}', f'=Lists!J{4 + i}')
        for c in 'BCDEFG': put(f'{c}{50 + i}', av(tm, f'{CD("C")},$A{50 + i}', f'{CD("D")},{c}$49'), '0.0')
        for c in 'BCD': put(f'{c}{60 + i}', av(f'{CD("C")},$A{60 + i}', f'{CD("E")},{c}$59'), '0.0')
    for r, n, k in ((68, 'Entered twice', 'Entered twice'), (69, 'Mark above the maximum', 'Check mark'), (70, 'No exam mark', 'No exam mark')): put(f'A{r}', n); put(f'B{r}', f'=COUNTIF({CD("H")},"{k}")')
    s = b.sheet('Students'); s.set_tab_color(BLUE); s.hide_gridlines(2); s.freeze_panes(3, 1); s.set_column('A:N', 12, F()); s.write('A1', 'One row for each student in the chosen term. The dashboard reads this sheet.', F(bold=True)); H = F(bold=True, font_color='#FFFFFF', bg_color=HEAD, text_wrap=True); s.set_row(2, 44)
    for c, h in enumerate(('Student', 'Class', 'Average', 'Subjects failed', 'Attendance', 'Needs help', 'Sort key', 'Chart: attendance', 'Chart: average', 'Number of scores', '', 'Needed help, First', 'Needed help, Second', 'Needed help, Third')):
        if h: s.write(2, c, h, H)
    for i, (no, c) in enumerate(students):
        r = 4 + i; s.write(f'A{r}', no, F()); s.write(f'B{r}', CL[c], F()); x = f'{CD("B")},$A{r},{CD("E")}'; P = lambda col, v, nf=None: b.put(s, f'{col}{r}', v, F(num_format=nf) if nf else F())
        P('C', f'=AVERAGEIFS({CD("I")},{x},Model!$B$3)', '0.0'); P('J', f'=COUNTIFS({x},Model!$B$3,{on})'); P('D', f'=J{r}-SUMIFS({CD("L")},{x},Model!$B$3)'); P('E', f'=SUMIFS({AT("E")},{AT("A")},$A{r},{AT("C")},Model!$B$3)/SUMIFS({AT("D")},{AT("A")},$A{r},{AT("C")},Model!$B$3)', '0%')
        P('F', f'=IF(OR(C{r}<Lists!$I$4,D{r}>=3),"Yes","No")'); P('G', f'=IF(AND(F{r}="Yes",OR(Model!$B$4="*",Model!$B$4=B{r})),C{r},1000)+ROW()/100000', '0.000'); P('H', f'=IF(OR(Model!$B$4="*",Model!$B$4=B{r}),E{r},NA())', '0%'); P('I', f'=IF(OR(Model!$B$4="*",Model!$B$4=B{r}),C{r},NA())', '0.0')
        for col, t in zip('LMN', TERM): P(col, f'=IF(OR(AVERAGEIFS({CD("I")},{x},"{t}")<Lists!$I$4,COUNTIFS({x},"{t}",{on})-SUMIFS({CD("L")},{x},"{t}")>=3),"Yes","No")')
    df = frame(cache, [x[0] for x in COLS], len(messy))
    pivots = [{'title': 'Average score by class and subject', 'at': 'A8', 'row': 'Class', 'col': 'Subject', 'page': 'Term', 'data': [('Average', 'Score', 'average', 2)]}, {'title': 'Results at each grade', 'at': 'J8', 'row': 'Grade', 'data': [('Results', 'Counted', 'sum', 3)]}, {'title': 'What happened to each row', 'at': 'M8', 'row': 'Status', 'data': [('Rows', 'Student', 'count', 3)]}]
    if df is not None: df['Grade'] = df['Grade'].fillna('')
    pivot.write_sheet(b, df, pivots, BLUE); b.table('Clean Data', COLS, [[None] * len(COLS)] * len(messy), 'tblResults', TEAL)
    b.raw([('Student no', 12), ('Class', 10), ('Subject', 20), ('Term', 14), ('Test out of 40', 12), ('Exam out of 60', 12)], messy)
    b.table('Attendance', [('Student', 12, None, None), ('Class', 10, None, None), ('Term', 10, None, None), ('Days open', 10, '0', None), ('Days present', 10, '0', None), ('Share', 9, '0%', '=E{r}/D{r}')], [[a, CL[c], TERM[t], o, p, None] for a, c, t, o, p in attend], 'tblAttendance', VIOLET)
    b.lists('Correct names, grades and choices. Change the blue cell to set another pass mark.', [('A', 18, 'Subject', SN, None), ('C', 16, 'Subject as typed', list(WS), None), ('D', 18, 'Correct subject', list(WS.values()), None), ('F', 8, 'Grade', [g[0] for g in GR], None), ('G', 10, 'From this score', [g[1] for g in GR], None), ('I', 10, 'Pass mark', [], None), ('J', 10, 'Class', CL, None), ('K', 12, 'Class choice', ['All'] + CL, None), ('L', 10, 'Term', TERM, None)]); b.sheet('Lists').write('I4', 50, F(font_color='#0000FF'))
    b.log([('=Model!B68', 'The same result entered twice', 'Status', 'COUNTIFS finds a student, subject and term seen before. The repeat stays in view but is not counted.'), ('=Model!B69', 'Exam marks above 60', 'Status', 'Marked "Check mark" and not counted, because the right mark is not known.'), ('=Model!B70', 'No exam mark', 'Status', 'Not counted. A missing mark is not the same as zero.'), (f'=SUMPRODUCT(--NOT(EXACT({RW("C")},{CD("D")})))', 'Subjects typed in different ways', 'Subject', 'TRIM removes spaces. INDEX and MATCH find the correct name, or look up the short form in Lists.'), (f'=SUMPRODUCT(--((NOT(EXACT({RW("B")},{CD("C")}))+NOT(EXACT({RW("D")},{CD("E")})))>0))', 'Classes and terms typed in different ways', 'Class, Term', 'SUBSTITUTE puts the space back in "SS1". The first letter or number gives the term.'), (f'=SUMPRODUCT(--((ISTEXT({RW("E")})+ISTEXT({RW("F")})*({RW("F")}<>"Absent"))>0))', 'Marks typed as "32/40"', 'Test, Exam', 'SUBSTITUTE removes the "/40" and VALUE makes a number.')])
    b.save(); return df, pivots, ()


if __name__ == '__main__':
    print(len(students), 'students,', len(messy), 'rows'); json.dump(truth, open(sys.argv[2] + '/school-truth.json', 'w'))
    build(make, str(here.parent.parent / 'assets/excel/Student-Results.xlsx'), sys.argv[1])
