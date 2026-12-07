"""Fresh-process IPython execution for hosts that prohibit Jupyter sockets.

Normal users should use run_notebooks.py (nbclient/Jupyter). This explicit
fallback preserves real stdout and rich display outputs without fabricating
execution counts or swallowing failures. Each notebook gets a fresh process.
"""
import sys
from pathlib import Path
import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output

path = Path(sys.argv[1])
nb = nbformat.read(path, as_version=4)
shell = InteractiveShell.instance()
count = 0
for cell in nb.cells:
    if cell.cell_type != 'code':
        continue
    count += 1
    with capture_output(stdout=True, stderr=True, display=True) as captured:
        result = shell.run_cell(cell.source, store_history=True)
    if result.error_before_exec or result.error_in_exec:
        print(captured.stdout, captured.stderr)
        raise RuntimeError(f'Notebook failed at code cell {count}')
    outputs = []
    if captured.stdout:
        outputs.append(nbformat.v4.new_output('stream', name='stdout', text=captured.stdout))
    if captured.stderr:
        outputs.append(nbformat.v4.new_output('stream', name='stderr', text=captured.stderr))
    for rich in captured.outputs:
        outputs.append(nbformat.v4.new_output('display_data', data=rich.data, metadata=rich.metadata))
    cell.execution_count = count
    cell.outputs = outputs
nb.metadata['execution_method'] = 'Fresh process per notebook; IPython in-process shell (host prohibits kernel sockets)'
nbformat.write(nb, path)
