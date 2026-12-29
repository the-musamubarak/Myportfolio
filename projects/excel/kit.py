"""Shared look for the Excel dashboards: colours, cards, panels, charts and data sheets.

Every number on a dashboard is a formula. A workbook is written twice: LibreOffice works out the
formulas after the first pass, and the second pass stores those results so previews show them too.
"""
import json
import subprocess
import sys
from pathlib import Path

import openpyxl
import pandas as pd
import xlsxwriter
import xlsxwriter.chart
from xlsxwriter.utility import xl_cell_to_rowcol, xl_rowcol_to_cell

import pivot

# Each workbook has its own colours. All sets were checked for colour-blind readers on their own background.
DARK = dict(BG='#0B1424', CARD='#13203A', LINE='#2A3C61', INK='#EAF0FA', SOFT='#9DB0CF', STRIP='#12333F', HEAD='#13203A', TEAL='#199E86', AMBER='#C98500', BLUE='#3987E5', PINK='#D55181', VIOLET='#9085E9', GREY='#5B6F95')
THEMES = {
    'accounts': dict(BG='#E9EFEC', CARD='#FFFFFF', LINE='#D3DDD8', INK='#12261F', SOFT='#55675F', STRIP='#D3EBE2', HEAD='#0B4A3A', TEAL='#0E7C5F', AMBER='#C27A00', BLUE='#2F6FC4', PINK='#C23B6B', VIOLET='#7B57C2', GREY='#A3B1AB'),
    'project': dict(BG='#E8EEF6', CARD='#FFFFFF', LINE='#D2DCE9', INK='#10233B', SOFT='#53657C', STRIP='#D5E5F6', HEAD='#123A63', TEAL='#1F6FB8', AMBER='#D9730D', BLUE='#0F8A6D', PINK='#C23B6B', VIOLET='#7B57C2', GREY='#A5B3C6'),
    'staff': dict(BG='#180F24', CARD='#271A38', LINE='#48365F', INK='#F3ECFB', SOFT='#BBAAD2', STRIP='#3A2556', HEAD='#33214B', TEAL='#9A7BEA', AMBER='#C98500', BLUE='#2F9E8F', PINK='#DB5C86', VIOLET='#4A8BE8', GREY='#77659A'),
}
C = THEMES.get(Path(sys.argv[0]).stem, DARK)
BG, CARD, LINE, INK, SOFT, STRIP, HEAD = (C[x] for x in ('BG', 'CARD', 'LINE', 'INK', 'SOFT', 'STRIP', 'HEAD'))
TEAL, AMBER, BLUE, PINK, VIOLET, GREY, GOLD = *(C[x] for x in ('TEAL', 'AMBER', 'BLUE', 'PINK', 'VIOLET', 'GREY')), '#FFC857'   # TEAL is the main colour, PINK marks bad news
GOOD, WARN, BAD = ('#5FD3BC', '#FFC857', '#FF8FB0') if BG in (DARK['BG'], THEMES['staff']['BG']) else ('#0E7C5F', '#8A5A00', '#B3254F')
FONT, BLOCK, GAP = 'Arial', 66, 14          # a dashboard is 6 blocks of 3 columns, with a narrow gap between
AUTHOR = 'Musa Mubarak Abdulaziz'


def _num_cache(self, data):
    """xlsxwriter stores #N/A as 0 in a chart's copy of the data. Leave those points out instead."""
    self._xml_start_tag('c:numCache')
    self._write_format_code('General')
    self._write_pt_count(len(data))
    for i, v in enumerate(data):
        if isinstance(v, (int, float)):
            self._write_pt(i, v)
    self._xml_end_tag('c:numCache')


xlsxwriter.chart.Chart._write_num_cache = _num_cache


