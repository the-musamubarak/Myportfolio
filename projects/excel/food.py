"""Food prices in Borno and Yobe. Usage: python food.py <path to recalc.py>
Needs wfp_food_prices_nga.csv in ../borno-yobe-food-prices (see its README)."""
import sys
from pathlib import Path

import pandas as pd

import pivot
from kit import *

here = Path(__file__).parent
RAW = here.parent / 'borno-yobe-food-prices/wfp_food_prices_nga.csv'
FOODS = {'Rice (local)': ('2.7 KG', 2.7), 'Rice (imported)': ('2.8 KG', 2.8), 'Maize flour': ('2.1 KG', 2.1), 'Sorghum': ('2.7 KG', 2.7), 'Millet': ('2.6 KG', 2.6), 'Beans (white)': ('2.5 KG', 2.5),
         'Groundnuts': ('2.2 KG', 2.2), 'Yam': ('2.5 KG', 2.5), 'Onions': ('0.5 KG', .5), 'Tomatoes': ('0.5 KG', .5), 'Meat (beef)': ('KG', 1), 'Meat (goat)': ('KG', 1), 'Eggs': ('30 pcs', 1), 'Oil (palm)': ('L', 1), 'Oil (vegetable)': ('L', 1)}
UNIT = lambda f: 'tray of 30' if f == 'Eggs' else 'litre' if f.startswith('Oil') else 'kg'

full = pd.read_csv(RAW, low_memory=False)
full['date'] = pd.to_datetime(full['date'])
step = [('Rows in the World Food Programme file', len(full))]
d = full[full.admin1.isin(['Borno', 'Yobe'])]; step.append(('In Borno or Yobe', len(d)))
d = d[d.pricetype == 'Retail']; step.append(('Retail prices only', len(d)))
d = d[d.date >= '2019-01-01']; step.append(('From January 2019', len(d)))
d = d[d.commodity.isin(list(FOODS))]; step.append(('One of the 15 foods', len(d)))
d = d[d.unit == d.commodity.map(lambda c: FOODS[c][0])].copy(); step.append(('Sold in the usual measure', len(d)))
d['p'] = d.price.astype(float) / d.commodity.map(lambda c: FOODS[c][1])
d['m'] = d.date.dt.to_period('M').dt.to_timestamp()
mid = d.groupby(['commodity', 'm']).p.transform('median')
d['bad'] = (d.p > 3 * mid) | (d.p < mid / 3)
step.append(('After removing likely typing errors', int((~d.bad).sum())))
d = d.sort_values(['commodity', 'm', 'admin1', 'market']).reset_index(drop=True)
raw = [[r.date.to_pydatetime(), r.admin1, r.market, r.commodity, r.unit, float(r.price), 'Removed' if r.bad else 'Kept'] for r in d.itertuples()]
c = d[~d.bad].reset_index(drop=True)
old = {(r.commodity, r.admin1, r.market, r.m): r.p for r in c.itertuples()}
rows = [[r.commodity, r.m.to_pydatetime(), r.admin1, r.market, UNIT(r.commodity), round(r.p, 2), None if (v := old.get((r.commodity, r.admin1, r.market, r.m - pd.DateOffset(years=1)))) is None else round(v, 2), None, r.m.year] for r in c.itertuples()]
assert not c.duplicated(['commodity', 'm', 'admin1', 'market']).any()
foods, months = sorted(FOODS), [t.to_pydatetime() for t in sorted(c.m.unique())]
N, M = len(rows) + 1, len(months)
CD = lambda col: f"'Clean Data'!${col}$2:${col}${N}"


