"""Windows-only desktop Settings home (1080i/Settings.xml, replacing the landscape skin's own window for this app).

One page, one column, margin to margin (the owner's rule for every page): KODI (skin, interface, player, media, providers, library status, system, services, profiles) and
ACCOUNTS AND TOOLS (Google Drive, favourites, updates, how it works, add-ons, file manager, event log, diagnostics, information).
It follows the platform capability table (capabilities.py, DEC-WIN-003): a row tied to a capability the Windows edition does not have
(AI upscale needs the converter, the iPhone's closed-app notifications, AirPlay, iPhone recovery) is left out, and the bottom line says so in
plain words, built from the same table, so a later change to the table changes this page. Rows open Kodi's own settings windows or the shared
pages (placed by column.py); the page draws, it never changes a setting itself.
"""
from pathlib import Path
import sys
import xml.sax.saxutils as sx

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
sys.path.insert(0, str(ROOT / 'migration/windows/service.kodi.windows.bootstrap'))
import portrait as p
import capabilities

W, H = 1920, 1080
M = 72
GAP = 24
ROW_W = W - 2 * M                      # 1776: margin to margin
ROW_H, ROW_GAP = 60, 10                # 60: with Customisation and Streaming the home has 13 rows and 68 ran past the bottom of the 1080 screen (1166)
LIST_Y = 124
TILE = 42
GROUP_GAP = 30
BACK = 9001
BOOT = 'RunScript(service.kodi.ios.bootstrap,%s)'
BLUE, GREEN, ORANGE, PURPLE, TEAL, SILVER, RED = 'FF0A84FF', 'FF30D158', 'FFFF9F0A', 'FFBF5AF2', 'FF30B0C7', 'FF48484A', 'FFFF453A'   # TEAL and SILVER darker: a white glyph on the light shades vanished (PC test, build 88)

# (label, one grey line, action, glyph, tint, capability that must be supported or limited)
KODI = [
    # First: the master profile and the others (owner: the master profile at the top so services and such can be adjusted). The page is the shared one, drawn wide by profilespage.py.
    ('Accounts', 'Sign in to AllDebrid, Trakt, Google Drive and providers', BOOT % 'accounts_page', 'circle-user.png', GREEN, ''),
    ('Profiles', 'Master profile, login screen and other profiles', BOOT % 'profiles_page', 'user.png', BLUE, ''),
    ('Skin', 'Menus, looks and details', 'ActivateWindow(skinsettings)', 'paintbrush.png', PURPLE, ''),
    ('Customisation', 'Tabs, controls, badges, views', 'RunScript(service.kodi.windows.bootstrap,custom,custom)', 'sliders.png', BLUE, ''),
    ('Streaming', 'Quality, seasons, downloads, next episode', 'RunScript(service.kodi.windows.bootstrap,custom,streaming)', 'film.png', TEAL, ''),
    ('Interface', 'Language, regional, screensaver', 'ActivateWindow(interfacesettings)', 'palette.png', BLUE, ''),
    ('Player', 'Playback, subtitles', 'ActivateWindow(playersettings)', 'circle-play.png', GREEN, ''),
    ('Media', 'Library and metadata', 'ActivateWindow(mediasettings)', 'film.png', ORANGE, ''),
    ('Providers', 'Where sources come from', BOOT % 'providers_page', 'tower-broadcast.png', TEAL, ''),
    ('Library status', 'What is ready, waiting or paused', BOOT % 'library_status', 'file-waveform.png', PURPLE, ''),
    ('AI Upscale', 'Sharper new downloads', BOOT % 'upscale_settings', 'wand-magic-sparkles.png', PURPLE, 'preparation_conversion'),
]
DEVICE = [
    ('System', 'Display, audio, internet', 'ActivateWindow(systemsettings)', 'gear.png', SILVER, ''),
    ('Services', 'Control, UPnP, weather', 'ActivateWindow(servicesettings)', 'sitemap.png', TEAL, ''),
]
TOOLS_WINDOW = 1130
TOOLS_FILE = 'Custom_1130_Tools.xml'
TOOLS_ROW = ('Tools and help', 'Updates, add-ons, logs, favourites', 'ActivateWindow(%d)' % TOOLS_WINDOW, 'wrench.png', SILVER, '')
TOOLS = [
    ('Google Drive', 'Accounts and the Kodi Downloads folder', BOOT % 'drive_accounts_page', 'cloud.png', BLUE, ''),
    ('Favourites', 'Your lists and imports', BOOT % 'favourites_manager', 'star.png', ORANGE, ''),
    ('Notifications', 'Sends a test notice while Kodi is open', BOOT % 'notify_test', 'bell.png', RED, 'notifications_when_closed'),
    ('Check for updates', 'Updates the app in place', 'RunScript(service.kodi.windows.bootstrap,update)', 'cloud-arrow-down.png', GREEN, ''),
    ('How it works', 'A short walk through the app', BOOT % 'how_it_works_page', 'circle-info.png', SILVER, ''),
    ('Add-ons', 'Installed and updates', 'ActivateWindow(addonbrowser)', 'puzzle-piece.png', ORANGE, ''),
    ('File manager', 'Folders and sources', 'ActivateWindow(filemanager)', 'folder.png', TEAL, ''),
    ('Event log', 'What Kodi noted', 'ActivateWindow(eventlog)', 'list.png', SILVER, ''),
    ('Export diagnostic log', 'A log to share, no accounts in it', BOOT % 'export_logs', 'list.png', BLUE, ''),
    ('AirPlay test', 'Send a test video to a TV (build test)', 'RunScript(service.kodi.windows.bootstrap,playontv)', 'tv.png', PURPLE, ''),
    ('Information', 'Version, storage, hardware', 'ActivateWindow(systeminfo)', 'circle-info.png', SILVER, ''),
]
# What the bottom line calls each capability that is switched off.
NAMES = {'preparation_conversion': 'AI upscale and the converter', 'airplay': 'AirPlay sending',
         'notifications_when_closed': 'notices while Kodi is closed'}
