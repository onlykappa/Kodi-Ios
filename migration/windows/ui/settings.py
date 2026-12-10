"""Windows-only desktop Settings home (1080i/Settings.xml, replacing the landscape skin's own window for this app).

One page in two columns: KODI (skin, interface, player, media, providers, library status, system, services, profiles) and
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
COL_W = (W - 2 * M - GAP) // 2          # 876
ROW_H, ROW_GAP = 72, 8
HEAD_Y = 150
FIRST_Y = 196
TILE = 56
BACK = 9001
BOOT = 'RunScript(service.kodi.ios.bootstrap,%s)'
BLUE, GREEN, ORANGE, PURPLE, TEAL, SILVER, RED = 'FF0A84FF', 'FF30D158', 'FFFF9F0A', 'FFBF5AF2', 'FF64D2FF', 'FFAEAEB2', 'FFFF453A'

# (label, one grey line, action, glyph, tint, capability that must be supported or limited)
KODI = [
    ('Skin', 'Menus, looks and details', 'ActivateWindow(skinsettings)', 'paintbrush.png', PURPLE, ''),
    ('Interface', 'Language, regional, screensaver', 'ActivateWindow(interfacesettings)', 'palette.png', BLUE, ''),
    ('Player', 'Playback, subtitles', 'ActivateWindow(playersettings)', 'circle-play.png', GREEN, ''),
    ('Media', 'Library and metadata', 'ActivateWindow(mediasettings)', 'film.png', ORANGE, ''),
    ('Providers', 'Where sources come from', BOOT % 'providers_page', 'tower-broadcast.png', TEAL, ''),
    ('Library status', 'What is ready, waiting or paused', BOOT % 'library_status', 'file-waveform.png', PURPLE, ''),
    ('AI Upscale', 'Sharper new downloads', BOOT % 'upscale_settings', 'wand-magic-sparkles.png', PURPLE, 'preparation_conversion'),
    ('System', 'Display, audio, input, internet', 'ActivateWindow(systemsettings)', 'gear.png', SILVER, ''),
    ('Services', 'Control, UPnP, weather', 'ActivateWindow(servicesettings)', 'sitemap.png', TEAL, ''),
    ('Profiles', 'Login screen and profiles', 'ActivateWindow(profiles)', 'user.png', BLUE, ''),
]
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


def row(ident, x, y, spec, left, right):
    label, sub, action, glyph, tint, _ = spec
    body = ('<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><label></label>'
            '<texturenofocus border="36" colordiffuse="FF1C1C1E">%sglass_72.png</texturenofocus>'
            '<texturefocus border="36" colordiffuse="FF505054">%sglass_72.png</texturefocus>'
            '<onleft>%s</onleft><onright>%s</onright><onclick>%s</onclick></control>'
            % (ident, x, y, COL_W, ROW_H, p.MEDIA, p.MEDIA, left, right, sx.escape(action)))
    body += p.surface(x + 16, y + (ROW_H - TILE) // 2, TILE, TILE, 'tile84.png', 'FF000000', 24)
    body += p.icon(x + 16 + 10, y + (ROW_H - TILE) // 2 + 10, TILE - 20, glyph, tint)
    body += p.label(x + 96, y + 6, COL_W - 160, 34, '[B]%s[/B]' % label, 'wd_button', p.WHITE, 'left', '<scroll>false</scroll>')
    body += p.label(x + 96, y + 36, COL_W - 160, 28, sub, 'wd_caption', p.GREY, 'left', '<scroll>false</scroll>')
    body += p.icon(x + COL_W - 56, y + (ROW_H - 24) // 2, 24, 'chevron-right.png', p.GREY)
    return body


def xml(table=None):
    cols = [supported(KODI, table), supported(TOOLS, table)]
    body = p.image(0, 0, W, H, p.MEDIA + 'white.png', p.BG)
    body += p.nav_button(BACK, M - 10 + 18, 16, 'chevron-left.png', 'Action(Back)')
    body += p.label(M + 90, 32, 900, 76, 'Settings', 'wd_page', p.WHITE, 'left')
    for c, (title, rows) in enumerate((('KODI', cols[0]), ('ACCOUNTS AND TOOLS', cols[1]))):
        x = M + c * (COL_W + GAP)
        body += p.label(x + 8, HEAD_Y, COL_W, 36, title, 'wd_caption', p.GREY, 'left')
        for n, spec in enumerate(rows):
            ident = 9100 + c * 100 + n
            left = 9100 + (n if n < len(cols[0]) else len(cols[0]) - 1) if c else BACK
            right = 9200 + min(n, len(cols[1]) - 1) if not c else ident
            body += row(ident, x, FIRST_Y + n * (ROW_H + ROW_GAP), spec, left, right)
    line = note(table)
    if line:
        body += p.label(M + 8, H - 62, W - 2 * M, 36, line, 'wd_caption', p.GREY, 'left')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<window><defaultcontrol always="true">9100</defaultcontrol><controls>' + body + '</controls></window>')


def install(skin):
    landscape = Path(skin) / '1080i'
    original = landscape / WINDOW_FILE
    backup = Path(skin) / BACKUP
    if original.exists() and not backup.exists():
        backup.write_bytes(original.read_bytes())
    original.write_text(xml(), encoding='utf-8')
    return [WINDOW_FILE]
