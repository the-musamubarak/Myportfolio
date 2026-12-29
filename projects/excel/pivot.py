"""Real Excel PivotTables. xlsxwriter cannot make them, so their parts are added to the finished file.
Excel refreshes them when the file opens; the numbers already in the cells come from the same data."""
import datetime as dt
import re
import shutil
import zipfile
from xml.sax.saxutils import quoteattr as q

import pandas as pd
from xlsxwriter.utility import xl_cell_to_rowcol, xl_range, xl_rowcol_to_cell

NS = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
CT = 'application/vnd.openxmlformats-officedocument.spreadsheetml.'
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
FN = {'sum': 'sum', 'average': 'mean', 'count': 'count', 'max': 'max', 'min': 'min'}
isnum = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
num = lambda v: repr(int(v)) if float(v).is_integer() else repr(float(v))


def agg(s, how):
    if how != 'count':
        s = pd.to_numeric(s, errors='coerce')
    else:
        s = s[s.notna()]
    s = s.dropna()
    return None if not len(s) else float(getattr(s, FN[how])())


def layout(p, df):
    """Work out the cells of one PivotTable: a grid of values with its header rows."""
    rows = sorted(df[p['row']].unique())
    if p.get('col'):
        cols, (cap, src, how, _) = sorted(df[p['col']].unique()), p['data'][0]
        body = lambda d: [agg(d[d[p['col']] == c][src], how) for c in cols] + [agg(d[src], how)]
        grid = [[cap, p['col']] + [None] * len(cols), [p['row']] + cols + ['Grand Total']]
    else:
        cols = []
        body = lambda d: [agg(d[s], h) for _, s, h, _ in p['data']]
        grid = [[p['row']] + [x[0] for x in p['data']]]
    head = len(grid)
    grid += [[r] + body(df[df[p['row']] == r]) for r in rows]
    if p.get('total', True):
        grid.append(['Grand Total'] + body(df))
    return grid, head, rows, cols


def write_sheet(book, df, pivots, tab):
    """Put the PivotTable values on their own sheet. df is None on the first pass."""
    ws = book.sheet('Pivot Tables')
    ws.set_tab_color(tab)
    ws.hide_gridlines(2)
    F = book.fmt
    ws.write(0, 0, 'Pivot tables', F(bold=True, font_size=16))
    ws.write(1, 0, 'Built from Clean Data. Click inside a table to change its fields, or use the filter above it.', F(italic=True, font_color='#5B6B85'))
    if df is None:
        return ws
    for p in pivots:
        r0, c0 = xl_cell_to_rowcol(p['at'])
        grid, head, rows, cols = layout(p, df)
        p['ref'] = xl_range(r0, c0, r0 + len(grid) - 1, c0 + len(grid[0]) - 1)
        ws.write(3, c0, p['title'], F(bold=True, font_size=12, font_color='#157A68'))
        if p.get('page'):
            ws.write(r0 - 2, c0, p['page'], F(bold=True))
            ws.write(r0 - 2, c0 + 1, '(All)', F())
        for i, line in enumerate(grid):
            top, last = i < head, line[0] == 'Grand Total'
            for j, v in enumerate(line):
                k = dict(font_color='#FFFFFF', bg_color='#13203A', bold=True) if top else dict(bold=True, bg_color='#DCEBE8', top=1) if last else dict(bottom=1, bottom_color='#E3E8F1')
                if j and not top:
                    k['num_format'] = '#,##0' if p['data'][0 if cols else j - 1][3] == 3 else '0.0%' if p['data'][0 if cols else j - 1][3] == 10 else '0'
                if top and j:
                    k.update(align='right', text_wrap=not cols)
                ws.write(r0 + i, c0 + j, v, F(**k)) if v is not None else ws.write_blank(r0 + i, c0 + j, None, F(**k))
        ws.set_column(c0, c0, max(len(str(g[0])) for g in grid) + 4)
        ws.set_column(c0 + 1, c0 + len(grid[0]) - 1, max([12] + [len(str(c)) + 3 for c in cols]))
    return ws


