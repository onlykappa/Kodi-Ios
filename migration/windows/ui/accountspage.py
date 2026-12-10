"""Windows-only Accounts page (IOSAccounts.xml), laid out for a wide window instead of the phone's one long list.

The shared page (settings_page.accounts_page) stacks everything in one 1080-wide scrolling list under a big profile picture. On a desktop that leaves
the right two thirds of the window empty. Here: the back arrow top left, the profile (picture, name, "0 of 4 services signed in") centred at the top, and two columns of the same rows side by side: Streaming and Your sources on the left, Storage & History and the profile link on the right.
The profile is centred at the top and the columns are centred under it. The rows are the shared row builders (same ids, properties, actions, pills and states) drawn 855 wide; only their arrangement and the keyboard moves
between the two columns are new.
"""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import portrait as p
import accounts as shared_accounts
import settings_page as sp

NAME = 'IOSAccounts.xml'
MARGIN = 90
COL_W = 855                        # a column's rows
GAP = 30
RIGHT_X = MARGIN + COL_W + GAP     # 975: the right column ends at 1830
LIST_TOP = 290
AVATAR = 112


def _list(ident, x, body, onleft='', onright=''):
    """A column: a scrolling list placed so its rows (54 in from the list's edge, as the shared builders draw them) start at x."""
    return ('<control type="grouplist" id="%d"><left>%d</left><top>%d</top><width>%d</width><bottom>40</bottom><orientation>vertical</orientation><itemgap>0</itemgap>'
            '<usecontrolcoords>true</usecontrolcoords><onup>9001</onup>%s%s%s</control>') % (ident, x - p.SIDE, LIST_TOP, COL_W + p.SIDE, onleft, onright, body)


