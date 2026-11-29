"""portrait/IOSSettingsCategory.xml for settings_category.py: a Kodi settings category as in docs/design/settings-redesign-mockups.html board D. A back button with the parent's name in blue, a large
title, then groups: a small grey capital header, one rounded inset card of rows (rounded at the first and last row only, a hairline between rows starting inside the text), each row one line:
the label on the left, the value in grey and a chevron on the right, or a switch. List items carry the properties kind (header | switch | button), pos (only | first | mid | last), label, value, on."""
import status_ui as u

WINDOW = 'IOSSettingsCategory.xml'
LIST, BACK = 9310, 9001
ROW, HEAD = 140, 120
PAD = 43
VALUE_W = 400            # the room the value (and the chevron) may take on the right of a row
SWITCH_W = 130           # the switch


def page(p):
    w = p.WIDTH - 2 * p.SIDE
    M = p.MEDIA
    L = lambda k: '$INFO[ListItem.Property(%s)]' % k
    kind = lambda k: 'String.IsEqual(ListItem.Property(kind),%s)' % k
    pos = lambda k: 'String.IsEqual(ListItem.Property(pos),%s)' % k
    is_row = u.neg(kind('header'))

    def row(focused):
        back = ''
        for name, texture in (('only', 'row_only.png'), ('first', 'row_first.png'), ('last', 'row_last.png'), ('mid', 'white.png')):
            vis = '<visible>%s + %s</visible>' % (is_row, pos(name))
            back += p.image(0, 0, w, ROW, M + texture, p.SURFACE2 if focused else p.SURFACE, vis, border=43 if name != 'mid' else '')
        out = back
        # the hairline between rows, starting inside the text (not above the first row)
        out += p.image(PAD, 0, w - PAD, 2, M + 'white.png', p.SEP, '<visible>%s + [%s | %s]</visible>' % (is_row, pos('mid'), pos('last')))
        label_w = w - 2 * PAD - (SWITCH_W + 30 if False else 0)
        # button: label, value (grey, right) and a chevron
        has = '!String.IsEmpty(ListItem.Property(value))'
        out += p.label(PAD, 0, w - 2 * PAD - VALUE_W, ROW, L('label'), 'p_pill', p.WHITE, 'left', '<scroll>false</scroll><visible>%s + %s</visible>' % (kind('button'), has))
        out += p.label(PAD, 0, w - 2 * PAD - 60, ROW, L('label'), 'p_pill', p.WHITE, 'left', '<scroll>false</scroll><visible>%s + String.IsEmpty(ListItem.Property(value))</visible>' % kind('button'))
        out += p.label(w - PAD - VALUE_W + 10, 0, VALUE_W - 60, ROW, L('value'), 'p_pill', p.GREY, 'right', '<scroll>false</scroll><visible>%s</visible>' % kind('button'))
        out += p.icon(w - PAD - 34, (ROW - 34) // 2, 34, 'chevron-right.png', p.DIM, '<visible>%s</visible>' % kind('button'))
        # switch: the label gets the room, the switch is on the right
        out += p.label(PAD, 0, w - 2 * PAD - SWITCH_W - 30, ROW, L('label'), 'p_pill', p.WHITE, 'left', '<scroll>false</scroll><visible>%s</visible>' % kind('switch'))
        out += p.image(w - PAD - SWITCH_W, (ROW - 58) // 2, SWITCH_W, 58, M + 'toggle_on.png', p.WHITE, '<visible>%s + !String.IsEmpty(ListItem.Property(on))</visible>' % kind('switch'))
        out += p.image(w - PAD - SWITCH_W, (ROW - 58) // 2, SWITCH_W, 58, M + 'toggle_off.png', p.WHITE, '<visible>%s + String.IsEmpty(ListItem.Property(on))</visible>' % kind('switch'))
        return out

    def header():
        # small grey capitals on the page, sitting just above the card
        return p.label(PAD, 0, w - 2 * PAD, HEAD, L('label'), 'p_cap', p.GREY, 'left', '<aligny>bottom</aligny><scroll>false</scroll>')

    def layouts(focused):
        tag = 'focusedlayout' if focused else 'itemlayout'
        return ('<%s height="%d" width="%d" condition="%s">%s</%s>' % (tag, HEAD, w, kind('header'), header(), tag) +
                '<%s height="%d" width="%d">%s</%s>' % (tag, ROW, w, row(focused), tag))
    lst = ('<control type="list" id="%d"><left>%d</left><top>330</top><width>%d</width><bottom>0</bottom><orientation>vertical</orientation>'
           '<scrolltime tween="cubic" easing="out">200</scrolltime><onup>%d</onup>%s%s</control>') % (LIST, p.SIDE, w, BACK, layouts(False), layouts(True))
    title = p.label(p.SIDE + PAD, 200, w - 2 * PAD, 140, '$INFO[Window().Property(title)]', 'p_large', p.WHITE, 'left', '<scroll>false</scroll>')
    nav = (p.image(0, 0, p.WIDTH, 190, M + 'white.png', p.BG) + p.image(0, 190, p.WIDTH, 60, M + 'fade_down.png') +
           p.nav_button(BACK, p.SIDE, 36, 'chevron-left.png', [('', 'Close')], '<ondown>%d</ondown>' % LIST) +
           p.label(p.SIDE + 128, 36, 600, 118, '$INFO[Window().Property(parent)]', 'p_body', p.ACCENT, 'left', '<scroll>false</scroll>'))
    body = p.backdrop() + lst + title + nav
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- %s settings category -->\n<window><defaultcontrol always="true">%d</defaultcontrol>'
            '<animation effect="fade" start="0" end="100" time="180">WindowOpen</animation><controls>%s</controls></window>\n') % (p.MARKER, LIST, body)


def files(p):
    return {p.FOLDER + '/' + WINDOW: page(p).encode()}