def make(path, cache):
    b = Book(path, 'Food prices in Borno and Yobe', cache)
    F = b.fmt
    ws = b.dashboard('Food prices in Borno and Yobe', f'Retail prices of 15 foods in {c.market.nunique()} markets, January 2019 to November 2026. Source: World Food Programme, through the Humanitarian Data Exchange.', 69)
    m = b.sheet('Model')
    # The rows for the chosen food only: the clean data is sorted by food, so this is one block.
    for name, col in (('sel_month', 'B'), ('sel_state', 'C'), ('sel_market', 'D'), ('sel_price', 'F'), ('sel_yearago', 'G'), ('sel_change', 'H')):
        b.wb.define_name(name, f"=INDEX({CD(col)},Model!$B$5):INDEX({CD(col)},Model!$B$6)")
    T1, T2 = 12, 11 + M
    R = lambda col: f'=Model!${col}${T1}:${col}${T2}'

    ws.set_row_pixels(3, 10)
    pf = b.picker(4, 0, 'Food', 'Rice (local)', '=Model!$H$12:$H$26', tip='Pick any of the 15 foods')
    pm = b.picker(4, 2, 'Month', months[-2], f'=Model!$A${T1}:$A${T2}', nf='mmm yyyy', tip='January 2019 to November 2026')
    ws.set_row_pixels(5, 10)
    now = lambda col: f'INDEX(Model!${col}${T1}:${col}${T2},Model!$B$7)'
    na = lambda x: f'=IF(ISNUMBER({x}),{x},"n/a")'
    chg = lambda x: f'IF(ISNUMBER({x}),IF({x}>=0,"▲ ","▼ ")&TEXT(ABS({x}),"0%")&" on the same markets a year ago","Too few markets to compare")'
    b.kpi(6, 0, 'Typical price, both states', na(now('B')), '₦#,##0', '="Naira per "&Model!$B$4', R('B'), VIOLET)
    b.kpi(6, 1, 'Borno', na(now('C')), '₦#,##0', '=' + chg('Model!$E$4').replace(' on the same markets a year ago', ' in a year'), R('C'), TEAL)
    b.kpi(6, 2, 'Yobe', na(now('D')), '₦#,##0', '=' + chg('Model!$E$5').replace(' on the same markets a year ago', ' in a year'), R('D'), AMBER)
    b.kpi(6, 3, 'Change in a year', na('Model!$E$6'), '+0%;-0%;0%', '="Same markets, "&Model!$E$7&" of them"', '=Model!$I$30:$I$37', BLUE, 'column')
    b.kpi(6, 4, 'Below its highest price', f'=IF(ISNUMBER({now("B")}),1-{now("B")}/Model!$E$8,"n/a")', '0%', '="Peak ₦"&TEXT(Model!$E$8,"#,##0")&" in "&TEXT(Model!$E$9,"mmm yyyy")', R('B'), PINK)
    b.kpi(6, 5, 'Markets reporting', '=' + now('E'), '0', '="Prices for this food in "&TEXT(Model!$B$3,"mmm yyyy")', R('E'), GREY, 'column')
    ws.set_row_pixels(10, 12)
    b.strip(11, '=TEXT(Model!$B$3,"mmmm yyyy")&": "&COUNTIF(Model!$J$12:$J$26,"<0")&" of "&COUNT(Model!$J$12:$J$26)&" foods with enough prices cost less than a year before."&IF(COUNT(Model!$J$12:$J$26)=0,""," Biggest fall: "&INDEX(Model!$H$12:$H$26,MATCH(MIN(Model!$J$12:$J$26),Model!$J$12:$J$26,0))&" ("&TEXT(MIN(Model!$J$12:$J$26),"+0%;-0%")&"). Biggest rise: "&INDEX(Model!$H$12:$H$26,MATCH(MAX(Model!$J$12:$J$26),Model!$J$12:$J$26,0))&" ("&TEXT(MAX(Model!$J$12:$J$26),"+0%;-0%")&").")')
    ws.set_row_pixels(12, 12)

    _, _, w = b.panel(13, 28, 0, 5, '=Model!$B$2&": typical price each month (naira per "&Model!$B$4&")"', 'The middle price across markets. A gap means fewer than 4 markets reported that month.')
    ch = b.chart('line')
    for col, colour in (('C', TEAL), ('D', AMBER)):
        ch.add_series({'categories': R('A'), 'values': R(col), 'name': f'=Model!${col}$11', 'line': {'color': colour, 'width': 2.25}})
    ch.add_series({'categories': R('A'), 'values': R('G'), 'name': 'Chosen month', 'line': {'none': True}, 'marker': {'type': 'circle', 'size': 10, 'fill': {'color': GOLD}, 'border': {'color': CARD}}})
    b.place(ch, 15, 0, w, 272, alt='Line chart of the monthly price in Borno and Yobe', x=time_axis(), y={'num_format': '₦#,##0', 'min': 0})
    ws.set_row_pixels(29, 14)

    _, _, w = b.panel(30, 47, 0, 2, '="Change in a year, every food, "&TEXT(Model!$B$3,"mmm yyyy")', 'Each market is compared only with itself. Foods with fewer than 4 matched markets are left out.')
    ch = b.chart('bar', 'stacked')
    for col, colour in (('N', TEAL), ('O', PINK)):
        ch.add_series({'categories': '=Model!$L$12:$L$26', 'values': f'=Model!${col}$12:${col}$26', 'name': 'Cheaper' if col == 'N' else 'Dearer', 'fill': {'color': colour}, 'gap': 35, 'data_labels': label(num_format='+0%;-0%;;', position='inside_base')})
    b.place(ch, 32, 0, w, 318, alt='Bar chart of the yearly change for every food', x={'visible': False, 'major_gridlines': {'visible': False}},
            y={'reverse': True, 'label_position': 'low', 'major_gridlines': {'visible': False}, 'num_font': {'name': FONT, 'size': 9, 'color': INK}})

    _, _, w = b.panel(30, 47, 3, 5, '=Model!$B$2&" every "&TEXT(Model!$B$3,"mmmm")', 'The same month each year, so harvest seasons do not mislead. Both states, naira per unit.')
    ch = b.chart('column')
    ch.add_series({'categories': '=Model!$H$30:$H$37', 'values': '=Model!$I$30:$I$37', 'fill': {'color': VIOLET}, 'gap': 45, 'data_labels': label(num_format='#,##0')})
    b.place(ch, 32, 3, w, 318, legend=False, alt='Column chart of the price in the same month of each year', y={'num_format': '₦#,##0', 'min': 0})
    ws.set_row_pixels(48, 14)

    for bl, title, start, note in ((0, 'Cheapest markets', 0, 'Lowest prices for this food and month'), (3, 'Dearest markets', 1, 'Highest prices for this food and month')):
        b.panel(49, 59, bl, bl + 2, title, note)
        o = 1 + 4 * bl
        for c1, c2, h, al in ((o, o, '#', 'center'), (o + 1, o + 4, 'Market', 'left'), (o + 5, o + 6, 'State', 'left'), (o + 8, o + 9, 'Price', 'center'), (o + 10, o + 10, 'In a year', 'center')):
            b.merge(51, c1, c2, h, F(bold=True, font_size=9, font_color=SOFT, bg_color=CARD, bottom=1, bottom_color=LINE, align=al))
        ws.write_blank(51, o + 7, None, F(bg_color=CARD, bottom=1, bottom_color=LINE))
        for i in range(7):
            r, q = 52 + i, 42 + i
            z = 'HIJKL' if not start else 'NOPQR'
            for c1, c2, col, k in ((o, o, z[0], dict(align='center', font_color=SOFT)), (o + 1, o + 4, z[1], dict(bold=True)), (o + 5, o + 6, z[2], {}), (o + 8, o + 9, z[3], dict(num_format='₦#,##0', align='center')), (o + 10, o + 10, z[4], dict(num_format='+0%;-0%;0%', align='center'))):
                b.merge(r, c1, c2, f'=Model!${col}${q}', F(**{'font_color': INK, 'bg_color': CARD, **k}))
        ws.conditional_format(52, o + 10, 58, o + 10, {'type': 'cell', 'criteria': '<', 'value': 0, 'format': b.wb.add_format({'font_color': '#4FD1B5'})})
        ws.conditional_format(52, o + 10, 58, o + 10, {'type': 'formula', 'criteria': f'=AND(ISNUMBER({xl_rowcol_to_cell(52, o + 10)}),{xl_rowcol_to_cell(52, o + 10)}>0)', 'format': b.wb.add_format({'font_color': '#F48FB1'})})
    ws.set_row_pixels(60, 14)
    b.panel(61, 67, 0, 5, 'How to read this', None)
    for i, t in enumerate(('Pick a food and a month in the gold cells. Every card, chart and table follows.', 'Typical price is the median: the middle price when all markets are put in order. One very high or low price does not move it.',
                           'Yearly change compares each market with itself 12 months earlier, because the markets surveyed change from month to month.', 'Prices are in naira and are not adjusted for general inflation. Borno and Yobe are the only two states surveyed every year.')):
        ws.set_row_pixels(62 + i, 24)
        b.merge(62 + i, 1, 23, t, F(font_color=INK, bg_color=CARD, indent=1))
    ws.set_row_pixels(66, 6); ws.set_row_pixels(67, 6)
    b.merge(69, 1, 23, 'Data licence: CC BY-IGO. By Musa Mubarak Abdulaziz, themusamubarak.name.ng', F(font_size=9, font_color=SOFT, bg_color=BG))

    # ---------- model ----------
    m.set_tab_color(AMBER); m.hide_gridlines(2)
    m.set_column('A:G', 15, F()); m.set_column('H:H', 20, F()); m.set_column('I:R', 15, F())
    head = F(bold=True, font_color='#FFFFFF', bg_color=CARD, text_wrap=True)
    P, D0, MY = '+0%;-0%;0%', '#,##0', 'mmm yyyy'
    m.write('A1', 'Working sheet behind the dashboard. Change the gold cells on the Dashboard, not this sheet. An #N/A here is deliberate: it leaves a gap in a chart.', F(bold=True))
    med = lambda cond, what: f'IF(SUMPRODUCT({cond})<4,NA(),MEDIAN(IF({cond}=1,{what})))'
    yr = '(sel_month=$B$3)*ISNUMBER(sel_change)'
    for r, (n, v, nf, arr) in enumerate((('Food', f'=Dashboard!{pf}', None, 0), ('Month', f'=Dashboard!{pm}', MY, 0), ('Unit', f'=INDEX({CD("E")},B5)', None, 0), ('First row of the food', f'=MATCH(B2,{CD("A")},0)', None, 0),
                                         ('Last row of the food', f'=B5+COUNTIF({CD("A")},B2)-1', None, 0), ('Place of the month', f'=MATCH(B3,A{T1}:A{T2},0)', None, 0)), 1):
        m.write(r, 0, n, F()); b.put(m, (r, 1), v, F(bold=True, **({'num_format': nf} if nf else {})))
    for r, (n, v, nf) in enumerate((('Borno, change in a year', '=' + med(yr + '*(sel_state="Borno")', 'sel_change'), P), ('Yobe, change in a year', '=' + med(yr + '*(sel_state="Yobe")', 'sel_change'), P), ('Both, change in a year', '=' + med(yr, 'sel_change'), P),
                                    ('Matched markets', f'=SUMPRODUCT({yr})', D0), ('Highest typical price', f'=MAX(IF(ISNUMBER(B{T1}:B{T2}),B{T1}:B{T2}))', D0), ('Month of the highest', f'=INDEX(A{T1}:A{T2},MATCH(E8,B{T1}:B{T2},0))', MY)), 3):
        m.write(r, 3, n, F()); b.put(m, (r, 4), v, F(bold=True, num_format=nf), array=True)
    for q, h in enumerate(['Month', 'Both', 'Borno', 'Yobe', 'Markets', '', 'Chosen month', 'Food', 'First row', 'Change in a year', 'Sort key', 'Sorted: food', 'Sorted: change', 'Cheaper', 'Dearer']):
        m.write(10, q, h, head)
    for i, t in enumerate(months):
        r = T1 + i
        m.write_datetime(r - 1, 0, t, F(num_format=MY))
        c0 = f'(sel_month=$A{r})'
        for col, cond in (('B', f'{c0}*1'), ('C', f'{c0}*(sel_state="Borno")'), ('D', f'{c0}*(sel_state="Yobe")')):
            b.put(m, f'{col}{r}', '=' + med(cond, 'sel_price'), F(num_format=D0), array=True)
        b.put(m, f'E{r}', f'=SUMPRODUCT({c0}*1)', F())
        b.put(m, f'G{r}', f'=IF(A{r}=$B$3,IF(ISNUMBER(C{r}),C{r},D{r}),NA())', F(num_format=D0))
    for i, f in enumerate(foods):
        r = 12 + i
        m.write(f'H{r}', f, F())
        b.put(m, f'I{r}', f'=MATCH(H{r},{CD("A")},0)', F())
        blk = lambda col: f'INDEX({CD(col)},$I{r}):INDEX({CD(col)},$I{r}+COUNTIF({CD("A")},$H{r})-1)'
        cond = f'({blk("B")}=$B$3)*ISNUMBER({blk("H")})'
        b.put(m, f'J{r}', f'=IF(SUMPRODUCT({cond})<4,"",MEDIAN(IF({cond}=1,{blk("H")})))', F(num_format=P), array=True)
        b.put(m, f'K{r}', f'=IF(J{r}="",999,J{r})+ROW()/10000000', F(num_format='0.0000000'))
        b.put(m, f'L{r}', f'=INDEX($H$12:$H$26,MATCH(SMALL($K$12:$K$26,ROW()-11),$K$12:$K$26,0))', F())
        b.put(m, f'M{r}', f'=INDEX($J$12:$J$26,MATCH(L{r},$H$12:$H$26,0))', F(num_format=P))
        b.put(m, f'N{r}', f'=IF(M{r}="",0,MIN(M{r},0))', F(num_format=P))
        b.put(m, f'O{r}', f'=IF(M{r}="",0,MAX(M{r},0))', F(num_format=P))
    m.write('H29', 'Same month each year', head); m.write('I29', 'Typical price', head)
    for i in range(8):
        r = 30 + i
        m.write(f'H{r}', 2019 + i, F())
        b.put(m, f'I{r}', f'=IFERROR(INDEX($B${T1}:$B${T2},MATCH(DATE(H{r},MONTH($B$3),1),$A${T1}:$A${T2},0)),NA())', F(num_format=D0))
    m.write('H40', 'Cheapest markets', F(bold=True, font_color=TEAL)); m.write('N40', 'Dearest markets', F(bold=True, font_color=TEAL))
    for q, h in enumerate(['Place', 'Market', 'State', 'Price', 'Change in a year', 'Row in data']):
        m.write(40, 7 + q, h, head); m.write(40, 13 + q, h, head)
    for i in range(7):
        r = 42 + i
        # Price plus a tiny amount for the row, so two markets with the same price both appear.
        for a, fn, z in (('H', 'SMALL', 'HIJKLM'), ('N', 'LARGE', 'NOPQRS')):
            key = 'IF(sel_month=$B$3,sel_price+ROW(sel_price)/100000000)'
            b.put(m, f'{z[0]}{r}', f'=IF({i + 1}>INDEX($E${T1}:$E${T2},$B$7),"",{i + 1})', F())
            b.put(m, f'{z[5]}{r}', f'=IF({z[0]}{r}="","",MATCH({fn}({key},{z[0]}{r}),{key},0))', F(), array=True)
            for col, nm, nf in ((z[1], 'sel_market', None), (z[2], 'sel_state', None), (z[3], 'sel_price', D0), (z[4], 'sel_change', P)):
                b.put(m, f'{col}{r}', f'=IF({z[0]}{r}="","",' + (f'IF(INDEX({nm},{z[5]}{r})="","",ROUND(INDEX({nm},{z[5]}{r}),2))' if nm == 'sel_change' else f'INDEX({nm},{z[5]}{r})') + ')', F(num_format=nf) if nf else F())

    cols = [('Food', 18, None, None), ('Month', 11, MY, None), ('State', 9, None, None), ('Market', 26, None, None), ('Unit', 11, None, None), ('Price (naira per unit)', 13, '#,##0.00', None),
                           ('Same market, a year earlier', 15, '#,##0.00', None), ('Change in a year', 11, P, '=IF(G{r}="","",F{r}/G{r}-1)'), ('Year', 7, None, None)]
    df = frame(cache, [x[0] for x in cols], len(rows))
    pivots = [{'title': 'Average price of each food, year by year (naira per unit)', 'at': 'A8', 'row': 'Food', 'col': 'Year', 'page': 'State', 'total': False, 'data': [('Average price', 'Price (naira per unit)', 'average', 3)]},
              {'title': 'How much each market has reported', 'at': 'L8', 'row': 'Market', 'data': [('Prices collected', 'Price (naira per unit)', 'count', 3), ('First year', 'Year', 'min', 1), ('Last year', 'Year', 'max', 1)]}]
    pivot.write_sheet(b, df, pivots, BLUE)
    b.table('Clean Data', cols, rows, 'tblPrices', TEAL)
    b.notes('Cleaning Log', 'Cleaning log', [('p', 'How the World Food Programme file became the clean table. The Rows column shows what was left after each step.'), ('head', ['Step', 'Rows', 'What was done', 'Rows left out', 'Reason'])] +
            [('row', [i, f'{n:,}', a, f'{step[i - 2][1] - n:,}' if i > 1 else '0', why]) for i, ((a, n), why) in enumerate(zip(step, (
                'The full download, exactly as published.', 'The only two states surveyed every year, so the trend is fair.', 'Wholesale prices are for large sacks and are not comparable.', 'Earlier years cover few markets.',
                'Everyday foods with steady records. Fuel, wages and rarely recorded foods are left out.', 'The same food in another measure would distort the price.', 'More than 3 times above or below the middle price for that food and month.')), 1)] +
            [('row', [8, f'{len(rows):,}', 'Changed prices to one kilogram, one litre or one tray of 30 eggs.', '0', 'Markets sell in odd measures such as 2.7 kg, so foods could not be compared.']),
             ('row', [9, f'{len(rows):,}', 'Matched each price with the same food and market 12 months earlier.', '0', f'{sum(1 for x in rows if x[6] is not None):,} rows have a match. The rest stay blank.'])], widths=(6, 12, 52, 16, 62))
    b.notes('Data Dictionary', 'Data dictionary: Clean Data', [('head', ['Field', 'Type', 'Meaning'])] + [('row', x) for x in (
        ['Food', 'Text', 'One of 15 foods.'], ['Month', 'Date', 'First day of the month in which the price was collected.'], ['State', 'Text', 'Borno or Yobe.'], ['Market', 'Text', 'Market name as published.'],
        ['Unit', 'Text', 'What the price buys: 1 kg, 1 litre or a tray of 30 eggs.'], ['Price (naira per unit)', 'Number', 'Raw price divided by the size of the measure.'],
        ['Same market, a year earlier', 'Number', 'Price of the same food in the same market 12 months before. Blank if none was collected.'], ['Change in a year', 'Formula', 'Price divided by the price a year earlier, minus 1.'], ['Year', 'Number', 'Year of the month, for the pivot tables.'])], widths=(28, 14, 80))
    b.table('Raw Data', [('Date', 12, 'yyyy-mm-dd', None), ('State', 9, None, None), ('Market', 26, None, None), ('Food', 18, None, None), ('Measure', 10, None, None), ('Price (as published)', 13, '#,##0.00', None), ('Decision', 11, None, None)], raw, 'tblRaw')
    b.save()
    return df, pivots, ('Month',)


if __name__ == '__main__':
    for x in step: print(*x)
    build(make, str(here.parent.parent / 'assets/excel/Borno-Yobe-Food-Prices.xlsx'), sys.argv[1])
