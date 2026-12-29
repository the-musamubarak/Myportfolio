"""Loan portfolio of a made-up microfinance bank (sample data).
Usage: python loans.py <path to recalc.py> <folder for the test's answers>"""
import json
import math
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pivot
from kit import *

here, R = Path(__file__).parent, random.Random(909)
REPORT = date(2026, 11, 30)
BR = ['Abuja', 'Bauchi', 'Jos', 'Kaduna', 'Kano']
PROD = [('Equipment loan', .25, (18, 24), (700, 2600), .8), ('Farm loan', .24, (10, 12), (150, 900), 1.9), ('Market trader loan', .30, (6, 12), (60, 450), .75), ('School fees loan', .26, (6, 6), (80, 400), .55), ('Small business loan', .28, (12, 18), (300, 1800), 1.0)]
PN = [p[0] for p in PROD]
SIZES = ['Under 200k', '200k to 499k', '500k to 999k', '1m and over']
RISKY = {'Bauchi': 1.5, 'Kano': .9, 'Abuja': .8, 'Jos': 1.15, 'Kaduna': 1.0}
OFF = [f'Officer {i:02d}' for i in range(1, 11)]
elapsed = lambda d: (REPORT.year - d.year) * 12 + REPORT.month - d.month - (REPORT.day < d.day)
loans = []
for i in range(920):
    d = date(2025, 1, 1) + timedelta(days=int(668 * R.random() ** .85)); b = R.choices(range(5), (28, 14, 17, 19, 22))[0]; p = R.choices(range(5), (12, 24, 32, 12, 20))[0]
    if p == 1 and d.month not in (3, 4, 5, 6): d = date(d.year, R.choice((3, 4, 5, 6)), min(d.day, 28))
    n, rate, terms, (lo, hi), risk = PROD[p]; term = R.choice(terms); amt = round(math.exp(R.uniform(math.log(lo), math.log(hi)))) * 1000; amt = round(amt, -4)
    total = round(amt * (1 + rate * term / 12)); inst = round(total / term); due_n = min(term, max(0, elapsed(d))); due = total if due_n == term else inst * due_n
    paid = due; x = R.random(); late = .15 * risk * RISKY[BR[b]] * (1.25 if date(2025, 10, 1) <= d < date(2026, 4, 1) else .9)
    if x < late and due_n: miss = min(due_n, R.choices((1, 2, 3, 4, 5, 6), (26, 20, 15, 14, 13, 12))[0]); paid = max(0, due - inst * miss + (round(inst * R.uniform(.1, .8)) if R.random() < .4 else 0))
    elif x > .93 and due_n < term: paid = min(total, due + inst)
    loans.append([f'LN-{1001 + i}', f'C-{R.randint(100, 760):03d}', b, p, d, amt, term, rate, paid, OFF[b * 2 + R.randint(0, 1)]])
loans.sort(key=lambda r: r[4])
for i, r in enumerate(loans): r[0] = f'LN-{1001 + i}'
truth = {'report': REPORT.isoformat(), 'loans': [[r[0], BR[r[2]], PN[r[3]], r[4].isoformat(), *r[5:9]] for r in loans]}
WB = {'Abj': 'Abuja', 'FCT Abuja': 'Abuja', 'Buachi': 'Bauchi', 'Jos branch': 'Jos', 'Kaduna branch': 'Kaduna', 'KD': 'Kaduna', 'Kano br.': 'Kano'}
WP = {'Equipment': PN[0], 'Agric loan': PN[1], 'Farming loan': PN[1], 'Trader loan': PN[2], 'Market loan': PN[2], 'School fees': PN[3], 'SME loan': PN[4], 'Business loan': PN[4]}
cash = lambda a: a if (x := R.random()) < .72 else f'₦{a:,}' if x < .88 else f'{a:,}'
messy, twice = [], set(R.sample(range(len(loans)), 19))
for i, r in enumerate(loans):
    q = [r[0] if R.random() > .05 else r[0].lower() + ' ', r[1], typed_name(BR[r[2]], WB, R), typed_name(PN[r[3]], WP, R), typed_date(r[4], R), cash(r[5]), r[6] if R.random() > .1 else f'{r[6]} months', r[7] if (x := R.random()) < .7 else f'{r[7]:.0%}' if x < .86 else round(r[7] * 100), cash(r[8]), r[9]]
    messy.append(q)
    if i in twice: messy.append(list(q))
