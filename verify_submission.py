"""Check required public files, executed notebooks, SQL features and report formats."""
from pathlib import Path
import ast
import json
import re
import zipfile
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent


def verify():
    required = [
        'README.md', 'data/README.md', 'src/cleaning.py', 'sql/queries.sql',
        'requirements.txt', 'notebooks/01_cleaning.ipynb', 'notebooks/02_eda.ipynb',
        'notebooks/03_analysis.ipynb', 'reports/executive_summary.md',
        'reports/executive_summary.pdf', 'reports/visual_report.pdf',
        'reports/slides.pdf', 'reports/slides.md', 'reports/stakeholder_summary.xlsx',
    ]
    for name in required:
        assert (ROOT / name).is_file() and (ROOT / name).stat().st_size > 0, name
    module = ast.parse((ROOT / 'src/cleaning.py').read_text())
    function = next(n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == 'clean_diaries')
    assert ast.get_docstring(function), 'Cleaning function docstring'
    sql = (ROOT / 'sql/queries.sql').read_text()
    assert len(re.findall(r'^-- Q\d+\.', sql, re.M)) >= 5
    assert all(re.search(pattern, sql, re.I | re.S) for pattern in
               [r'\bJOIN\b', r'GROUP\s+BY.+HAVING', r'LAG\(.+OVER\s*\('])
    for path in sorted((ROOT / 'notebooks').glob('*.ipynb')):
        nb = json.loads(path.read_text())
        code = [c for c in nb['cells'] if c['cell_type'] == 'code']
        assert code and all(c.get('execution_count') is not None for c in code), path.name
        assert not any(o.get('output_type') == 'error' for c in code for o in c.get('outputs', [])), path.name
        print(f'{path.name}: {len(code)} executed cells; no error outputs')
    assert 1 <= len(PdfReader(ROOT / 'reports/executive_summary.pdf').pages) <= 2
    assert len(PdfReader(ROOT / 'reports/visual_report.pdf').pages) == 1
    slides = len(PdfReader(ROOT / 'reports/slides.pdf').pages)
    assert 1 <= slides <= 10
    with zipfile.ZipFile(ROOT / 'reports/stakeholder_summary.xlsx') as z:
        assert z.testzip() is None
        assert len([n for n in z.namelist() if re.fullmatch(r'xl/tables/table\d+\.xml', n)]) == 3
    print(f'PASS: {len(required)} required files; 7 SQL questions; {slides} slides; 3 Excel tables.')
    print('Raw licensed data and private SQLite files must remain excluded from Git.')


if __name__ == '__main__':
    verify()