WINDOW_FILE = 'Settings.xml'
BACKUP = 'windows-original-Settings.xml'


def supported(rows, table=None):
    """The rows the Windows edition can offer: a row with a capability is kept unless the table says unsupported."""
    table = table or capabilities.table()
    return [r for r in rows if not r[5] or table.get(r[5], {}).get('status') != 'unsupported']


def left_out(table=None):
    table = table or capabilities.table()
    return [NAMES[k] for k in sorted(NAMES) if table.get(k, {}).get('status') == 'unsupported']


def note(table=None):
    gone = left_out(table)
    if not gone:
        return ''
    return 'Not on Windows: ' + ', '.join(gone[:-1]) + (' and ' if len(gone) > 1 else '') + gone[-1] + '.'


CARD_R = 26                            # the card and focus corner (round_s.png)


def row(ident, y, spec, first, up, down, sub=False):
    """One row of a card (approved mockup settings-accounts-proposed.html): a coloured tile with a white glyph, the name, the grey words at the right (or under the name for
    the Accounts row) and a chevron. The white rim on a focused row is two surfaces drawn under the text; the button itself is transparent. y is the row's top inside its card."""
    label, text, action, glyph, tint, _ = spec
    w = ROW_W
    out = ('<control type="button" id="%d"><left>0</left><top>%d</top><width>%d</width><height>%d</height><label></label><texturefocus /><texturenofocus />'
           '<onup>%s</onup><ondown>%s</ondown><onclick>%s</onclick></control>' % (ident, y, w, ROW_H, up, down, sx.escape(action)))
    focus = '<visible>Control.HasFocus(%d)</visible>' % ident
    out += p.surface(0, y, w, ROW_H, 'round_s.png', 'FFFFFFFF', CARD_R, focus) + p.surface(3, y + 3, w - 6, ROW_H - 6, 'round_s.png', 'FF2C2C2E', CARD_R - 3, focus)
    if not first:
        out += p.image(96, y, w - 96 - 24, 1, p.MEDIA + 'white.png', '24EBEBF5', '<visible>!Control.HasFocus(%d)</visible>' % ident)
    out += p.surface(24, y + (ROW_H - TILE) // 2, TILE, TILE, 'tile84.png', tint, 21) + p.icon(24 + 5, y + (ROW_H - TILE) // 2 + 5, TILE - 10, glyph, p.WHITE)
    if sub:
        out += p.label(96, y + 4, w - 200, 32, '[B]%s[/B]' % label, 'wd_button', p.WHITE, 'left', '<scroll>false</scroll>')
        out += p.label(96, y + 31, w - 200, 26, text, 'wd_caption', p.GREY, 'left', '<scroll>false</scroll>')
    else:
        out += p.label(96, y, 700, ROW_H, '[B]%s[/B]' % label, 'wd_button', p.WHITE, 'left', '<aligny>center</aligny><scroll>false</scroll>')
        out += p.label(w - 700 - 64, y, 700, ROW_H, text, 'wd_caption', p.GREY, 'right', '<aligny>center</aligny><scroll>false</scroll>')
    out += p.icon(w - 52, y + (ROW_H - 22) // 2, 22, 'chevron-right.png', p.GREY)
    return out


def page(title, groups, first_id, back=BACK, window=''):
    """groups: [(heading or '', [spec, ...], accounts_style)]. Absolute layout, no scrolling: the pages fit on the 1080 canvas. Up from the first row is Back; Down on the last stays."""
    flat = [(first_id + n) for n in range(sum(len(g[1]) for g in groups))]
    body = p.image(0, 0, W, H, p.MEDIA + 'white.png', p.BG)
    y, n = LIST_Y, 0
    for heading, rows, sub in groups:
        if heading:
            body += p.label(M + 24, y + 4, 800, 30, heading.upper(), 'wd_caption', p.GREY, 'left', '<aligny>center</aligny>')
            y += 34
        h = ROW_H * len(rows)
        inner = p.surface(0, 0, ROW_W, h, 'round_s.png', p.SURFACE, CARD_R)
        for i, spec in enumerate(rows):
            ident = flat[n]
            up = flat[n - 1] if n else back
            down = flat[n + 1] if n + 1 < len(flat) else ident
            inner += row(ident, i * ROW_H, spec, i == 0, up, down, sub)
            n += 1
        body += '<control type="group"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>%s</control>' % (M, y, ROW_W, h, inner)
        y += h + GROUP_GAP
    body += p.nav_button(back, M - 10 + 18, 16, 'chevron-left.png', 'Action(Back)', '<ondown>%d</ondown>' % flat[0])
    body += p.label(M + 90, 32, 900, 76, title, 'wd_page', p.WHITE, 'left')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<window%s><defaultcontrol always="true">%d</defaultcontrol><controls>' % (window, flat[0]) + body + '</controls></window>')


def xml(table=None):
    """Settings home: Accounts, then Kodi, Device, and one Tools and help row (approved mockup, board 1)."""
    return page('Settings', [('', [KODI[0]], True), ('Kodi', supported(KODI[1:], table), False), ('Device', supported(DEVICE, table), False), ('', [TOOLS_ROW], False)], 9100)


def tools_xml(table=None):
    """Tools and help: the rows that used to fill the second half of Settings."""
    return page('Tools and help', [('', supported(TOOLS, table), False)], 9200, window=' type="window" id="%d"' % TOOLS_WINDOW)


def install(skin):
    landscape = Path(skin) / '1080i'
    original = landscape / WINDOW_FILE
    backup = Path(skin) / BACKUP
    if original.exists() and not backup.exists():
        backup.write_bytes(original.read_bytes())
    original.write_text(xml(), encoding='utf-8')
    (landscape / TOOLS_FILE).write_text(tools_xml(), encoding='utf-8')
    return [WINDOW_FILE, TOOLS_FILE]
