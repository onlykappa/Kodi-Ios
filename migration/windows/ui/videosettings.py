"""Windows-only Video settings sheet (owner approved board 2 of migration/windows/mockups/video-settings-proposed.html, 2026-12-12).

A centred card over the video: "Video settings" with the X, a "Picture" caption over one rounded card holding Saturation, a "View" caption over a rounded card of rows (Video stream,
View mode, Zoom amount, Vertical shift, Pixel ratio), the white focus pill on whatever has focus. The window is IOSVideoSettings.xml; video_page.py in the Windows bootstrap add-on
opens it and fills the Window properties vs.sat, vs.stream, vs.mode, vs.zoom, vs.shift, vs.par.
Kodi itself keeps Deinterlace, Scaling, Orientation, Set as default and Calibration to its own window (scripts cannot change them), so they are not here (owner chose the exact look, 2026-12-12).
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import portrait as p

FILE = 'IOSVideoSettings.xml'
CARD_W, PAD = 880, 48
INNER = CARD_W - 2 * PAD
ROW = 80
CLOSE = 9900
SAT, SAT_MINUS, SAT_PLUS = 9910, 9911, 9912
STREAM, MODE = 9920, 9930
ZOOM, SHIFT, PAR = 9940, 9950, 9960          # each: row, then - and + (id + 1, id + 2)
ORDER = (CLOSE, SAT, STREAM, MODE, ZOOM, SHIFT, PAR)
STEPPERS = {SAT: 'sat', ZOOM: 'zoom', SHIFT: 'shift', PAR: 'par'}
INK = 'FF000000'


def _prop(name):
    return '$INFO[Window.Property(%s)]' % name


def _focus(*ids):
    return ' | '.join('Control.HasFocus(%d)' % i for i in ids)


def _label(x, w, y, text, font, color, align, visible=''):
    return p.label(x, y, w, ROW, text, font, color, align, '<scroll>false</scroll>' + ('<visible>%s</visible>' % visible if visible else ''))


def _nav(ident, above, below, left='', right=''):
    out = '<onup>%d</onup><ondown>%d</ondown>' % (above, below)
    if left:
        out += '<onleft>%d</onleft>' % left
    if right:
        out += '<onright>%d</onright>' % right
    return out


def _row(ident, y, label, above, below, value, stepper):
    """One 80 tall row: the label, then the value on the right, or - value + for a stepper. The white pill sits behind the row, or behind its - and +, while any of them has focus."""
    ids = (ident, ident + 1, ident + 2) if stepper else (ident,)
    hot = _focus(*ids)
    cold = '![%s]' % hot
    body = p.surface(PAD, y, INNER, ROW, 'pill_72.png', p.WHITE, 36, '<visible>%s</visible>' % hot)
    body += _label(PAD + 36, 400, y, label, 'wd_body', INK, 'left', hot)
    body += _label(PAD + 36, 400, y, label, 'wd_body', p.WHITE, 'left', cold)
    if stepper:
        vx, vw = PAD + INNER - 36 - 76 - 120 - 76 + 40, 160
        body += _label(vx, vw, y, _prop(value), 'wd_body', INK, 'center', hot)
        body += _label(vx, vw, y, _prop(value), 'wd_body', p.GREY, 'center', cold)
        for k, glyph in ((1, '–'), (2, '+')):
            bx = vx - 76 - 4 if k == 1 else vx + vw + 4
            body += p.surface(bx, y + 8, 76, 64, 'pill_72.png', '1F000000', 32, '<visible>%s</visible>' % _focus(ident + k))
            body += _label(bx, 76, y, glyph, 'wd_body', INK, 'center', hot)
            body += _label(bx, 76, y, glyph, 'wd_body', p.GREY, 'center', cold)
        body += ('<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><texturefocus /><texturenofocus />%s</control>'
                 % (ident, PAD, y, vx - 76 - 4 - PAD, ROW, _nav(ident, above, below, '', ident + 1)))
        for k in (1, 2):
            bx = vx - 76 - 4 if k == 1 else vx + vw + 4
            body += ('<control type="button" id="%d"><left>%d</left><top>%d</top><width>76</width><height>%d</height><texturefocus /><texturenofocus />%s</control>'
                     % (ident + k, bx, y, ROW, _nav(ident, above, below, ident if k == 1 else ident + 1, ident + 2 if k == 1 else '')))
    else:
        body += _label(PAD + INNER - 36 - 420, 420, y, _prop(value), 'wd_body', INK, 'right', hot)
        body += _label(PAD + INNER - 36 - 420, 420, y, _prop(value), 'wd_body', p.GREY, 'right', cold)
        body += ('<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><texturefocus /><texturenofocus />%s</control>'
                 % (ident, PAD, y, INNER, ROW, _nav(ident, above, below)))
    return body


def window():
    top = 112
    pic_cap, pic_y = top, top + 44
    view_cap = pic_y + ROW + 36
    view_y = view_cap + 44
    height = view_y + 4 * ROW + 40
    height += ROW
    body = p.label(PAD, 30, 600, 64, '[B]Video settings[/B]', 'wd_page', p.WHITE, 'left', '<aligny>center</aligny>')
    body += p.surface(CARD_W - PAD - 64, 32, 64, 64, 'pill_72.png', '2EFFFFFF', 32)
    body += p.surface(CARD_W - PAD - 64, 32, 64, 64, 'pill_72.png', p.WHITE, 32, '<visible>Control.HasFocus(%d)</visible>' % CLOSE)
    body += p.label(CARD_W - PAD - 64, 32, 64, 64, '×', 'wd_page', p.WHITE, 'center', '<aligny>center</aligny><visible>!Control.HasFocus(%d)</visible>' % CLOSE)
    body += p.label(CARD_W - PAD - 64, 32, 64, 64, '×', 'wd_page', INK, 'center', '<aligny>center</aligny><visible>Control.HasFocus(%d)</visible>' % CLOSE)
    body += ('<control type="button" id="%d"><left>%d</left><top>32</top><width>64</width><height>64</height><texturefocus /><texturenofocus />%s</control>'
             % (CLOSE, CARD_W - PAD - 64, _nav(CLOSE, PAR, SAT)))
    body += p.label(PAD + 12, pic_cap, 400, 40, 'Picture', 'wd_caption', p.GREY, 'left', '<aligny>center</aligny>')
    body += p.surface(PAD, pic_y, INNER, ROW, 'round_s.png', p.SURFACE2, 26)
    body += _row(SAT, pic_y, 'Saturation', CLOSE, STREAM, 'vs.sat', True)
    body += p.label(PAD + 12, view_cap, 400, 40, 'View', 'wd_caption', p.GREY, 'left', '<aligny>center</aligny>')
    body += p.surface(PAD, view_y, INNER, 5 * ROW, 'round_s.png', p.SURFACE2, 26)
    rows = ((STREAM, 'Video stream', 'vs.stream', False), (MODE, 'View mode', 'vs.mode', False), (ZOOM, 'Zoom amount', 'vs.zoom', True),
            (SHIFT, 'Vertical shift', 'vs.shift', True), (PAR, 'Pixel ratio', 'vs.par', True))
    ids = [SAT] + [r[0] for r in rows] + [CLOSE]
    for n, (ident, label, value, stepper) in enumerate(rows):
        above = ids[n]
        below = ids[n + 2]
        body += _row(ident, view_y + n * ROW, label, above, below, value, stepper)
    card = ('<control type="group"><centerleft>50%%</centerleft><centertop>50%%</centertop><width>%d</width><height>%d</height>%s%s</control>'
            % (CARD_W, height, p.surface(0, 0, CARD_W, height, 'group.png', p.SURFACE, 72), body))
    dim = p.image(0, 0, 1920, 1080, p.MEDIA + 'white.png', '73000000')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- %s, desktop video settings sheet -->\n<window type="dialog"><defaultcontrol always="true">%d</defaultcontrol>'
            '<animation effect="fade" start="0" end="100" time="160">WindowOpen</animation><animation effect="fade" start="100" end="0" time="120">WindowClose</animation>'
            '<controls>%s%s</controls></window>\n') % (p.MARKER, SAT, dim, card)


def install(skin):
    target = Path(skin) / '1080i' / FILE
    text = window()
    if target.is_file() and target.read_text(encoding='utf-8') == text:
        return []
    target.write_text(text, encoding='utf-8')
    return [FILE]