truth['twice'] = len(twice)
N = len(messy) + 1
CD = lambda c: f"'Clean Data'!${c}$2:${c}${N}"
RW = lambda c: f"'Raw Data'!${c}$2:${c}${N}"
RD = 'Lists!$N$4'
COLS = [('Raw row', 8, None, '=ROW()'), ('Loan', 11, None, "=UPPER(TRIM('Raw Data'!A{r}))"), ('Branch', 11, None, '=' + clean_name("'Raw Data'!C{r}", 'Lists!$A$4:$A$8', f'Lists!$C$4:$C${3 + len(WB)}', f'Lists!$D$4:$D${3 + len(WB)}')),
        ('Product', 21, None, '=' + clean_name("'Raw Data'!D{r}", 'Lists!$B$4:$B$8', f'Lists!$F$4:$F${3 + len(WP)}', f'Lists!$G$4:$G${3 + len(WP)}')), ('Officer', 12, None, "='Raw Data'!J{r}"), ('Paid out', 12, 'dd mmm yyyy', '=' + clean_date("'Raw Data'!E{r}")),
        ('Quarter', 10, None, '=YEAR(F{r})&" Q"&ROUNDUP(MONTH(F{r})/3,0)'), ('Amount', 12, '#,##0', '=' + clean_number("'Raw Data'!F{r}")), ('Months', 8, '0', "=IF(ISNUMBER('Raw Data'!G{r}),'Raw Data'!G{r},VALUE(TRIM(SUBSTITUTE('Raw Data'!G{r},\"months\",\"\"))))"),
        ('Yearly rate', 8, '0%', "=IF(ISNUMBER('Raw Data'!H{r}),IF('Raw Data'!H{r}>1,'Raw Data'!H{r}/100,'Raw Data'!H{r}),VALUE(SUBSTITUTE('Raw Data'!H{r},\"%\",\"\"))/100)"), ('To repay', 12, '#,##0', '=ROUND(H{r}*(1+J{r}*I{r}/12),0)'), ('Instalment', 11, '#,##0', '=ROUND(K{r}/I{r},0)'),
        ('Paid back', 12, '#,##0', '=' + clean_number("'Raw Data'!I{r}")), ('Due by now', 12, '#,##0', f'=IF(DATEDIF(F{{r}},{RD},"m")>=I{{r}},K{{r}},L{{r}}*DATEDIF(F{{r}},{RD},"m"))'), ('Behind by', 12, '#,##0', '=MAX(0,N{r}-M{r})'),
        ('Status', 13, None, '=IF(COUNTIF(B$2:B{r},B{r})>1,"Entered twice",IF(M{r}>=K{r},"Repaid","Running"))'), ('Days late', 9, '0', '=IF(P{r}="Running",ROUNDUP(ROUND(O{r}/L{r},3),0)*30,0)'), ('Still owed', 12, '#,##0', '=IF(P{r}="Running",ROUND(H{r}*(1-M{r}/K{r}),0),0)'),
        ('How late', 15, None, '=IF(P{r}<>"Running","Closed",IF(Q{r}=0,"Up to date",IF(Q{r}<=30,"Up to 30 days",IF(Q{r}<=60,"31 to 60 days",IF(Q{r}<=90,"61 to 90 days","Over 90 days")))))'), ('At risk', 12, '#,##0', '=IF(Q{r}>30,R{r},0)'),
        ('Set aside', 12, '#,##0', '=IF(P{r}="Running",R{r}*VLOOKUP(S{r},Lists!$I$4:$J$8,2,FALSE),0)'), ('Size', 14, None, '=IF(H{r}<200000,"Under 200k",IF(H{r}<500000,"200k to 499k",IF(H{r}<1000000,"500k to 999k","1m and over")))'), ('Compared by', 20, None, '=CHOOSE(Model!$B$5,C{r},D{r},V{r})')]
QS = [f'{y} Q{q}' for y in (2025, 2026) for q in (1, 2, 3, 4)]
AGES = ['Up to date', 'Up to 30 days', '31 to 60 days', '61 to 90 days', 'Over 90 days']


