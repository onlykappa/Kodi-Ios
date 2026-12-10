"""Windows-only wide Library status (IOSLibraryStatus.xml): two columns on the 1920x1080 canvas.

Left: the needs-you card, the live check, the summary card with its four counts, WORKING NOW. Right: UP NEXT and KEPT AS IT IS.
The shared generators (library_page._needs/_check/_summary/_running/_pool/_header) draw every row; this only gives each column
its own width and list. The left column keeps the phone's 1080-unit width on purpose: the page script (library_status.py) sizes
the summary bar's coloured segments and counts text lines from that width, so the script runs unchanged. The right column
holds only rows the script fills by property, so it can be narrower. Control ids and window properties are the shared page's.
"""
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
sys.path.insert(0, str(HERE))
import portrait as p
import library_page as lp
import status_ui as u

W, H = 1920, 1080
LEFT_X, LEFT_W = 24, 1080
RIGHT_X, RIGHT_W = 1104, 800
LIST_TOP = 300
RIGHT_LIST = 9299          # the second list; 9300 (the shared list id) stays the left one


def columns(base=p):
    """The portrait namespace with another page width, for the shared generators."""
    def width(value):
        ns = types.SimpleNamespace(**vars(base))
        ns.WIDTH = value
        return ns
    return width(W), width(LEFT_W), width(RIGHT_W)


def xml():
    full, left, right = columns()
    S, P = full.SIDE, u.P
    titles = {'next': 'UP NEXT', 'kept': 'KEPT AS IT IS'}
    pools = {}
    for key, base, slots, h in lp.POOLS:
        if key not in titles:
            continue
        action = u.link(right, lp.EDIT, right.WIDTH - right.SIDE - 300, -18, 290, 118, P('queue.label')) if key == 'next' else ''
        pools[key] = (lp._header(right, u, titles[key], u.has('%s.0.title' % key), action) +
                      lp._pool(right, u, key, base, slots, h) + u.group(right, u.GAP, '', u.has('%s.0.title' % key)))
    list_h = H - LIST_TOP
    open_list = ('<control type="grouplist" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><orientation>vertical</orientation>'
                 '<itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords>%s')
    left_list = (open_list % (lp.LIST, LEFT_X, LIST_TOP, LEFT_W, list_h, '<onright>%d</onright>' % RIGHT_LIST) +
                 lp._needs(left, u) + lp._check(left, u) + lp._summary(left, u) + lp._running(left, u) + u.group(left, 200, '') + '</control>')
    right_list = (open_list % (RIGHT_LIST, RIGHT_X, LIST_TOP, RIGHT_W, list_h, '<onleft>%d</onleft>' % lp.LIST) +
                  pools['next'] + pools['kept'] +
                  u.group(right, 150, u.text(right, right.SIDE, 30, right.WIDTH - 2 * right.SIDE, 60, P('empty'), 'p_foot', p.GREY), u.has('empty')) +
                  u.group(right, 200, '') + '</control>')
    body = p.image(0, 0, W, H, p.MEDIA + 'white.png', p.BG)
    body += p.nav_button(lp.BACK, S, 20, 'chevron-left.png', [('String.IsEqual(Window().Property(filter),all)', 'Close')])
    body += ('<control type="button" id="%d"><left>%d</left><top>24</top><width>118</width><height>118</height><label></label>'
             '<texturefocus /><texturenofocus /><onclick>noop</onclick></control>' % (lp.CHECK, W - S - 118))
    body += u.glyph(full, W - S - 85, 57, 52, 'arrow-rotate-right.png', p.ACCENT,
                    '<animation effect="fade" start="100" end="65" time="0" condition="Control.HasFocus(%d)">Conditional</animation>' % lp.CHECK)
    body += u.text(full, S + 24, 100, 1200, 110, P('title'), 'p_large') + p.textbox(S + 24, 206, 1400, 80, P('sub'), 'p_cap', p.GREY)
    body += left_list + right_list
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<window><defaultcontrol always="true">9001</defaultcontrol><controls>' +
            body + '</controls></window>')


def install(skin):
    (Path(skin) / '1080i' / lp.WINDOW).write_text(xml(), encoding='utf-8')
    return [lp.WINDOW]
