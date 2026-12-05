"""The Live page (owner-approved mockup docs/design/live-tv-mockups.html, boards 5, 7 and 9; DEC-082): IOSLive.xml.

Back, the title "Live" and "<playlist> · N channels", a chip row (For you and the biggest groups), then rows like Home: one horizontal row of channel cards per group
(Favourites first). A card: the channel's logo on a tinted tile, a LIVE tag, the channel, what is on now and a red bar for how far in (ten widths). "See all" opens the group
as a list (the board-5 rows). A playlist that cannot be read says "Can't load <name>" with Try again; no playlist shows nothing to look at (the page is not offered then).
Kodi skin XML in portrait units. Properties (live.py sets them): title ('Live' or 'Live channels'), state ('ok'|'none'|'error'), sub, err.title / err.text, chip.N / chip.N.on, chip ('' = For you, else the row),
all ('' or the row shown as a list), row.R.title / row.R.more ("See all"), all.title; list items (ids LIST0+R, ALL): label = channel, label2 = what is on, art thumb = logo,
properties tint, initials, bar (0-9 or ''), fav, times.
"""
import status_ui as u
import sports_live_page as slp

WINDOW = 'IOSLive.xml'
BACK, RETRY, CHECK, ADD = 9001, 9106, 9107, 9108
LIST0 = 9700            # row R's card list is LIST0 + R (R = 1..ROWS)
MORE0 = 9720            # row R's "See all" is MORE0 + R
ALL = 9790              # the one list of a whole group
ROWS = 6
CARD_W, CARD_GAP, ART_H = 424, 27, 247
CARD_H = 412
ROW_H = 96 + CARD_H + 40
LIST_ROW = 214
TOP = 500


def chip_cond(r):
    return '[String.IsEmpty(Window().Property(chip)) | String.IsEqual(Window().Property(chip),%d)]' % r


def _bar(p, w, y, fill_texture, prefix):
    """A track and ten widths of red: item property `bar` 0-9 picks one."""
    out = p.surface(0, y, w, 8, 'white.png', '24EBEBF5')
    for n in range(10):
        out += p.surface(0, y, int(w * (n + 1) / 10.0), 8, 'white.png', 'FFFF453A', extra='<visible>String.IsEqual(ListItem.Property(bar),%d)</visible>' % n)
    return out


def _logo(p, x, y, w, h):
    tint = '$INFO[ListItem.Property(tint)]'
    out = p.surface(x, y, w, h, 'tile100.png', tint, 28)
    out += p.label(x, y, w, h, '$INFO[ListItem.Property(initials)]', 'p_h2', p.WHITE, 'center', '<scroll>false</scroll><visible>String.IsEmpty(ListItem.Art(thumb))</visible>')
    out += p.image(x + 24, y + 14, w - 48, h - 28, '$INFO[ListItem.Art(thumb)]', p.WHITE, '', '>keep')
    return out


def card_layout(p):
    live = (p.surface(16, 16, 128, 44, 'pill_96.png', p.WHITE, 22) + p.surface(30, 31, 14, 14, 'dot.png', 'FFFF453A') +
            p.label(52, 16, 92, 44, 'LIVE', 'p_cap', 'FF8E1B16', 'left', '<scroll>false</scroll>'))
    body = (_logo(p, 0, 0, CARD_W, ART_H) + live +
            p.label(0, ART_H + 12, CARD_W, 56, '$INFO[ListItem.Label]', 'p_foot_b', p.WHITE, 'left', '<scroll>false</scroll>') +
            p.label(0, ART_H + 66, CARD_W, 46, '$INFO[ListItem.Label2]', 'p_cap', p.GREY, 'left', '<scroll>false</scroll>') +
            _bar(p, CARD_W, ART_H + 124, '', 'card'))
    return body


def row_layout(p, w):
    h = LIST_ROW
    body = (_logo(p, 0, 22, 170, 170) +
            p.label(200, 28, w - 200 - 300, 56, '$INFO[ListItem.Label]', 'p_body', p.WHITE, 'left', '<scroll>false</scroll>') +
            p.label(200, 88, w - 200 - 300, 46, '$INFO[ListItem.Label2]', 'p_cap', p.GREY, 'left', '<scroll>false</scroll>') +
            p.label(w - 300, 28, 280, 46, '$INFO[ListItem.Property(times)]', 'p_cap', p.GREY, 'right', '<scroll>false</scroll>') +
            '<control type="group"><left>200</left><top>150</top><width>%d</width><height>10</height>%s</control>' % (w - 220, _bar(p, w - 220, 0, '', 'row')) +
            p.surface(200, h - 2, w - 200, 2, 'white.png', '24EBEBF5'))
    return body


def _list(p, ident, left, top, width, height, layout, w_item, h_item, horizontal, cond=''):
    orient = 'horizontal' if horizontal else 'vertical'
    lay = '<itemlayout width="%d" height="%d">%s</itemlayout><focusedlayout width="%d" height="%d">%s</focusedlayout>' % (w_item, h_item, layout, w_item, h_item, layout)
    return ('<control type="list" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><orientation>%s</orientation><scrolltime>200</scrolltime>%s'
            '<usecontrolcoords>true</usecontrolcoords>%s<content/></control>') % (ident, left, top, width, height, orient, lay, cond)