def page():
    P = lambda k: '$INFO[Window().Property(%s)]' % k
    services, links = shared_accounts.SERVICES, shared_accounts.LINKS
    stream = [n for n, svc in enumerate(services, 1) if svc['section'] == shared_accounts.STREAM]
    storage = [n for n, svc in enumerate(services, 1) if svc['section'] == shared_accounts.STORAGE]
    left_order = [(9600 + n, '[!String.IsEmpty(Window().Property(acct.%d.signed)) | !String.IsEmpty(Window().Property(acct.%d.attention))]' % (n, n)) for n in stream]
    left_order += [(sp.ADD_SERVICE_ID, '!String.IsEmpty(Window().Property(stream.add))')]
    left_order += [(sp.PLAYLIST_BASE + i, '!String.IsEmpty(Window().Property(src.%d.name))' % i) for i in range(1, shared_accounts.PLAYLISTS + 1)] + [(sp.ADD_PLAYLIST_ID, '')]
    right_order = [(9600 + n, '') for n in storage] + [(9611 + i, '') for i in range(len(links))]
    left_moves, right_moves = sp.nav(left_order), sp.nav(right_order)
    w = COL_W

    # Left column: Streaming (only the services signed in, Add a service, the notes), then Your sources (playlists, Add a playlist).
    note = lambda prop, color: ('<control type="group"><width>%d</width><height>80</height><visible>!String.IsEmpty(Window().Property(%s))</visible>' % (p.WIDTH, prop) +
                                p.label(p.SIDE + sp.PAD, 0, w - 2 * sp.PAD, 80, P(prop), 'wd_caption', color, 'left', '<wrapmultiline>true</wrapmultiline><aligny>top</aligny><scroll>false</scroll>') + '</control>')
    left = sp.section(p, shared_accounts.SECTIONS[0])
    left += ''.join(sp.stream_row(p, n, w, left_moves[9600 + n]) for n in stream)
    left += sp.action_row(p, sp.ADD_SERVICE_ID, w, 'add', 'Add a service', left_moves[sp.ADD_SERVICE_ID], '!String.IsEmpty(Window().Property(stream.add))')
    left += note('stream.note.ok', sp.GREEN) + note('stream.note', p.GREY) + sp.spacer(40)
    left += sp.section(p, shared_accounts.SECTIONS[1])
    left += ''.join(sp.playlist_row(p, i, w, left_moves[sp.PLAYLIST_BASE + i]) for i in range(1, shared_accounts.PLAYLISTS + 1))
    left += sp.action_row(p, sp.ADD_PLAYLIST_ID, w, 'srcadd', 'Add a playlist', left_moves[sp.ADD_PLAYLIST_ID], 'true') + sp.spacer(40)

    # Right column: Storage & History (Google Drive, Trakt) and the Profiles & Login Screen link.
    h = sp.ROW2 * len(storage)
    inner = ''.join(sp.account_row(p, n, i * sp.ROW2, i == 0, right_moves[9600 + n], w) for i, n in enumerate(storage))
    right = sp.section(p, shared_accounts.SECTIONS[2])
    right += ('<control type="group"><width>%d</width><height>%d</height>' % (p.WIDTH, h) + p.surface(p.SIDE, 0, w, h, 'group.png', p.SURFACE, sp.RADIUS) +
              '<control type="group"><left>%d</left>%s</control></control>' % (p.SIDE, inner) + sp.spacer(40))
    link_rows = [sp.R(9611 + i, t, a_, g, c) for i, (t, g, c, a_) in enumerate(links)]
    link_rows = [(r[0], r[1], '', r[3], r[4], '', '') for r in link_rows]   # taps are handled by accounts_page.py (onClick)
    right += sp.card(p, link_rows, right_moves).replace('<onclick></onclick>', '')

    # The row builders draw a 1080 wide card (p.WIDTH, 54 side): swap in the column's own width for the card they make.
    right = right.replace('<width>%d</width>' % (p.WIDTH - 2 * p.SIDE), '<width>%d</width>' % w)
    arrow = p.nav_button(9001, MARGIN - 18, 40, 'chevron-left.png', [('', 'Close')], '<ondown>9300</ondown><onright>9601</onright>')
    thumb = '!String.IsEmpty(Window().Property(thumb))'
    ax, ay = (1920 - AVATAR) // 2, 28
    profile = (p.surface(ax, ay, AVATAR, AVATAR, 'avatar.png', 'FF7B88C4') + p.label(ax, ay, AVATAR, AVATAR, P('initials'), 'wd_page', p.WHITE, 'center', '<visible>!%s</visible>' % thumb) +
               p.image(ax, ay, AVATAR, AVATAR, P('thumb'), p.WHITE, '<visible>%s</visible>' % thumb, '', p.MEDIA + 'avatar.png') +
               p.label(560, ay + AVATAR + 6, 800, 60, P('name'), 'wd_page', p.WHITE, 'center') +
               p.label(560, ay + AVATAR + 66, 800, 36, P('summary'), 'wd_body', p.GREY, 'center'))
    title = p.label(MARGIN + 100, 40, 700, 108, 'Accounts', 'wd_page', p.WHITE, 'left')
    lists = _list(9300, MARGIN, left, onright='<onright>9603</onright>') + _list(9301, RIGHT_X, right, onleft='<onleft>9620</onleft>')
    body = p.image(0, 0, 1920, 1080, p.MEDIA + 'white.png', p.BG) + profile + lists + title + arrow
    root = ET.fromstring('<window><defaultcontrol always="true">9601</defaultcontrol><animation effect="fade" start="0" end="100" time="180">WindowOpen</animation><controls>%s</controls></window>' % body)
    # A row with no Left / Right of its own goes to the other column (the pill of a service keeps its own).
    for node in root.iter('control'):
        ident = node.get('id') or ''
        if node.get('type') != 'button' or not ident.isdigit():
            continue
        ident = int(ident)
        if ident in [i for i, _ in left_order + right_order]:
            ET.SubElement(node, 'onup').text = '9001'          # last: the rows' own conditional Ups win; at the top of a column Up goes to the arrow
        if ident in [i for i, _ in left_order] and node.find('onright') is None:
            ET.SubElement(node, 'onright').text = '9603'
        elif ident in [i for i, _ in right_order] and node.find('onleft') is None:
            ET.SubElement(node, 'onleft').text = '9620'
    return '<?xml version="1.0" encoding="UTF-8"?>\n<!-- Kodi-iOS player controls: Accounts page, desktop (two columns) -->\n' + ET.tostring(root, encoding='unicode') + '\n'


def install(skin):
    target = Path(skin) / '1080i' / NAME
    text = page()
    if target.is_file() and target.read_text(encoding='utf-8') == text:
        return []
    target.write_text(text, encoding='utf-8')
    return [NAME]
