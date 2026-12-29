"""Africa Economic Pulse. Usage: python africa.py <path to recalc.py>"""
import sys
from pathlib import Path

import openpyxl

import pivot
from kit import *

here = Path(__file__).parent
src = openpyxl.load_workbook(here / 'source/africa-original.xlsx', data_only=True)
clean = [list(r) for r in src['Clean Data'].iter_rows(min_row=2, values_only=True)]
raw = [list(r) for r in src['Raw Data'].iter_rows(min_row=2, values_only=True)]
meta = [list(r) for r in src['Raw Country Metadata'].iter_rows(min_row=2, values_only=True)]
countries = [src['Model'].cell(r, 1).value for r in range(8, 26)]
regions = ['North Africa', 'West Africa', 'East Africa', 'Central Africa', 'Southern Africa']
N = len(clean) + 1
CD = lambda col: f"'Clean Data'!${col}$2:${col}${N}"
NAME, YEAR = CD('B'), CD('F')


def get(col, who, year, missing=None):
    """One value for a country and year. Blank source values stay blank instead of becoming zero."""
    s = f'SUMIFS({CD(col)},{NAME},{who},{YEAR},{year})'
    return '=' + s if missing is None else f'=IF(COUNTIFS({NAME},{who},{YEAR},{year},{CD(col)},"<>")=0,{missing},{s})'


