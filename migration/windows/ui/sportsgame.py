"""Windows-only desktop Sports > game page (1080i/IOSSportsGame.xml) for the 1920x1080 canvas.

Approved board 2026-12-17 (windows-sports-game-page-round-3.html): two columns. Left: the score card (each team's logo centred over its name and record, the start time or the
score between them), the action (Play best source / Play anyway / finding), then the sources, best first ("Best" and "Also good"), or, with none, "No source for this game yet" with
Remind me and Look again, or, for a game that has not started, "This game has not started" with Remind me. Right: the game's own tabs (Stats, Play-By-Play, Standings) and rows,
the same shared controls as the phone page drawn at 80 % so they fit the pane, with a visible scroll bar. Round Refresh (9002) at the top. No pills, no phone-shaped sheet.

The page script (sports_game.py) and the shared properties and ids are untouched: BACK 9001, REFRESH 9002, RETRY 9003, SEARCH_RETRY 9004, AUTO 9005, REMIND 9006,
AUTO_SLOW 9007, REMIND_ON 9008, MORE 9012, LIST 9300, a source row 50000 + n (opens "what was checked"), its round play button 51000 + n, the tabs 9021-9023, the quarter chips
9031-9035. A missing logo is a round badge with the team's letters (avatar_s.png), never an empty box.
"""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
sys.path.insert(0, str(HERE))
import portrait as p
import status_ui as u
import sports_game_page as page
import sports_game_feed_page as feed_page

W, H = 1920, 1080
M = 72
LW = 880                          # the left column's content width (x 72 to 952)
RX = 1040                         # the right pane's left edge
RZ = 0.80                         # the shared feed controls (drawn for a 1080 column) are zoomed to this
TOP = 130
LIST, LEFT_BAR, RIGHT_LIST, RIGHT_BAR = page.LIST, 9398, 9301, 9399
PLAY_SOURCE = 51000               # sports_game.PLAY_SOURCE
ROW_H = 128
SOURCE_SLOTS = page.SLOTS
BLUE = 'FF0A84FF'
CARD_H = 330
SHOWN = 'String.IsEqual(Window().Property(%s),%s)'
STATE = lambda value: SHOWN % ('state', value)
LIVE = u.has('game.live')
NOT_LIVE = u.neg(LIVE)
EVENT = SHOWN % ('event', 'true')
TEAMS = u.neg(EVENT)


def grp(height, body, cond='true', width=None):
    return '<control type="group"><width>%d</width><height>%d</height><visible>%s</visible>%s</control>' % (width or (M + LW), height, cond, body)


