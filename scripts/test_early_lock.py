"""The reload lock must be raised before the service's slow imports (ISSUE-692)."""
from pathlib import Path
text=(Path(__file__).resolve().parent.parent/'migration/bundled-bootstrap/service.py').read_text()
lock=text.index("setProperty('KodiIOS.Activating','true')")
assert lock<text.index('from bootstrap import initialize'),'lock is raised after the heavy imports'
assert lock<text.index('import native_ui'),'lock should precede the native UI start'
print('ok')
