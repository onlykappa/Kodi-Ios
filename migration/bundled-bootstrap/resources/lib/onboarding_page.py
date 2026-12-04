"""The first-open checklist page, "Set up Kodi" (owner-approved simple version, 2026-12-03)."""
WINDOW = 'IOSOnboarding.xml'
KEYS = ('drive', 'alldebrid', 'trakt', 'notify')


def page(p):
    """Owner-approved 2026-12-03 (docs/design/set-up-kodi-simple-mockups.html): one card of four rows (name, one detail line, a blue action or a green tick), a short
    no-AllDebrid note, one white button and Skip. Everything is optional, so there are no tags."""
    import status_ui as u
    side, width = p.SIDE, p.WIDTH - 2 * p.SIDE
    body = p.backdrop()
    body += p.label(side, 170, width, 115, 'Set up Kodi', 'p_large')
    body += p.label(side, 290, width, 70, 'Sign in to what you want.', 'p_body', p.GREY)
    rows = (('Google Drive', 'Where all your media is stored.'),
            ('AllDebrid', 'Faster, higher-quality sources.'),
            ('Trakt', 'Personalizes your Home pages.'),
            ('Notifications', 'For sports and episode releases.'))
    top, row_h = 400, 232
    body += u.card(p, side, top, width, row_h * 4)
    for n, (name, sub) in enumerate(rows):
        y = top + n * row_h
        if n:
            body += p.image(side + 46, y, width - 92, 3, p.MEDIA + 'white.png', '1FEBEBF5')
        text_x, action_x = side + 46, side + width - 46 - 300
        body += p.label(text_x, y + 34, 560, 70, '[B]' + name + '[/B]', 'p_body')
        body += p.label(text_x, y + 118, width - 92, 60, sub, 'p_foot', p.GREY, 'left', '<visible>!String.IsEqual(Window.Property(sub.%d),true)</visible>' % n)
        body += p.label(text_x, y + 118, width - 92, 60, 'Signed in, but needs a subscription.', 'p_foot', p.GREY, 'left',
                        '<visible>String.IsEqual(Window.Property(sub.%d),true)</visible>' % n)
        for text, color, visible in (('Allow ›' if n == 3 else 'Sign in ›', p.ACCENT, '!String.IsEqual(Window.Property(done.%d),true) + !String.IsEqual(Window.Property(sub.%d),true)' % (n, n)),
                                     ('Subscribe ›', p.ACCENT, 'String.IsEqual(Window.Property(sub.%d),true)' % n),
                                     ('\u2713', p.GREEN, 'String.IsEqual(Window.Property(done.%d),true)' % n)):
            body += p.label(action_x, y + 40, 300, 60, text, 'p_foot_b', color, 'right', '<visible>%s</visible>' % visible)
        body += u.tap(p, 9100 + n, side, y, width, row_h)
    note = top + row_h * 4 + 34
    body += p.label(side + 12, note, width - 24, 50, '[B]No AllDebrid? Use a P2P VPN.[/B]', 'p_foot')
    body += p.textbox(side + 12, note + 52, width - 24, 150, 'Kodi then finds torrent sources by itself. They start a little slower, and the VPN keeps them private.', 'p_foot', p.GREY)
    # Bottom anchoring keeps both actions visible on the iPhone 7's 1080x1920 canvas as well as the taller 1080x2090 canvas.
    body += '<control type="group"><bottom>46</bottom><width>%d</width><height>284</height>' % p.WIDTH
    body += p.pill_button(9200, side, 0, width, 134,
                          '$INFO[Window.Property(primary)]', [], 'primary')
    body += p.label(side, 150, width, 124, 'Skip for now', 'p_body', p.GREY, 'center')
    body += u.tap(p, 9201, side, 150, width, 124)
    body += '</control>'
    return ('<?xml version="1.0" encoding="UTF-8"?><!-- Kodi-iOS player controls: approved first-run checklist -->'
            '<window type="dialog"><defaultcontrol always="true">9100</defaultcontrol><controls>'
            + body + '</controls></window>')


def files(p):
    # Match the other app sheets: the same portrait canvas is used in the fallback folder.
    xml = page(p).encode()
    return {folder + '/' + WINDOW: xml for folder in ('portrait', '1080i')}