def button(ident, x, y, w, h, label, primary=True, cond='', glyph='', extra=''):
    """A desktop capsule: white with black text (primary) or frosted with white text; a faint ring while focused. The label is centred; the glyph, if any, sits before it."""
    tex, tint, ink = ('pill_96.png', p.WHITE, 'FF000000') if primary else ('pill_96.png', '2EEBEBF5', p.WHITE)
    body = p.image(0, 0, w, h, p.MEDIA + tex, tint, border=48)
    body += p.image(-3, -3, w + 6, h + 6, p.MEDIA + 'pill_96.png', '66FFFFFF', '<visible>Control.HasFocus(%d)</visible>' % ident, border=48)
    body += u.text(p, 0, 0, w, h, label, 'wd_button', ink, 'center')
    if glyph:
        body += p.icon(w // 2 - 130, (h - 36) // 2, 36, glyph, ink)
    body += '<control type="button" id="%d"><left>0</left><top>0</top><width>%d</width><height>%d</height><label></label><texturefocus /><texturenofocus />%s</control>' % (ident, w, h, extra)
    vis = '<visible>%s</visible>' % cond if cond else ''
    return '<control type="group"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>%s%s</control>' % (x, y, w, h, vis, body)


def crest(prefix, cx, y, size):
    """A team's logo centred on cx (its name and record sit centred on the same x below it). No logo: a round badge with the letters."""
    gone = u.neg(u.has(prefix + '.crest'))
    left = cx - size // 2
    out = p.image(left, y, size, size, u.P(prefix + '.crest'), p.WHITE, '<aspectratio>keep</aspectratio><visible>%s</visible>' % u.has(prefix + '.crest'))
    out += p.image(left, y, size, size, p.MEDIA + 'avatar_s.png', '33EBEBF5', '<aspectratio>stretch</aspectratio><visible>%s</visible>' % gone)
    out += u.text(p, left, y, size, size, u.P(prefix + '.code'), 'wd_heading', p.WHITE, 'center').replace('<scroll>false</scroll>', '<scroll>false</scroll><visible>%s</visible>' % gone, 1)
    return out


def team(side, cx):
    out = crest(side, cx, 26, 128)
    out += u.text(p, cx - 150, 166, 300, 44, u.P(side + '.name'), 'wd_action', p.WHITE, 'center')
    out += u.text(p, cx - 150, 212, 300, 36, u.P(side + '.record'), 'wd_caption', p.GREY, 'center')
    return out


def score_card():
    """The score card: both logos centred over their name and record, the time (upcoming) or the score and clock (live) between them."""
    cx_away, cx_home, mid = M + LW // 5, M + LW - LW // 5, M + LW // 2
    body = u.card(p, M, 0, LW, CARD_H - 20)
    teams = team('away', cx_away) + team('home', cx_home)
    teams += u.text(p, mid - 190, 56, 380, 80, u.P('clock'), 'wd_s_title', p.WHITE, 'center')
    teams += u.text(p, mid - 190, 140, 380, 40, u.P('when'), 'wd_body', p.GREY, 'center')
    teams += u.text(p, mid - 190, 12, 380, 34, '[COLOR FFFF453A][B]● LIVE[/B][/COLOR]', 'wd_caption', p.WHITE, 'center').replace('</control>', '<visible>%s</visible></control>' % LIVE, 1)
    event = crest('away', M + LW // 2, 20, 150)
    event += u.text(p, M + 40, 180, LW - 80, 50, u.P('away.name'), 'wd_heading', p.WHITE, 'center')
    event += u.text(p, M + 40, 230, LW - 80, 36, u.P('event.sub'), 'wd_caption', p.GREY, 'center')
    event += u.text(p, M + 40, 266, LW - 80, 34, u.P('clock'), 'wd_body', p.GREY, 'center')
    body += '<control type="group"><visible>%s</visible>%s</control>' % (TEAMS, teams) + '<control type="group"><visible>%s</visible>%s</control>' % (EVENT, event)
    return grp(CARD_H, body)


def action_area():
    play = button(page.AUTO, M, 8, LW, 96, 'Play best source', True, glyph='play.png') if False else button(page.AUTO, M, 8, LW, 96, '▶  Play best source', True)
    slow = button(page.AUTO_SLOW, M, 8, LW, 96, '▶  Play anyway', True)
    finding = (p.image(M, 8, LW, 96, p.MEDIA + 'pill_96.png', '2EEBEBF5', border=48) + u.text(p, M, 8, LW, 96, u.P('action.text'), 'wd_button', p.WHITE, 'center') +
               p.image(M + 40, 8 + 26, 44, 44, p.MEDIA + 'ring.png', p.ACCENT, '<animation effect="rotate" end="-360" center="auto" time="1000" loop="true" reversible="false" condition="true">Conditional</animation>'))
    out = grp(112, play, SHOWN % ('action', 'play')) + grp(112, slow, SHOWN % ('action', 'slow')) + grp(112, finding, SHOWN % ('action', 'finding'))
    out += grp(56, u.text(p, M, 0, LW, 46, u.P('action.note'), 'wd_caption', p.GREY, 'center'), u.has('action.note'))
    return out


def chip(x, y, w, text, tint, ink, cond):
    return ('<control type="group"><left>%d</left><top>%d</top><width>%d</width><height>40</height><visible>%s</visible>' % (x, y, w, cond) +
            page.capsule(p, 0, 0, w, 40, tint) + u.text(p, 0, 0, w, 40, text, 'wd_caption', ink, 'center') + '</control>')


def source_row(n):
    """One source: its picture size (a small green HD from 720p), the speed bars and "6.1 Mb/s . 214 watching", Best / Also good, a round play button. A row still being checked
    says so; a row that did not start is dimmed."""
    key = 'source.%d.' % n
    is_ = lambda value: SHOWN % (key + 'pill', value)
    ready, checking, waiting, dead = is_('ready'), is_('checking'), is_('waiting'), is_('dead')
    best = SHOWN % (key + 'best', 'true')
    b = p.image(M, 4, LW, ROW_H - 8, p.MEDIA + 'row_only.png', p.SURFACE, border=43)
    b += u.tap(p, page.SOURCE + n, M, 0, LW, ROW_H)
    b += ('<control type="grouplist"><left>%d</left><top>20</top><width>520</width><height>48</height><orientation>horizontal</orientation><itemgap>14</itemgap><usecontrolcoords>true</usecontrolcoords>'
          '<control type="label"><width max="380">auto</width><height>48</height><font>wd_action</font><textcolor>%s</textcolor><aligny>center</aligny><label>%s</label><scroll>false</scroll></control>'
          '<control type="label"><width>50</width><height>48</height><font>wd_button</font><textcolor>%s</textcolor><aligny>center</aligny><label>HD</label><scroll>false</scroll>'
          '<visible>%s</visible></control></control>') % (M + 28, p.WHITE, u.P(key + 'title'), p.GREEN, u.has(key + 'hd'))
    for level in (1, 2, 3):
        for i in range(3):
            lit = page.BAR_TONES[level] if i < level else '33EBEBF5'
            b += page.upright(p, M + 28 + i * 13, 84 + 30 - page.BAR_HEIGHTS[i] * 30 // 32, 8, page.BAR_HEIGHTS[i] * 30 // 32, lit, '%s + String.IsEqual(Window().Property(%sbars),%d)' % (ready, key, level))
    no_bars = SHOWN % (key + 'bars', '0')
    b += u.text(p, M + 28, 74, 560, 40, u.P(key + 'meta'), 'wd_caption', p.GREY).replace('</control>', '<visible>%s + %s</visible></control>' % (ready, no_bars), 1)
    b += u.text(p, M + 28 + 52, 74, 520, 40, u.P(key + 'meta'), 'wd_caption', p.GREY).replace('</control>', '<visible>%s + !%s</visible></control>' % (ready, no_bars), 1)
    b += u.text(p, M + 28, 74, 560, 40, 'Measuring speed…', 'wd_caption', p.GREY).replace('</control>', '<visible>[%s | %s]</visible></control>' % (checking, waiting), 1)
    b += u.text(p, M + 28, 74, 560, 40, 'Did not start', 'wd_caption', p.GREY).replace('</control>', '<visible>%s</visible></control>' % dead, 1)
    right = M + LW - 28
    disc = 80
    b += chip(right - disc - 20 - 120, (ROW_H - 40) // 2, 120, 'Best', 'FF16324F', p.ACCENT, '%s + %s' % (ready, best))
    b += chip(right - disc - 20 - 150, (ROW_H - 40) // 2, 150, 'Also good', 'FF3A3A3C', p.GREY, '%s + !%s' % (ready, best))
    b += chip(right - disc - 20 - 150, (ROW_H - 40) // 2, 150, 'Checking…', 'FF16324F', p.ACCENT, '[%s | %s]' % (checking, waiting))
    y = (ROW_H - disc) // 2
    b += p.image(right - disc, y, disc, disc, p.MEDIA + 'dot.png', '2EEBEBF5', '<visible>%s + !%s</visible>' % (ready, best))
    b += p.image(right - disc, y, disc, disc, p.MEDIA + 'dot.png', p.WHITE, '<visible>%s + %s</visible>' % (ready, best))
    b += p.image(right - disc + 29, y + 22, 28, 36, p.MEDIA + 'play.png', p.WHITE, '<visible>%s + !%s</visible>' % (ready, best), aspect='>keep')
    b += p.image(right - disc + 29, y + 22, 28, 36, p.MEDIA + 'play.png', 'FF000000', '<visible>%s + %s</visible>' % (ready, best), aspect='>keep')
    b += '<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><label></label><texturefocus colordiffuse="4DFFFFFF">%sdot.png</texturefocus><texturenofocus /><visible>%s</visible><onleft>%d</onleft></control>' % (
        PLAY_SOURCE + n, right - disc, y, disc, disc, p.MEDIA, ready, page.SOURCE + n)
    b += '<animation effect="fade" start="100" end="55" time="0" condition="%s">Conditional</animation>' % dead
    row = grp(ROW_H, b, u.has(key + 'pill'))
    node = ET.fromstring(row)
    row_btn = next(c for c in node.iter('control') if c.get('id') == str(page.SOURCE + n))
    ET.SubElement(row_btn, 'onright').text = str(PLAY_SOURCE + n)
    return ET.tostring(node, encoding='unicode')


def sources_block():
    head = u.text(p, M + 8, 24, 400, 50, 'Sources', 'wd_heading', p.WHITE) + u.text(p, M + 400, 28, LW - 400 - 8, 44, u.P('sources.head'), 'wd_body', p.GREY, 'right')
    out = grp(90, head, STATE('ready'))
    track = p.image(M, 6, LW, 8, p.MEDIA + 'white.png', '33EBEBF5')
    fills = ''.join(p.image(M, 6, max(16, LW * n // 10), 8, p.MEDIA + 'white.png', p.ACCENT,
                            '<visible>%s + %s + !%s</visible>' % (STATE('ready'), SHOWN % ('sources.bar', n), SHOWN % ('sources.bar.done', 'true'))) for n in range(1, 11))
    out += grp(24, track + fills, STATE('ready') + ' + ' + u.has('sources.bar'))
    out += ''.join(source_row(n) for n in range(SOURCE_SLOTS))
    out += grp(90, u.link(p, page.MORE, M, 0, LW, 90, u.P('more.text'), 'center', 'wd_body'), u.has('more.text'))
    return out


def empty_block():
    """No source yet. A game that has not started: the plain words and Remind me (it moves to Live Now at its start). A live game: "No source for this game yet" and Look again."""
    soon = STATE('empty') + ' + ' + NOT_LIVE
    live = STATE('empty') + ' + ' + LIVE
    out = grp(120, u.text(p, M, 36, LW, 56, 'This game has not started', 'wd_heading', p.WHITE, 'center'), soon)
    out += grp(110, u.text(p, M + 40, 0, LW - 80, 40, 'It moves to Live Now at the start time.', 'wd_body', p.GREY, 'center') +
               u.text(p, M + 40, 44, LW - 80, 40, 'Sources usually appear about an hour before the start.', 'wd_body', p.GREY, 'center'), soon)
    out += grp(120, button(page.REMIND, M + (LW - 420) // 2, 8, 420, 96, 'Remind me', True, u.neg(u.has('remind.on'))) +
               button(page.REMIND_ON, M + (LW - 420) // 2, 8, 420, 96, 'Reminder on', False, u.has('remind.on')), soon)
    out += grp(60, u.text(p, M + 40, 0, LW - 80, 46, u.P('remind.note'), 'wd_caption', p.GREY, 'center'), soon + ' + ' + u.has('remind.note'))
    out += grp(120, u.text(p, M, 36, LW, 56, 'No source for this game yet', 'wd_heading', p.WHITE, 'center'), live)
    out += grp(110, u.text(p, M + 40, 0, LW - 80, 40, 'They usually appear close to the start of the game.', 'wd_body', p.GREY, 'center') +
               u.text(p, M + 40, 44, LW - 80, 40, u.P('checked'), 'wd_caption', p.GREY, 'center'), live)
    out += grp(120, button(page.SEARCH_RETRY, M + (LW - 420) // 2, 8, 420, 96, 'Look again', True), live)
    searching = u.card(p, M, 0, LW, 150) + u.text(p, M, 28, LW, 50, 'Looking for sources', 'wd_heading', p.WHITE, 'center') + \
        u.text(p, M, 82, LW, 40, 'This usually takes a few seconds. They appear here as they are found.', 'wd_body', p.GREY, 'center')
    out += grp(170, searching, STATE('searching'))
    err = u.text(p, M, 20, LW, 56, u.P('error.title'), 'wd_heading', p.WHITE, 'center') + button(page.RETRY, M + (LW - 420) // 2, 100, 420, 96, 'Try again', True)
    out += grp(240, err, u.has('error.title'))
    out += grp(90, u.text(p, M + 20, 10, LW - 40, 70, u.P('play.error'), 'wd_body', p.GREY, 'center'), u.has('play.error'))
    return out


def left_column():
    return score_card() + action_area() + sources_block() + empty_block() + grp(60, '')


def right_column(p_):
    """The shared feed controls (tabs, quarter chips, rows, the F1 map), exactly as the phone page draws them in a 1080 column, scaled to fit the pane."""
    content = feed_page.map_card(p) + u.group(p, 130, feed_page.tabs(p), 'true')
    content += u.group(p, feed_page.QTR_H, feed_page.quarters(p), u.has('qtr.on')) + feed_page.feed_slots(p)
    content += u.group(p, 220, '<control type="button" id="%d"><left>0</left><top>0</top><width>1</width><height>1</height><label></label><texturefocus /><texturenofocus /></control>' % page.END_STOP)
    height = int((H - TOP - 10) / RZ)
    left = RX - int(feed_page.SIDE * RZ)
    lst = ('<control type="grouplist" id="%d"><left>0</left><top>0</top><width>1080</width><height>%d</height><orientation>vertical</orientation><itemgap>0</itemgap>'
           '<usecontrolcoords>true</usecontrolcoords><pagecontrol>%d</pagecontrol><scrolltime tween="cubic" easing="out">220</scrolltime>%s</control>') % (RIGHT_LIST, height, RIGHT_BAR, content)
    return ('<control type="group"><left>%d</left><top>%d</top><width>1080</width><height>%d</height>%s'
            '<animation effect="zoom" start="%d" end="%d" time="0" center="%d,%d" condition="true">Conditional</animation></control>') % (left, TOP, height, lst, RZ * 100, RZ * 100, left, TOP)


def bar(ident, x, list_id):
    tex = lambda tag, colour: '<%s colordiffuse="%s">special://skin/extras/portrait/white.png</%s>' % (tag, colour, tag)
    return ('<control type="scrollbar" id="%d"><left>%d</left><top>%d</top><width>10</width><height>%d</height>%s%s%s<textureslidernib /><textureslidernibfocus />'
            '<onup>%d</onup><onleft>%d</onleft><orientation>vertical</orientation><showonepage>false</showonepage></control>'
            % (ident, x, TOP, H - TOP - 20, tex('texturesliderbackground', '12FFFFFF'), tex('texturesliderbar', '55FFFFFF'), tex('texturesliderbarfocus', 'CCFFFFFF'), list_id, list_id))


def header():
    title = ('<control type="label"><left>%d</left><top>20</top><width>%d</width><height>54</height><font>wd_action</font><textcolor>%s</textcolor><aligny>center</aligny>'
             '<label>[B]%s[/B]</label><scroll>false</scroll><visible>%s</visible></control>')
    out = p.nav_button(page.BACK, M - 10 + 18, 16, 'chevron-left.png', 'noop')
    out += title % (M + 100, 760, p.WHITE, '$INFO[Window().Property(away.name)] v $INFO[Window().Property(home.name)]', TEAMS + ' + ' + u.has('home.name'))
    out += title % (M + 100, 760, p.WHITE, '$INFO[Window().Property(away.name)]', EVENT)
    out += u.text(p, M + 100, 72, 760, 36, u.P('info.title'), 'wd_caption', p.GREY)
    out += p.nav_button(page.REFRESH, M + LW - 150 + 18, 16, p.MEDIA + 'hdr_refresh.png', 'noop', glyph_size=52)
    return out


def sheet():
    """What was checked for one source, over the page (the desktop opens it from a row): the shared sheet, drawn centred at its own size."""
    body = page.sheet(p)
    z = 0.5
    left = (W - int(p.WIDTH * z)) // 2
    return ('<control type="group"><visible>%s</visible><left>%d</left><top>0</top>%s'
            '<animation effect="zoom" start="%d" end="%d" time="0" center="%d,0" condition="true">Conditional</animation></control>') % (u.has('sheet.on'), left, body, z * 100, z * 100, left)


def navigation(root):
    ids = {c.get('id'): c for c in root.iter('control') if c.get('id')}

    def put(ident, tag, target, cond=None):
        node = ids.get(str(ident))
        if node is not None and str(target) in ids:
            extra = ET.SubElement(node, tag)
            if cond:
                extra.set('condition', cond)
            extra.text = str(target)
    put(page.BACK, 'onright', page.REFRESH)
    put(page.REFRESH, 'onleft', page.BACK)
    for n in range(SOURCE_SLOTS):   # a button inside a group of a grouplist does not find the next row by itself (PC #139): name Down and Up
        ident = page.SOURCE + n
        for m in range(n + 1, min(n + 4, SOURCE_SLOTS)):
            put(ident, 'ondown', page.SOURCE + m, u.has('source.%d.pill' % m))
            put(PLAY_SOURCE + n, 'ondown', PLAY_SOURCE + m, u.has('source.%d.pill' % m))
        for m in range(n - 1, max(n - 4, -1), -1):
            put(ident, 'onup', page.SOURCE + m, u.has('source.%d.pill' % m))
            put(PLAY_SOURCE + n, 'onup', PLAY_SOURCE + m, u.has('source.%d.pill' % m))
    below = [page.AUTO, page.AUTO_SLOW, page.REMIND, page.REMIND_ON, page.SEARCH_RETRY, page.RETRY, page.SOURCE, page.MORE]
    for top in (page.BACK, page.REFRESH):
        for target in below:
            put(top, 'ondown', target)
    for target in below[:6]:
        for first in (page.SOURCE,):
            put(target, 'ondown', first, u.has('source.0.pill'))
    put(page.SOURCE, 'onup', page.AUTO, SHOWN % ('action', 'play'))
    put(page.SOURCE, 'onup', page.AUTO_SLOW, SHOWN % ('action', 'slow'))
    put(page.SOURCE, 'onup', page.BACK)
    for ident in (page.AUTO, page.AUTO_SLOW, page.REMIND, page.REMIND_ON, page.SEARCH_RETRY, page.RETRY):
        put(ident, 'onup', page.BACK)
    for ident in (page.MORE, page.AUTO, page.AUTO_SLOW, page.REMIND, page.REMIND_ON, page.SEARCH_RETRY):
        put(ident, 'onright', next(iter(feed_page.TAB_IDS.values())))
    for n in range(SOURCE_SLOTS):
        put(PLAY_SOURCE + n, 'onright', next(iter(feed_page.TAB_IDS.values())))
    for tab in feed_page.TAB_IDS.values():
        put(tab, 'ondown', RIGHT_BAR)


def build():
    left = ('<control type="grouplist" id="%d"><left>0</left><top>%d</top><width>%d</width><height>%d</height><orientation>vertical</orientation><itemgap>0</itemgap>'
            '<usecontrolcoords>true</usecontrolcoords><pagecontrol>%d</pagecontrol><scrolltime tween="cubic" easing="out">220</scrolltime>%s</control>') % (
                LIST, TOP, M + LW + 30, H - TOP, LEFT_BAR, left_column())
    body = p.image(0, 0, W, H, p.MEDIA + 'white.png', p.BG) + left + right_column(p) + header() + bar(LEFT_BAR, M + LW + 24, LIST) + bar(RIGHT_BAR, 1902, RIGHT_LIST) + sheet()
    text = ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- Sports game page, Windows desktop (approved board 2026-12-17, round 3) -->\n'
            '<window><defaultcontrol always="false">%d</defaultcontrol><controls>%s</controls></window>') % (page.BACK, body)
    root = ET.fromstring(text)
    navigation(root)
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding='unicode')


def install(skin):
    (Path(skin) / '1080i' / page.WINDOW).write_text(build(), encoding='utf-8')
    return [page.WINDOW]
