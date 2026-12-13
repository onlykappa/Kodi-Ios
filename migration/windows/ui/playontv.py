"""Windows-only Play on TV pages (approved boards 1-6c of docs/design/windows-airplay-mockups.html, 2026-12-13).

Two windows, both written by install(skin) and opened by playontv_ui.py in the Windows bootstrap add-on:
  IOSWinPlayOnTV.xml     a centred dark card (820 wide) whose content follows Window.Property(pt.state):
                         search (looking for TVs) | choose (the TVs found, "Ready" / "Needs PIN") | pin (four boxes) | connect (the iPhone's ring and three steps) | error (icon, title, text, two buttons).
  IOSWinPlayOnTVNow.xml  the full "playing on <TV>" page: a large poster, the title, a progress bar with both times, round -10 / pause / +10 buttons, "Watch on this PC" and "Stop".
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
CHOOSE_ROWS = (9711, 9712, 9713, 9714)
PIN_CANCEL = 9720
STOP = 9730
PRIMARY, SECONDARY = 9741, 9742
BAR, BACK, PAUSE, FORWARD, WATCH, END = 9801, 9811, 9812, 9813, 9821, 9822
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
    cards = _search() + _choose(2, state('choose') + ' + String.IsEmpty(Window.Property(pt.n3))') + _choose(4, state('choose') + ' + !String.IsEmpty(Window.Property(pt.n3))')
    cards += _pin() + _connect() + _error()
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- %s, desktop Play on TV card -->\n<window type="dialog"><defaultcontrol always="true">%d</defaultcontrol>'
            '<onload>SetFocus(9701)</onload>'
            '<animation effect="fade" start="0" end="100" time="160">WindowOpen</animation><animation effect="fade" start="100" end="0" time="120">WindowClose</animation>'
            '<controls>%s%s</controls></window>\n') % (p.MARKER, SEARCH_CANCEL, dim, cards)


def _round_button(ident, x, y, size, body, nav, fill='2EFFFFFF', fill_hot=None):
    hot = 'Control.HasFocus(%d)' % ident
    out = p.surface(x, y, size, size, 'pill_72.png', fill, size // 2)
    out += p.surface(x, y, size, size, 'pill_72.png', fill_hot or p.WHITE, size // 2, '<visible>%s</visible>' % hot)
    out += body
    return out + ('<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><texturefocus /><texturenofocus />%s</control>'
                  % (ident, x, y, size, size, nav))


def now_window():
    px, py, pw, ph = 170, 150, 540, 780
    rx, rw = 800, 940
    body = p.image(0, 0, 1920, 1080, p.MEDIA + 'white.png', prop('pt.tint'))
    body += p.image(0, 0, 1920, 1080, p.MEDIA + 'white.png', '99000000')
    body += p.image(px, py, pw, ph, '$INFO[Window.Property(pt.poster)]', p.WHITE, aspect='>scale')
    body += p.icon(rx, 190, 36, 'tv.png', p.ACCENT)
    body += p.label(rx + 52, 184, 700, 48, '[B]Playing on %s[/B]' % prop('pt.tv'), 'wd_body', p.ACCENT, 'left', '<aligny>center</aligny>')
    body += p.label(rx, 252, rw, 120, '[B]%s[/B]' % prop('pt.name'), 'wd_title', p.WHITE, 'left', '<aligny>top</aligny><wrapmultiline>true</wrapmultiline>')
    body += p.label(rx, 400, rw, 44, prop('pt.facts'), 'wd_body', p.GREY, 'left', '<aligny>center</aligny>')
    by = 500
    body += p.image(rx, by, rw, 8, p.MEDIA + 'white.png', '33FFFFFF', '<visible>String.IsEqual(Window.Property(pt.bar),1)</visible>')
    body += ('<control type="progress" id="%d"><visible>String.IsEqual(Window.Property(pt.bar),1)</visible><left>%d</left><top>%d</top><width>%d</width><height>8</height><texturebg />'
             '<lefttexture /><midtexture colordiffuse="%s">%swhite.png</midtexture><righttexture /><overlaytexture /></control>' % (BAR, rx, by, rw, p.WHITE, p.MEDIA))
    body += p.label(rx, by + 20, 300, 36, prop('pt.at'), 'wd_caption', p.GREY, 'left', '<aligny>center</aligny>')
    body += p.label(rx + rw - 300, by + 20, 300, 36, prop('pt.left'), 'wd_caption', p.GREY, 'right', '<aligny>center</aligny>')
    cy, gap = 650, 150
    cx = rx + rw // 2
    for ident, ox, flip, nav in ((BACK, -gap, '', '<onright>%d</onright><onup>%d</onup><ondown>%d</ondown>' % (PAUSE, BACK, WATCH)),
                                 (FORWARD, gap, '<flipx>true</flipx>', '<onleft>%d</onleft><onup>%d</onup><ondown>%d</ondown>' % (PAUSE, FORWARD, END))):
        s = 76
        x = cx + ox - s // 2
        inner = p.image(x + 16, cy - s // 2 + 16, s - 32, s - 32, p.MEDIA + 'skip_arrow.png', p.WHITE, flip, '>keep')
        inner += p.label(x, cy - s // 2, s, s, '10', 'wd_caption', p.WHITE, 'center', '<aligny>center</aligny>')
        body += _round_button(ident, x, cy - s // 2, s, inner, nav)
    big = 112
    pause_nav = '<onleft>%d</onleft><onright>%d</onright><onup>%d</onup><ondown>%d</ondown>' % (BACK, FORWARD, PAUSE, WATCH)
    glyph = p.icon(cx - 28, cy - 28, 56, 'pause.png', INK, '<visible>!String.IsEqual(Window.Property(pt.paused),1)</visible>')
    glyph += p.icon(cx - 24, cy - 28, 56, 'play.png', INK, '<visible>String.IsEqual(Window.Property(pt.paused),1)</visible>')
    body += _round_button(PAUSE, cx - big // 2, cy - big // 2, big, glyph, pause_nav, p.WHITE, 'FFE5E5EA')
    wy = 800
    for ident, x, fill, text, ink, nav in ((WATCH, rx, '2EFFFFFF', 'Watch on this PC', p.WHITE, '<onright>%d</onright><onup>%d</onup><ondown>%d</ondown>' % (END, PAUSE, WATCH)),
                                           (END, rx + 410, RED, 'Stop', p.WHITE, '<onleft>%d</onleft><onup>%d</onup><ondown>%d</ondown>' % (WATCH, FORWARD, END))):
        w = 380 if ident == WATCH else 190
        body += ('<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>72</height><label>[B]%s[/B]</label><font>wd_button</font>'
                 '<textcolor>%s</textcolor><focusedcolor>%s</focusedcolor><align>center</align><aligny>center</aligny>'
                 '<texturefocus border="36" colordiffuse="%s">%spill_72.png</texturefocus><texturenofocus border="36" colordiffuse="%s">%spill_72.png</texturenofocus>%s</control>'
                 % (ident, x, wy, w, text, p.WHITE, INK if ident == WATCH else p.WHITE, p.WHITE if ident == WATCH else 'FFFF6961', p.MEDIA, fill, p.MEDIA, nav))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- %s, desktop Play on TV now-playing page -->\n<window type="dialog"><defaultcontrol always="true">%d</defaultcontrol>'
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
