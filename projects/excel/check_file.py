"""Check the file parts against the Office Open XML rules: python check_file.py schema-folder"""
import sys, zipfile, glob
from lxml import etree
sch = etree.XMLSchema(etree.parse(sys.argv[1] + '/sml.xsd'))
ch = etree.XMLSchema(etree.parse(sys.argv[1] + '/dml-chart.xsd'))
MC = '{http://schemas.openxmlformats.org/markup-compatibility/2006}'
for f in sorted(glob.glob('../../assets/excel/*.xlsx')):
    z, bad, n = zipfile.ZipFile(f), 0, 0
    ct = z.read('[Content_Types].xml').decode()
    for p in z.namelist():
        root = etree.fromstring(z.read(p), etree.XMLParser(huge_tree=True))
        s = ch if p.startswith('xl/charts/') else sch if p.startswith('xl/') and p.count('_rels') == 0 and 'theme' not in p and 'drawings' not in p else None
        if s is None: continue
        for a in [a for a in root.attrib if a.startswith(MC)]: del root.attrib[a]
        for e in root.iter():   # standard attributes this copy of the rules leaves out
            for a in [a for a in e.attrib if a.endswith('}dyDescent') or a.endswith('namespace}space')]: del e.attrib[a]
        n += 1
        if not s.validate(root):
            bad += 1; print(f.split('/')[-1], p, [str(e.message)[:230] for e in list(s.error_log)[:3]])
        if '/' + p not in ct: print('no content type', p)
    print(f.split('/')[-1], n, 'parts checked,', bad, 'bad; pivots', sum('pivotTables/pivotTable' in p for p in z.namelist()))
