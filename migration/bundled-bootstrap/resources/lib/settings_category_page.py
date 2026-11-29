"""portrait/IOSSettingsCategory.xml for settings_category.py: a Kodi settings category as in docs/design/settings-redesign-mockups.html board D. A back button with the parent's name in blue, a large
title, then groups: a small grey capital header, one rounded inset card of rows (rounded at the first and last row only, a hairline between rows starting inside the text), each row one line:
the label on the left, the value in grey and a chevron on the right, or a switch. List items carry the properties kind (header | switch | button), pos (only | first | mid | last), label, value, on."""
import status_ui as u
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

WINDOW = 'IOSSettingsCategory.xml'
LIST, BACK = 9310, 9001
BAR_CANCEL, BAR_DONE = 9311, 9312   # the add-on settings pages: Cancel and Done at the bottom (Window property bar)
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
        # button: label, value (grey, right) and a chevron; switch: the label gets the room, the switch is on the right. Each text has four tiers (catalog.fit_tier): sizes 38, 34, 30 and a
        # scroll for what still does not fit, so nothing is ever cut with "...". A row with a value is split three ways (catalog.SPLITS) so a short value leaves the label the room.
        has = '!String.IsEmpty(ListItem.Property(value))'
        tier = lambda prop, n: 'String.IsEqual(ListItem.Property(%s),%d)' % (prop, n)
        import settings_catalog as cat
        for n, font in enumerate(cat.FONTS):
            scroll = 'true' if n == 3 else 'false'
            for name, room in cat.SPLITS:
                split = 'String.IsEqual(ListItem.Property(split),%s)' % name
                out += p.label(PAD, 0, cat.label_room(room), ROW, L('label'), font, p.WHITE, 'left', '<scroll>%s</scroll><visible>%s + %s + %s + %s</visible>' % (scroll, kind('button'), has, split, tier('lt', n)))
                out += p.label(w - PAD - room - cat.CHEVRON + 20, 0, room, ROW, L('value'), font, p.GREY, 'right', '<scroll>%s</scroll><visible>%s + %s + %s + %s</visible>' % (scroll, kind('button'), has, split, tier('vt', n)))
            out += p.label(PAD, 0, w - 2 * PAD - 60, ROW, L('label'), font, p.WHITE, 'left', '<scroll>%s</scroll><visible>%s + String.IsEmpty(ListItem.Property(value)) + %s</visible>' % (scroll, kind('button'), tier('lt', n)))
            out += p.label(PAD, 0, w - 2 * PAD - SWITCH_W - 30, ROW, L('label'), font, p.WHITE, 'left', '<scroll>%s</scroll><visible>%s + %s</visible>' % (scroll, kind('switch'), tier('lt', n)))
        out += p.icon(w - PAD - 34, (ROW - 34) // 2, 34, 'chevron-right.png', p.DIM, '<visible>%s</visible>' % kind('button'))
        out += p.image(w - PAD - SWITCH_W, (ROW - 58) // 2, SWITCH_W, 58, M + 'toggle_on.png', p.WHITE, '<visible>%s + !String.IsEmpty(ListItem.Property(on))</visible>' % kind('switch'))
        out += p.image(w - PAD - SWITCH_W, (ROW - 58) // 2, SWITCH_W, 58, M + 'toggle_off.png', p.WHITE, '<visible>%s + String.IsEmpty(ListItem.Property(on))</visible>' % kind('switch'))
        return out

    def header():
        # small grey capitals on the page, sitting just above the card
        return p.label(PAD, 0, w - 2 * PAD, HEAD, L('label'), 'p_cap', p.GREY, 'left', '<aligny>bottom</aligny><scroll>false</scroll>')

    def layouts(focused):
        tag = 'focusedlayout' if focused else 'itemlayout'
        return ('<%s height="%d" width="%d" condition="%s">%s</%s>' % (tag, HEAD, w, kind('header'), header(), tag) +
                '<%s height="%d" width="%d" condition="%s"></%s>' % (tag, 220, w, kind('spacer'), tag) +      # room under the last row for the Cancel / Done bar
                '<%s height="%d" width="%d">%s</%s>' % (tag, ROW, w, row(focused), tag))
    lst = ('<control type="list" id="%d"><left>%d</left><top>330</top><width>%d</width><bottom>0</bottom><orientation>vertical</orientation>'
           '<scrolltime tween="cubic" easing="out">200</scrolltime><onup>%d</onup>%s%s</control>') % (LIST, p.SIDE, w, BACK, layouts(False), layouts(True))
    title = p.label(p.SIDE + PAD, 200, w - 2 * PAD, 140, '$INFO[Window().Property(title)]', 'p_large', p.WHITE, 'left', '<scroll>false</scroll>')
    nav = (p.image(0, 0, p.WIDTH, 190, M + 'white.png', p.BG) + p.image(0, 190, p.WIDTH, 60, M + 'fade_down.png') +
           p.nav_button(BACK, p.SIDE, 36, 'chevron-left.png', [('', 'Close')], '<ondown>%d</ondown>' % LIST) +
           p.label(p.SIDE + 128, 36, 600, 118, '$INFO[Window().Property(parent)]', 'p_body', p.ACCENT, 'left', '<scroll>false</scroll>'))
    bar_vis = '<visible>!String.IsEmpty(Window().Property(bar))</visible>'
    bar = (p.image(0, p.HEIGHT - 330, p.WIDTH, 330, M + 'fade_up.png', 'FF000000', bar_vis) +
           p.pill_button(BAR_CANCEL, p.SIDE, p.HEIGHT - 128 - 70, 440, 128, 'Cancel', [('', 'noop')], 'glass', '', bar_vis + '<onup>%d</onup><onright>%d</onright>' % (LIST, BAR_DONE)) +
           p.pill_button(BAR_DONE, p.WIDTH - p.SIDE - 440, p.HEIGHT - 128 - 70, 440, 128, 'Done', [('', 'noop')], 'primary', '', bar_vis + '<onup>%d</onup><onleft>%d</onleft>' % (LIST, BAR_CANCEL)))
    body = p.backdrop() + lst + title + nav + bar
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- %s settings category -->\n<window><defaultcontrol always="true">%d</defaultcontrol>'
            '<animation effect="fade" start="0" end="100" time="180">WindowOpen</animation><controls>%s</controls></window>\n') % (p.MARKER, LIST, body)


def files(p):
    return {p.FOLDER + '/' + WINDOW: page(p).encode(), p.FOLDER + '/' + STEPPER: stepper_window(p).encode()}


# The number stepper: a bottom sheet for a number setting (replaces Kodi's numeric keyboard). Heading, the value large with its range under it, a minus and a plus, Cancel and Done.
STEPPER = 'IOSNumberStepper.xml'
S_CANCEL, S_DONE, S_MINUS, S_PLUS = 9901, 9902, 9903, 9904
S_H = 700


def stepper_window(p):
    W, M, S = p.WIDTH, p.MEDIA, p.SIDE
    P = lambda k: '$INFO[Window().Property(%s)]' % k
    top = p.HEIGHT - S_H - 120
    btn = lambda i, x, glyph, left, right: (
        p.image(x, top + 300, 200, 200, M + 'pill_96.png', p.SURFACE, '', border=48) +
        p.label(x, top + 300, 200, 200, glyph, 'p_large', p.WHITE, 'center', '<scroll>false</scroll>') +
        '<control type="button" id="%d"><left>%d</left><top>%d</top><width>200</width><height>200</height><label></label><texturefocus /><texturenofocus /><onleft>%d</onleft><onright>%d</onright><ondown>%d</ondown></control>' % (i, x, top + 300, left, right, S_DONE))
    sheet = (p.image(0, 0, W, p.HEIGHT, M + 'white.png', '99000000') +
             p.image(S, top, W - 2 * S, S_H, M + 'row_only.png', p.SURFACE2, '', border=43) +
             p.label(S + 43, top + 24, W - 2 * S - 86, 120, P('heading'), 'p_h3', p.WHITE, 'center', '<scroll>false</scroll>') +
             p.label(S + 43, top + 130, W - 2 * S - 86, 170, P('value'), 'p_large', p.WHITE, 'center', '<scroll>false</scroll>') +
             p.label(S + 43, top + 500, W - 2 * S - 86, 60, P('range'), 'p_foot', p.GREY, 'center', '<scroll>false</scroll>') +
             btn(S_MINUS, W // 2 - 300, '−', S_MINUS, S_PLUS) + btn(S_PLUS, W // 2 + 100, '+', S_MINUS, S_PLUS) +
             '<control type="button" id="%d"><left>%d</left><top>%d</top><width>400</width><height>118</height><label>Cancel</label><font>p_body</font><textcolor>%s</textcolor><focusedcolor>%s</focusedcolor><align>center</align><aligny>center</aligny><texturefocus /><texturenofocus /><onup>%d</onup><onright>%d</onright></control>' % (S_CANCEL, S + 60, top + S_H - 150, p.ACCENT, p.ACCENT, S_MINUS, S_DONE) +
             '<control type="button" id="%d"><left>%d</left><top>%d</top><width>400</width><height>118</height><label>Done</label><font>p_h3</font><textcolor>%s</textcolor><focusedcolor>%s</focusedcolor><align>center</align><aligny>center</aligny><texturefocus /><texturenofocus /><onup>%d</onup><onleft>%d</onleft></control>' % (S_DONE, W - S - 60 - 400, top + S_H - 150, p.ACCENT, p.ACCENT, S_PLUS, S_CANCEL))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- %s number stepper -->\n<window><defaultcontrol always="true">%d</defaultcontrol>'
            '<animation effect="fade" start="0" end="100" time="160">WindowOpen</animation><controls>%s</controls></window>\n') % (p.MARKER, S_DONE, sheet)
