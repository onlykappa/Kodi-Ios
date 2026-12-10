"""Windows-only Accounts page (IOSAccounts.xml), drawn for a wide window: one centred list.

The shared page (settings_page.accounts_page) puts a big profile picture on top of one long list, in the phone's 972-wide column. Here the profile (picture,
name, "0 of 4 services signed in") sits at the top in the middle, fixed, and the same list (Streaming, Your sources, Storage & History, Profiles & Login Screen)
scrolls under it as one centred column the width of the window between the margins (1740), so the rows are not stretched across the window and not squeezed into a phone column either. The rows are
the shared row builders (same ids, properties, actions, pills and states); only the width and the top of the page are new.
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
COL_W = 1740                       # the list's rows, from the 90 margin to the 90 margin
LIST_TOP = 290
AVATAR = 112


def _list(ident, x, body):
    """The scrolling list, placed so its rows (54 in from the list's edge, as the shared builders draw them) start at x."""
    return ('<control type="grouplist" id="%d"><left>%d</left><top>%d</top><width>%d</width><bottom>0</bottom><orientation>vertical</orientation><itemgap>0</itemgap>'
            '<usecontrolcoords>true</usecontrolcoords><onup>9001</onup>%s</control>') % (ident, x - p.SIDE, LIST_TOP, COL_W + p.SIDE, body)


def page():
    P = lambda k: '$INFO[Window().Property(%s)]' % k
    services, links = shared_accounts.SERVICES, shared_accounts.LINKS
    stream = [n for n, svc in enumerate(services, 1) if svc['section'] == shared_accounts.STREAM]
    storage = [n for n, svc in enumerate(services, 1) if svc['section'] == shared_accounts.STORAGE]
    order = [(9600 + n, '[!String.IsEmpty(Window().Property(acct.%d.signed)) | !String.IsEmpty(Window().Property(acct.%d.attention))]' % (n, n)) for n in stream]
    order += [(sp.ADD_SERVICE_ID, '!String.IsEmpty(Window().Property(stream.add))')]
    order += [(sp.PLAYLIST_BASE + i, '!String.IsEmpty(Window().Property(src.%d.name))' % i) for i in range(1, shared_accounts.PLAYLISTS + 1)] + [(sp.ADD_PLAYLIST_ID, '')]
    order += [(9600 + n, '') for n in storage] + [(9611 + i, '') for i in range(len(links))]
    moves = sp.nav(order)
    w = COL_W
    note = lambda prop, color: ('<control type="group"><width>%d</width><height>80</height><visible>!String.IsEmpty(Window().Property(%s))</visible>' % (p.WIDTH, prop) +
                                p.label(p.SIDE + sp.PAD, 0, w - 2 * sp.PAD, 80, P(prop), 'wd_caption', color, 'left', '<wrapmultiline>true</wrapmultiline><aligny>top</aligny><scroll>false</scroll>') + '</control>')
    body = sp.section(p, shared_accounts.SECTIONS[0])
    body += ''.join(sp.stream_row(p, n, w, moves[9600 + n]) for n in stream)
    body += sp.action_row(p, sp.ADD_SERVICE_ID, w, 'add', 'Add a service', moves[sp.ADD_SERVICE_ID], '!String.IsEmpty(Window().Property(stream.add))')
    body += note('stream.note.ok', sp.GREEN) + note('stream.note', p.GREY) + sp.spacer(40)
    body += sp.section(p, shared_accounts.SECTIONS[1])
    body += ''.join(sp.playlist_row(p, i, w, moves[sp.PLAYLIST_BASE + i]) for i in range(1, shared_accounts.PLAYLISTS + 1))
    body += sp.action_row(p, sp.ADD_PLAYLIST_ID, w, 'srcadd', 'Add a playlist', moves[sp.ADD_PLAYLIST_ID], 'true') + sp.spacer(40)
    body += sp.section(p, shared_accounts.SECTIONS[2])
    h = sp.ROW2 * len(storage)
    inner = ''.join(sp.account_row(p, n, i * sp.ROW2, i == 0, moves[9600 + n], w) for i, n in enumerate(storage))
    body += ('<control type="group"><width>%d</width><height>%d</height>' % (p.WIDTH, h) + p.surface(p.SIDE, 0, w, h, 'group.png', p.SURFACE, sp.RADIUS) +
             '<control type="group"><left>%d</left>%s</control></control>' % (p.SIDE, inner) + sp.spacer(40))
    link_rows = [sp.R(9611 + i, t, a_, g, c) for i, (t, g, c, a_) in enumerate(links)]
    link_rows = [(r[0], r[1], '', r[3], r[4], '', '') for r in link_rows]   # taps are handled by accounts_page.py (onClick)
    card = sp.card(p, link_rows, moves).replace('<onclick></onclick>', '')
    # The row builders draw a 1080 wide card (p.WIDTH, 54 side): swap in this list's own width for the card they make.
    body += card.replace('<width>%d</width>' % (p.WIDTH - 2 * p.SIDE), '<width>%d</width>' % w) + sp.spacer(80)
    arrow = p.nav_button(9001, MARGIN - 18, 40, 'chevron-left.png', [('', 'Close')], '<ondown>9300</ondown>')
    thumb = '!String.IsEmpty(Window().Property(thumb))'
    ax, ay = (1920 - AVATAR) // 2, 28
    profile = (p.surface(ax, ay, AVATAR, AVATAR, 'avatar.png', 'FF7B88C4') + p.label(ax, ay, AVATAR, AVATAR, P('initials'), 'wd_page', p.WHITE, 'center', '<visible>!%s</visible>' % thumb) +
               p.image(ax, ay, AVATAR, AVATAR, P('thumb'), p.WHITE, '<visible>%s</visible>' % thumb, '', p.MEDIA + 'avatar.png') +
               p.label(560, ay + AVATAR + 6, 800, 60, P('name'), 'wd_page', p.WHITE, 'center') +
               p.label(560, ay + AVATAR + 66, 800, 36, P('summary'), 'wd_body', p.GREY, 'center'))
    title = p.label(MARGIN + 100, 40, 500, 108, 'Accounts', 'wd_page', p.WHITE, 'left')
    page_body = p.image(0, 0, 1920, 1080, p.MEDIA + 'white.png', p.BG) + _list(9300, (1920 - COL_W) // 2, body) + profile + title + arrow
    root = ET.fromstring('<window><defaultcontrol always="true">9601</defaultcontrol><animation effect="fade" start="0" end="100" time="180">WindowOpen</animation><controls>%s</controls></window>' % page_body)
    # The first row of the list has no Up of its own: Up goes to the back arrow (last, so the rows' own conditional Ups win).
    for node in root.iter('control'):
        ident = node.get('id') or ''
        if node.get('type') == 'button' and ident.isdigit() and int(ident) in [i for i, _ in order]:
            ET.SubElement(node, 'onup').text = '9001'
    return '<?xml version="1.0" encoding="UTF-8"?>\n<!-- Kodi-iOS player controls: Accounts page, desktop (one centred list) -->\n' + ET.tostring(root, encoding='unicode') + '\n'


def install(skin):
    target = Path(skin) / '1080i' / NAME
    text = page()
    if target.is_file() and target.read_text(encoding='utf-8') == text:
        return []
    target.write_text(text, encoding='utf-8')
    return [NAME]