def make(path, cache):
    b = Book(path, 'Loan portfolio (sample data)', cache); F = b.fmt
    ws = b.dashboard('Loan portfolio', 'SAMPLE DATA: a made-up microfinance bank at 30 November 2026. Which loans may not be paid back?', 77, ('Pivot Tables', 'Clean Data', 'Raw Data', 'Loan Calculator', 'Model', 'Lists'))
    MN = '₦#,##0.0,,"m"'; ws.set_row_pixels(3, 10)
    pb = b.picker(4, 0, 'Branch', 'All', '=Lists!$K$4:$K$9', tip='One branch, or All'); pp = b.picker(4, 2, 'Loan type', 'All', '=Lists!$L$4:$L$9', tip='One type of loan, or All'); pg = b.picker(4, 4, 'Compare', 'Branch', '=Lists!$M$4:$M$6', tip='Changes the "Share at risk" chart')
    ws.set_row_pixels(5, 10); tr = lambda c: f'=Model!${c}$33:${c}$39'
    b.kpi(6, 0, 'Still owed to the bank', '=Model!B8', MN, '=Model!B7&" running loans"', tr('C'), TEAL, 'column')
    b.kpi(6, 1, 'At risk (over 30 days late)', '=Model!B10', '0.0%', '=TEXT(Model!B9/1000000,"₦#,##0.0")&"m, from "&Model!B11&" loans"', tr('E'), PINK, 'column')
    b.kpi(6, 2, 'Money to set aside', '=Model!B12', MN, '="In case loans are not repaid"', tr('F'), AMBER, 'column')
    b.kpi(6, 3, 'Payments collected', '=Model!B13', '0.0%', '="Paid, out of all that was due"', tr('G'), BLUE)
    b.kpi(6, 4, 'Lent since January 2025', '=Model!B14', MN, '=Model!B15&" loans, "&Model!B16&" fully repaid"', tr('B'), TEAL, 'column')
    b.kpi(6, 5, 'Middle loan size', '=Model!B17', '₦#,##0', '="Half are larger, half smaller"', tr('H'), GREY, 'column')
    ws.set_row_pixels(10, 12)
    b.strip(11, '=TEXT(Model!B10,"0.0%")&" of the money still owed is more than 30 days late. "&IF(Model!K33>0,"The highest share is in "&IF(Model!B5=1,"",IF(Model!B5=2,"the ","loans of "))&LOWER(LEFT(Model!J33,IF(Model!B5=1,0,1)))&MID(Model!J33,IF(Model!B5=1,1,2),40)&", at "&TEXT(Model!K33,"0%")&".","")')
    ws.set_row_pixels(12, 12); off = {'visible': False, 'major_gridlines': {'visible': False}}; ink = {'num_font': {'name': FONT, 'size': 9, 'color': INK}}; names = {'reverse': True, 'major_gridlines': {'visible': False}, **ink}
    _, _, w = b.panel(13, 28, 0, 2, 'How late are the repayments?', 'Money still owed, by the age of the oldest missed payment')
    ch = b.chart('column'); ch.add_series({'categories': '=Model!$A$21:$A$25', 'values': '=Model!$B$21:$B$25', 'gap': 40, 'data_labels': label(num_format='#,##0.0,,"m"'), 'points': [{'fill': {'color': c}} for c in (TEAL, '#8FA35A', AMBER, '#D9714A', PINK)]})
    b.place(ch, 15, 0, w, 272, legend=False, alt='Column chart of money owed by how late it is', x=ink, y=off)
    _, _, w = b.panel(13, 28, 3, 5, '="Share at risk by "&LOWER(Dashboard!' + pg + ')', 'Money more than 30 days late, as a share of the money still owed')
    ch = b.chart('bar'); ch.add_series({'categories': '=Model!$J$33:$J$37', 'values': '=Model!$K$33:$K$37', 'fill': {'color': PINK}, 'gap': 45, 'data_labels': label(num_format='0.0%')})
    b.place(ch, 15, 3, w, 272, legend=False, alt='Bar chart of the share at risk by group', x={**off, 'min': 0}, y=names); ws.set_row_pixels(29, 14)
    _, _, w = b.panel(30, 45, 0, 2, 'Which quarters of lending went wrong?', 'Of the money lent in each quarter, the share now owed on loans over 30 days late')
    ch = b.chart('column'); ch.add_series({'categories': '=Model!$A$33:$A$40', 'values': '=Model!$D$33:$D$40', 'fill': {'color': AMBER}, 'gap': 45, 'data_labels': label(num_format='0.0%')})
    b.place(ch, 32, 0, w, 340, legend=False, alt='Column chart of the share at risk by the quarter the loan was paid out', x=ink, y=off)
    b.panel(30, 45, 3, 5, 'Branch and loan type together', 'Share at risk in the whole bank. A dash means nothing is owed.')
    hs = [(17, 18), (19, 19), (20, 21), (22, 22), (23, 23)]
    b.grid(32, 5, [(13, 16, 'Loan type', lambda i: f'=Model!$A${45 + i}', {})] + [(a, z, BR[j], (lambda j: lambda i: f'=Model!${"BCDEF"[j]}${45 + i}')(j), dict(num_format='0%', align='center', bold=True)) for j, (a, z) in enumerate(hs)])
    for r in range(33, 38): ws.set_row_pixels(r, 34)
    b.heat(33, 37, hs, (('="-"', '', CARD, SOFT), ('>=', .195, '#7A2440', '#FFFFFF'), ('>=', .095, '#6B4A00', '#FFFFFF'), ('<', .095, '#1D5A45', '#FFFFFF')))
    b.words(39, 13, 23, ['Green is below 10%, gold is 10% to 19% and red is 20% or more.', '="In the whole bank, the "&Model!B53&" largest loans still running hold "&TEXT(Model!B54,"0%")&" of the money owed."', '=TEXT(Model!B55,"0%")&" of loans under ₦200k are at risk, against "&TEXT(Model!B56,"0%")&" of loans of ₦1m and over."'])
    ws.set_row_pixels(46, 14)
    b.panel(47, 57, 0, 5, 'Call these customers first', 'Loans more than 30 days late, with the most money still owed first')
    m = lambda c: (lambda i: f'=Model!${c}${60 + i}'); n0 = dict(num_format='#,##0', align='right')
    b.grid(49, 8, [(1, 2, 'Loan', m('A'), {}), (3, 5, 'Branch', m('B'), {}), (6, 9, 'Loan type', m('C'), {}), (10, 11, 'Officer', m('D'), {}), (12, 14, 'Amount lent', m('E'), n0), (15, 17, 'Still owed', m('F'), dict(bold=True, **n0)), (18, 20, 'Behind by', m('G'), n0), (21, 23, 'Days late', m('H'), dict(num_format='0', align='center', bold=True))])
    b.colour(50, 57, 21, (('==', '""', INK), ('>', 90, BAD), ('>', 30, WARN))); ws.set_row_pixels(58, 14)
    b.panel(59, 75, 0, 2, 'What a loan costs the customer', 'Worked out in the Loan Calculator sheet. Change the blue cells there.')
    for i, (t, c, nf) in enumerate((('Loan', 'B4', '₦#,##0'), ('Yearly interest, on the balance', 'B5', '0%'), ('Months', 'B6', '0'), ('Payment each month', 'B8', '₦#,##0'), ('Interest in total', 'B9', '₦#,##0'))):
        b.merge(61 + i, 1, 7, t, F(font_color=INK, bg_color=CARD, indent=1)); b.merge(61 + i, 8, 11, f"='Loan Calculator'!{c}", F(font_color=INK, bg_color=CARD, bold=True, num_format=nf, align='right', indent=1))
    ch = b.chart('column', 'stacked')
    for c, colour, n in (('D', TEAL, 'Loan repaid'), ('C', AMBER, 'Interest')): ch.add_series({'categories': "='Loan Calculator'!$A$13:$A$36", 'values': f"='Loan Calculator'!${c}$13:${c}$36", 'name': n, 'fill': {'color': colour}, 'gap': 25})
    b.place(ch, 66, 0, 3 * (3 * BLOCK + GAP) - GAP, 178, alt='Stacked columns of interest and loan repaid each month', y={'num_format': '#,##0,"k"'})
    b.panel(59, 75, 3, 5, 'How to read this', 'What the words mean, and what was assumed')
    b.words(61, 13, 23, ['At risk: the whole unpaid loan counts once a payment is over 30 days late.', 'Days late: each missed monthly payment counts as 30 days.', 'Still owed: the part of the original loan not yet repaid, without interest.', 'Set aside: 1% of loans on time, up to 100% of loans over 90 days late.', 'These rates are examples. A real bank follows its regulator. Change them in Lists.', 'The small charts on the cards follow the quarter each loan was paid out.', 'Loans here charge interest on the original amount. The calculator uses the balance.', '', '=Model!$B$57&" loans were entered twice in the raw file. They are counted once."'])
    b.merge(77, 1, 23, 'Sample data: the bank, customers and loans are invented. By Musa Mubarak Abdulaziz, themusamubarak.name.ng', F(font_size=9, font_color=SOFT, bg_color=BG))

    put, T, rank = b.model(A=30, B=16, C=22, J=22)
    f0, f1 = '#,##0', '0.0%'; sel = f'{CD("C")},$B$3,{CD("D")},$B$4'; live = f'{sel},{CD("P")},"Running"'; cnt = f'{sel},{CD("P")},"<>Entered twice"'
    for r, n, v, nf in ((3, 'Branch (a star means all)', f'=IF(Dashboard!{pb}="All","*",Dashboard!{pb})', None), (4, 'Loan type', f'=IF(Dashboard!{pp}="All","*",Dashboard!{pp})', None), (5, 'Compare by', f'=MATCH(Dashboard!{pg},Lists!$M$4:$M$6,0)', None), (7, 'Running loans', f'=COUNTIFS({live})', None), (8, 'Still owed', f'=SUMIFS({CD("R")},{sel})', f0), (9, 'At risk', f'=SUMIFS({CD("T")},{sel})', f0),
                        (10, 'Share at risk', '=IF(B8=0,0,B9/B8)', f1), (11, 'Loans at risk', f'=COUNTIFS({sel},{CD("T")},">0")', None), (12, 'Set aside', f'=SUMIFS({CD("U")},{sel})', f0), (13, 'Repaid on time', f'=1-SUMIFS({CD("O")},{cnt})/SUMIFS({CD("N")},{cnt})', f1), (14, 'Lent', f'=SUMIFS({CD("H")},{cnt})', f0), (15, 'Loans', f'=COUNTIFS({cnt})', None), (16, 'Repaid', f'=COUNTIFS({sel},{CD("P")},"Repaid")', None)): put(f'A{r}', n); put(f'B{r}', v, nf)
    pick = f'({CD("P")}<>"Entered twice")*((($B$3="*")+({CD("C")}=$B$3))>0)*((($B$4="*")+({CD("D")}=$B$4))>0)'
    put('A17', 'Middle loan size'); put('B17', f'=MEDIAN(IF({pick},{CD("H")}))', f0, True)
    T('A20', 'How late', 'Still owed')
    for i, a in enumerate(AGES): put(f'A{21 + i}', a); put(f'B{21 + i}', f'=SUMIFS({CD("R")},{sel},{CD("S")},A{21 + i})', f0)
    T('A32', 'Quarter paid out', 'Lent', 'Still owed', 'Now at risk, share of lent', 'Share at risk', 'Set aside', 'Repaid on time', 'Middle size'); T('J32', 'Group', 'Share at risk')
    for i, q in enumerate(QS):
        r = 33 + i; put(f'A{r}', q); q_ = f',{CD("G")},$A{r}'
        put(f'B{r}', f'=SUMIFS({CD("H")},{cnt}{q_})', f0); put(f'C{r}', f'=SUMIFS({CD("R")},{sel}{q_})', f0); put(f'D{r}', f'=IF(B{r}=0,0,SUMIFS({CD("T")},{sel}{q_})/B{r})', f1); put(f'E{r}', f'=IF(C{r}=0,0,SUMIFS({CD("T")},{sel}{q_})/C{r})', f1); put(f'F{r}', f'=SUMIFS({CD("U")},{sel}{q_})', f0)
        put(f'G{r}', f'=IFERROR(1-SUMIFS({CD("O")},{cnt}{q_})/SUMIFS({CD("N")},{cnt}{q_}),1)', f1); put(f'H{r}', f'=IFERROR(MEDIAN(IF({pick}*({CD("G")}=$A{r}),{CD("H")})),0)', f0, True)
    T('M32', 'Group', 'Share at risk', 'Sort key')
    for i in range(5):
        r = 33 + i; put(f'M{r}', f'=CHOOSE($B$5,Lists!A{4 + i},Lists!B{4 + i},{"Lists!H" + str(4 + i) if i < 4 else chr(34) * 2})'); s = f'SUMIFS({CD("R")},{sel},{CD("W")},M{r})'
        put(f'N{r}', f'=IF(M{r}="",0,IF({s}=0,0,SUMIFS({CD("T")},{sel},{CD("W")},M{r})/{s}))', f1); put(f'O{r}', f'=IF(M{r}="",-1,N{r})-ROW()/10000000')
    rank(33, 5, ('O', 33, 37), (('M', 'J', None), ('N', 'K', f1)))
    T('A44', 'Share at risk', *BR)
    for i in range(5):
        r = 45 + i; put(f'A{r}', f'=Lists!B{4 + i}')
        for c in 'BCDEF': x = f'{CD("C")},{c}$44,{CD("D")},$A{r}'; put(f'{c}{r}', f'=IF(SUMIFS({CD("R")},{x})=0,"-",SUMIFS({CD("T")},{x})/SUMIFS({CD("R")},{x}))', f1)
    sz = lambda s: f'=COUNTIFS({CD("V")},"{s}",{CD("T")},">0")/COUNTIFS({CD("V")},"{s}",{CD("P")},"Running")'
    for r, n, v, nf in ((53, 'Largest loans counted', 50, None), (54, 'Their share of money owed', f'=SUMPRODUCT(LARGE({CD("R")},ROW($A$1:$A$50)))/SUM({CD("R")})', f1), (55, 'Small loans at risk', sz('Under 200k'), f1), (56, 'Large loans at risk', sz('1m and over'), f1), (57, 'Entered twice', f'=COUNTIF({CD("P")},"Entered twice")', None)): put(f'A{r}', n); put(f'B{r}', v, nf)
    T('A59', 'Loan', 'Branch', 'Loan type', 'Officer', 'Lent', 'Still owed', 'Behind by', 'Days late', 'Row')
    for i in range(8):
        r = 60 + i; b.put(b.sheet('Model'), f'I{r}', f'=IF($B$11<{i + 1},0,MATCH(LARGE(IF({CD("T")}*((($B$3="*")+({CD("C")}=$B$3))>0)*((($B$4="*")+({CD("D")}=$B$4))>0)>0,{CD("T")}-ROW({CD("T")})/100000),{i + 1}),IF({CD("T")}*((($B$3="*")+({CD("C")}=$B$3))>0)*((($B$4="*")+({CD("D")}=$B$4))>0)>0,{CD("T")}-ROW({CD("T")})/100000),0))', F(), True)
        for c, s, nf in (('A', 'B', None), ('B', 'C', None), ('C', 'D', None), ('D', 'E', None), ('E', 'H', f0), ('F', 'R', f0), ('G', 'O', f0), ('H', 'Q', None)): put(f'{c}{r}', f'=IF($I{r}=0,"",INDEX({CD(s)},$I{r}))', nf)

    c = b.sheet('Loan Calculator'); c.set_tab_color(AMBER); c.hide_gridlines(2); c.set_column('A:A', 34, F()); c.set_column('B:F', 16, F()); c.write('A1', 'Loan calculator. Change the blue cells.', F(bold=True, font_size=14)); H = F(bold=True, font_color='#FFFFFF', bg_color=HEAD)
    blue = lambda nf: F(font_color='#0000FF', bg_color='#FFF6D6', num_format=nf, border=1, border_color='#D9C98A')
    for r, n, v, nf in ((4, 'Loan amount (naira)', 500000, '#,##0'), (5, 'Interest for a year, on the balance', .28, '0%'), (6, 'Months to repay (up to 24)', 12, '0')): c.write(f'A{r}', n, F()); c.write(f'B{r}', v, blue(nf))
    c.data_validation('B6', {'validate': 'integer', 'criteria': 'between', 'minimum': 1, 'maximum': 24, 'error_message': 'Enter 1 to 24 months.'})
    for r, n, v in ((8, 'Payment each month', '=-PMT(B5/12,B6,B4)'), (9, 'Interest in total', '=B8*B6-B4'), (10, 'Paid in total', '=B8*B6')): c.write(f'A{r}', n, F(bold=True)); b.put(c, f'B{r}', v, F(num_format='#,##0', bold=True))
    for i, h in enumerate(('Month', 'Payment', 'Interest', 'Loan repaid', 'Left to repay')): c.write(11, i, h, H)
    for i in range(24):
        r = 13 + i; prev = '$B$4' if i == 0 else f'E{r - 1}'; b.put(c, f'A{r}', i + 1, F(align='left'))
        for col, v in (('B', '$B$8'), ('C', f'{prev}*$B$5/12'), ('D', f'B{r}-C{r}'), ('E', f'{prev}-D{r}')): b.put(c, f'{col}{r}', f'=IF($A{r}>$B$6,0,{v})', F(num_format='#,##0;-#,##0;"-"'))
    df = frame(cache, [x[0] for x in COLS], len(messy))
    pivots = [{'title': 'Money still owed by branch and how late it is', 'at': 'A8', 'row': 'Branch', 'col': 'How late', 'page': 'Product', 'data': [('Owed', 'Still owed', 'sum', 3)]}, {'title': 'Results by loan type', 'at': 'J8', 'row': 'Product', 'data': [('Loans', 'Loan', 'count', 3), ('Owed ', 'Still owed', 'sum', 3), ('At risk ', 'At risk', 'sum', 3)]}, {'title': 'What happened to each row', 'at': 'O8', 'row': 'Status', 'data': [('Rows', 'Loan', 'count', 3)]}]
    pivot.write_sheet(b, df, pivots, BLUE); b.table('Clean Data', COLS, [[None] * len(COLS)] * len(messy), 'tblLoans', TEAL)
    b.raw([('Loan no', 12), ('Customer no', 12), ('Branch', 16), ('Loan type', 24), ('Date paid out', 14), ('Amount', 14), ('Months', 12), ('Rate per year', 10), ('Paid back so far', 16), ('Officer', 12)], messy)
    b.lists('Correct names, choices, rates and the report date. Change the blue cells to test other rates.', [('A', 12, 'Branch', BR, None), ('B', 22, 'Loan type', PN, None), ('C', 18, 'Branch as typed', list(WB), None), ('D', 14, 'Correct branch', list(WB.values()), None), ('F', 18, 'Loan type as typed', list(WP), None), ('G', 22, 'Correct loan type', list(WP.values()), None), ('H', 14, 'Size', SIZES, None),
        ('I', 16, 'How late', AGES, None), ('J', 12, 'Set aside', [.01, .05, .25, .5, 1], '0%'), ('K', 12, 'Branch choice', ['All'] + BR, None), ('L', 22, 'Loan type choice', ['All'] + PN, None), ('M', 14, 'Compare by', ['Branch', 'Loan type', 'Loan size'], None), ('N', 14, 'Report date', [], None)])
    L_ = b.sheet('Lists'); L_.write_datetime('N4', datetime(2026, 11, 30), F(num_format='dd mmm yyyy', font_color='#0000FF')); [L_.write(3 + i, 9, x, F(num_format='0%', font_color='#0000FF')) for i, x in enumerate((.01, .05, .25, .5, 1))]
    diff = lambda a, z: f'=SUMPRODUCT(--NOT(EXACT({RW(a)},{CD(z)})))'; txt = lambda *a: '=SUMPRODUCT(--((' + '+'.join(f'ISTEXT({RW(x)})' for x in a) + ')>0))'
    b.log([('=Model!B57', 'The same loan entered twice', 'Status', 'COUNTIF finds a loan number seen before. The repeat stays in view but is not counted.'), (diff('C', 'C'), 'Branch names typed in different ways', 'Branch', 'TRIM removes spaces. INDEX and MATCH find the correct name, or look up the misspelling in Lists.'), (diff('D', 'D'), 'Loan types typed in different ways', 'Product', 'The same method, with its own list.'), (txt('E'), 'Dates stored as text', 'Paid out', 'DATE with LEFT, MID and RIGHT rebuilds a real date, day first.'),
           (txt('F', 'I'), 'Amounts stored as text', 'Amount, Paid back', 'SUBSTITUTE removes the naira sign and commas, and VALUE makes a number.'), (f'=SUMPRODUCT(--ISTEXT({RW("H")}))+COUNTIF({RW("H")},">1")', 'Rates typed as 28 or "28%" and not 0.28', 'Yearly rate', 'A number above 1 is divided by 100. Text is turned into a number first.'), (txt('G'), 'Months typed with the word "months"', 'Months', 'SUBSTITUTE removes the word and VALUE makes a number.')])
    b.save(); return df, pivots, ('Paid out',)


if __name__ == '__main__':
    print(len(loans), 'loans,', len(messy), 'rows'); json.dump(truth, open(sys.argv[2] + '/loans-truth.json', 'w'))
    build(make, str(here.parent.parent / 'assets/excel/Loan-Portfolio.xlsx'), sys.argv[1])
