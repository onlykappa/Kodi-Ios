"""Windows-only: the app's Library hub (window 1103) and Search page (1105) replace the skin's stock hub screens.

The stock Kodi skin draws a top menu (Search, Home, TV Shows, Movies, Downloaded ...) over its hub windows from two dialogs: 1181 (submenu) and
1182 (top menu overlay). Both stay for the stock windows they list; here windows 1103, 1104 and 1105 are taken out of their conditions so the
app's own pages are not covered. The shared portrait pages are placed through `column.wrap` (centred column, same control ids and scripts) and
`wide` then spreads them. Originals are kept as `windows-original-<name>` in the skin root. The portrait folder is never edited.
"""
from pathlib import Path
import importlib.util
import re

HERE = Path(__file__).resolve().parent
PAGES = ('Custom_1103_Hub.xml', 'Custom_1105_Search.xml')
OVERLAYS = ('Custom_1181_Dialog_Submenu.xml', 'Custom_1182_Dialog_Topmenu_Overlay.xml')
TAKEN = (1103, 1104, 1105)


def _load(name):
    spec = importlib.util.spec_from_file_location('windows_' + name, HERE / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def free_overlay(text):
    """The dialog's window conditions without the windows the app draws itself."""
    for ident in TAKEN:
        text = re.sub(r'\s*\|\s*Window\.IsVisible\(%d\)' % ident, '', text)
        text = re.sub(r'Window\.IsVisible\(%d\)\s*\|\s*' % ident, '', text)
    return text


def _keep(skin, name):
    target = Path(skin) / '1080i' / name
    backup = Path(skin) / ('windows-original-' + name)
    if target.is_file() and not backup.is_file():
        backup.write_bytes(target.read_bytes())


def install(skin):
    skin = Path(skin)
    column = _load('column')
    done = []
    for name in PAGES:
        source = skin / 'portrait' / name
        if not source.is_file():
            continue
        _keep(skin, name)
        (skin / '1080i' / name).write_text(column.wrap(source.read_text(encoding='utf-8')), encoding='utf-8')
        done.append(name)
    for name in OVERLAYS:
        target = skin / '1080i' / name
        if target.is_file():
            _keep(skin, name)
            original = (skin / ('windows-original-' + name)).read_text(encoding='utf-8')   # always start from the stock file
            target.write_text(free_overlay(original), encoding='utf-8')
            done.append(name)
    return done
