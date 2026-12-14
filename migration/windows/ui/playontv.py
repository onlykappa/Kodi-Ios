"""Windows-only Play on TV pages (approved boards 1-6c of docs/design/windows-airplay-mockups.html, 2026-12-13).

Two windows, both written by install(skin) and opened by playontv_ui.py in the Windows bootstrap add-on:
  IOSWinPlayOnTV.xml     a centred dark card (820 wide) whose content follows Window.Property(pt.state):
                         search (looking for TVs) | choose (the TVs found, "Ready" / "Needs PIN") | pin (four boxes) | connect (the iPhone's ring and three steps) | error (icon, title, text, two buttons).
  IOSWinPlayOnTVNow.xml  the full "playing on <TV>" page, round 2 (docs/design/windows-airplay-now-v2-mockups.html, boards A-F, owner approved 2026-12-13): a large poster, the title,
                         a bar that can be dragged or clicked (Kodi's slider) with time played and time left, plain -10 / +10 arrows, one round pause button, "Watch on this PC" and
                         "Stop" that show at once that they are working (pt.busy), and the key hint.
The loader is the one the iPhone has: a grey ring with a blue arc that turns, and a full blue ring when the picture starts. Colours are the shared tokens; the Now page is tinted from the
poster (Window.Property(pt.tint), a dark ARGB colour the script works out). Nothing here is shown until the script opens it, and the corner button stays hidden until AirPlay is proven.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
sys.path.insert(0, str(HERE))
import portrait as p

CARD_FILE, NOW_FILE = 'IOSWinPlayOnTV.xml', 'IOSWinPlayOnTVNow.xml'
CARD_W, PAD = 820, 56
INNER = CARD_W - 2 * PAD
INK = 'FF000000'
AMBER, RED = 'FFFF9F0A', 'FFFF453A'
SEARCH_CANCEL = 9701
CHOOSE_CANCEL = 9710
CHOOSE_ROWS = (9711, 9712, 9713, 9714, 9715)      # five TVs show at once (the list showed four and hid a fifth); more scroll under a bar
CHOOSE_TRACK, CHOOSE_THUMB = 9717, 9718      # the scroll bar of the TV list, drawn only when more than five TVs answered (the script sizes the thumb)
TRACK_X, TRACK_W = CARD_W - 28, 6
PIN_CANCEL = 9720
STOP = 9730
PRIMARY, SECONDARY = 9741, 9742
BAR, BACK, PAUSE, FORWARD, WATCH, END = 9801, 9811, 9812, 9813, 9821, 9822
FILL = 9804                       # the played part of the bar (an image as high as the track, its width set by the script, under the slider)
ROW = 96


def state(*names):
    return ' | '.join('String.IsEqual(Window.Property(pt.state),%s)' % n for n in names)


def prop(name):
    return '$INFO[Window.Property(%s)]' % name


def _text(y, h, text, font, color, extra=''):
    return p.label(PAD, y, INNER, h, text, font, color, 'center', '<aligny>top</aligny><wrapmultiline>true</wrapmultiline>' + extra)


def _card(height, condition, body):
    return ('<control type="group"><visible>%s</visible><centerleft>50%%</centerleft><centertop>50%%</centertop><width>%d</width><height>%d</height>%s%s</control>'
            % (condition, CARD_W, height, p.surface(0, 0, CARD_W, height, 'group.png', p.SURFACE, 72), body))


def _pill(ident, y, fill, text, onup, ondown, dark=False, show=''):
    ink = INK if dark else p.WHITE
    return ('<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>72</height><label>[B]%s[/B]</label><font>wd_button</font>'
            '<textcolor>%s</textcolor><focusedcolor>%s</focusedcolor><align>center</align><aligny>center</aligny>'
            '<texturefocus border="36" colordiffuse="%s">%spill_72.png</texturefocus><texturenofocus border="36" colordiffuse="%s">%spill_72.png</texturenofocus>'
            '<onup>%d</onup><ondown>%d</ondown>%s</control>' % (ident, PAD, y, INNER, text, ink, ink, fill, p.MEDIA, fill, p.MEDIA, onup, ondown, show))


def _link(ident, y, text, onup, ondown, show=''):
    return ('<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>60</height><label>%s</label><font>wd_body</font>'
            '<textcolor>%s</textcolor><focusedcolor>%s</focusedcolor><align>center</align><aligny>center</aligny><texturefocus /><texturenofocus />'
            '<onup>%d</onup><ondown>%d</ondown>%s</control>' % (ident, PAD, y, INNER, text, p.ACCENT, p.WHITE, onup, ondown, show))


def _round(y, size=96):
    """A round glass icon (the TV or the crossed-out TV) centred on the card."""
    x = (CARD_W - size) // 2
    return p.surface(x, y, size, size, 'pill_72.png', p.SURFACE2, 36) + p.icon(x + size // 4, y + size // 4, size // 2, 'tv.png', p.GREY)


def _search():
    track_w, seg = 480, 200
    x = (CARD_W - track_w) // 2
    body = _text(52, 52, '[B]Looking for TVs[/B]', 'wd_page', p.WHITE)
    body += _text(120, 90, 'Make sure the TV is on and on the same Wi-Fi as this PC.', 'wd_body', p.GREY, '<height>90</height>')
    body += p.image(x, 262, track_w, 8, p.MEDIA + 'white.png', '33FFFFFF')
    body += ('<control type="group"><left>%d</left><top>262</top><width>%d</width><height>8</height>'
             '<animation effect="slide" start="0,0" end="%d,0" time="1100" tween="sine" easing="inout" pulse="true" condition="true">Conditional</animation>%s</control>'
             % (x, seg, track_w - seg, p.image(0, 0, seg, 8, p.MEDIA + 'white.png', p.ACCENT)))
    body += _link(SEARCH_CANCEL, 330, 'Cancel', SEARCH_CANCEL, SEARCH_CANCEL)
    return _card(430, state('search'), body)


def _choose(rows, cond):
    body = _text(48, 52, '[B]Choose a TV[/B]', 'wd_page', p.WHITE)
    body += _text(112, 40, 'Play this video on a TV near you.', 'wd_body', p.GREY)
    y = 180
    for i in range(rows):
        ident, k = CHOOSE_ROWS[i], i + 1
        here = '!String.IsEmpty(Window.Property(pt.n%d))' % k
        hot, cold = 'Control.HasFocus(%d)' % ident, '!Control.HasFocus(%d)' % ident
        up = CHOOSE_ROWS[i - 1] if i else CHOOSE_CANCEL
        down = CHOOSE_ROWS[i + 1] if i + 1 < rows else CHOOSE_CANCEL
        body += p.surface(PAD, y, INNER, ROW - 8, 'pill_72.png', p.SURFACE2, 36, '<visible>%s + %s</visible>' % (here, cold))
        body += p.surface(PAD, y, INNER, ROW - 8, 'pill_72.png', p.WHITE, 36, '<visible>%s + %s</visible>' % (here, hot))
        body += p.icon(PAD + 30, y + 24, 40, 'tv.png', p.GREY, '<visible>%s + %s</visible>' % (here, cold))
        body += p.icon(PAD + 30, y + 24, 40, 'tv.png', INK, '<visible>%s + %s</visible>' % (here, hot))
        for color, vis in ((p.WHITE, cold), (INK, hot)):
            body += p.label(PAD + 94, y, 420, ROW - 8, '[B]%s[/B]' % prop('pt.n%d' % k), 'wd_body', color, 'left', '<aligny>center</aligny><visible>%s + %s</visible>' % (here, vis))
        ready = 'String.IsEqual(Window.Property(pt.s%d),ready)' % k
        pin = 'String.IsEqual(Window.Property(pt.s%d),pin)' % k
        body += p.label(PAD + INNER - 30 - 200, y, 200, ROW - 8, 'Ready', 'wd_caption', p.GREEN, 'right', '<aligny>center</aligny><visible>%s + %s + %s</visible>' % (here, ready, cold))
        body += p.label(PAD + INNER - 30 - 200, y, 200, ROW - 8, 'Ready', 'wd_caption', INK, 'right', '<aligny>center</aligny><visible>%s + %s + %s</visible>' % (here, ready, hot))
        body += p.label(PAD + INNER - 30 - 200, y, 200, ROW - 8, 'Needs PIN', 'wd_caption', AMBER, 'right', '<aligny>center</aligny><visible>%s + %s + %s</visible>' % (here, pin, cold))
        body += p.label(PAD + INNER - 30 - 200, y, 200, ROW - 8, 'Needs PIN', 'wd_caption', INK, 'right', '<aligny>center</aligny><visible>%s + %s + %s</visible>' % (here, pin, hot))
        body += ('<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><texturefocus /><texturenofocus />'
                 '<onup>%d</onup><ondown>%d</ondown><visible>%s</visible></control>' % (ident, PAD, y, INNER, ROW - 8, up, down, here))
        y += ROW
    if rows == len(CHOOSE_ROWS):
        more = '<visible>String.IsEqual(Window.Property(pt.more),1)</visible>'
        for ident, color in ((CHOOSE_TRACK, '33FFFFFF'), (CHOOSE_THUMB, 'CCFFFFFF')):
            body += ('<control type="image" id="%d"><left>%d</left><top>180</top><width>%d</width><height>%d</height>%s<texture colordiffuse="%s">%swhite.png</texture></control>'
                     % (ident, TRACK_X, TRACK_W, rows * ROW - 8, more, color, p.MEDIA))
    body += _link(CHOOSE_CANCEL, y + 16, 'Cancel', CHOOSE_ROWS[rows - 1], CHOOSE_ROWS[0])
    return _card(y + 16 + 60 + 40, cond, body)


def _pin():
    body = _text(48, 52, '[B]Enter the PIN on your TV[/B]', 'wd_page', p.WHITE)
    body += _text(112, 80, 'Type the 4 digits shown on the TV screen.', 'wd_body', p.GREY, '<height>80</height>')
    box_w, gap = 112, 24
    x0 = (CARD_W - (4 * box_w + 3 * gap)) // 2
    for k in range(4):
        x = x0 + k * (box_w + gap)
        here = 'String.IsEqual(Window.Property(pt.pos),%d)' % k
        body += p.surface(x, 224, box_w, 136, 'round_s.png', p.SURFACE2, 26)
        body += p.surface(x, 224, box_w, 136, 'round_s.png', '334FA8FF', 26, '<visible>%s</visible>' % here)
        body += p.label(x, 224, box_w, 136, '[B]%s[/B]' % prop('pt.d%d' % (k + 1)), 'wd_title', p.WHITE, 'center', '<aligny>center</aligny>')
    body += _link(PIN_CANCEL, 404, 'Cancel', PIN_CANCEL, PIN_CANCEL)
    return _card(520, state('pin'), body)


def _connect():
    size = 150
    x = (CARD_W - size) // 2
    body = p.image(x, 60, size, size, p.MEDIA + 'qc_track.png', '33FFFFFF')
    body += ('<control type="group"><left>%d</left><top>60</top><width>%d</width><height>%d</height><visible>!String.IsEqual(Window.Property(pt.stage),3)</visible>'
             '<animation effect="rotate" start="0" end="-360" center="auto" time="1200" loop="true" condition="true">Conditional</animation>%s</control>'
             % (x, size, size, p.image(0, 0, size, size, p.MEDIA + 'qc_arc.png', p.ACCENT)))
    body += p.image(x, 60, size, size, p.MEDIA + 'qc_track.png', p.ACCENT, '<visible>String.IsEqual(Window.Property(pt.stage),3)</visible>')
    body += p.icon(x + 45, 105, 60, 'tv.png', p.WHITE)
    body += _text(250, 56, '[B]%s[/B]' % prop('pt.title'), 'wd_page', p.WHITE)
    body += _text(314, 40, prop('pt.text'), 'wd_body', p.GREY)
    gap, dot = 36, 14
    d0 = (CARD_W - (3 * dot + 2 * gap)) // 2
    for k in range(1, 4):
        reached = ' | '.join('String.IsEqual(Window.Property(pt.stage),%d)' % s for s in range(k, 4))
        body += p.image(d0 + (k - 1) * (dot + gap), 392, dot, dot, p.MEDIA + 'dot.png', '33FFFFFF', border=7)
        body += p.image(d0 + (k - 1) * (dot + gap), 392, dot, dot, p.MEDIA + 'dot.png', p.ACCENT, '<visible>%s</visible>' % reached, border=7)
    body += _pill(STOP, 452, p.SURFACE2, 'Stop', STOP, STOP)
    return _card(592, state('connect'), body)


def _error():
    body = _round(52)
    body += _text(176, 52, '[B]%s[/B]' % prop('pt.title'), 'wd_page', p.WHITE)
    body += _text(244, 120, prop('pt.text'), 'wd_body', p.GREY, '<height>120</height>')
    body += _pill(PRIMARY, 392, p.WHITE, prop('pt.primary'), SECONDARY, SECONDARY, True)
    body += _link(SECONDARY, 480, prop('pt.secondary'), PRIMARY, PRIMARY, '<visible>!String.IsEmpty(Window.Property(pt.secondary))</visible>')
    return _card(600, state('error'), body)


def card_window():
    dim = p.image(0, 0, 1920, 1080, p.MEDIA + 'white.png', '99000000')
    cards = _search() + _choose(2, state('choose') + ' + String.IsEmpty(Window.Property(pt.n3))') + _choose(4, state('choose') + ' + !String.IsEmpty(Window.Property(pt.n3)) + String.IsEmpty(Window.Property(pt.n5))') + _choose(5, state('choose') + ' + !String.IsEmpty(Window.Property(pt.n5))')
    cards += _pin() + _connect() + _error()
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- %s, desktop Play on TV card -->\n<window type="dialog"><defaultcontrol always="true">%d</defaultcontrol>'
            '<onload>SetFocus(9701)</onload>'
            '<animation effect="fade" start="0" end="100" time="160">WindowOpen</animation><animation effect="fade" start="100" end="0" time="120">WindowClose</animation>'
            '<controls>%s%s</controls></window>\n') % (p.MARKER, SEARCH_CANCEL, dim, cards)


BUSY = 'Window.Property(pt.busy)'
IDLE = 'String.IsEmpty(%s)' % BUSY
KNOWN = 'String.IsEqual(Window.Property(pt.bar),1)'
DRAG = 'String.IsEqual(Window.Property(pt.drag),1)'
PAUSED = 'String.IsEqual(Window.Property(pt.paused),1)'
RX, RW = 820, 940                 # the right column (board A: 410 and 470 at half size)
CX = RX + RW // 2
BAR_Y, BAR_H, TRACK_H = 470, 34, 10
BUBBLE, BUBBLE_W = 9803, 170      # the time bubble over the handle while dragging (moved by the script)
PILL_H, PILL_GAP, MINI_W = 96, 28, 140
BUTTONS = {'watch': 440, 'stop': 220, 'watch_busy': 600, 'stop_busy': 420}


def _skip(ident, x, cy, flip, nav):
    """A plain '10' arrow (board A): no disc behind it, a soft round highlight only while focused; the hit area is 112."""
    size = 112
    out = p.surface(x, cy - size // 2, size, size, 'pill_112.png', '29FFFFFF', 0, '<visible>Control.HasFocus(%d)</visible>' % ident)
    out += p.image(x + 18, cy - size // 2 + 18, size - 36, size - 36, p.MEDIA + 'skip_arrow.png', p.WHITE, flip, '>keep')
    out += p.label(x, cy - size // 2, size, size, '[B]10[/B]', 'wd_caption', p.WHITE, 'center', '<aligny>center</aligny>')
    return out + ('<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><texturefocus /><texturenofocus />%s</control>'
                  % (ident, x, cy - size // 2, size, size, nav))


def _pause(cy, nav):
    """One clean round button (board A): a drawn 128 disc (a real circle texture, not a stretched capsule), the ink glyph, a thin ring while focused; hit area 144."""
    disc, hit = 128, 144
    x = CX - hit // 2
    out = p.surface(CX - hit // 2, cy - hit // 2, hit, hit, 'pill_150.png', '59FFFFFF', 0, '<visible>Control.HasFocus(%d)</visible>' % PAUSE)
    out += p.surface(CX - hit // 2 + 6, cy - hit // 2 + 6, hit - 12, hit - 12, 'pill_150.png', '99000000', 0, '<visible>Control.HasFocus(%d)</visible>' % PAUSE)
    out += p.surface(CX - disc // 2, cy - disc // 2, disc, disc, 'pill_128.png', p.WHITE)
    out += p.icon(CX - 26, cy - 26, 52, 'pause.png', INK, '<visible>!%s</visible>' % PAUSED)
    out += p.icon(CX - 22, cy - 26, 52, 'play.png', INK, '<visible>%s</visible>' % PAUSED)
    return out + ('<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><texturefocus /><texturenofocus />%s</control>'
                  % (PAUSE, x, cy - hit // 2, hit, hit, nav))


def _pill_face(x, y, w, fill, text, ink, mini='', extra=''):
    """A capsule with its text (and a sliding mini bar after it while busy, boards D and E). Not a button: the busy faces take no input."""
    out = p.surface(x, y, w, PILL_H, 'pill_96.png', fill, 48)
    if not mini:
        return '<control type="group">%s%s%s</control>' % (extra, out, p.label(x, y, w, PILL_H, '[B]%s[/B]' % text, 'wd_action', ink, 'center', '<aligny>center</aligny>'))
    text_w = w - 2 * 52 - MINI_W - 24
    out += p.label(x + 52, y, text_w, PILL_H, '[B]%s[/B]' % text, 'wd_action', ink, 'left', '<aligny>center</aligny>')
    bx, seg = x + 52 + text_w + 24, 48
    out += p.image(bx, y + PILL_H // 2 - 4, MINI_W, 8, p.MEDIA + 'dot.png', mini[0], border='4')
    out += ('<control type="group"><left>%d</left><top>%d</top><width>%d</width><height>8</height>'
            '<animation effect="slide" start="0,0" end="%d,0" time="900" tween="sine" easing="inout" pulse="true" condition="true">Conditional</animation>%s</control>'
            % (bx, y + PILL_H // 2 - 4, seg, MINI_W - seg, p.image(0, 0, seg, 8, p.MEDIA + 'dot.png', mini[1], border='4')))
    return '<control type="group">%s%s</control>' % (extra, out)


def _buttons(y):
    """Watch on this PC and Stop, centred as a pair. pt.busy=watch or stop swaps in the busy face at once (the script sets it before any network call); the other one dims."""
    def row(left_w, right_w):
        x0 = CX - (left_w + PILL_GAP + right_w) // 2
        return x0, x0 + left_w + PILL_GAP
    wx, sx = row(BUTTONS['watch'], BUTTONS['stop'])
    out = ''
    for ident, x, w, fill, hot, text, ink_hot, nav in (
            (WATCH, wx, BUTTONS['watch'], '2EFFFFFF', p.WHITE, 'Watch on this PC', INK, '<onright>%d</onright><onleft>%d</onleft><onup>%d</onup><ondown>%d</ondown>' % (END, WATCH, PAUSE, WATCH)),
            (END, sx, BUTTONS['stop'], '38FF453A', RED, 'Stop', p.WHITE, '<onleft>%d</onleft><onright>%d</onright><onup>%d</onup><ondown>%d</ondown>' % (WATCH, END, PAUSE, END))):
        out += ('<control type="button" id="%d"><visible>%s</visible><left>%d</left><top>%d</top><width>%d</width><height>%d</height><label>[B]%s[/B]</label><font>wd_action</font>'
                '<textcolor>%s</textcolor><focusedcolor>%s</focusedcolor><align>center</align><aligny>center</aligny>'
                '<texturefocus border="48" colordiffuse="%s">%spill_96.png</texturefocus><texturenofocus border="48" colordiffuse="%s">%spill_96.png</texturenofocus>%s</control>'
                % (ident, IDLE, x, y, w, PILL_H, text, 'FFFF6961' if ident == END else p.WHITE, ink_hot, hot, p.MEDIA, fill, p.MEDIA, nav))
    dim = '<animation effect="fade" start="100" end="35" time="0" condition="true">Conditional</animation>'
    wx, sx = row(BUTTONS['watch_busy'], BUTTONS['stop'])
    face = _pill_face(wx, y, BUTTONS['watch_busy'], '2EFFFFFF', 'Moving to this PC', p.WHITE, ('40FFFFFF', p.WHITE))
    face += _pill_face(sx, y, BUTTONS['stop'], '38FF453A', 'Stop', 'FFFF6961', '', dim)
    out += '<control type="group"><visible>String.IsEqual(%s,watch)</visible>%s</control>' % (BUSY, face)
    wx, sx = row(BUTTONS['watch'], BUTTONS['stop_busy'])
    face = _pill_face(wx, y, BUTTONS['watch'], '2EFFFFFF', 'Watch on this PC', p.WHITE, '', dim)
    face += _pill_face(sx, y, BUTTONS['stop_busy'], '38FF453A', 'Stopping', 'FFFF6961', ('4DFF6961', 'FFFF6961'))
    out += '<control type="group"><visible>String.IsEqual(%s,stop)</visible>%s</control>' % (BUSY, face)
    return out


def _scrubber():
    """Boards A, B and F. The bar: a track, the played part (image 9804, its width set from the script) and Kodi's own slider on top (9801), whose handle is dragged or clicked with the mouse and
    stepped 10 s by the arrows (the script sets its range to the length with setFloat(position, 0, 10, length)). While dragging (pt.drag) the handle's bubble shows the target time.
    With no length yet (pt.bar 0) a slim segment slides along the track and the slider is hidden, so nothing can be dragged."""
    live = 'String.IsEqual(Window.Property(pt.live),1)'
    ty = BAR_Y + (BAR_H - TRACK_H) // 2
    out = p.image(RX, ty, RW, TRACK_H, p.MEDIA + 'dot.png', '38FFFFFF', border='5')
    # A progress control drew this part with its texture's own size and offset (owner screenshot 2026-12-14: a fat white pill under the thin track, away from the knob). An image
    # has exactly the track's height and top; the script sets its width (playontv_ui.fill_width).
    out += ('<control type="image" id="%d"><visible>%s</visible><left>%d</left><top>%d</top><width>0</width><height>%d</height><texture border="5" colordiffuse="%s">%sdot.png</texture></control>'
            % (FILL, KNOWN, RX, ty, TRACK_H, p.WHITE, p.MEDIA))
    seg = 170
    out += ('<control type="group"><visible>!%s + !%s</visible><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<animation effect="slide" start="0,0" end="%d,0" time="1400" tween="sine" easing="inout" pulse="true" condition="true">Conditional</animation>%s</control>'
            % (KNOWN, live, RX, ty, seg, TRACK_H, RW - seg, p.image(0, 0, seg, TRACK_H, p.MEDIA + 'dot.png', 'B3FFFFFF', border='5')))
    out += ('<control type="slider" id="%d"><visible>%s</visible><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<texturesliderbar>%sclear48.png</texturesliderbar><textureslidernib colordiffuse="FFE5E5EA">%sknob.png</textureslidernib>'
            '<textureslidernibfocus colordiffuse="%s">%sknob.png</textureslidernibfocus><onup>%d</onup><ondown>%d</ondown></control>'
            % (BAR, KNOWN, RX, BAR_Y, RW, BAR_H, p.MEDIA, p.MEDIA, p.WHITE, p.MEDIA, BAR, PAUSE))
    bubble = p.surface(0, 0, BUBBLE_W, 56, 'pill_56.png', p.WHITE, 28) + p.label(0, 0, BUBBLE_W, 56, '[B]%s[/B]' % prop('pt.target'), 'wd_body', INK, 'center', '<aligny>center</aligny>')
    out += ('<control type="group" id="%d"><visible>%s + %s</visible><left>%d</left><top>%d</top><width>%d</width><height>56</height>%s</control>'
            % (BUBBLE, KNOWN, DRAG, RX - BUBBLE_W // 2, BAR_Y - 72, BUBBLE_W, bubble))
    ly = BAR_Y + BAR_H + 14
    out += p.label(RX, ly, 400, 40, prop('pt.at'), 'wd_body', p.GREY, 'left', '<aligny>center</aligny>')
    out += p.label(RX + RW - 520, ly, 520, 40, prop('pt.left'), 'wd_body', p.GREY, 'right', '<aligny>center</aligny><visible>%s</visible>' % KNOWN)
    out += p.label(RX + RW - 520, ly, 520, 40, 'Getting the length…', 'wd_body', p.GREY, 'right', '<aligny>center</aligny><visible>!%s + !%s</visible>' % (KNOWN, live))
    out += p.label(RX, ly, 400, 40, '[B]Live[/B]', 'wd_body', p.ACCENT, 'left', '<aligny>center</aligny><visible>%s</visible>' % live)
    return out


def now_window():
    """The Playing on TV page, round 2 (docs/design/windows-airplay-now-v2-mockups.html, boards A to F, owner approved 2026-12-13)."""
    px, py, pw, ph = 170, 150, 540, 780
    body = p.image(0, 0, 1920, 1080, p.MEDIA + 'white.png', prop('pt.tint'))
    body += p.image(0, 0, 1920, 1080, p.MEDIA + 'white.png', '99000000')
    body += p.image(px, py, pw, ph, '$INFO[Window.Property(pt.poster)]', p.WHITE, aspect='>scale')
    # "Playing on <TV>" and the Paused chip right after the name (board C): a horizontal grouplist, so the chip follows any name length
    chip = ('<control type="group"><visible>%s</visible><width>150</width><height>48</height>%s%s</control>'
            % (PAUSED, p.surface(18, 4, 132, 40, 'pill_56.png', '29FFFFFF', 20), p.label(18, 4, 132, 40, '[B]Paused[/B]', 'wd_caption', p.WHITE, 'center', '<aligny>center</aligny>')))
    body += p.icon(RX, 182, 36, 'tv.png', p.ACCENT)
    body += ('<control type="grouplist"><left>%d</left><top>176</top><width>%d</width><height>48</height><orientation>horizontal</orientation><itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords>'
             '<control type="label"><width>auto</width><height>48</height><font>wd_body</font><textcolor>%s</textcolor><aligny>center</aligny><label>[B]Playing on %s[/B]</label></control>%s</control>'
             % (RX + 52, RW - 52, p.ACCENT, prop('pt.tv'), chip))
    body += p.label(RX, 236, RW, 160, '[B]%s[/B]' % prop('pt.name'), 'wd_title', p.WHITE, 'left', '<aligny>top</aligny><wrapmultiline>true</wrapmultiline>')
    body += p.label(RX, 400, RW, 44, prop('pt.facts'), 'wd_body', p.GREY, 'left', '<aligny>center</aligny>')
    cy = 690
    nav_bar = '<onup>%d</onup><ondown>%d</ondown>' % (BAR, WATCH)
    controls = _scrubber()
    controls += _skip(BACK, CX - 200 - 56, cy, '', '<onright>%d</onright><onleft>%d</onleft>%s' % (PAUSE, BACK, nav_bar))
    controls += _pause(cy, '<onleft>%d</onleft><onright>%d</onright>%s' % (PAUSE, PAUSE, nav_bar))
    controls += _skip(FORWARD, CX + 200 - 56, cy, '<flipx>true</flipx>', '<onleft>%d</onleft><onright>%d</onright>%s' % (PAUSE, FORWARD, nav_bar))
    body += ('<control type="group"><animation effect="fade" start="100" end="35" time="150" tween="cubic" easing="out" condition="!%s">Conditional</animation>%s</control>'
             % (IDLE, controls))
    body += _buttons(820)
    body += p.label(RX, 936, RW, 40, prop('pt.status'), 'wd_body', p.GREY, 'center', '<aligny>center</aligny><visible>!%s</visible>' % IDLE)
    hint = '%s · ← → 10 seconds · Esc back'
    body += p.label(RX, 1010, RW, 40, hint % 'Space pause', 'wd_caption', p.GREY, 'center', '<aligny>center</aligny><visible>%s + !%s</visible>' % (IDLE, PAUSED))
    body += p.label(RX, 1010, RW, 40, hint % 'Space play', 'wd_caption', p.GREY, 'center', '<aligny>center</aligny><visible>%s + %s</visible>' % (IDLE, PAUSED))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- %s, desktop Play on TV now-playing page (round 2) -->\n<window type="dialog"><defaultcontrol always="true">%d</defaultcontrol>'
            '<animation effect="fade" start="0" end="100" time="200">WindowOpen</animation><animation effect="fade" start="100" end="0" time="140">WindowClose</animation>'
            '<controls>%s</controls></window>\n') % (p.MARKER, PAUSE, body)


def install(skin):
    done = []
    for name, text in ((CARD_FILE, card_window()), (NOW_FILE, now_window())):
        target = Path(skin) / '1080i' / name
        if target.is_file() and target.read_text(encoding='utf-8') == text:
            continue
        target.write_text(text, encoding='utf-8')
        done.append(name)
    return done
