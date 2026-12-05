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
SHEET_DIM, SHEET_PLAY, SHEET_AGAIN, SHEET_CLOSE = 9070, 9071, 9072, 9073   # the tap-a-source sheet (docs/design/source-check-mockups.html board 4)
SOURCE, SLOTS = 50000, 24
MORE = 9012                         # "Show more sources" / "Show fewer" under the top three
# A source row (round-four mockup, 2026-12-05): "Source 1", its quality, a status pill and a play circle, with one small line under the name when there is something to say
# (why it failed, or that it moved up). FORMS: (line,) 0 or 1.
FORMS = (0, 1)
TITLE_LINE, DETAIL_LINE = 66, 51
PILLS = (('ready', 'Ready', 'GREEN', '3330D158'), ('slow', 'Slow', 'FFFF9F0A', '33FF9F0A'), ('failed', 'Failed', 'FFFF453A', '33FF453A'),
         ('checking', 'Checking', 'ACCENT', '330A84FF'), ('waiting', 'Waiting', 'GREY', '24EBEBF5'), ('notchecked', 'Not checked', 'GREY', '24EBEBF5'))
PILL_ROW_W = 230
PILL_ROW_X = 626

PILL_W = 640                    # the action capsule is centred and narrower than the cards (mockup page 6)
PILL_X = (1080 - PILL_W) // 2


def source_height(line):
    return 210 if line else 161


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
    """24 row slots in two forms (with or without the small line). The pill says Ready / Slow / Failed / Checking / Waiting / Not checked (the colour never carries the meaning alone)."""
    out = ''
    for n in range(SLOTS):
        key = 'source.%d.' % n
        for form, line in enumerate(FORMS):
            h = source_height(line)
            top = (h - TITLE_LINE - (DETAIL_LINE if line else 0)) // 2
            b = u.row_back(p, key, 972, h)
            b += u.tap(p, SOURCE + n * len(FORMS) + form, p.SIDE, 0, 972, h)
            b += ('<control type="grouplist"><left>92</left><top>%d</top><width>520</width><height>%d</height><orientation>horizontal</orientation><itemgap>16</itemgap><usecontrolcoords>true</usecontrolcoords>'
                  '<control type="label"><width max="300">auto</width><height>%d</height><font>p_h3</font><textcolor>%s</textcolor><aligny>center</aligny><label>%s</label><scroll>false</scroll></control>'
                  '<control type="label"><width max="180">auto</width><height>%d</height><font>p_foot_b</font><textcolor>%s</textcolor><aligny>center</aligny><label>%s</label><scroll>false</scroll></control></control>') % (
                      top, TITLE_LINE, TITLE_LINE, p.WHITE, u.P(key + 'name'), TITLE_LINE, p.GREY, u.P(key + 'quality'))
            if line:
                b += u.text(p, 92, top + TITLE_LINE, 500, DETAIL_LINE, u.P(key + 'line'), 'p_sub', p.GREY).replace('</control>', '<visible>!String.IsEqual(Window().Property(%slinetone),green)</visible></control>' % key)
                b += u.text(p, 92, top + TITLE_LINE, 500, DETAIL_LINE, u.P(key + 'line'), 'p_sub', p.GREEN).replace('</control>', '<visible>String.IsEqual(Window().Property(%slinetone),green)</visible></control>' % key)
            for name, label, color, fill in PILLS:
                tint = {'GREEN': p.GREEN, 'ACCENT': p.ACCENT, 'GREY': p.GREY}.get(color, color)
                vis = '<visible>String.IsEqual(Window().Property(%spill),%s)</visible>' % (key, name)
                b += p.image(PILL_ROW_X, (h - 64) // 2, PILL_ROW_W, 64, p.MEDIA + 'pill_56.png', fill, vis, border=28)
                b += u.text(p, PILL_ROW_X, (h - 64) // 2, PILL_ROW_W, 64, label, 'p_foot_b', tint, 'center').replace('</control>', vis + '</control>')
            spin = '<visible>String.IsEqual(Window().Property(%spill),checking)</visible>' % key
            b += p.image(898 + 24, (h - 44) // 2, 44, 44, p.MEDIA + 'ring.png', p.ACCENT, spin + '<animation effect="rotate" end="-360" center="auto" time="1000" loop="true" reversible="false" condition="true">Conditional</animation>')
            for tone, fill, glyph, names in (('on', p.WHITE, 'FF000000', ('ready', 'slow', 'notchecked')), ('off', '66EBEBF5', 'FF2C2C2E', ('waiting', 'failed'))):
                vis = '<visible>%s</visible>' % ' | '.join('String.IsEqual(Window().Property(%spill),%s)' % (key, name) for name in names)
                b += p.image(898, (h - 92) // 2, 92, 92, p.MEDIA + 'pill_96.png', fill, vis, border=46)
                b += p.image(924, (h - 43) // 2, 43, 43, p.MEDIA + 'play.png', glyph, vis, aspect='>keep')
            out += u.group(p, h, b, 'String.IsEqual(Window().Property(%sform),%d)' % (key, form))
    return out


def page(p):
    header = p.nav_button(BACK, 32, 5, 'chevron-left.png', 'noop')
    # No refresh button: ESPN's answer is kept fresh by the service (sports_data loop), so nothing needs refreshing by hand (owner, build 619)
    content = u.group(p, 134, header) + hero.hero(p)
    # The action under the teams (round-four mockup): a loading capsule while sources are found and checked one after another, and Play only once they are sorted.
    auto = p.pill_button(AUTO, p.SIDE, 27, 972, 128, 'Play', [('', 'noop')], 'primary', 'play.png', inline=True)
    content += u.group(p, 182, auto, 'String.IsEqual(Window().Property(action),play)')
    loading = (p.image(p.SIDE, 27, 972, 128, p.MEDIA + 'glass_128.png', p.WHITE, border=64) + u.text(p, p.SIDE, 27, 972, 128, u.P('action.text'), 'p_btn', p.WHITE, 'center') +
               p.image(p.SIDE + 56, 27 + 42, 44, 44, p.MEDIA + 'ring.png', p.ACCENT, '<animation effect="rotate" end="-360" center="auto" time="1000" loop="true" reversible="false" condition="true">Conditional</animation>'))
    content += u.group(p, 182, loading, 'String.IsEqual(Window().Property(action),finding) | String.IsEqual(Window().Property(action),checking)')
    content += u.group(p, 70, u.text(p, p.SIDE, 0, 972, 60, u.P('action.note'), 'p_sub', p.GREY, 'center'), u.has('action.note'))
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
    content += u.group(p, 118, u.link(p, MORE, 290, 0, 500, 118, u.P('more.text'), 'center'), u.has('more.text'))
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
    body += u.link(p, SHEET_AGAIN, PILL_X, top + 220 + 4 * 116 + 190, PILL_W, 118, 'Check again', 'center', 'p_body')
    body += p.textbox(S + 20, top + 220 + 4 * 116 + 400, w - 40, 160, 'Working means the first seconds of video arrive at least as fast as they play.', 'p_sub', p.GREY)
    body += p.textbox(S + 20, top + 220 + 4 * 116 + 316, w - 40, 100, u.P('sheet.note'), 'p_sub', p.GREY)
    return u.group(p, p.HEIGHT, '<control type="group"><top>0</top>%s</control>' % body, on)


def files(p):
    out = {p.FOLDER + '/' + WINDOW: page(p).encode()}
    out.update({'extras/portrait/' + name: data for name, data in hero.textures(p).items()})
    return out
