"""Owner-approved checklist, first-run-setup-mockups.html board 1 (2026-12-02)."""
WINDOW = 'IOSOnboarding.xml'
KEYS = ('drive', 'alldebrid', 'trakt', 'notify')


def page(p):
    import status_ui as u
    side, width = p.SIDE, p.WIDTH - 2 * p.SIDE
    body = p.backdrop()
    for n in range(4):
        body += p.image(p.WIDTH // 2 - 74 + n * 42, 108, 22, 22,
                        p.MEDIA + 'dot.png', p.WHITE if n == 0 else p.GREY)
    body += p.label(side, 180, width, 115, 'Set up Kodi', 'p_large')
    body += p.textbox(side, 320, width, 140,
                     'Four quick steps. You can skip any and finish later from Home.', 'p_body', p.GREY)
    rows = (('Google Drive', 'Keeps your library\nand downloads', 'cloud.png', 'FF1A9E5C'),
            ('AllDebrid', 'Finds the sources to play', 'cloud-arrow-down.png', 'FFE8A317'),
            ('Trakt', 'Watch history and\nrecommendations', 'circle-check.png', 'FFED1C24'),
            ('Notifications', 'Episode and game alerts', 'bell.png', 'FFFF453A'))
    for n, (name, sub, glyph, tint) in enumerate(rows):
        y = 520 + n * 250
        body += u.card(p, side, y, width, 230)
        body += u.card(p, side + 38, y + 49, 132, 132, tint)
        body += p.icon(side + 66, y + 77, 76, glyph)
        # The action has its own column and a 38-unit inset, including Allow.
        text_x, action_x = side + 208, side + width - 208
        title_w = 150 if n == 2 else 300 if n == 3 else action_x - text_x - 24
        body += p.label(text_x, y + 30, title_w, 65, '[B]' + name + '[/B]', 'p_body')
        if n >= 2:
            body += p.label(text_x + title_w + 12, y + 38, 165, 50, 'OPTIONAL', 'p_cap', p.GREY)
        body += p.textbox(text_x, y + 100, action_x - text_x - 24, 100, sub.replace('\n', '[CR]'), 'p_foot', p.GREY)
        for done, color in ((False, p.ACCENT), (True, p.GREEN)):
            visible = '<visible>%sString.IsEqual(Window.Property(done.%d),true)</visible>' % ('' if done else '!', n)
            body += p.label(action_x, y + 70, 170, 80, '✓' if done else ('Allow ›' if n == 3 else 'Sign in ›'),
                            'p_foot', color, 'right', visible)
        body += u.tap(p, 9100 + n, side, y, width, 230)
    # Bottom anchoring keeps both actions visible on the iPhone 7's 1080x1920
    # canvas as well as the taller 1080x2090 canvas.
    body += '<control type="group"><bottom>46</bottom><width>%d</width><height>284</height>' % p.WIDTH
    body += p.pill_button(9200, side, 0, width, 134,
                          '$INFO[Window.Property(primary)]', [], 'primary')
    body += p.label(side, 150, width, 124, 'Skip setup for now', 'p_body', p.GREY, 'center')
    body += u.tap(p, 9201, side, 150, width, 124)
    body += '</control>'
    return ('<?xml version="1.0" encoding="UTF-8"?><!-- Kodi-iOS player controls: approved first-run checklist -->'
            '<window type="dialog"><defaultcontrol always="true">9100</defaultcontrol><controls>'
            + body + '</controls></window>')


def files(p):
    # Match the other app sheets: the same portrait canvas is used in the fallback folder.
    xml = page(p).encode()
    return {folder + '/' + WINDOW: xml for folder in ('portrait', '1080i')}