class Book:
    HEAD = HEAD
    def __init__(self, path, title, cache):
        self.wb = xlsxwriter.Workbook(path)
        self.wb.set_properties({'title': title, 'author': AUTHOR, 'company': 'themusamubarak.name.ng'})
        self.wb.set_calc_mode('auto')
        self.cache, self._f = cache or {}, {}

    def fmt(self, **k):
        k = {'font_name': FONT, 'font_size': 10, 'valign': 'vcenter', **k}
        key = tuple(sorted(k.items()))
        if key not in self._f:
            self._f[key] = self.wb.add_format(k)
        return self._f[key]

    def sheet(self, name):
        return self.wb.get_worksheet_by_name(name) or self.wb.add_worksheet(name)

    def put(self, ws, cell, v, f=None, array=False):
        r, c = xl_cell_to_rowcol(cell) if isinstance(cell, str) else cell
        if isinstance(v, str) and v.startswith('='):
            val = self.cache.get((ws.name, xl_rowcol_to_cell(r, c)), 0)
            val = '' if val is None else val
            if array:
                ws.write_array_formula(r, c, r, c, '{' + v + '}', f, val)
            else:
                ws.write_formula(r, c, v, f, val)
        elif v is None or v == '':
            ws.write_blank(r, c, None, f)
        else:
            ws.write(r, c, v, f)

    # ---------- data sheets ----------
    def table(self, name, cols, rows, table=None, tab=GREY, note=None):
        """cols: (header, width, number format, formula or None)."""
        ws = self.sheet(name)
        ws.set_tab_color(tab)
        ws.hide_gridlines(2)
        top = 0
        if note:
            ws.write(0, 0, note, self.fmt(italic=True, font_color='#5B6B85'))
            top = 1
        head = self.fmt(bold=True, font_color='#FFFFFF', bg_color=HEAD, text_wrap=True, bottom=2, bottom_color=TEAL)
        for c, (h, w, nf, _) in enumerate(cols):
            ws.set_column(c, c, w, self.fmt(num_format=nf) if nf else self.fmt())
        ws.set_row(top, 32)
        n = len(rows)
        ws.add_table(top, 0, top + n, len(cols) - 1, {
            'name': table or 'tbl' + name.replace(' ', ''), 'style': 'Table Style Light 1',
            'columns': [{'header': c[0], 'header_format': head} for c in cols]})
        for i, row in enumerate(rows, top + 1):
            for c, (h, w, nf, formula) in enumerate(cols):
                f = self.fmt(num_format=nf) if nf else self.fmt()
                v = formula.replace('{r}', str(i + 1)) if formula else row[c]
                if v is not None and v != '':
                    self.put(ws, (i, c), v, f)
        ws.freeze_panes(top + 1, 1)
        return ws

    def notes(self, name, title, lines, tab=GREY, widths=(6, 18, 58, 34, 58)):
        """A document sheet: lines are ('h', text), ('head', [...]) or ('row', [...])."""
        ws = self.sheet(name)
        ws.set_tab_color(tab)
        ws.hide_gridlines(2)
        for c, w in enumerate(widths):
            ws.set_column(c, c, w)
        ws.set_row(0, 34)
        for c in range(len(widths)):
            ws.write_blank(0, c, None, self.fmt(bg_color=BG))
        ws.write(0, 0, title, self.fmt(bold=True, font_size=16, font_color=INK, bg_color=BG))
        r = 2
        for kind, v in lines:
            if kind == 'h':
                ws.write(r, 0, v, self.fmt(bold=True, font_size=12, font_color=TEAL))
            elif kind == 'p':
                ws.merge_range(r, 0, r, len(widths) - 1, v, self.fmt(text_wrap=True, valign='top'))
                ws.set_row(r, 15 * (1 + len(v) // int(sum(widths) * 0.95)))
            else:
                f = (self.fmt(bold=True, font_color='#FFFFFF', bg_color=HEAD, text_wrap=True) if kind == 'head'
                     else self.fmt(text_wrap=True, valign='top', align='left', bottom=1, bottom_color='#D9E0EC'))
                for c, x in enumerate(v):
                    self.put(ws, (r, c), x, f)
                ws.set_row(r, 15 * max(1 + int(len(str(x)) // (widths[c] * .92)) for c, x in enumerate(v) if not str(x).startswith('=')) + 4)
            r += 1
        return ws

    # ---------- dashboards ----------
    def dashboard(self, title, subtitle, last_row, tabs=('Pivot Tables', 'Clean Data', 'Raw Data', 'Model')):
        ws = self.ws = self.sheet('Dashboard')
        for name in tabs:      # sets the order of the tabs
            self.sheet(name)
        ws.set_tab_color(TEAL)
        ws.hide_gridlines(2)
        ws.hide_row_col_headers()
        ws.set_column(0, 16383, None, self.fmt(bg_color=BG))
        ws.set_column_pixels(0, 0, 22, self.fmt(bg_color=BG))
        for b in range(6):
            ws.set_column_pixels(1 + 4 * b, 3 + 4 * b, BLOCK, self.fmt(bg_color=BG))
            ws.set_column_pixels(4 + 4 * b, 4 + 4 * b, GAP, self.fmt(bg_color=BG))
        ws.set_row_pixels(0, 14)
        ws.set_row_pixels(1, 40)
        ws.set_row_pixels(2, 22)
        ws.write(1, 1, title, self.fmt(bold=True, font_size=22, font_color=INK, bg_color=BG))
        ws.write(2, 1, subtitle, self.fmt(font_color=SOFT, bg_color=BG))
        ws.set_portrait()
        ws.set_paper(8)
        ws.fit_to_pages(1, 1)
        ws.print_area(0, 0, last_row, 24)
        ws.set_margins(.2, .2, .2, .2)
        ws.set_zoom(90)
        ws.activate()
        ws.set_first_sheet()
        return ws

    def merge(self, r, c1, c2, v, f, array=False):
        if c2 > c1:
            self.ws.merge_range(r, c1, r, c2, '', f)
        self.put(self.ws, (r, c1), v, f, array)

    def picker(self, r, block, label, value, source, nf=None, tip=''):
        c = 1 + 4 * block
        self.ws.set_row_pixels(r, 30)
        self.ws.write(r, c, label, self.fmt(bold=True, font_color=SOFT, bg_color=BG))
        f = dict(bold=True, font_size=12, font_color='#1B1300', bg_color=GOLD, align='center')
        if nf:
            f['num_format'] = nf
        self.merge(r, c + 1, c + 4 + 1, None, self.fmt(**f))
        if nf:
            self.ws.write_datetime(r, c + 1, value, self.fmt(**f))
        else:
            self.ws.write(r, c + 1, value, self.fmt(**f))
        self.ws.data_validation(r, c + 1, r, c + 1, {'validate': 'list', 'source': source, 'input_title': label,
                                'input_message': tip, 'error_title': 'Not in the list', 'error_message': 'Choose a value from the drop-down list.'})
        return xl_rowcol_to_cell(r, c + 1, True, True)

    def kpi(self, r, block, label, value, nf, note, spark, colour=TEAL, kind='line'):
        ws, c = self.ws, 1 + 4 * block
        for i, h in enumerate((26, 38, 20, 36)):
            ws.set_row_pixels(r + i, h)
        self.merge(r, c, c + 2, label, self.fmt(font_color=SOFT, bg_color=CARD, top=5, top_color=colour, indent=1))
        self.merge(r + 1, c, c + 2, value, self.fmt(bold=True, font_size=21, font_color=INK, bg_color=CARD, num_format=nf, align='left', indent=1))
        self.merge(r + 2, c, c + 2, note, self.fmt(font_size=9, font_color=SOFT, bg_color=CARD, indent=1, shrink=True))
        self.merge(r + 3, c, c + 2, None, self.fmt(bg_color=CARD))
        if spark:   # a small chart, not a sparkline, so it shows in every spreadsheet program
            ch = self.chart(kind)
            ch.add_series({'values': spark, **({'line': {'color': colour, 'width': 1.75}} if kind == 'line' else {'fill': {'color': colour}, 'gap': 30, 'invert_if_negative': True, 'invert_if_negative_color': PINK})})
            off = {'visible': False, 'major_gridlines': {'visible': False}}
            self.place(ch, r + 3, block, 3 * BLOCK, 32, legend=False, alt=label + ' over time', x=off, y=off)

    def strip(self, r, v):
        self.ws.set_row_pixels(r, 34)
        self.merge(r, 1, 23, v, self.fmt(bold=True, font_size=11, font_color=INK, bg_color=STRIP, left=5, left_color=TEAL, indent=1))

    def panel(self, r1, r2, b1, b2, title, note=None):
        """A card from row r1 to r2 across blocks b1..b2. The chart or table goes under the title and note."""
        ws, c1, c2 = self.ws, 1 + 4 * b1, 3 + 4 * b2
        for r in range(r1, r2 + 1):
            for c in range(c1, c2 + 1):
                ws.write_blank(r, c, None, self.fmt(bg_color=CARD))
        ws.set_row_pixels(r1, 30)
        ws.set_row_pixels(r1 + 1, 20)
        self.merge(r1, c1, c2, title, self.fmt(bold=True, font_size=12, font_color=INK, bg_color=CARD, indent=1))
        if note:
            self.merge(r1 + 1, c1, c2, note, self.fmt(font_size=9, font_color=SOFT, bg_color=CARD, indent=1))
        return c1, c2, (b2 - b1 + 1) * (3 * BLOCK + GAP) - GAP

    def grid(self, r, n, cols, strong=()):
        """A table on the dashboard. cols: (first column, last column, header, row -> formula, format). strong: rows in bold."""
        for c1, c2, h, v, k in cols:
            al = k.get('align', 'left')
            self.merge(r, c1, c2, h, self.fmt(bold=True, font_size=9, font_color=SOFT, bg_color=CARD, bottom=1, bottom_color=LINE, align=al, indent=0 if al == 'center' else 1))
            for i in range(n):
                self.merge(r + 1 + i, c1, c2, v(i), self.fmt(**{'font_color': INK, 'bg_color': CARD, 'align': al, 'indent': 0 if al == 'center' else 1, **k, **({'bold': True, 'bg_color': STRIP} if i in strong else {})}))

    def colour(self, r1, r2, c, rules):
        """Colour the text of cells by their value. rules: (criteria, value, colour)."""
        for how, v, col in rules:
            self.ws.conditional_format(r1, c, r2, c, {'type': 'cell', 'criteria': how, 'value': v, 'format': self.wb.add_format({'font_color': col})})

    def chart(self, kind, sub=None):
        return self.wb.add_chart({'type': kind, **({'subtype': sub} if sub else {})})

    def place(self, ch, r, b1, width, height, legend=True, alt='', x=None, y=None, legend_pos='top'):
        axis = {'num_font': {'name': FONT, 'size': 9, 'color': SOFT}, 'line': {'color': LINE}, 'major_tick_mark': 'none', 'minor_tick_mark': 'none'}
        ch.set_x_axis({**axis, **(x or {})})
        ch.set_y_axis({**axis, 'line': {'none': True}, 'major_gridlines': {'visible': True, 'line': {'color': LINE, 'width': .5}}, **(y or {})})
        ch.set_chartarea({'fill': {'color': CARD}, 'border': {'none': True}})
        ch.set_plotarea({'fill': {'none': True}})
        ch.set_title({'none': True})
        ch.set_legend({'position': legend_pos, 'font': {'name': FONT, 'size': 9, 'color': INK}} if legend else {'none': True})
        ch.show_na_as_empty_cell()
        ch.show_blanks_as('gap')
        ch.set_size({'width': width - 12, 'height': height})
        self.ws.insert_chart(r, 1 + 4 * b1, ch, {'x_offset': 6, 'y_offset': 2, 'object_position': 2, 'description': alt})

    def save(self):
        self.wb.close()


def time_axis(every=1):
    """Real dates along the bottom, labelled by year."""
    return {'date_axis': True, 'major_unit': every, 'major_unit_type': 'years', 'num_format': 'yyyy'}


def label(colour=INK, **k):
    return {'value': True, 'font': {'name': FONT, 'size': 9, 'color': colour}, **k}


MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def clean_date(ref):
    """A real date from a date, or from text such as 05/01/2025, 2025-01-05 or 05 Jan 2025."""
    t, names = f'TRIM({ref})', '{' + ','.join(f'"{m}"' for m in MON) + '}'
    return (f'IF({t}="","",IF(ISNUMBER({ref}),{ref},IF(MID({t},5,1)="-",DATE(LEFT({t},4),MID({t},6,2),RIGHT({t},2)),IF(MID({t},3,1)="/",DATE(RIGHT({t},4),MID({t},4,2),LEFT({t},2)),'
            f'DATE(RIGHT({t},4),MATCH(MID({t},4,3),{names},0),LEFT({t},2))))))')


def clean_number(ref, blank='0'):
    """A number from a number, or from text such as ₦12,500 or 1,200 NGN."""
    return f'IF(TRIM({ref})="",{blank},IF(ISNUMBER({ref}),{ref},VALUE(TRIM(SUBSTITUTE(SUBSTITUTE(SUBSTITUTE({ref},"₦",""),"NGN",""),",","")))))'


def clean_name(ref, right, typed, fixed):
    """The correct spelling, from the correct list or from a list of known misspellings."""
    return f'IFERROR(INDEX({right},MATCH(TRIM({ref}),{right},0)),IFERROR(INDEX({fixed},MATCH(TRIM({ref}),{typed},0)),"CHECK"))'


def frame(cache, headers, n):
    """The clean table with every formula worked out, for the PivotTables. None on the first pass."""
    if cache is None:
        return None
    return pd.DataFrame({h: pd.Series([cache.get(('Clean Data', xl_rowcol_to_cell(r, c))) for r in range(1, n + 1)], dtype=object) for c, h in enumerate(headers)})


def build(make, path, recalc):
    """Write, calculate, write again with the results stored, then add the PivotTables."""
    def calc():
        out = json.loads(subprocess.run([sys.executable, recalc, path, '280'], capture_output=True, text=True).stdout)
        kinds = {e: x['count'] for e, x in out.get('error_summary', {}).items()}
        print(Path(path).name, out.get('total_formulas'), 'formulas; errors', kinds, out.get('error', ''))
        assert set(kinds) <= {'#N/A'} and 'status' in out   # #N/A is used on purpose to leave gaps in charts
    make(path, None)
    calc()
    cache = {}
    for ws in openpyxl.load_workbook(path, data_only=True):
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None and not isinstance(c, openpyxl.cell.cell.MergedCell):
                    v = c.value
                    cache[(ws.title, c.coordinate)] = v if isinstance(v, (int, float, str, bool)) else openpyxl.utils.datetime.to_excel(v)
    df, pivots, dates = make(path, cache)
    calc()
    pivot.inject(path, df, pivots, dates)
