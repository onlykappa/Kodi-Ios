"""Windows-only Profiles page (IOSProfiles.xml), drawn for a wide window: one list from margin to margin.

The shared page (settings_page.profiles_page) is the phone's 972-wide column under a big "Profiles" title. Here the back arrow and the title share a line at the top
left and the same rows (one per profile, "Add Profile", the footer line) run the width of the window between the 90 margins, so there are no black bars at the sides.
Same ids (9600+n switch to profile n, 9609 Add Profile, 9001 back), properties and actions as the phone: the rows are the shared row builders.
"""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import portrait as p
import profiles_rows
import settings_page as sp

NAME = 'IOSProfiles.xml'
MARGIN = 90
ROWS_W = 1740
LIST_TOP = 170


def page():
    w, h = ROWS_W, sp.ROW2
    n_rows = profiles_rows.MAX + 1
    x = sp.PAD + 130 + 40
    add = ('<control type="group"><width>%d</width><height>%d</height>' % (w, h) +
           '<control type="button" id="9609"><left>0</left><top>0</top><width>%d</width><height>%d</height><label></label>%s</control>' % (w, h, sp.highlight(p, w, h)) +
           p.image(x, 0, w - x, 2, p.MEDIA + 'white.png', p.SEP) +
           p.surface(sp.PAD, (h - 130) // 2, 130, 130, 'avatar_s.png', p.SURFACE2) + p.label(sp.PAD, (h - 130) // 2, 130, 130, '+', 'p_h2', p.ACCENT, 'center') +
           p.label(x, 0, w - x - sp.PAD, h, profiles_rows.ADD, 'p_body', p.ACCENT, 'left', '<scroll>false</scroll>') + '</control>')
    rows = ''.join(sp.profile_row(p, n, w) for n in range(1, profiles_rows.MAX + 1)) + add
    # The card's background and the footer under it are drawn for each row count (property rows), as the shared page does.
    fit = ''.join('<control type="group"><visible>String.IsEqual(Window().Property(rows),%d)</visible>' % k +
                  p.surface(0, 0, w, k * h, 'group.png', p.SURFACE, sp.RADIUS) +
                  p.label(sp.PAD, k * h + 14, w - 2 * sp.PAD, 100, profiles_rows.FOOT, 'wd_caption', p.GREY, 'left', '<aligny>top</aligny><wrapmultiline>true</wrapmultiline>') + '</control>'
                  for k in range(1, n_rows + 1))
    shell = ('<control type="group"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>%s' % (MARGIN, LIST_TOP, w, n_rows * h + 160, fit) +
             '<control type="grouplist" id="9310"><left>0</left><top>0</top><width>%d</width><height>%d</height><orientation>vertical</orientation>'
             '<itemgap>0</itemgap><usecontrolcoords>false</usecontrolcoords>%s</control></control>' % (w, n_rows * h, rows))
    arrow = p.nav_button(9001, MARGIN - 18, 40, 'chevron-left.png', [('', 'Close')], '<ondown>9310</ondown>')
    title = p.label(MARGIN + 100, 40, 800, 108, 'Profiles', 'wd_page', p.WHITE, 'left')
    body = p.image(0, 0, 1920, 1080, p.MEDIA + 'white.png', p.BG) + shell + title + arrow
    root = ET.fromstring('<window><defaultcontrol always="true">9601</defaultcontrol><animation effect="fade" start="0" end="100" time="180">WindowOpen</animation>'
                         '<controls>%s</controls></window>' % body)
    # Kodi does not step between these rows by itself (a row can be hidden): Up and Down go to the next row that has a profile in it, Up from the first to the arrow.
    order = [(9600 + n, '!String.IsEmpty(Window().Property(profile.%d.name))' % n) for n in range(1, profiles_rows.MAX + 1)] + [(9609, '')]
    moves = sp.nav(order)
    for node in root.iter('control'):
        ident = node.get('id') or ''
        if node.get('type') == 'button' and ident.isdigit() and int(ident) in moves:
            for tag, items in zip(('onup', 'ondown'), moves[int(ident)]):
                for cond, target in items:
                    child = ET.SubElement(node, tag)
                    child.text = str(target)
                    if cond:
                        child.set('condition', cond)
            if int(ident) == 9601 or not node.findall('onup'):
                ET.SubElement(node, 'onup').text = '9001'
    return '<?xml version="1.0" encoding="UTF-8"?>\n<!-- Kodi-iOS player controls: Profiles page, desktop (wide list) -->\n' + ET.tostring(root, encoding='unicode') + '\n'


def install(skin):
    target = Path(skin) / '1080i' / NAME
    text = page()
    if target.is_file() and target.read_text(encoding='utf-8') == text:
        return []
    target.write_text(text, encoding='utf-8')
    return [NAME]
