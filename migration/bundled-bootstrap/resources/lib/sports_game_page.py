"""The game page (owner mockup page 6, 2026-11-19): the two teams on their colours, the time, Remind me / Play, Sources, Game info."""
import status_ui as u
import sports_hero as hero
import sports_game_feed_page as feed_page

WINDOW = 'IOSSportsGame.xml'
BACK, REFRESH, LIST, RETRY = 9001, 9002, 9300, 9003
SEARCH_RETRY = 9004
AUTO = 9005
REMIND, REMIND_ON = 9006, 9008      # Remind me / Reminder on (two buttons, one visible at a time) (board C of docs/design/sports-game-mockups.html)
INFO_OPEN = 9011                    # the "Game info" card (opens the game's Info / Standings page)
OTHER = 9012                        # "Other sources (3)" under the best-source line: jumps to the list
SHEET_DIM, SHEET_PLAY, SHEET_AGAIN, SHEET_CLOSE = 9070, 9071, 9072, 9073   # the tap-a-source sheet (docs/design/source-check-mockups.html board 4)
SOURCE, SLOTS = 50000, 24
# A source row (owner mockup, 2026-11-29): the name (1-2 lines), a row of chips when the picture is known (0/1), the track-record line (1-2 lines).
FORMS = tuple((title, status, chips) for title in (1, 2) for status in (1, 2) for chips in (0, 1))
TITLE_LINE, DETAIL_LINE, CHIP_ROW = 66, 51, 70
CHIP_W = {'A': 150, 'B': 110, 'C': 190}   # a chip's width by what it holds (resolution, frame rate, bitrate); a row packs the ones it has from the left
CHIP_GAP = 24
DOT = 22
MASKS = tuple(m for m in ('A', 'B', 'C', 'AB', 'AC', 'BC', 'ABC'))


PILL_W = 640                    # the action capsule is centred and narrower than the cards (mockup page 6)
PILL_X = (1080 - PILL_W) // 2


def source_height(title, status, chips=0):
    return max(161, 48 + TITLE_LINE*title + (CHIP_ROW if chips else 0) + DETAIL_LINE*status)


def _badge(p, x, y, w, text, tint=None, fill=None):
    return (p.image(x,y,w,56,p.MEDIA+'r21.png',fill or p.SURFACE2,border=21) +
            u.text(p,x,y,w,56,text,'p_foot_b',tint or p.WHITE,'center'))


def _chips(p, key, y):
    """The chips of a row, packed from the left by which of the three it has (the script writes chips = 'AB', 'ABC' ... and the texts chipA/B/C); the resolution chip is green from 1080p."""
    out = ''
    for mask in MASKS:
        x, body = 231, ''
        for letter in mask:
            w = CHIP_W[letter]
            text = u.P(key + 'chip' + letter)
            if letter == 'A':   # the picture size is the one pill (like Best): green tint from 1080p, a soft grey tint below
                body += p.image(x, y, w, 56, p.MEDIA + 'pill_56.png', '3330D158', '<visible>String.IsEqual(Window().Property(%schipAk),strong)</visible>' % key, border=28)
                body += p.image(x, y, w, 56, p.MEDIA + 'pill_56.png', '24EBEBF5', '<visible>!String.IsEqual(Window().Property(%schipAk),strong)</visible>' % key, border=28)
                body += u.text(p, x, y, w, 56, text, 'p_cap', p.GREEN, 'center').replace('</control>', '<visible>String.IsEqual(Window().Property(%schipAk),strong)</visible></control>' % key)
                body += u.text(p, x, y, w, 56, text, 'p_cap', p.GREY, 'center').replace('</control>', '<visible>!String.IsEqual(Window().Property(%schipAk),strong)</visible></control>' % key)
            else:   # frame rate and bitrate are plain grey text, not pills: "59 fps · 9.5 Mbps"
                if letter == 'C' and 'B' in mask:
                    body += u.text(p, x - 24, y, 24, 56, '\u00b7', 'p_cap', p.GREY, 'center')
                body += u.text(p, x, y, w, 56, text, 'p_cap', p.GREY, 'left')
            x += w + CHIP_GAP
        out += '<control type="group"><visible>String.IsEqual(Window().Property(%schips),%s)</visible>%s</control>' % (key, mask, body)
    return out


