"""Windows-only Customisation and Streaming pages (the phone's Settings > Customisation, drawn as the Audio settings sheet is; owner 2026-12-13: Customisation like the iPhone's, Streaming its own row).

One window per page (see switch_pages.PAGES): a title with the X, then each group as a small-caps caption over a rounded group of 60 tall rows (the row a person focuses turns white). A row is a
switch (on/off on the right), a tick (one of several), a value with a chevron (a setting or a script) or a plain chevron (opens another page). Rows and their order come from the phone's own
lists (switch_pages.groups); service.kodi.windows.bootstrap/switch_pages.py opens the window and runs a click.
"""
from pathlib import Path
import importlib.util
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
sys.path.insert(0, str(HERE))
import portrait as p
import videosettings as vs
import tracksheets as ts

_spec = importlib.util.spec_from_file_location('windows_switch_pages', ROOT / 'migration/windows/service.kodi.windows.bootstrap/switch_pages.py')
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)

PAD, INNER, ROW, CLOSE = vs.PAD, vs.INNER, vs.ROW, sp.CLOSE
FIRST = sp.FIRST_ROW


def _row(row, ident, y, prop, above, below, first):
    kind = row['kind']
    if kind == 'switch':
        return ts._switch_row(ident, y, row['text'], prop, above, below, first)
    if kind == 'open':
        return ts._action_row(ident, y, row['text'], above, below, first)
    hot, cold = vs._focus(ident), '!Control.HasFocus(%d)' % ident
    x, w = PAD, INNER
    body = p.surface(x, y, w, ROW, 'pill_72.png', p.WHITE, 30, '<visible>%s</visible>' % hot)
    if not first:
        body += vs._line(y)
    body += vs._label(x + 28, w - 220, y, ROW, '[B]%s[/B]' % row['text'], 'wd_body', ts.INK, 'left', hot)
    body += vs._label(x + 28, w - 220, y, ROW, '[B]%s[/B]' % row['text'], 'wd_body', p.WHITE, 'left', cold)
    if kind == 'radio':
        tick = 'String.IsEqual(Window.Property(%s),1)' % prop
        body += p.icon(x + w - 28 - 30, y + (ROW - 30) // 2, 30, 'check.png', ts.INK, '<visible>%s + %s</visible>' % (tick, hot))
        body += p.icon(x + w - 28 - 30, y + (ROW - 30) // 2, 30, 'check.png', p.ACCENT, '<visible>%s + %s</visible>' % (tick, cold))
    else:
        value = '$INFO[Window.Property(%s)]' % prop
        body += vs._label(x + w - 70 - 180, 180, y, ROW, value, 'wd_body', ts.INK, 'right', hot)
        body += vs._label(x + w - 70 - 180, 180, y, ROW, value, 'wd_body', p.GREY, 'right', cold)
        body += p.icon(x + w - 28 - 22, y + (ROW - 22) // 2, 22, 'chevron-right.png', p.GREY)
    return body + vs._button(ident, x, y, w, ROW, vs._nav(above, below))


def window(kind):
    title = sp.PAGES[kind][0]
    parts = sp.groups(kind)
    total = sum(len(rows) for _, rows in parts)
    y = 118
    body = ''
    index = 0
    for caption, rows in parts:
        card = y + 34
        body += vs._caption(y, caption.upper()) + p.surface(PAD, card, INNER, len(rows) * ROW, 'round_s.png', p.SURFACE2, 26)
        for k, row in enumerate(rows):
            ident = FIRST + index
            above = FIRST + index - 1 if index else CLOSE
            below = FIRST + index + 1 if index + 1 < total else CLOSE
            body += _row(row, ident, card + k * ROW, 'cu.%d' % index, above, below, k == 0)
            index += 1
        y = card + len(rows) * ROW + 24
    close = vs._button(CLOSE, vs.CARD_W - PAD - 56, 38, 56, 56, vs._nav(FIRST + total - 1, FIRST))
    return ts._sheet(title, FIRST, {'close': close, 'body': body}, y + 16)


def install(skin):
    done = []
    for kind, (_, name) in sp.PAGES.items():
        text = window(kind)
        target = Path(skin) / '1080i' / name
        if target.is_file() and target.read_text(encoding='utf-8') == text:
            continue
        target.write_text(text, encoding='utf-8')
        done.append(name)
    return done
