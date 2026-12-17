"""Windows-only desktop Sports home (1080i/IOSSports.xml) for the 1920x1080 canvas.

The shared page is one phone column. Here the same controls, ids and window properties are laid out for a wide screen: a title bar
(back arrow, title and sub line on one centre line, Edit at the right), the Live Now card across the whole width, Upcoming and
Leagues side by side, the Live channels row, then "Up next" as two columns of game cards. The game cards are the shared `game_row`
drawing at half width, each on its own rounded card (the phone's first/mid/last corner rule is for a stacked list, so it is dropped here).
Left / Right move between the two cards of a row and between the two tiles, Up / Down scroll the list. The page script (sports.py in
the bootstrap) fills it unchanged. Nothing in the shared sources is edited.
"""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import portrait as p
import status_ui as u
import sports_page as sp
import sports_upcoming_page as up
import sports_edit_button as edit_button

W, H = 1920, 1080


def edit_width():
    """The capsule's width: 360 for "League selection" once sports_edit_button.xml takes a width (the leagues branch), else the 250 of "Edit"."""
    import inspect
    return 360 if 'w' in inspect.signature(edit_button.xml).parameters else edit_button.W


def edit_xml(x, y):
    return edit_button.xml(p, x, y, w=edit_width()) if edit_width() != edit_button.W else edit_button.xml(p, x, y)
M = 72
S = p.SIDE                                    # the shared drawings start at x = 54
SHIFT = M - S                                 # so every shared drawing is placed this far right
FULL = W - 2 * M                              # 1776
GAP = 24
HALF = (FULL - GAP) // 2                      # 876
TOP = 168
TILE_H = 176                                  # room for the Upcoming tile's second detail line
LIVE_H = 220                                  # shorter than the phone's 269: the first row of games should show without scrolling
CHAN_H = 110
HEAD_H = 96
BODY_H = H - TOP
CARD_H = up.ROW_H
ROWS = sp.NEXT_ROWS // 2
FORMS = list(up.FORMS)


def grp(height, inner, cond='true', left=SHIFT, width=W):
    return ('<control type="group"><left>%d</left><width>%d</width><height>%d</height><visible>%s</visible>%s</control>' % (left, width, height, cond, inner))


def live_card():
    out = p.image(S, 0, FULL, LIVE_H, p.MEDIA + 'row_only.png', p.SURFACE, '<visible>String.IsEqual(Window().Property(live.mode),idle)</visible>', border=43)
    out += p.image(S, 0, FULL, LIVE_H, p.MEDIA + 'sports_live.png', p.WHITE, '<visible>String.IsEqual(Window().Property(live.mode),live)</visible>', '>stretch', border=54)   # nine-slice: the corners keep the phone's radius at any width
    out += u.text(p, S + sp.PAD, 22, 500, 48, 'LIVE NOW', 'p_foot_b', p.GREY)
    out += u.text(p, S + sp.PAD, 72, FULL - 2 * sp.PAD - 300, 62, u.P('live.title'), 'p_h3')
    out += p.textbox(S + sp.PAD, 138, FULL - 2 * sp.PAD - 300, 70, u.P('live.detail'), 'p_foot', 'EBFFFFFF')
    out = up.quiet('live', out).replace('<control type="group">', '<control type="group"><animation effect="fade" end="55" time="0" condition="!String.IsEmpty(Window().Property(dim))">Conditional</animation>', 1)
    out += ('<control type="button" id="%d"><left>%d</left><top>0</top><width>%d</width><height>%d</height><label></label>'
            '<texturefocus colordiffuse="30FFFFFF" border="43">%srow_only.png</texturefocus><texturenofocus /></control>' % (sp.LIVE, S, FULL, LIVE_H, p.MEDIA))
    return out


def badge():
    body = p.image(0, 0, 250, 72, p.MEDIA + 'pill_72.png', p.WHITE, border=36)
    body += p.image(26, 25, 22, 22, p.MEDIA + 'dot.png', 'FFFF453A')
    body += u.text(p, 62, 0, 170, 72, u.P('live.badge'), 'p_foot_b', 'FF8E1B16')
    return ('<control type="group"><left>%d</left><top>22</top><width>250</width><height>72</height><visible>%s</visible>%s</control>'
            % (S + FULL - sp.PAD - 250, u.has('live.badge'), body))