def chips_row(p):
    """The chip row: pills as wide as their words (a horizontal list of auto-width buttons), the chosen one white. Properties chip.N / chip.N.on; ids CHIP0 + N."""
    out = ''
    for n in range(5):
        key = 'chip.%d' % n
        on = 'String.IsEqual(Window().Property(%s.on),true)' % key
        for chosen in (True, False):
            out += ('<control type="button" id="%d"><width min="120" max="520">auto</width><height>91</height><visible>%s + %s</visible><label>$INFO[Window().Property(%s)]</label>'
                    '<font>p_pill</font><textcolor>%s</textcolor><focusedcolor>%s</focusedcolor><align>center</align><aligny>center</aligny><textoffsetx>38</textoffsetx>'
                    '<scroll>false</scroll><texturenofocus colordiffuse="%s" border="45">%spill_96.png</texturenofocus><texturefocus colordiffuse="%s" border="45">%spill_96.png</texturefocus></control>'
                    % (slp.CHIP0 + n, u.has(key)[1:] if False else u.has(key), on if chosen else u.neg(on), key, 'FF000000' if chosen else 'FFFFFFFF',
                       'FF000000' if chosen else 'FFFFFFFF', 'FFFFFFFF' if chosen else 'FF1C1C1E', slp.p_media if hasattr(slp, 'p_media') else 'special://skin/extras/portrait/',
                       'FFFFFFFF' if chosen else 'FF1C1C1E', 'special://skin/extras/portrait/'))
    return ('<control type="grouplist"><left>%d</left><top>0</top><width>%d</width><height>91</height><orientation>horizontal</orientation><itemgap>21</itemgap>'
            '<usecontrolcoords>true</usecontrolcoords>%s</control>') % (p.SIDE, p.WIDTH - p.SIDE, out)


def rows(p):
    S, W = p.SIDE, p.WIDTH
    out = ''
    for r in range(1, ROWS + 1):
        title = u.text(p, S, 0, W - 2 * S - 300, 80, u.P('row.%d.title' % r), 'p_h3', p.WHITE)
        more = u.link(p, MORE0 + r, W - S - 300, 0, 300, 80, 'See all', 'right', 'p_sub', 'FF4FA8FF') if hasattr(u, 'link') else ''
        listing = _list(p, LIST0 + r, 0, 96, W, CARD_H, '<control type="group"><left>%d</left>%s</control>' % (S, card_layout(p)), CARD_W + CARD_GAP, CARD_H, True)
        out += ('<control type="group"><width>%d</width><height>%d</height><visible>%s + !String.IsEmpty(Window().Property(row.%d.title))</visible>%s%s%s</control>'
                % (W, ROW_H, chip_cond(r), r, title, more, listing))
    return out


def page(p):
    S, W = p.SIDE, p.WIDTH
    w = W - 2 * S
    P = u.P
    state = lambda s: 'String.IsEqual(Window().Property(state),%s)' % s
    notall = 'String.IsEmpty(Window().Property(all))'
    head = p.backdrop() + p.nav_button(BACK, S, 36, 'chevron-left.png', 'Close')
    head += u.text(p, S, 160, w, 110, P('title'), 'p_large') + u.text(p, S, 268, w, 56, P('sub'), 'p_sub', p.GREY)
    chips = '<control type="group"><top>350</top><visible>%s + %s</visible>%s</control>' % (state('ok'), notall, chips_row(p))
    listing = ('<control type="grouplist" id="9300"><left>0</left><top>%d</top><width>%d</width><bottom>0</bottom><orientation>vertical</orientation>'
               '<usecontrolcoords>true</usecontrolcoords><visible>%s + %s</visible>%s%s</control>') % (TOP, W, state('ok'), notall, rows(p), u.group(p, 360, '', 'true'))
    group = ('<control type="group"><top>350</top><visible>%s + !%s</visible>%s%s</control>' % (
        state('ok'), notall, u.text(p, S, 0, w, 80, P('all.title'), 'p_h3', p.WHITE) + u.link(p, MORE0, W - S - 300, 0, 300, 80, 'Back', 'right', 'p_sub', 'FF4FA8FF').replace('<control type="button"', '<control type="button"', 1).replace('</control>', '<visible>String.IsEmpty(Window().Property(solo))</visible></control>', 1),
        _list(p, ALL, S, 100, w, 1700, row_layout(p, w), w, LIST_ROW, False)))

    def message(cond, key, glyph, tint, bg, button_id, button, link=0):
        out = p.image((W - 161) // 2, 640, 161, 161, p.MEDIA + 'pill_150.png', bg)
        out += p.icon((W - 80) // 2, 680, 80, glyph, tint)
        out += u.text(p, S, 840, w, 80, P(key + '.title'), 'p_h3', p.WHITE, 'center')
        out += p.label(S + 60, 930, w - 120, 130, P(key + '.text'), 'p_sub', p.GREY, 'center', '<wrapmultiline>true</wrapmultiline><aligny>top</aligny><scroll>false</scroll>')
        out += p.pill_button(button_id, (W - 440) // 2, 1090, 440, 134, button, [('', 'noop')], 'primary')
        if link:
            out += u.link(p, link, S, 1250, w, 80, 'Check the playlist link', 'center', 'p_sub', 'FF4FA8FF')
        return '<control type="group"><visible>%s</visible>%s</control>' % (cond, out)
    failed = message(state('error'), 'err', 'triangle-exclamation.png', 'FFFF9F0A', '2EFF9F0A', RETRY, 'Try again', CHECK)
    nothing = message(state('none'), 'none', 'tower-broadcast.png', p.GREY, '24EBEBF5', ADD, 'Add a playlist')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- Live: approved boards 5, 7 and 9 (DEC-082) -->\n'
            '<window><defaultcontrol always="true">%d</defaultcontrol><controls>%s</controls></window>' % (BACK, head + chips + listing + group + failed + nothing))


def files(p):
    return {p.FOLDER + '/' + WINDOW: page(p).encode()}
