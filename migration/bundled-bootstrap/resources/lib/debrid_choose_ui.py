"""The streaming-service choice (owner, 2026-12-04: "people have options ... TorBox for streaming or AllDebrid for a premium streaming experience").

One sheet, two rows, the app's own choice sheet (no new layout; the prettier version is a mockup for the owner first). Each row names the service, one plain line, and
says "Signed in" once it is. Tapping a row goes to that service's own sign-in sheet (or its sign-out sheet when already signed in). Plain Python: the sheet and
the page opener are injected, so every rule is tested without Kodi.
"""
SERVICES = (
    ('alldebrid', 'AllDebrid', 'Premium streaming experience.', 'RunScript(service.kodi.ios.bootstrap,debrid_signin_page)'),
    ('torbox', 'TorBox', 'Streaming, and a backup for AllDebrid.', 'RunScript(service.kodi.ios.bootstrap,torbox_signin_page)'),
)


def spec(signed, advice=None):
    """The sheet. `signed` is {'alldebrid': bool, 'torbox': bool}; `advice` is debrid_advice.advise's answer (the service to suggest and why), or None."""
    rows = []
    for key, name, line, _ in SERVICES:
        detail = 'Signed in. Tap to manage it.' if signed.get(key) else line
        label = name + (' (suggested)' if advice and advice.get('key') == key and not signed.get(key) else '')
        rows.append({'label': label, 'detail': detail})
    sub = advice['title'] + '.' if advice else 'Pick one. You can add the other later.'
    return {'heading': 'Streaming service', 'sub': sub, 'rows': rows, 'button': 'Not now'}


def run(choose, go, signed, advice=None):
    """Show the sheet; `go(action)` opens the chosen service's page. Returns the key chosen, or '' for Not now."""
    picked = choose(spec(signed, advice))
    if isinstance(picked, int) and 0 <= picked < len(SERVICES):
        key, _, _, action = SERVICES[picked]
        go(action[:-1] + ',manage)' if signed.get(key) else action)
        return key
    return ''