def tile_text(key):
    """Title, then two detail lines (board 3b: "Next: Red Wings v Capitals · 4:00 PM" over "Today 14 games · in 6 h 37 min"); a tile with one line centres it lower."""
    out = u.text(p, sp.PAD, 22, HALF - 2 * sp.PAD - 50, 58, u.P(key + '.title'), 'p_h3')
    out += u.text(p, sp.PAD, 82, HALF - 2 * sp.PAD - 50, 40, u.P(key + '.d1'), 'p_foot', 'EBFFFFFF')
    out += u.text(p, sp.PAD, 122, HALF - 2 * sp.PAD - 50, 40, u.P(key + '.d2'), 'p_foot', 'B3FFFFFF')
    out += u.glyph(p, HALF - sp.PAD - 8, TILE_H // 2, 36, 'chevron-right.png', 'EBFFFFFF')
    return out


def tile(ident, key, x, texture):
    """The shared gradient tile at half width: the gradient image and the focus mask are nine-sliced so the corners stay round."""
    out = up.quiet('tiles', p.image(0, 0, HALF, TILE_H, p.MEDIA + 'sports_%s.png' % texture, p.WHITE, aspect='>stretch', border=54) + tile_text(key))
    out += ('<control type="button" id="%d"><left>0</left><top>0</top><width>%d</width><height>%d</height><label></label>'
            '<texturefocus colordiffuse="30FFFFFF" border="54">%ssports_half_mask.png</texturefocus><texturenofocus /></control>' % (ident, HALF, TILE_H, p.MEDIA))
    return '<control type="group"><left>%d</left><top>0</top><width>%d</width><height>%d</height>%s</control>' % (x, HALF, TILE_H, out)


def channels():
    row = (p.image(S, 0, FULL, CHAN_H, p.MEDIA + 'row_only.png', p.SURFACE, border=43) +
           p.surface(S + sp.PAD, (CHAN_H - 72) // 2, 72, 72, 'tile100.png', 'FF8E5BE8', 26) +
           p.icon(S + sp.PAD - 8, (CHAN_H - 88) // 2, 88, 'tower-broadcast.png', p.WHITE) +
           u.text(p, S + sp.PAD + 110, 0, 420, CHAN_H, 'Live channels', 'p_body', p.WHITE) +
           u.text(p, S + FULL - sp.PAD - 70 - 360, 0, 360, CHAN_H, u.P('live.channels'), 'p_foot', p.GREY, 'right') +
           p.icon(S + FULL - sp.PAD - 34, (CHAN_H - 34) // 2, 34, 'chevron-right.png', p.DIM) +
           focus_ring(sp.LIVE_CHANNELS, FULL, CHAN_H) + u.tap(p, sp.LIVE_CHANNELS, S, 0, FULL, CHAN_H))
    return row


def finished():
    """Finished today: a quiet row with the count (no page behind it yet, so no chevron and nothing to tap)."""
    return (p.image(S, 0, FULL, CHAN_H, p.MEDIA + 'row_only.png', p.SURFACE, border=43) +
            u.text(p, S + sp.PAD, 0, 700, CHAN_H, 'Finished today', 'p_body', p.WHITE) +
            u.text(p, S + FULL - sp.PAD - 400, 0, 400, CHAN_H, u.P('fin.count'), 'p_foot', p.GREY, 'right'))


def focus_ring(ident, w, h):
    """The shared tap area is invisible; a keyboard or mouse hover needs something to see."""
    return p.image(S, 0, w, h, p.MEDIA + 'row_only.png', '33FFFFFF', '<visible>Control.HasFocus(%d)</visible>' % ident, border=43)


def card(slot, col):
    """One Up next cell: the shared game row at half width, on one rounded card, for each of its forms (two teams / one event)."""
    key = 'next.%d.' % slot
    out = ''
    x = col * (HALF + GAP)
    for form in FORMS:
        ident = sp.NEXT + 4 * slot + form - 1
        row = ET.fromstring('<g>%s</g>' % up.game_row(p, key, ident, form, HALF))
        _without_corner_rules(row)
        _letter_badges(row, key)
        stripped = ''.join(ET.tostring(c, encoding='unicode') for c in row)
        back = p.image(S, 0, HALF, CARD_H, p.MEDIA + 'row_only.png', p.SURFACE, border=43)
        ring = focus_ring(ident, HALF, CARD_H)
        out += grp(CARD_H, back + stripped + ring, 'String.IsEqual(Window().Property(%slines),%d)' % (key, form), left=x, width=HALF + S)
    return out


def _letter_badges(row, key):
    """The shared row shows a grey ring where a crest has not arrived; here that is a round badge with the team's letters (never an empty ring)."""
    for parent in list(row.iter()):
        for child in list(parent):
            if child.tag == 'control' and child.get('type') == 'image' and 'ring_20.png' in (child.findtext('texture') or ''):
                parent.remove(child)
    colw = (HALF - up.TIME_W) // 2
    extra = ''
    for side, x in (('away', S), ('home', S + colw + up.TIME_W)):
        k = key + side + '.'
        lx = x + (colw - up.LOGO) // 2
        gone = u.neg(u.has(k + 'logo'))
        extra += p.image(lx, 28, up.LOGO, up.LOGO, p.MEDIA + 'avatar_s.png', '33EBEBF5', '<aspectratio>stretch</aspectratio><visible>%s</visible>' % (gone + ' + ' + u.has(key + 'lines')))
        extra += u.text(p, lx, 28, up.LOGO, up.LOGO, u.P(k + 'code'), 'wd_caption', p.WHITE, 'center').replace('<scroll>false</scroll>', '<scroll>false</scroll><visible>%s</visible>' % gone, 1)
    elx = S + (HALF - up.LOGO) // 2   # an event (F1, a tournament): its league's letters on a round badge until the league logo arrives
    egone = u.neg(u.has(key + 'event.logo')) + ' + String.IsEqual(Window().Property(%slines),2)' % key
    extra += p.image(elx, 28, up.LOGO, up.LOGO, p.MEDIA + 'avatar_s.png', '33EBEBF5', '<aspectratio>stretch</aspectratio><visible>%s</visible>' % egone)
    extra += u.text(p, elx, 28, up.LOGO, up.LOGO, u.P(key + 'event.code'), 'wd_caption', p.WHITE, 'center').replace('<scroll>false</scroll>', '<scroll>false</scroll><visible>%s</visible>' % egone, 1)
    for c in ET.fromstring('<g>%s</g>' % extra):
        row.insert(1, c)


def _without_corner_rules(row):
    """The shared row draws a background by `<key>pos` (first / mid / last corners) and a hairline: drop them, each card has its own shape."""
    for parent in list(row.iter()):
        for child in list(parent):
            if child.tag == 'control' and child.get('type') == 'image' and '.pos)' in (child.findtext('visible') or ''):
                parent.remove(child)


def items():
    live = grp(LIVE_H + GAP, live_card() + up.quiet('live', badge()))
    tiles = tile(sp.UPCOMING, 'up', S, 'up') + tile(sp.LEAGUES, 'lg', S + HALF + GAP, 'lg')
    out = live + grp(TILE_H + GAP, tiles)
    out += grp(CHAN_H + GAP, channels(), u.has('live.channels'))
    out += grp(CHAN_H + GAP, finished(), u.has('fin.count'))
    see_all = ('<control type="button" id="%d"><left>%d</left><top>0</top><width>260</width><height>%d</height><label>See all</label><font>p_sub</font>'
               '<textcolor>%s</textcolor><focusedcolor>%s</focusedcolor><align>right</align><aligny>center</aligny><textoffsetx>0</textoffsetx><scroll>false</scroll>'
               '<texturefocus /><texturenofocus /></control>' % (sp.SEE_ALL, S + FULL - 260, HEAD_H, p.GREY, p.WHITE))
    out += grp(HEAD_H, u.text(p, S + 10, 12, 600, 70, 'Up next', 'p_h2') + see_all, u.has('next.0.lines') + ' | ' + u.has('next.empty'))
    for r in range(ROWS):
        cond = u.has('next.%d.lines' % (2 * r))
        out += grp(CARD_H + GAP, card(2 * r, 0) + card(2 * r + 1, 1), cond)
    empty = p.image(S, 0, FULL, 150, p.MEDIA + 'row_only.png', p.SURFACE, border=43) + u.text(p, S + sp.PAD, 0, FULL - 2 * sp.PAD, 150, u.P('next.empty'), 'p_sub', p.GREY, 'center')
    out += grp(150 + GAP, empty, u.has('next.empty'))
    out += grp(120, '')
    return out


def navigation(root):
    """Left / Right between the two tiles and the two cards of a row (a conditional target per form, only one is on screen)."""
    def add(ident, tag, target_slot=None, target=None):
        for node in root.iter('control'):
            if node.get('id') == str(ident):
                if target is not None:
                    ET.SubElement(node, tag).text = str(target)
                else:
                    for form in FORMS:
                        extra = ET.SubElement(node, tag)
                        extra.set('condition', 'String.IsEqual(Window().Property(next.%d.lines),%d)' % (target_slot, form))
                        extra.text = str(sp.NEXT + 4 * target_slot + form - 1)
    add(sp.BACK, 'ondown', target=sp.LIST)
    add(sp.BACK, 'onright', target=sp.REFRESH)
    add(sp.REFRESH, 'onleft', target=sp.BACK)
    add(sp.REFRESH, 'onright', target=edit_button.ID)
    add(sp.REFRESH, 'ondown', target=sp.LIST)
    add(edit_button.ID, 'ondown', target=sp.LIST)
    add(edit_button.ID, 'onleft', target=sp.REFRESH)
    add(sp.LIST, 'onup', target=sp.BACK)
    add(sp.UPCOMING, 'onright', target=sp.LEAGUES)
    add(sp.LEAGUES, 'onleft', target=sp.UPCOMING)
    for r in range(ROWS):
        a, b = 2 * r, 2 * r + 1
        for form in FORMS:
            add(sp.NEXT + 4 * a + form - 1, 'onright', target_slot=b)
            add(sp.NEXT + 4 * b + form - 1, 'onleft', target_slot=a)


def stops():
    """The page's focus stops, top to bottom: each row is a list of columns, each column the (control id, condition) of what can be there.
    Kodi does not move focus between the buttons inside a scrolling list by itself, so Up / Down are written out below."""
    lines = lambda n, f: 'String.IsEqual(Window().Property(next.%d.lines),%d)' % (n, f)
    rows = [[[(sp.LIVE, 'true')]],
            [[(sp.UPCOMING, 'true')], [(sp.LEAGUES, 'true')]],
            [[(sp.LIVE_CHANNELS, u.has('live.channels'))]],
            [[(sp.SEE_ALL, u.has('next.0.lines') + ' | ' + u.has('next.empty'))]]]
    for r in range(ROWS):
        rows.append([[(sp.NEXT + 4 * n + f - 1, lines(n, f)) for f in FORMS] for n in (2 * r, 2 * r + 1)])
    return rows


def vertical(root):
    rows = stops()

    def options(j, col):
        cols = rows[j]
        first = cols[min(col, len(cols) - 1)]
        return first + (cols[0] if col > 0 and col < len(cols) else [])

    for i, cols in enumerate(rows):
        for col, entries in enumerate(cols):
            for ident, _ in entries:
                node = next((n for n in root.iter('control') if n.get('id') == str(ident)), None)
                if node is None:
                    continue
                for tag, order in (('ondown', range(i + 1, len(rows))), ('onup', range(i - 1, -1, -1))):
                    for j in order:
                        for target, cond in options(j, col):
                            extra = ET.SubElement(node, tag)
                            extra.set('condition', cond)
                            extra.text = str(target)
                if i == 0:
                    ET.SubElement(node, 'onup').text = str(sp.BACK)


def xml():
    ok, bad = 'String.IsEqual(Window().Property(state),ok)', 'String.IsEqual(Window().Property(state),error)'
    head = p.image(0, 0, W, H, p.MEDIA + 'white.png', p.BG)
    head += p.nav_button(sp.BACK, M - 10 + 18, 16, 'chevron-left.png', 'Close')
    head += edit_xml(W - M - edit_width(), 31)
    head += p.nav_button(sp.REFRESH, W - M - edit_width() - 150, 16, p.MEDIA + 'hdr_refresh.png', 'noop', glyph_size=52)   # the manual Refresh (board 3b), beside Edit
    head += u.text(p, M + 90, 32, 800, 76, 'Sports', 'wd_page') + u.text(p, M + 90, 100, 800, 40, u.P('sub'), 'wd_caption', p.GREY)
    lst = ('<control type="grouplist" id="%d"><left>0</left><top>%d</top><width>%d</width><height>%d</height><orientation>vertical</orientation>'
           '<itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords><visible>%s</visible><scrolltime tween="cubic" easing="out">220</scrolltime>%s</control>'
           % (sp.LIST, TOP, W, BODY_H, ok, items()))
    err = p.icon((W - 80) // 2, 380, 80, 'triangle-exclamation.png', 'FFFF9F0A')
    err += u.text(p, M, 480, FULL, 80, u.P('err.title'), 'wd_heading', p.WHITE, 'center')
    err += p.label(M + 200, 570, FULL - 400, 130, u.P('err.text'), 'wd_body', p.GREY, 'center', '<wrapmultiline>true</wrapmultiline><aligny>top</aligny><scroll>false</scroll>')
    err += p.pill_button(sp.RETRY, (W - 340) // 2, 720, 340, 96, u.P('err.button'), [('', 'noop')], 'primary')
    err = '<control type="group"><visible>%s</visible>%s</control>' % (bad, err)
    text = ('<?xml version="1.0" encoding="UTF-8"?>\n<window><defaultcontrol always="true">%d</defaultcontrol><controls>%s</controls></window>'
            % (sp.LIST, head + lst + err))
    root = ET.fromstring(text)
    navigation(root)
    vertical(root)
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding='unicode')


def install(skin):
    (Path(skin) / '1080i' / sp.WINDOW).write_text(xml(), encoding='utf-8')
    return [sp.WINDOW]
