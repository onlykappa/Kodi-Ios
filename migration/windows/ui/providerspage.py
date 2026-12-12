"""Windows-only Providers pages (IOSProviders.xml and IOSProvider.xml), drawn for a wide window.

Approved mockup: migration/windows/mockups/status-pages-proposed.html, board 1 (full-width column, 72 px margins, 24 px rows, rounded grouped cards). The shared pages
(settings_page.providers_page / provider_page) are the phone's 1080-wide column at phone sizes; the shared script (providers_page.py) fills these in unchanged, so every id
and window property is the shared page's: tabs 9101 / 9102 (property tab), a provider 9611 + n (prov.N.name / .sub / .initial / .tint / .status / .tone / .pos / .head),
Check all 9690, Stop checking 9691, the counts n.total / n.working / n.attention / n.unchecked, foot, running, run.title / run.note / run.bar, list.title, count, 9001 back;
and on the one-provider page the switch 9611, Check this provider 9612 / Checking 9613, name, initial, tint, head.status / head.tone, covers, when, facts and fact.N.label / .value, on, switch.label, busy, note.
"""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import portrait as p
import settings_page as sp

LIST_NAME, ONE_NAME = 'IOSProviders.xml', 'IOSProvider.xml'
M, W, ROW, TILE, CARD_R, LIST_TOP = 72, 1776, 68, 42, 26, 170
SLOTS = sp.PROV_SLOTS
GREEN, ORANGE = 'FF30D158', 'FFFF9F0A'
TONES = (('ok', GREEN), ('warn', ORANGE), ('dim', 'FF8E8E93'))
FOCUS_RIM = 'FFFFFFFF'
P = lambda k: '$INFO[Window().Property(%s)]' % k


def _gap(h):
    return '<control type="group"><width>%d</width><height>%d</height></control>' % (W, h)


def _heading(text, visible=''):
    vis = '<visible>%s</visible>' % visible if visible else ''
    return ('<control type="group">%s<width>%d</width><height>44</height>' % (vis, W) +
            p.label(24, 0, 900, 40, text, 'wd_caption', p.GREY, 'left', '<aligny>center</aligny>') + '</control>')


def _list(body, top=LIST_TOP):
    return ('<control type="grouplist" id="9300"><left>%d</left><top>%d</top><width>%d</width><bottom>0</bottom><orientation>vertical</orientation><itemgap>0</itemgap>'
            '<usecontrolcoords>true</usecontrolcoords><onup>9001</onup>%s</control>') % (M, top, W, body)


def _rim(ident, w, h, r=CARD_R):
    focus = '<visible>Control.HasFocus(%d)</visible>' % ident
    return p.surface(0, 0, w, h, 'round_s.png', FOCUS_RIM, r, focus) + p.surface(3, 3, w - 6, h - 6, 'round_s.png', 'FF2C2C2E', r - 3, focus)


def _button(ident, w, h, nav='', extra='', r=CARD_R):
    return ('<control type="button" id="%d"><left>0</left><top>0</top><width>%d</width><height>%d</height><label></label><texturefocus /><texturenofocus />%s%s</control>'
            % (ident, w, h, nav, extra) + _rim(ident, w, h, r))


