"""Execute each notebook top to bottom in a separate fresh Jupyter kernel."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient
import sys, subprocess

ROOT = Path(__file__).resolve().parent
for path in sorted((ROOT / 'notebooks').glob('*.ipynb')):
    nb = nbformat.read(path, as_version=4)
    for cell in nb.cells:
        if cell.cell_type == 'code':
            cell.outputs = []
            cell.execution_count = None
    if '--inprocess' in sys.argv:
        subprocess.run([sys.executable, str(ROOT / 'execute_inprocess.py'), str(path)],
                       cwd=ROOT, check=True)
    else:
        NotebookClient(nb, timeout=600, kernel_name='python3',
                       resources={'metadata': {'path': str(ROOT)}},
                       allow_errors=False).execute()
        nbformat.write(nb, path)
    print(f'Executed and saved: {path.name}', flush=True)