def make(path, cache):
    b = Book(path, 'Africa Economic Pulse', cache)
    F = b.fmt
    ws = b.dashboard('Africa Economic Pulse', 'GDP, growth, prices, jobs and electricity in 18 African economies, 2000 to 2025. Source: World Bank, World Development Indicators.', 87)
    m = b.sheet('Model')

    # ---------- dashboard ----------
    ws.set_row_pixels(3, 10)
    pc = b.picker(4, 0, 'Country', 'Nigeria', '=Model!$A$8:$A$25', tip='Pick any of the 18 countries')
    py = b.picker(4, 2, 'Year', 2024, '=Model!$A$31:$A$56', tip='2000 to 2025')
    pv = b.picker(4, 4, 'Compare', 'South Africa', '=Model!$A$8:$A$25', tip='Pick a second country')
    ws.set_row_pixels(5, 10)
    me = lambda col: f'INDEX(Model!${col}$8:${col}$25,Model!$B$5)'
    prev = "SUMIFS({0},{1},Model!$B$2,{2},Model!$B$3-1)".format(CD('G'), NAME, YEAR)
    arrow = lambda a, z: f'IF({a}>={z},"▲ above","▼ below")'
    b.kpi(6, 0, 'GDP (US$ billion)', '=' + me('C'), '$#,##0.0',
          f'=IF(Model!$B$3=2000,"First year in the data",IF({me("C")}>={prev},"▲ ","▼ ")&TEXT(ABS({me("C")}/{prev}-1),"0.0%")&" on "&(Model!$B$3-1)&" in dollars")', '=Model!$I$31:$I$56')
    b.kpi(6, 1, 'GDP per person (US$)', '=' + me('D'), '$#,##0', f'="Rank "&(COUNTIF(Model!$D$8:$D$25,">"&{me("D")})+1)&" of 18"', '=Model!$B$31:$B$56')
    b.kpi(6, 2, 'Real GDP growth', '=' + me('E'), '0.0%', f'={arrow(me("E"), "Model!$E$26")}&" the median, "&TEXT(Model!$E$26,"0.0%")', '=Model!$E$31:$E$56', kind='column')
    b.kpi(6, 3, 'Inflation', f'=IF({me("F")}="","n/a",{me("F")})', '0.0%', f'=IF({me("F")}="","Not reported by the source",{arrow(me("F"), "Model!$F$26")}&" the median, "&TEXT(Model!$F$26,"0.0%"))', '=Model!$F$31:$F$56', AMBER)
    b.kpi(6, 4, 'Unemployment', '=' + me('G'), '0.0%', '="ILO estimate, "&Model!$B$3', '=Model!$G$31:$G$56', BLUE)
    b.kpi(6, 5, 'Access to electricity', f'=IF({me("H")}="","n/a",{me("H")})', '0.0%', f'="Population "&TEXT({me("I")},"#,##0.0")&" million"', '=Model!$H$31:$H$55', VIOLET)
    ws.set_row_pixels(10, 12)
    b.strip(11, f'=Model!$B$2&" in "&Model!$B$3&": number "&INDEX(Model!$L$8:$L$25,Model!$B$5)&" of 18 by GDP, with "&TEXT({me("C")}/Model!$C$26,"0.0%")&" of the group\'s total. The economy "&IF({me("E")}>=0,"grew ","shrank ")&TEXT(ABS({me("E")}),"0.0%")&" while the median country"&IF(Model!$E$26>=0," grew "," shrank ")&TEXT(ABS(Model!$E$26),"0.0%")&"."')
    ws.set_row_pixels(12, 12)

    line = lambda col, colour, **k: {'categories': '=Model!$J$31:$J$56', 'values': f'=Model!${col}$31:${col}$56', 'name': f'=Model!${col}$30', 'line': {'color': colour, 'width': 2.25, **k}}
    years = time_axis(5)
    _, _, w = b.panel(13, 28, 0, 2, 'GDP per person (US$)', 'Dashed line: simple average of the 18 countries')
    ch = b.chart('line')
    for col, colour, k in (('B', TEAL, {}), ('C', AMBER, {}), ('D', SOFT, {'dash_type': 'dash', 'width': 1.5})):
        ch.add_series(line(col, colour, **k))
    b.place(ch, 15, 0, w, 272, alt='Line chart of GDP per person for the two chosen countries and the average', x=years, y={'num_format': '$#,##0'})

    _, _, w = b.panel(13, 28, 3, 5, '="GDP ranking in "&Model!$B$3&" (US$ billion)"', '="Highlighted: "&Model!$B$2&". All 18 together: $"&TEXT(Model!$C$26,"#,##0")&" billion"')
    ch = b.chart('bar', 'stacked')
    for col, colour in (('P', TEAL), ('Q', GREY)):
        ch.add_series({'categories': '=Model!$O$8:$O$25', 'values': f'=Model!${col}$8:${col}$25', 'fill': {'color': colour}, 'gap': 35,
                       'data_labels': label(num_format='#,##0;;', position='inside_base')})
    b.place(ch, 15, 3, w, 272, legend=False, alt='Bar chart ranking the 18 countries by GDP', x={'visible': False, 'major_gridlines': {'visible': False}},
            y={'reverse': True, 'major_gridlines': {'visible': False}, 'num_font': {'name': FONT, 'size': 8, 'color': INK}})
    ws.set_row_pixels(29, 14)

    # Growth and inflation get a chart each: one shared scale, or two different ones, would mislead.
    _, _, w = b.panel(30, 45, 0, 2, '=Model!$B$2&": growth and inflation"', '=IF(Model!$B$6=0,"Two charts, because the two rates can be very different sizes","No inflation figure in "&Model!$B$6&" of 26 years, so the line has a gap")')
    ch = b.chart('column')
    ch.add_series({'categories': '=Model!$J$31:$J$56', 'values': '=Model!$E$31:$E$56', 'name': 'Real GDP growth', 'fill': {'color': TEAL}, 'gap': 40, 'invert_if_negative': True, 'invert_if_negative_color': PINK})
    b.place(ch, 32, 0, w, 134, alt='Column chart of real GDP growth', x={**years, 'label_position': 'low'}, y={'num_format': '0%'})
    ch = b.chart('line')
    ch.add_series({**line('F', AMBER), 'name': 'Inflation'})
    b.place(ch, 39, 0, w, 134, alt='Line chart of inflation', x=years, y={'num_format': '0%'})

    _, _, w = b.panel(30, 45, 3, 5, '="Income and electricity in "&Model!$B$3', '=IF(COUNT(Model!$H$8:$H$25)=0,"Electricity figures for "&Model!$B$3&" are not published yet. Pick 2024 or earlier.","Lowest access: "&INDEX(Model!$A$8:$A$25,MATCH(MIN(Model!$H$8:$H$25),Model!$H$8:$H$25,0))&" at "&TEXT(MIN(Model!$H$8:$H$25),"0.0%")&". Each dot is a country.")')
    ch = b.chart('scatter')
    dot = lambda fill, size: {'type': 'circle', 'size': size, 'fill': {'color': fill}, 'border': {'color': CARD}}
    ch.add_series({'name': 'Other countries', 'categories': '=Model!$T$8:$T$25', 'values': '=Model!$U$8:$U$25', 'marker': dot(GREY, 8)})
    ch.add_series({'name': '=Model!$B$2', 'categories': '=Model!$T$28:$T$28', 'values': '=Model!$U$28:$U$28', 'marker': dot(TEAL, 12), 'data_labels': {'series_name': True, 'position': 'right', 'font': {'name': FONT, 'size': 10, 'bold': True, 'color': INK}}})
    ch.add_series({'name': '=Model!$B$4', 'categories': '=Model!$T$29:$T$29', 'values': '=Model!$U$29:$U$29', 'marker': dot(AMBER, 12), 'data_labels': {'series_name': True, 'position': 'left', 'font': {'name': FONT, 'size': 10, 'bold': True, 'color': INK}}})
    t = lambda s: {'name': s, 'name_font': {'name': FONT, 'size': 9, 'color': SOFT, 'bold': False}}
    b.place(ch, 32, 3, w, 272, legend=False, alt='Scatter chart of GDP per person against access to electricity', x={**t('GDP per person (US$)'), 'num_format': '$#,##0', 'min': 0, 'major_gridlines': {'visible': False}},
            y={**t('People with electricity'), 'num_format': '0%', 'min': 0, 'max': 1})
    ws.set_row_pixels(46, 14)

    # Scorecard
    b.panel(47, 67, 0, 3, '="Scorecard: all 18 countries in "&Model!$B$3', 'Sorted by GDP. Stronger colour means a higher figure.')
    spans = [(1, 2, 'Country', 'O', None), (3, 5, 'Region', 'B', None), (6, 7, 'GDP ($bn)', 'C', '#,##0.0'), (8, 9, 'Per person', 'D', '$#,##0'), (10, 11, 'Growth', 'E', '0.0%'),
             (12, 13, 'Inflation', 'F', '0.0%'), (14, 14, 'Jobless', 'G', '0.0%'), (15, 15, 'Power', 'H', '0%')]
    ws.set_row_pixels(49, 24)
    for c1, c2, h, col, nf in spans:
        b.merge(49, c1, c2, h, F(bold=True, font_size=9, font_color=SOFT, bg_color=CARD, bottom=1, bottom_color=LINE, align='left' if not nf else 'center', indent=1 if not nf else 0))
        for i in range(18):
            r = 50 + i
            v = f'=Model!$O${8 + i}' if col == 'O' else f'=INDEX(Model!${col}$8:${col}$25,MATCH(Model!$O${8 + i},Model!$A$8:$A$25,0))'
            if col in 'FH':
                v = f'=IF({v[1:]}="","n/a",{v[1:]})'
            b.merge(r, c1, c2, v, F(font_color=INK, bg_color=CARD, font_size=9, align='left' if not nf else 'center', indent=1 if not nf else 0, **({'num_format': nf} if nf else {})))
    for c, hi in ((8, '#1B6F78'), (12, '#8A5A10'), (14, '#2B62A8'), (15, '#5F559F')):
        ws.conditional_format(50, c, 67, c, {'type': '2_color_scale', 'min_color': CARD, 'max_color': hi, **({'max_type': 'num', 'max_value': .4} if c == 12 else {})})
    ws.conditional_format(50, 10, 67, 10, {'type': '3_color_scale', 'min_color': '#93385A', 'mid_color': CARD, 'max_color': '#157A68', 'mid_type': 'num', 'mid_value': 0, 'min_type': 'num', 'min_value': -.1, 'max_type': 'num', 'max_value': .1})
    ws.conditional_format(50, 1, 67, 7, {'type': 'formula', 'criteria': '=$B51=Model!$B$2', 'format': b.wb.add_format({'bold': True, 'font_color': GOLD})})

    # Region share
    _, _, w = b.panel(47, 57, 4, 5, '="Share of GDP by region, "&Model!$B$3')
    ch = b.chart('doughnut')
    ch.add_series({'categories': '=Model!$A$60:$A$64', 'values': '=Model!$B$60:$B$64', 'points': [{'fill': {'color': c}, 'border': {'color': CARD, 'width': 2}} for c in (TEAL, AMBER, BLUE, PINK, VIOLET)],
                   'data_labels': {'percentage': True, 'font': {'name': FONT, 'size': 10, 'bold': True, 'color': '#FFFFFF'}}})
    ch.set_hole_size(58)
    b.place(ch, 49, 4, w, 176, alt='Doughnut chart of GDP share by region', legend_pos='right')
    # Fastest growth
    b.panel(59, 67, 4, 5, '="Fastest growth in "&Model!$B$3', '=IF(ISNUMBER(MATCH(Model!$B$2,Model!$B$69:$B$73,0)),Model!$B$2&" is in the top five.",Model!$B$2&" was number "&(COUNTIF(Model!$E$8:$E$25,">"&INDEX(Model!$E$8:$E$25,Model!$B$5))+1)&" of 18.")')
    for i in range(5):
        r = 61 + i
        b.merge(r, 17, 17, i + 1, F(font_color=SOFT, bg_color=CARD, align='center'))
        b.merge(r, 18, 20, f'=Model!$B${69 + i}', F(font_color=INK, bg_color=CARD, bold=True))
        b.merge(r, 21, 22, f'=Model!$C${69 + i}', F(font_color=CARD, bg_color=CARD, num_format=';;;'))
        b.merge(r, 23, 23, f'=Model!$C${69 + i}', F(font_color=INK, bg_color=CARD, num_format='0.0%', align='center'))
    ws.conditional_format(61, 21, 65, 21, {'type': 'data_bar', 'bar_color': TEAL, 'bar_solid': True, 'bar_only': True, 'min_type': 'num', 'min_value': 0, 'bar_border_color': TEAL})
    for r in range(47, 68):
        ws.set_row_pixels(r, 21)
    ws.set_row_pixels(68, 14)

    # Findings
    b.panel(69, 85, 0, 5, 'What the data shows, 2000 to 2024', 'These five points are about the whole period, so they do not change with the drop-downs.')
    points = [
        ('Nigeria slipped from first to fourth.', 'It was the largest of the 18 economies in 2014 (US$574 bn) and fourth in 2024 (US$252 bn). GDP per person fell from US$3,190 in 2019 to US$1,084. Most of that is the naira losing value: real growth stayed between 3.3% and 4.3% a year from 2022 to 2024.'),
        ('Ethiopia grew fastest.', 'It averaged 8.5% real growth a year from 2001 to 2024, ahead of Rwanda (7.4%) and Tanzania (6.2%). South Africa was slowest at 2.1%.'),
        ('Prices rose very unevenly in 2024.', 'Inflation was highest in Nigeria (33.2%), Egypt (28.3%) and Angola (28.2%), and below 2% in Rwanda, Morocco and Senegal.'),
        ('Rwanda connected the most people.', 'Electricity access went from 6.2% to 72.0% of people between 2000 and 2024, the biggest gain of the 18. Kenya added 61.8 points.'),
        ('The group is over four times larger.', 'Combined GDP rose from US$554 bn in 2000 to US$2.43 trillion in 2024 in current dollars. South Africa and Egypt hold a third of it.')]
    for i, (h, t_) in enumerate(points):
        r = 72 + i * 2
        ws.set_row_pixels(r, 38)
        ws.set_row_pixels(r + 1, 6)
        b.merge(r, 1, 6, h, F(bold=True, font_size=11, font_color=GOLD, bg_color=CARD, indent=1, text_wrap=True))
        b.merge(r, 7, 22, t_, F(font_color=INK, bg_color=CARD, text_wrap=True))
    for r in (82, 83, 84, 85):
        ws.set_row_pixels(r, 4)
    b.merge(87, 1, 23, 'Growth is measured in constant prices. GDP and GDP per person are in current US dollars, so exchange rates move them. The 2025 figures are the latest release and may be revised. By Musa Mubarak Abdulaziz, themusamubarak.name.ng', F(font_size=9, font_color=SOFT, bg_color=BG))

    # ---------- model ----------
    m.set_tab_color(AMBER)
    m.hide_gridlines(2)
    m.set_column('A:B', 20, F())
    m.set_column('C:L', 13, F())
    m.set_column('M:M', 3)
    m.set_column('N:Q', 15, F())
    m.set_column('R:S', 3)
    m.set_column('T:U', 16, F())
    H = lambda r, c, t: m.write(r, c, t, F(bold=True, font_size=12, font_color=TEAL))
    head = F(bold=True, font_color='#FFFFFF', bg_color=CARD, text_wrap=True)
    m.write('A1', 'Working sheet behind the dashboard. Change the gold cells on the Dashboard, not this sheet.', F(bold=True))
    for r, (n, v) in enumerate((('Country', f'=Dashboard!{pc}'), ('Year', f'=Dashboard!{py}'), ('Compare', f'=Dashboard!{pv}'), ('Row of the country', '=MATCH(B2,A8:A25,0)'), ('Years without inflation', f'=26-COUNTIFS({NAME},B2,{CD("J")},"<>")')), 1):
        m.write(r, 0, n, F())
        b.put(m, (r, 1), v, F(bold=True))
    P, D2, D0 = '0.0%', '#,##0.0', '#,##0'
    for c, h in enumerate(['Country', 'Region', 'GDP ($bn)', 'GDP per person', 'Real growth', 'Inflation', 'Unemployment', 'Electricity', 'Population (m)', 'GDP sort key', 'Growth sort key', 'GDP rank']):
        m.write(6, c, h, head)
    for i, n in enumerate(countries):
        r = 8 + i
        m.write(f'A{r}', n, F())
        a = f'$A{r}'
        for col, v, nf in (('B', f'=INDEX({CD("D")},MATCH({a},{NAME},0))', None), ('C', get('G', a, '$B$3'), D2), ('D', get('H', a, '$B$3'), D0), ('E', get('I', a, '$B$3'), P), ('F', get('J', a, '$B$3', '""'), P),
                           ('G', get('K', a, '$B$3'), P), ('H', get('M', a, '$B$3', '""'), P), ('I', get('L', a, '$B$3'), D2), ('J', f'=C{r}+ROW()/10000000', '0.0000000'), ('K', f'=E{r}+ROW()/10000000', '0.0000000'),
                           ('L', f'=RANK(J{r},$J$8:$J$25)', None), ('O', f'=INDEX($A$8:$A$25,MATCH(N{r},$L$8:$L$25,0))', None), ('P', f'=IF(O{r}=$B$2,INDEX($C$8:$C$25,MATCH(O{r},$A$8:$A$25,0)),0)', D2),
                           ('Q', f'=IF(O{r}=$B$2,0,INDEX($C$8:$C$25,MATCH(O{r},$A$8:$A$25,0)))', D2), ('T', f'=IF(OR({a}=$B$2,{a}=$B$4,H{r}=""),NA(),D{r})', D0), ('U', f'=IF(OR({a}=$B$2,{a}=$B$4,H{r}=""),NA(),H{r})', P)):
            b.put(m, f'{col}{r}', v, F(num_format=nf) if nf else F())
        m.write(f'N{r}', i + 1, F())
    for c, h in ((13, 'GDP rank'), (14, 'Country'), (15, 'Chosen country'), (16, 'Other countries'), (19, 'Dots: GDP per person'), (20, 'Dots: electricity')):
        m.write(6, c, h, head)
    m.write('A26', 'Total, or median', F(bold=True))
    for cell, v, nf in (('C26', '=SUM(C8:C25)', D2), ('E26', '=MEDIAN(E8:E25)', P), ('F26', '=MEDIAN(F8:F25)', P)):
        b.put(m, cell, v, F(num_format=nf, bold=True))
    for r, who, p in ((28, '$B$2', 'S'), (29, '$B$4', 'C')):
        b.put(m, f'S{r}', '', F())
        row = f'MATCH({who},$A$8:$A$25,0)'
        b.put(m, f'T{r}', f'=IF(INDEX($H$8:$H$25,{row})="",NA(),INDEX($D$8:$D$25,{row}))', F(num_format=D0))
        b.put(m, f'U{r}', f'=IF(INDEX($H$8:$H$25,{row})="",NA(),INDEX($H$8:$H$25,{row}))', F(num_format=P))
    m.write('T30', 'An #N/A here is deliberate: it leaves a gap in a chart instead of a false zero.', F(italic=True))
    for c, h in enumerate(['Year', '=B2', '=IF(B4=B2,B4&" (same country)",B4)', 'Average of 18', 'Real growth', 'Inflation', 'Unemployment', 'Electricity', 'GDP ($bn)', 'Date for charts']):
        b.put(m, (29, c), h, head)
    for i in range(26):
        r = 31 + i
        m.write(f'A{r}', 2000 + i, F())
        b.put(m, f'J{r}', f'=DATE(A{r},1,1)', F(num_format='yyyy'))
        y = f'$A{r}'
        for col, v, nf in (('B', get('H', '$B$2', y), D0), ('C', get('H', '$B$4', y), D0), ('D', f'=AVERAGEIFS({CD("H")},{YEAR},{y})', D0), ('E', get('I', '$B$2', y), P), ('F', get('J', '$B$2', y, 'NA()'), P),
                           ('G', get('K', '$B$2', y), P), ('H', get('M', '$B$2', y, 'NA()'), P), ('I', get('G', '$B$2', y), D2)):
            b.put(m, f'{col}{r}', v, F(num_format=nf))
    H(57, 0, 'GDP by region')
    for c, h in enumerate(['Region', 'GDP ($bn)']):
        m.write(58, c, h, head)
    for i, n in enumerate(regions):
        m.write(59 + i, 0, n, F())
        b.put(m, (59 + i, 1), f'=SUMIFS($C$8:$C$25,$B$8:$B$25,A{60 + i})', F(num_format=D2))
    H(66, 0, 'Fastest growth')
    for c, h in enumerate(['Place', 'Country', 'Real growth']):
        m.write(67, c, h, head)
    for i in range(5):
        r = 69 + i
        m.write(f'A{r}', i + 1, F())
        b.put(m, f'B{r}', f'=INDEX($A$8:$A$25,MATCH(LARGE($K$8:$K$25,A{r}),$K$8:$K$25,0))', F())
        b.put(m, f'C{r}', f'=INDEX($E$8:$E$25,MATCH(B{r},$A$8:$A$25,0))', F(num_format=P))

    # ---------- data ----------
    cols = [('Country Code', 9, None, None), ('Country', 16, None, None), ('WB Region', 30, None, None), ('AU Region', 16, None, None), ('Income Group', 21, None, None), ('Year', 7, None, None), ('GDP (US$ bn)', 11, '#,##0.00', None),
            ('GDP per Capita (US$)', 12, '#,##0', None), ('Real GDP Growth', 10, P, None), ('Inflation (CPI)', 10, P, None), ('Unemployment Rate', 14, P, None), ('Population (m)', 11, '#,##0.00', None), ('Electricity Access', 11, P, None),
            ('Metrics Reported (of 7)', 12, None, '=COUNT(G{r}:M{r})'), ('Data Note', 58, None, None)]
    df = frame(cache, [c[0] for c in cols], len(clean))
    pivots = [{'title': 'Average real growth by region and income group', 'at': 'A8', 'row': 'AU Region', 'col': 'Income Group', 'page': 'Year', 'data': [('Average growth', 'Real GDP Growth', 'average', 10)]},
              {'title': 'Each country over the whole period', 'at': 'G8', 'row': 'Country', 'data': [('Average growth ', 'Real GDP Growth', 'average', 10), ('Average inflation', 'Inflation (CPI)', 'average', 10), ('Highest GDP ($bn)', 'GDP (US$ bn)', 'max', 3), ('Highest GDP per person', 'GDP per Capita (US$)', 'max', 3)]}]
    pivot.write_sheet(b, df, pivots, BLUE)
    b.table('Clean Data', cols, clean, 'tblWDI', TEAL)
    log = [list(r)[:5] for r in src['Cleaning Log'].iter_rows(min_row=4, values_only=True) if isinstance(r[0], int)]
    log[4][3] = '418 of 468 rows agree within 0.3%. Morocco differs by 1.0% to 1.6% and Tanzania by 0.2% to 6.7%.'
    log[9][3] = '2,781 cells rescaled'
    b.notes('Cleaning Log', 'Cleaning log', [('p', 'Every step from the World Bank download (Raw Data, 3,276 rows) to the analysis table (Clean Data, 468 rows).'), ('head', ['Step', 'Stage', 'Action', 'Rows or cells affected', 'Reason'])] + [('row', x) for x in log])
    dic = [list(r)[:6] for r in src['Data Dictionary'].iter_rows(min_row=5, values_only=True) if r[1]]
    b.notes('Data Dictionary', 'Data dictionary: Clean Data', [('p', 'Source: World Bank, World Development Indicators, API v2. Retrieved 28 December 2026; last updated by the World Bank on 16 December 2026.'),
            ('head', ['Field', 'Type', 'Meaning', 'Source code', 'Change from the raw data'])] + [('row', [x[0], x[1], x[2], x[3] or 'Worked out', x[5] or 'None']) for x in dic], widths=(24, 24, 52, 22, 56))
    b.table('Raw Data', [(h, w, None, None) for h, w in zip(['Country Code', 'Country Name (as returned)', 'Indicator Code', 'Indicator Name', 'Year', 'Value (as returned)', 'Source', 'Source Last Updated'], (9, 20, 20, 50, 7, 20, 34, 16))], raw, 'tblRaw')
    b.table('Raw Country Metadata', [(h, 26, None, None) for h in ['Country Code', 'Name (as returned)', 'Region (as returned)', 'Income Level (as returned)', 'Lending Type', 'Capital City']], meta[:18], 'tblMeta')
    b.save()
    return df, pivots, ()


if __name__ == '__main__':
    build(make, str(here.parent.parent / 'assets/excel/Africa-Economic-Pulse.xlsx'), sys.argv[1])