def _back(n):
    """The row's background: rounded ends for the first and last row of a group (prov.N.pos), a hairline above the others."""
    cond = lambda v: 'String.IsEqual(Window().Property(prov.%d.pos),%s)' % (n, v)
    own = lambda v: '<visible>%s</visible>' % cond(v)
    out = p.surface(0, 0, W, ROW, 'round_s.png', p.SURFACE, CARD_R, own('only'))
    out += p.surface(0, 0, W, ROW, 'round_s.png', p.SURFACE, CARD_R, own('first')) + p.image(0, ROW // 2, W, ROW - ROW // 2, p.MEDIA + 'white.png', p.SURFACE, own('first'))
    out += p.surface(0, 0, W, ROW, 'round_s.png', p.SURFACE, CARD_R, own('last')) + p.image(0, 0, W, ROW // 2, p.MEDIA + 'white.png', p.SURFACE, own('last'))
    out += p.image(0, 0, W, ROW, p.MEDIA + 'white.png', p.SURFACE, own('mid'))
    out += p.image(96, 0, W - 96 - 24, 1, p.MEDIA + 'white.png', '24EBEBF5', '<visible>%s | %s</visible>' % (cond('mid'), cond('last')))
    return out


def _status(key, x, w, align='right', y=0, h=ROW):
    out = ''
    for tone, color in TONES:
        cond = '<visible>String.IsEqual(Window().Property(%s.tone),%s)</visible>' % (key, tone)
        out += p.label(x, y, w, h, P(key + '.status'), 'wd_caption', color, align, '<aligny>center</aligny><scroll>false</scroll>' + cond)
    return out


def provider_row(n, nav):
    key = 'prov.%d' % n
    q = lambda k: P('%s.%s' % (key, k))
    inner = (_back(n) + _button(9610 + n, W, ROW, nav) +
             p.surface(24, (ROW - TILE) // 2, TILE, TILE, 'tile84.png', q('tint'), 21) + p.label(24, (ROW - TILE) // 2, TILE, TILE, q('initial'), 'wd_caption', p.WHITE, 'center', '<aligny>center</aligny>') +
             p.label(96, 7, 900, 32, '[B]%s[/B]' % q('name'), 'wd_button', p.WHITE, 'left', '<scroll>false</scroll>') +
             p.label(96, 36, 1100, 26, q('sub'), 'wd_caption', p.GREY, 'left', '<scroll>false</scroll>') +
             _status(key, W - 64 - 420, 420) + p.icon(W - 52, (ROW - 22) // 2, 22, 'chevron-right.png', p.GREY))
    return ('<control type="group"><visible>!String.IsEmpty(Window().Property(%s.name))</visible><width>%d</width><height>%d</height>%s</control>' % (key, W, ROW, inner))


def _tile_stat(i, key, color, caption):
    cw = (W - 48 - 3 * 16) // 4
    x = 24 + i * (cw + 16)
    return (p.surface(x, 16, cw, 90, 'round_s.png', 'FF2C2C2E', 18) + p.label(x + 24, 20, cw - 48, 50, P(key), 'wd_page', color, 'left', '<aligny>center</aligny>') +
            p.label(x + 24, 72, cw - 48, 30, caption, 'wd_caption', p.GREY, 'left', '<aligny>center</aligny><scroll>false</scroll>'))


def _tabs():
    """Two segments (9101 Streaming & downloads, 9102 Sports); the active one is filled (property tab)."""
    out = p.surface(0, 0, 656, 62, 'round_s.png', p.SURFACE, 18)
    for ident, x, tab, text, side in ((9101, 3, 'streaming', 'Streaming & downloads', '<onright>9102</onright>'), (9102, 331, 'sports', 'Sports', '<onleft>9101</onleft>')):
        out += ('<control type="group"><left>%d</left><top>3</top>' % x +
                p.surface(0, 0, 322, 56, 'round_s.png', 'FF2C2C2E', 15, '<visible>String.IsEqual(Window().Property(tab),%s)</visible>' % tab) +
                '<control type="button" id="%d"><left>0</left><top>0</top><width>322</width><height>56</height><label></label><texturefocus /><texturenofocus />%s<onup>9001</onup><ondown>9611</ondown></control>' % (ident, side) +
                p.surface(0, 0, 322, 56, 'round_s.png', FOCUS_RIM, 15, '<visible>Control.HasFocus(%d)</visible>' % ident) +
                p.label(0, 0, 322, 56, text, 'wd_button', p.WHITE, 'center', '<aligny>center</aligny><scroll>false</scroll>') + '</control>')
    return '<control type="group"><width>%d</width><height>76</height><control type="group"><left>0</left><top>0</top>%s</control></control>' % (W, out)


def providers_body(moves):
    idle, running = 'String.IsEmpty(Window().Property(running))', '!String.IsEmpty(Window().Property(running))'
    totals = ('<control type="group"><visible>%s</visible><width>%d</width><height>158</height>' % (idle, W) + p.surface(0, 0, W, 122, 'round_s.png', p.SURFACE, CARD_R) +
              _tile_stat(0, 'n.total', p.WHITE, 'providers') + _tile_stat(1, 'n.working', GREEN, 'working') + _tile_stat(2, 'n.attention', ORANGE, 'need a look') +
              _tile_stat(3, 'n.unchecked', p.GREY, 'not checked') +
              p.label(24, 126, W - 48, 30, P('foot'), 'wd_caption', p.GREY, 'left', '<aligny>center</aligny><scroll>false</scroll>') + '</control>')
    bar = p.image(24, 76, W - 48, 8, p.MEDIA + 'white.png', 'FF3A3A3C') + ''.join(
        p.image(24, 76, max(16, (W - 48) * k // 10), 8, p.MEDIA + 'white.png', p.ACCENT, '<visible>String.IsEqual(Window().Property(run.bar),%d)</visible>' % k) for k in range(1, 11))
    progress = ('<control type="group"><visible>%s</visible><width>%d</width><height>190</height>' % (running, W) + p.surface(0, 0, W, 170, 'round_s.png', p.SURFACE, CARD_R) +
                p.label(24, 16, W - 48, 44, P('run.title'), 'wd_button', p.WHITE, 'left', '<aligny>center</aligny><scroll>false</scroll>') + bar +
                p.textbox(24, 96, W - 48, 70, P('run.note'), 'wd_caption', p.GREY) + '</control>')
    built = ('<control type="group"><width>%d</width><height>60</height>' % W + p.label(24, 14, W // 2, 40, P('list.title'), 'wd_caption', p.GREY, 'left', '<aligny>center</aligny>') +
             p.label(W // 2, 14, W // 2 - 24, 40, P('count'), 'wd_caption', p.GREY, 'right', '<aligny>center</aligny>') + '</control>')
    rows = ''.join(_heading(P('prov.%d.head' % n), '!String.IsEmpty(Window().Property(prov.%d.head))' % n) + provider_row(n, moves.get(9610 + n, '')) for n in range(1, SLOTS + 1))
    foot = ('<control type="group"><width>%d</width><height>110</height>' % W +
            p.textbox(24, 20, W - 48, 80, 'Tap a provider to see what it does, turn it on or off, or check it on its own.', 'wd_caption', p.GREY) + '</control>')
    return _tabs() + _gap(16) + totals + progress + _gap(8) + built + rows + foot


def _header(title, lead, back_to, right=''):
    arrow = p.nav_button(9001, M - 10 + 18, 16, 'chevron-left.png', [('', back_to)], '<ondown>9300</ondown>' + ('<onright>9690</onright>' if right else ''))
    return (p.label(M + 90, 32, 1100, 76, title, 'wd_page', p.WHITE, 'left', '<scroll>false</scroll>') + p.label(M + 24, 108, 1400, 34, lead, 'wd_caption', p.GREY, 'left', '<aligny>center</aligny><scroll>false</scroll>') +
            arrow + right)


def _check_buttons():
    out = ''
    for ident, text, fill, ink, cond in ((9690, 'Check all', 'FFFFFFFF', 'FF000000', 'String.IsEmpty(Window().Property(running))'),
                                        (9691, 'Stop checking', 'FF2C2C2E', 'FFFFFFFF', '!String.IsEmpty(Window().Property(running))')):
        out += ('<control type="group"><left>%d</left><top>34</top><visible>%s</visible>' % (1920 - M - 260, cond) + p.surface(0, 0, 260, 64, 'round_s.png', fill, 32) +
                '<control type="button" id="%d"><left>0</left><top>0</top><width>260</width><height>64</height><label></label><texturefocus /><texturenofocus /><onleft>9001</onleft><ondown>9101</ondown></control>' % ident +
                p.surface(0, 0, 260, 64, 'round_s.png', 'FF0A84FF', 32, '<visible>Control.HasFocus(%d)</visible>' % ident) + p.surface(4, 4, 252, 56, 'round_s.png', fill, 28, '<visible>Control.HasFocus(%d)</visible>' % ident) +
                p.label(0, 0, 260, 64, text, 'wd_button', ink, 'center', '<aligny>center</aligny><scroll>false</scroll>') + '</control>')
    return out


def providers_page():
    moves = {}
    order = [9610 + n for n in range(1, SLOTS + 1)]
    for i, ident in enumerate(order):
        n = ident - 9610
        up = ''.join('<onup condition="%s">%d</onup>' % ('!String.IsEmpty(Window().Property(prov.%d.name))' % (o - 9610), o) for o in reversed(order[:i]))
        down = ''.join('<ondown condition="%s">%d</ondown>' % ('!String.IsEmpty(Window().Property(prov.%d.name))' % (o - 9610), o) for o in order[i + 1:])
        moves[ident] = up + down + ('<onup>9101</onup>' if i == 0 else '')
    body = providers_body(moves)
    page = (p.image(0, 0, 1920, 1080, p.MEDIA + 'white.png', p.BG) + _list(body) + _header('Providers', P('lead'), 'Close', _check_buttons()))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- Kodi-iOS desktop: full width (own Providers page) -->\n<window><defaultcontrol always="true">9611</defaultcontrol>'
            '<animation effect="fade" start="0" end="100" time="180">WindowOpen</animation><controls>%s</controls></window>\n' % page)


def one_page():
    card = lambda inner, h, cond='': ('<control type="group">%s<width>%d</width><height>%d</height>' % ('<visible>%s</visible>' % cond if cond else '', W, h) +
                                      p.surface(0, 0, W, h, 'round_s.png', p.SURFACE, CARD_R) + inner + '</control>')
    covers = card(p.label(24, 0, 260, ROW, 'Covers', 'wd_button', p.GREY, 'left', '<aligny>center</aligny>') + p.label(300, 0, W - 324, ROW, P('covers'), 'wd_caption', p.WHITE, 'right', '<aligny>center</aligny><scroll>false</scroll>'), ROW,
                  '!String.IsEmpty(Window().Property(covers))')

    def fact(n, y):
        k = 'fact.%d.' % n
        return ('<control type="group"><visible>!String.IsEmpty(Window().Property(%slabel))</visible><top>%d</top><width>%d</width><height>%d</height>' % (k, y, W, ROW) +
                (p.image(24, 0, W - 48, 1, p.MEDIA + 'white.png', '24EBEBF5') if n > 1 else '') + p.label(24, 0, 420, ROW, P(k + 'label'), 'wd_caption', p.GREY, 'left', '<aligny>center</aligny><scroll>false</scroll>') +
                p.label(460, 0, W - 484, ROW, P(k + 'value'), 'wd_caption', p.WHITE, 'right', '<aligny>center</aligny><scroll>false</scroll>') + '</control>')
    facts = ''.join('<control type="group"><visible>String.IsEqual(Window().Property(facts),%d)</visible><width>%d</width><height>%d</height>' % (k, W, k * ROW) +
                    p.surface(0, 0, W, k * ROW, 'round_s.png', p.SURFACE, CARD_R) + ''.join(fact(n, (n - 1) * ROW) for n in range(1, k + 1)) + '</control>' for k in range(1, 6))
    sec = ('<control type="group"><visible>!String.IsEmpty(Window().Property(facts))</visible><width>%d</width><height>44</height>' % W + p.label(24, 0, 600, 40, 'LAST CHECK', 'wd_caption', p.GREY, 'left', '<aligny>center</aligny>') +
           p.label(W - 624, 0, 600, 40, P('when'), 'wd_caption', p.GREY, 'right', '<aligny>center</aligny>') + '</control>')
    switch = ('<control type="group"><width>%d</width><height>%d</height>' % (W, ROW) + p.surface(0, 0, W, ROW, 'round_s.png', p.SURFACE, CARD_R) + _button(9611, W, ROW, '<onup>9001</onup><ondown>9612</ondown>') +
              p.label(24, 0, W - 200, ROW, '[B]%s[/B]' % P('switch.label'), 'wd_button', p.WHITE, 'left', '<aligny>center</aligny><scroll>false</scroll>') +
              p.image(W - 24 - 80, (ROW - 36) // 2, 80, 36, p.MEDIA + 'toggle_on.png', p.WHITE, '<visible>!String.IsEmpty(Window().Property(on))</visible>') +
              p.image(W - 24 - 80, (ROW - 36) // 2, 80, 36, p.MEDIA + 'toggle_off.png', p.WHITE, '<visible>String.IsEmpty(Window().Property(on))</visible>') + '</control>')

    def pill(ident, text, fill, ink, cond):
        return ('<control type="group"><visible>%s</visible><width>%d</width><height>%d</height>' % (cond, W, 80) + p.surface(0, 6, W, 68, 'round_s.png', fill, 34) +
                '<control type="button" id="%d"><left>0</left><top>6</top><width>%d</width><height>68</height><label></label><texturefocus /><texturenofocus /><onup>9611</onup></control>' % (ident, W) +
                p.surface(0, 6, W, 68, 'round_s.png', 'FF0A84FF', 34, '<visible>Control.HasFocus(%d)</visible>' % ident) + p.surface(4, 10, W - 8, 60, 'round_s.png', fill, 30, '<visible>Control.HasFocus(%d)</visible>' % ident) + p.label(0, 6, W, 68, text, 'wd_button', ink, 'center', '<aligny>center</aligny>') + '</control>')
    buttons = (pill(9612, 'Check this provider', 'FFFFFFFF', 'FF000000', 'String.IsEmpty(Window().Property(busy))') + pill(9613, 'Checking', 'FF2C2C2E', 'FFFFFFFF', '!String.IsEmpty(Window().Property(busy))'))
    note = ('<control type="group"><visible>!String.IsEmpty(Window().Property(note))</visible><width>%d</width><height>100</height>' % W + p.textbox(24, 16, W - 48, 80, P('note'), 'wd_caption', p.GREY) + '</control>')
    body = covers + _gap(20) + sec + facts + _gap(24) + switch + _gap(20) + buttons + note + _gap(120)
    status = ''
    for tone, color in TONES:
        status += p.label(M + 24, 108, 900, 34, P('head.status'), 'wd_caption', color, 'left', '<aligny>center</aligny><scroll>false</scroll><visible>String.IsEqual(Window().Property(head.tone),%s)</visible>' % tone)
    head = _header(P('name'), '', 'Providers')
    page = p.image(0, 0, 1920, 1080, p.MEDIA + 'white.png', p.BG) + _list(body) + head + status
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- Kodi-iOS desktop: full width (own one-provider page) -->\n<window><defaultcontrol always="true">9612</defaultcontrol>'
            '<animation effect="fade" start="0" end="100" time="180">WindowOpen</animation><controls>%s</controls></window>\n' % page)


def install(skin):
    done = []
    for name, text in ((LIST_NAME, providers_page()), (ONE_NAME, one_page())):
        ET.fromstring(text.split('\n', 2)[2])                     # well formed before it is written
        target = Path(skin) / '1080i' / name
        if target.is_file() and target.read_text(encoding='utf-8') == text:
            continue
        target.write_text(text, encoding='utf-8')
        done.append(name)
    return done