def bar(p):
    """The source check's progress bar (docs/design/source-check-mockups.html): a pill, grey track filled in tenths, blue while checking and green when done.
    Round ends are circles (dot.png) with a flat piece between them, so the shape is the same at any length."""
    x0, w, h, y = p.SIDE + 4, 972 - 8, 14, 8
    def pill(width, color, visible=''):
        extra = '<visible>%s</visible>' % visible if visible else ''
        return (p.image(x0, y, h, h, p.MEDIA + 'dot.png', color, extra) + p.image(x0 + h // 2, y, width - h, h, p.MEDIA + 'white.png', color, extra) +
                p.image(x0 + width - h, y, h, h, p.MEDIA + 'dot.png', color, extra))
    body = pill(w, 'FF3A3A3C')
    for n in range(1, 11):
        for done, color in ((False, p.ACCENT), (True, p.GREEN)):
            cond = 'String.IsEqual(Window().Property(sources.bar),%d) + %sString.IsEqual(Window().Property(sources.bar.done),true)' % (n, '' if done else '!')
            body += pill(max(h * 2, w * n // 10), color, cond)
    return body


def _sources(p):
    out = ''
    for n in range(SLOTS):
        key = 'source.%d.' % n
        for form, (title, status, chips) in enumerate(FORMS):
            h = source_height(title, status, chips)
            top = (h - TITLE_LINE*title - (CHIP_ROW if chips else 0) - DETAIL_LINE*status)//2
            b = u.row_back(p, key, 972, h)
            b += u.tap(p, SOURCE + n*len(FORMS) + form, p.SIDE, 0, 972, h)
            b += p.image(92, (h-108)//2, 108, 108, p.MEDIA + 'r27.png', p.SURFACE2, border=27)
            b += u.text(p, 92, (h-108)//2, 108, 108, u.P(key + 'code'), 'p_foot_b', align='center')
            for kind, badge_w in (('best', 119), ('plain', 0)):
                text_w = 635 - (badge_w + 32 if badge_w else 0)
                inside = p.textbox(231, top, text_w, TITLE_LINE*title, u.P(key + 'title'), 'p_h3')
                if badge_w:
                    inside += _badge(p, 866 - badge_w, top + (TITLE_LINE*title - 56)//2, badge_w, 'Best', p.ACCENT, '330A84FF')
                b += '<control type="group"><visible>String.IsEqual(Window().Property(%stag),%s)</visible>%s</control>' % (key, kind, inside)
            y = top + TITLE_LINE*title
            if chips:
                b += _chips(p, key, y + 6)
                y += CHIP_ROW
            for color, tint in (('green', p.GREEN), ('orange', 'FFFF9F0A'), ('red', 'FFFF453A'), ('grey', p.GREY)):
                b += p.image(231, y + (DETAIL_LINE - DOT)//2 + 2, DOT, DOT, p.MEDIA + 'dot.png', tint, '<visible>String.IsEqual(Window().Property(%sdot),%s)</visible>' % (key, color))
            b += p.textbox(231 + DOT + 16, y, 635 - DOT - 16, DETAIL_LINE*status, u.P(key + 'status'), 'p_sub', p.GREY)
            b += p.image(898, (h-92)//2, 92, 92, p.MEDIA + 'pill_96.png', p.WHITE, border=46)
            b += p.image(924, (h-43)//2, 43, 43, p.MEDIA + 'play.png', 'FF000000', aspect='>keep')
            out += u.group(p, h, b, 'String.IsEqual(Window().Property(%sform),%d)' % (key, form))
    return out


def page(p):
    header = p.nav_button(BACK, 32, 5, 'chevron-left.png', 'noop')
    # No refresh button: ESPN's answer is kept fresh by the service (sports_data loop), so nothing needs refreshing by hand (owner, build 619)
    content = u.group(p, 134, header) + hero.hero(p)
    auto = p.pill_button(AUTO, PILL_X, 27, PILL_W, 128, 'Play', [('', 'noop')], 'primary', 'play.png', inline=True)
    content += u.group(p, 182, auto, u.has('sources.count'))
    # "Best source: The Loop · 1080p · English", under Play (owner: "providing you with best source").
    content += u.group(p, 70, u.text(p, p.SIDE, 0, 972, 60, u.P('play.best'), 'p_sub', p.GREY, 'center'), u.has('play.best'))
    content += u.group(p, 130, u.link(p, OTHER, p.SIDE, 6, 972, 118, '', 'center', 'p_body').replace('<label></label>', '<label>%s</label>' % u.P('other.text')), u.has('other.text'))
    # No source yet and the game has not started: Remind me (white) or Reminder on (frosted); the line under says what happens next.
    no_source = 'String.IsEqual(Window().Property(state),empty) + String.IsEmpty(Window().Property(game.live))'
    remind = p.pill_button(REMIND, PILL_X, 27, PILL_W, 128, 'Remind me', [('', 'noop')], 'primary', 'bell.png', inline=True)
    content += u.group(p, 182, remind, no_source + ' + String.IsEmpty(Window().Property(remind.on))')
    on = p.pill_button(REMIND_ON, PILL_X, 27, PILL_W, 128, 'Reminder on', [('', 'noop')], 'glass', 'check.png', inline=True)
    content += u.group(p, 182, on, no_source + ' + !String.IsEmpty(Window().Property(remind.on))')
    content += u.group(p, 134, p.textbox(92, 0, 896, 120, u.P('remind.note'), 'p_sub', p.GREY).replace('<autoscroll>', '<align>center</align><autoscroll>'),
                       'String.IsEqual(Window().Property(state),empty) + !String.IsEmpty(Window().Property(remind.note))')
    heading = u.text(p, p.SIDE, 43, 700, 70, 'Sources', 'p_h2') + u.text(p, p.SIDE + 520, 43, 452, 70, u.P('sources.head'), 'p_sub', p.GREY, 'right')   # "Checking..." / "Based on past plays"
    content += u.group(p, 134, heading, 'String.IsEqual(Window().Property(state),ready)')
    content += u.group(p, 36, bar(p), 'String.IsEqual(Window().Property(state),ready) + !String.IsEmpty(Window().Property(sources.bar))') + _sources(p)
    # No source yet: the note above says what Remind me does; "Check now" looks again (the big "None yet" card went with the redesign).
    content += u.group(p, 118, u.link(p, SEARCH_RETRY, 290, 0, 500, 118, 'Check now', 'center'), 'String.IsEqual(Window().Property(state),empty) + String.IsEmpty(Window().Property(game.live))')
    searching = u.card(p, p.SIDE, 0, 972, 180) + u.text(p, 97, 48, 886, 80, 'Searching for sources', 'p_h3', align='center')
    content += u.group(p, 180, searching, 'String.IsEqual(Window().Property(state),searching)')
    error = p.textbox(108, 118, 864, 160, u.P('error.title'), 'p_h2').replace('<autoscroll>', '<align>center</align><autoscroll>')
    error += p.pill_button(RETRY, 270, 320, 540, 134, 'Try again', [('', 'noop')], 'primary', extra='<visible>String.IsEqual(Window().Property(state),error)</visible>')
    content += u.group(p, 520, error, u.has('error.title'))
    content += u.group(p, 160, p.textbox(92, 21, 896, 120, u.P('play.error'), 'p_sub', p.GREY), u.has('play.error'))
    # ISSUE-510 (owner mockups 2026-11-28): the game's details are part of the page, under three plain text tabs (Stats, Play-By-Play, Standings), ending with its
    # information, the venue last: no "Game info" card, no second page.
    content += feed_page.map_card(p)
    content += u.group(p, 130, feed_page.tabs(p), 'true')
    content += u.group(p, feed_page.QTR_H, feed_page.quarters(p), u.has('qtr.on'))   # the Play-By-Play's quarter pills
    content += feed_page.feed_slots(p)
    # Kodi's group list scrolls to its very end when the LAST focusable control in it is focused (GUIControlGroupList.cpp: GUI_MSG_FOCUSED). The tabs were that control, so every tap
    # on Play-By-Play or Standings threw the page to the bottom (owner, 2026-11-29: "it sends me to the bottom"). A one-unit control at the foot of the page is the last one instead.
    content += u.group(p, 220, '<control type="button" id="%d"><left>0</left><top>0</top><width>1</width><height>1</height><label></label><texturefocus /><texturenofocus /></control>' % END_STOP)
    body = p.backdrop()
    body += ('<control type="grouplist" id="%d"><top>0</top><width>1080</width><bottom>0</bottom>'
             '<orientation>vertical</orientation><itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords>'
             '<scrolltime tween="cubic" easing="out">220</scrolltime>%s</control>') % (LIST, content)
    body += p.tabbar('library')
    body += '<control type="group"><visible>%s</visible><top>0</top><left>0</left>%s</control>' % (u.has('sheet.on'), sheet(p))
    return '<?xml version="1.0" encoding="UTF-8"?>\n<window><defaultcontrol always="false">9001</defaultcontrol><controls>%s</controls></window>' % body


END_STOP = 9099   # the inert last control of the page (see page())


def sheet(p):
    """What was checked for one source, over the page: four checks, Play this source, Check again. Shown while the window property sheet.on is set."""
    W, S, M = p.WIDTH, p.SIDE, p.MEDIA
    w, H, top = W - 2 * S, 1230, p.HEIGHT - 1230
    on = u.has('sheet.on')
    body = ('<control type="button" id="%d"><width>%d</width><height>%d</height><texturefocus colordiffuse="99000000">%swhite.png</texturefocus>'
            '<texturenofocus colordiffuse="99000000">%swhite.png</texturenofocus></control>' % (SHEET_DIM, W, p.HEIGHT, M, M))
    body += p.image(0, top, W, H + 140, M + 'sheet_bg.png', p.SURFACE, border=102)
    body += p.image((W - 100) // 2, top + 22, 100, 14, M + 'dot.png', '4DFFFFFF', border=7)
    body += u.text(p, S, top + 60, w - 140, 80, u.P('sheet.title'), 'p_h2', p.WHITE, 'left')
    body += u.text(p, S, top + 142, w, 50, u.P('sheet.when'), 'p_sub', p.GREY, 'left')
    body += p.close_button(SHEET_CLOSE, W - S - 118, top + 40, navigation='<ondown>%d</ondown>' % SHEET_PLAY)
    body += p.image(S, top + 220, w, 4 * 116, M + 'round.png', p.SURFACE2, border=32)
    for n in range(4):
        k, y = 'sheet.%d.' % n, top + 220 + n * 116
        for tone, glyph, color in (('ok', 'circle-check.png', p.GREEN), ('warn', 'triangle-exclamation.png', 'FFFF9F0A'), ('bad', 'circle-xmark.png', 'FFFF453A'), ('none', 'circle-minus.png', p.GREY)):
            body += u.glyph(p, S + 32, y + 38, 40, p.ICONS + glyph, color, '<visible>String.IsEqual(Window().Property(%stone),%s)</visible>' % (k, tone))
        body += u.text(p, S + 100, y, 420, 116, u.P(k + 'label'), 'p_body', p.WHITE, 'left')
        body += u.text(p, S + 440, y, w - 440 - 32, 116, u.P(k + 'value'), 'p_sub', p.GREY, 'right')
    body += p.pill_button(SHEET_PLAY, PILL_X, top + 220 + 4 * 116 + 40, PILL_W, 128, 'Play this source', [('', 'noop')], 'primary', 'play.png', inline=True,
                          extra='<onup>%d</onup><ondown>%d</ondown>' % (SHEET_CLOSE, SHEET_AGAIN))
    body += '<control type="group"><visible>%s</visible>%s</control>' % (u.has('sheet.again'), u.link(p, SHEET_AGAIN, PILL_X, top + 220 + 4 * 116 + 190, PILL_W, 118, 'Check again', 'center', 'p_body'))
    body += p.textbox(S + 20, top + 220 + 4 * 116 + 320, w - 40, 160, 'Working means the first seconds of video arrive at least as fast as they play. Nothing is played on screen while checking.', 'p_sub', p.GREY)
    return u.group(p, p.HEIGHT, '<control type="group"><top>0</top>%s</control>' % body, on)


def files(p):
    out = {p.FOLDER + '/' + WINDOW: page(p).encode()}
    out.update({'extras/portrait/' + name: data for name, data in hero.textures(p).items()})
    return out