def field_xml(name, vals, on_axis, is_date):
    if on_axis:
        items = sorted(set(vals))
        if all(isnum(v) for v in items):
            head = f'containsSemiMixedTypes="0" containsString="0" containsNumber="1" containsInteger="1" minValue="{num(items[0])}" maxValue="{num(items[-1])}" '
            body = ''.join(f'<n v="{num(v)}"/>' for v in items)
        else:
            head, body = '', ''.join(f'<s v={q(v)}/>' for v in items)
        return f'<cacheField name={q(name)} numFmtId="0"><sharedItems {head}count="{len(items)}">{body}</sharedItems></cacheField>', {v: i for i, v in enumerate(items)}
    nums, blank, text = [v for v in vals if isnum(v)], any(v is None for v in vals), any(isinstance(v, str) for v in vals)
    if is_date:
        d = lambda v: (dt.datetime(1899, 12, 30) + dt.timedelta(days=v)).strftime('%Y-%m-%dT00:00:00')
        a = f' containsSemiMixedTypes="0" containsNonDate="0" containsDate="1" containsString="0" minDate="{d(min(nums))}" maxDate="{d(max(nums) + 1)}"'
        return f'<cacheField name={q(name)} numFmtId="14"><sharedItems{a}/></cacheField>', d
    a = ''
    if nums:
        a = ' containsMixedTypes="1"' if text else ' containsString="0"' if blank else ' containsSemiMixedTypes="0" containsString="0"'
        a += (' containsBlank="1"' if blank else '') + ' containsNumber="1"' + (' containsInteger="1"' if all(float(v).is_integer() for v in nums) else '') + f' minValue="{num(min(nums))}" maxValue="{num(max(nums))}"'
    elif blank:
        a = ' containsBlank="1"'
    return f'<cacheField name={q(name)} numFmtId="0"><sharedItems{a}/></cacheField>', None


def table_xml(i, p, df, fields):
    grid, head, rows, cols = layout(p, df)
    axis = {p['row']: 'axisRow', p.get('col'): 'axisCol', p.get('page'): 'axisPage'}
    used, pf = {d[1] for d in p['data']}, ''
    for f in fields:
        data = ' dataField="1"' if f in used else ''
        if f in axis:
            n = df[f].nunique()
            pf += f'<pivotField axis="{axis[f]}"{data} compact="0" outline="0" showAll="0"><items count="{n + 1}">' + ''.join(f'<item x="{x}"/>' for x in range(n)) + '<item t="default"/></items></pivotField>'
        else:
            pf += f'<pivotField{data} compact="0" outline="0" showAll="0"/>'
    idx = fields.index
    items = lambda n, grand=True: ''.join('<i><x/></i>' if x == 0 else f'<i><x v="{x}"/></i>' for x in range(n)) + ('<i t="grand"><x/></i>' if grand else '')
    total = p.get('total', True)
    if cols:
        colpart = f'<colFields count="1"><field x="{idx(p["col"])}"/></colFields><colItems count="{len(cols) + 1}">{items(len(cols))}</colItems>'
    else:
        n = len(p['data'])
        colpart = f'<colFields count="1"><field x="-2"/></colFields><colItems count="{n}">' + ''.join('<i><x/></i>' if x == 0 else f'<i i="{x}"><x v="{x}"/></i>' for x in range(n)) + '</colItems>'
    page = f'<pageFields count="1"><pageField fld="{idx(p["page"])}" hier="-1"/></pageFields>' if p.get('page') else ''
    dfs = ''.join(f'<dataField name={q(c)} fld="{idx(s)}"' + ('' if h == 'sum' else f' subtotal="{h}"') + f' baseField="0" baseItem="0" numFmtId="{n}"/>' for c, s, h, n in p['data'])
    cap = f' rowHeaderCaption={q(p["row"])}' + (f' colHeaderCaption={q(p["col"])}' if cols else '')
    return (f'{HEAD}<pivotTableDefinition {NS.split(" xmlns:r")[0]} name="Pivot{i}" cacheId="1" applyNumberFormats="0" applyBorderFormats="0" applyFontFormats="0" applyPatternFormats="0" applyAlignmentFormats="0" '
            f'applyWidthHeightFormats="1" dataCaption="Values" updatedVersion="6" minRefreshableVersion="3" useAutoFormatting="1" itemPrintTitles="1" createdVersion="6" indent="0" compact="0" compactData="0" outline="0" multipleFieldFilters="0"{"" if total else ' colGrandTotals="0"'}{cap}>'
            f'<location ref="{p["ref"]}" firstHeaderRow="{1 if cols else 0}" firstDataRow="{head}" firstDataCol="1"{" rowPageCount=\"1\" colPageCount=\"1\"" if page else ""}/>'
            f'<pivotFields count="{len(fields)}">{pf}</pivotFields><rowFields count="1"><field x="{idx(p["row"])}"/></rowFields><rowItems count="{len(rows) + total}">{items(len(rows), total)}</rowItems>{colpart}{page}'
            f'<dataFields count="{len(p["data"])}">{dfs}</dataFields><pivotTableStyleInfo name="PivotStyleLight16" showRowHeaders="1" showColHeaders="1" showRowStripes="0" showColStripes="0" showLastColumn="1"/></pivotTableDefinition>')


