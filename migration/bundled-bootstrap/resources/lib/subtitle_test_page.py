"""Settings > Player > Test subtitles (owner-approved docs/design/settings-redesign-mockups.html, board J): portrait/IOSSubtitleTest.xml, a transparent window over the sample
video (so Kodi's own subtitle drawing shows through) with a Cancel at the top and, at the bottom, a sheet: one row of three tabs (Text: size, font, position, style; Colour: colour, opacity, border; Background), the
chosen tab's rows (a label, its value, a minus and a plus) and "Apply to all videos". subtitle_test.py fills it. Sizes in portrait units (2.687 per pt); every control at least 118."""
import status_ui as u

SHEET = 'IOSSubtitleTest.xml'
CANCEL, APPLY, PREVIEW = 9801, 9802, 9803
TAB, MINUS, PLUS = 9810, 9830, 9840        # + the tab or row number
TABS_MAX, ROWS_MAX = 3, 4
TAB_W = (313, 313, 314)                     # three equal tabs that exactly fill the row (972 units less two gaps of 16)
ROW_H = 150
HIT = 118
CIRCLE, GLYPH = 92, 52       # the round button and the symbol inside it


def page(p):
    W, S, M = p.WIDTH, p.SIDE, p.MEDIA
    w = W - 2 * S
    P = lambda k: '$INFO[Window().Property(%s)]' % k
    has = lambda k: u.has(k)
    hidden = has('hide')
    # The sheet is at the TOP and the video (Kodi draws the sample at the bottom of the screen, where subtitles are) fills the rest. "Preview" slides the sheet away
    # to see the whole screen (a Top of screen position is then visible); "Controls" brings it back.
    chips_y, rows_y = 190, 330
    sheet_h = rows_y + ROWS_MAX * ROW_H + 40 + 128 + 60
    bar = ('<control type="button" id="%d"><left>%d</left><top>36</top><width>300</width><height>118</height><label>Cancel</label><font>p_body</font><textcolor>%s</textcolor><focusedcolor>%s</focusedcolor>'
           '<align>left</align><aligny>center</aligny><textoffsetx>0</textoffsetx><texturefocus /><texturenofocus /><ondown>%d</ondown><onright>%d</onright></control>' % (CANCEL, S, p.ACCENT, p.ACCENT, TAB, PREVIEW) +
           '<control type="group"><visible>%s</visible>%s</control>' % (u.neg(hidden), p.label(300, 36, W - 600, 118, 'Test subtitles', 'p_h3', p.WHITE, 'center', '<scroll>false</scroll>')) +
           '<control type="button" id="%d"><left>%d</left><top>36</top><width>300</width><height>118</height><label>$INFO[Window().Property(preview.label)]</label><font>p_body</font><textcolor>%s</textcolor><focusedcolor>%s</focusedcolor>'
           '<align>right</align><aligny>center</aligny><textoffsetx>0</textoffsetx><texturefocus /><texturenofocus /><ondown>%d</ondown><onleft>%d</onleft></control>' % (PREVIEW, W - S - 300, p.ACCENT, p.ACCENT, TAB, CANCEL))
    chips = ''
    for n in range(TABS_MAX):
        k = 'tab.%d.' % n
        sel = has(k + 'on')   # subtitle_test.py sets tab.N.on on the chosen tab
        chips += ('<control type="group"><width>%d</width><height>%d</height><visible>%s</visible>' % (TAB_W[n], HIT, has(k + 'label')) +
                  p.image(0, 11, TAB_W[n], 96, M + 'pill_96.png', p.SURFACE2, '<visible>!%s</visible>' % sel, border=48) +
                  p.image(0, 11, TAB_W[n], 96, M + 'pill_96.png', 'FFFFFFFF', '<visible>%s</visible>' % sel, border=48) +
                  p.label(0, 11, TAB_W[n], 96, P(k + 'label'), 'p_foot_b', 'FFE5E5EA', 'center', '<scroll>false</scroll><visible>!%s</visible>' % sel) +
                  p.label(0, 11, TAB_W[n], 96, P(k + 'label'), 'p_foot_b', 'FF000000', 'center', '<scroll>false</scroll><visible>%s</visible>' % sel) +
                  '<control type="button" id="%d"><width>%d</width><height>%d</height><label></label><texturefocus /><texturenofocus /><onup>%d</onup><ondown>%d</ondown></control>' % (
                      TAB + n, TAB_W[n], HIT, CANCEL, MINUS) + '</control>')
    tabs = ('<control type="grouplist" id="9809"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><orientation>horizontal</orientation><itemgap>16</itemgap>'
            '<usecontrolcoords>true</usecontrolcoords>%s</control>' % (S, chips_y, w, HIT, chips))
    card = ''
    for k in range(1, ROWS_MAX + 1):
        card += '<control type="group"><visible>String.IsEqual(Window().Property(rows),%d)</visible>%s</control>' % (k, p.surface(S, rows_y, w, k * ROW_H, 'group.png', p.SURFACE2, 70))
    rows = ''
    for n in range(ROWS_MAX):
        k = 'row.%d.' % n
        y = rows_y + n * ROW_H
        off = 'String.IsEqual(Window().Property(%soff),true)' % k
        minus_x, plus_x = S + w - 30 - 118 - 92, S + w - 30 - 92
        rows += ('<control type="group"><left>0</left><top>%d</top><visible>%s</visible>' % (y, has(k + 'label')) +
                 (p.image(S + 30, 0, w - 30, 2, M + 'white.png', p.SEP) if n else '') +
                 p.label(S + 30, 0, 330, ROW_H, P(k + 'label'), 'p_body', p.WHITE, 'left', '<scroll>false</scroll><visible>!%s</visible>' % off) +
                 p.label(S + 30, 0, 330, ROW_H, P(k + 'label'), 'p_body', 'A6EBEBF5', 'left', '<scroll>false</scroll><visible>%s</visible>' % off) +
                 p.image(S + 340, (ROW_H - 52) // 2, 52, 52, M + 'dot.png', P(k + 'swatch'), '<visible>%s</visible>' % has(k + 'swatch')) +
                 p.label(S + 340 + 70, 0, 250, ROW_H, P(k + 'value'), 'p_body', p.GREY, 'left', '<scroll>false</scroll><visible>%s</visible>' % has(k + 'swatch')) +
                 p.label(S + 340, 0, 320, ROW_H, P(k + 'value'), 'p_body', p.GREY, 'left', '<scroll>false</scroll><visible>%s</visible>' % u.neg(has(k + 'swatch'))) +
                 # every button is the same dark grey circle with its symbol drawn as an icon, exactly centred (a text glyph sat off-centre); an end of the range only dims the symbol.
                 # Numbers step with minus and plus; choices and colours (font, position, style, colour, background) switch with arrows.
                 ''.join(
                     p.image(x, (ROW_H - CIRCLE) // 2, CIRCLE, CIRCLE, M + 'pill_96.png', p.SURFACE, '', border=CIRCLE // 2) +
                     ''.join(p.icon(x + (CIRCLE - GLYPH) // 2, (ROW_H - GLYPH) // 2, GLYPH, icon, color, '<visible>%s + %s</visible>' % (on, shape))
                             for shape, icons in ((has(k + 'arrows'), ('chevron-left.png', 'chevron-right.png')), (u.neg(has(k + 'arrows')), ('minus.png', 'plus.png')))
                             for icon in (icons[0 if flag == 'dec' else 1],)
                             for on, color in ((has(k + flag), p.WHITE), (u.neg(has(k + flag)), p.DIM))) +
                     ''
                     for x, flag in ((minus_x, 'dec'), (plus_x, 'inc'))) +
                 '<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><label></label><texturefocus /><texturenofocus /><onup>%d</onup><onright>%d</onright></control>' % (
                     MINUS + n, minus_x - 13, (ROW_H - HIT) // 2, HIT, HIT, TAB if n == 0 else MINUS + n - 1, PLUS + n) +
                 '<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><label></label><texturefocus /><texturenofocus /><onup>%d</onup><onleft>%d</onleft></control>' % (
                     PLUS + n, plus_x - 13, (ROW_H - HIT) // 2, HIT, HIT, TAB if n == 0 else PLUS + n - 1, MINUS + n) + '</control>')
    apply_ = p.pill_button(APPLY, (W - 640) // 2, rows_y + ROWS_MAX * ROW_H + 40, 640, 128, 'Apply to all videos', [('', 'noop')], 'primary', '', '<onup>%d</onup>' % MINUS)
    sheet = ('<control type="group">'
             '<animation effect="slide" start="0,-%d" end="0,0" time="260" tween="cubic" easing="out">WindowOpen</animation>'
             '<animation effect="slide" start="0,0" end="0,-%d" time="240" tween="cubic" easing="out" condition="%s">Conditional</animation>' % (sheet_h, sheet_h + 80, hidden) +
             p.image(0, -240, W, sheet_h + 240, M + 'round.png', p.SURFACE, border=32) + tabs + card + rows + apply_ + '</control>')
    body = sheet + bar
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- %s subtitle test -->\n<window><defaultcontrol always="true">%d</defaultcontrol><controls>%s</controls></window>\n') % (p.MARKER, TAB, body)


def files(p):
    return {p.FOLDER + '/' + SHEET: page(p).encode()}