def inject(path, df, pivots, dates=()):
    """Add the PivotTables to a finished workbook whose source table is 'Clean Data' from A1."""
    fields = list(df.columns)
    axes = {p[k] for p in pivots for k in ('row', 'col', 'page') if p.get(k)}
    xml, rec = '', []
    for f in fields:
        vals = list(df[f])
        x, how = field_xml(f, vals, f in axes, f in dates)
        xml += x
        rec.append([f'<x v="{how[v]}"/>' if f in axes else '<m/>' if v is None else f'<d v="{how(v)}"/>' if f in dates else f'<n v="{num(v)}"/>' if isnum(v) else f'<s v={q(v)}/>' for v in vals])
    records = ''.join('<r>' + ''.join(r) + '</r>' for r in zip(*rec))
    rels = lambda *t: f'{HEAD}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + ''.join(f'<Relationship Id="rId{i}" Type="{REL}/{k}" Target="{v}"/>' for i, (k, v) in enumerate(t, 1)) + '</Relationships>'
    src = xl_range(0, 0, len(df), len(fields) - 1)
    new = {'xl/pivotCache/pivotCacheDefinition1.xml': f'{HEAD}<pivotCacheDefinition {NS} r:id="rId1" refreshOnLoad="1" refreshedBy="Musa Mubarak Abdulaziz" createdVersion="6" refreshedVersion="6" minRefreshableVersion="3" recordCount="{len(df)}"><cacheSource type="worksheet"><worksheetSource ref="{src}" sheet="Clean Data"/></cacheSource><cacheFields count="{len(fields)}">{xml}</cacheFields></pivotCacheDefinition>',
           'xl/pivotCache/_rels/pivotCacheDefinition1.xml.rels': rels(('pivotCacheRecords', 'pivotCacheRecords1.xml')),
           'xl/pivotCache/pivotCacheRecords1.xml': f'{HEAD}<pivotCacheRecords {NS} count="{len(df)}">{records}</pivotCacheRecords>'}
    types = f'<Override PartName="/xl/pivotCache/pivotCacheDefinition1.xml" ContentType="{CT}pivotCacheDefinition+xml"/><Override PartName="/xl/pivotCache/pivotCacheRecords1.xml" ContentType="{CT}pivotCacheRecords+xml"/>'
    for i, p in enumerate(pivots, 1):
        new[f'xl/pivotTables/pivotTable{i}.xml'] = table_xml(i, p, df, fields)
        new[f'xl/pivotTables/_rels/pivotTable{i}.xml.rels'] = rels(('pivotCacheDefinition', '../pivotCache/pivotCacheDefinition1.xml'))
        types += f'<Override PartName="/xl/pivotTables/pivotTable{i}.xml" ContentType="{CT}pivotTable+xml"/>'
    with zipfile.ZipFile(path) as z:
        parts = {n: z.read(n) for n in z.namelist()}
    wb = parts['xl/workbook.xml'].decode()
    for name in parts:   # say outright that missing values are gaps; some programs draw zero otherwise
        if re.match(r'xl/charts/chart\d+\.xml$', name) and b'dispBlanksAs' not in parts[name]:
            parts[name] = parts[name].replace(b'<c:plotVisOnly val="1"/>', b'<c:plotVisOnly val="1"/><c:dispBlanksAs val="gap"/>')
    n = 1 + re.findall(r'<sheet name="([^"]+)"', wb).index('Pivot Tables')
    assert f'xl/worksheets/_rels/sheet{n}.xml.rels' not in parts
    new[f'xl/worksheets/_rels/sheet{n}.xml.rels'] = rels(*[('pivotTable', f'../pivotTables/pivotTable{i}.xml') for i in range(1, len(pivots) + 1)])
    wb, k = re.subn(r'(<calcPr[^>]*/>)', r'\1<pivotCaches><pivotCache cacheId="1" r:id="rId9001"/></pivotCaches>', wb)
    assert k == 1
    parts['xl/workbook.xml'] = wb.encode()
    for name, a, z_ in (('xl/_rels/workbook.xml.rels', '</Relationships>', f'<Relationship Id="rId9001" Type="{REL}/pivotCacheDefinition" Target="pivotCache/pivotCacheDefinition1.xml"/>'), ('[Content_Types].xml', '</Types>', types)):
        parts[name] = parts[name].decode().replace(a, z_ + a).encode()
    with zipfile.ZipFile(path + '.tmp', 'w', zipfile.ZIP_DEFLATED) as z:
        for name, body in {**parts, **new}.items():
            z.writestr(name, body)
    shutil.move(path + '.tmp', path)
