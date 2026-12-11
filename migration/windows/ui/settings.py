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
ROW_H, ROW_GAP = 92, 10
LIST_Y = 124
TILE = 64
BACK = 9001
BOOT = 'RunScript(service.kodi.ios.bootstrap,%s)'
BLUE, GREEN, ORANGE, PURPLE, TEAL, SILVER, RED = 'FF0A84FF', 'FF30D158', 'FFFF9F0A', 'FFBF5AF2', 'FF64D2FF', 'FFAEAEB2', 'FFFF453A'

# (label, one grey line, action, glyph, tint, capability that must be supported or limited)
KODI = [
    # First: the master profile and the others (owner: the master profile at the top so services and such can be adjusted). The page is the shared one, drawn wide by profilespage.py.
    ('Accounts', 'Sign in to AllDebrid, Trakt, Google Drive and providers', BOOT % 'accounts_page', 'circle-user.png', GREEN, ''),
    ('Profiles', 'Master profile, login screen and other profiles', BOOT % 'profiles_page', 'user.png', BLUE, ''),
    ('Skin', 'Menus, looks and details', 'ActivateWindow(skinsettings)', 'paintbrush.png', PURPLE, ''),
    ('Interface', 'Language, regional, screensaver', 'ActivateWindow(interfacesettings)', 'palette.png', BLUE, ''),
    ('Player', 'Playback, subtitles', 'ActivateWindow(playersettings)', 'circle-play.png', GREEN, ''),
    ('Media', 'Library and metadata', 'ActivateWindow(mediasettings)', 'film.png', ORANGE, ''),
    ('Providers', 'Where sources come from', BOOT % 'providers_page', 'tower-broadcast.png', TEAL, ''),
    ('Library status', 'What is ready, waiting or paused', BOOT % 'library_status', 'file-waveform.png', PURPLE, ''),
    ('AI Upscale', 'Sharper new downloads', BOOT % 'upscale_settings', 'wand-magic-sparkles.png', PURPLE, 'preparation_conversion'),
    ('System', 'Display, audio, input, internet', 'ActivateWindow(systemsettings)', 'gear.png', SILVER, ''),
    ('Services', 'Control, UPnP, weather', 'ActivateWindow(servicesettings)', 'sitemap.png', TEAL, ''),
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


def row(ident, spec):
    """One full-width row: a tile, the name, one grey line and a chevron. Placed by the column (grouplist) it sits in."""
    label, sub, action, glyph, tint, _ = spec
    h = ROW_H
    body = ('<control type="button" id="%d"><left>0</left><top>0</top><width>%d</width><height>%d</height><label></label>'
            '<texturenofocus border="36" colordiffuse="FF1C1C1E">%sglass_72.png</texturenofocus>'
            '<texturefocus border="36" colordiffuse="FF505054">%sglass_72.png</texturefocus>'
            '<onclick>%s</onclick></control>'
            % (ident, ROW_W, h, p.MEDIA, p.MEDIA, sx.escape(action)))
    body += p.surface(20, (h - TILE) // 2, TILE, TILE, 'tile84.png', 'FF000000', 24)
    body += p.icon(20 + 14, (h - TILE) // 2 + 14, TILE - 28, glyph, tint)
    body += p.label(112, 14, ROW_W - 200, 38, '[B]%s[/B]' % label, 'wd_button', p.WHITE, 'left', '<scroll>false</scroll>')
    body += p.label(112, 52, ROW_W - 200, 30, sub, 'wd_caption', p.GREY, 'left', '<scroll>false</scroll>')
    body += p.icon(ROW_W - 64, (h - 28) // 2, 28, 'chevron-right.png', p.GREY)
    return '<control type="group"><width>%d</width><height>%d</height>%s</control>' % (ROW_W, h, body)


def xml(table=None):
    """One column, margin to margin, that scrolls: KODI, then ACCOUNTS AND TOOLS, then the line about what Windows leaves out."""
    sections = (('KODI', supported(KODI, table)), ('ACCOUNTS AND TOOLS', supported(TOOLS, table)))
    body = p.image(0, 0, W, H, p.MEDIA + 'white.png', p.BG)
    items = ''
    n = 0
    for title, rows in sections:
        items += '<control type="label"><left>8</left><width>%d</width><height>56</height><aligny>bottom</aligny><font>wd_caption</font><textcolor>%s</textcolor><label>%s</label></control>' % (ROW_W, p.GREY, title)
        for spec in rows:
            items += row(9100 + n, spec)
            n += 1
    line = note(table)
    if line:
        items += '<control type="label"><left>8</left><width>%d</width><height>72</height><aligny>center</aligny><font>wd_caption</font><textcolor>%s</textcolor><label>%s</label></control>' % (ROW_W, p.GREY, line)
    body += ('<control type="grouplist" id="9050"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><orientation>vertical</orientation>'
             '<itemgap>%d</itemgap><usecontrolcoords>true</usecontrolcoords><onup>%d</onup><scrolltime>200</scrolltime>%s</control>'
             % (M, LIST_Y, ROW_W, H - LIST_Y, ROW_GAP, BACK, items))
    body += p.image(0, 0, W, LIST_Y, p.MEDIA + 'white.png', p.BG)
    body += p.nav_button(BACK, M - 10 + 18, 16, 'chevron-left.png', 'Action(Back)', '<ondown>9100</ondown>')
    body += p.label(M + 90, 32, 900, 76, 'Settings', 'wd_page', p.WHITE, 'left')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<window><defaultcontrol always="true">9100</defaultcontrol><controls>' + body + '</controls></window>')


def install(skin):
    landscape = Path(skin) / '1080i'
    original = landscape / WINDOW_FILE
    backup = Path(skin) / BACKUP
    if original.exists() and not backup.exists():
        backup.write_bytes(original.read_bytes())
    original.write_text(xml(), encoding='utf-8')
    return [WINDOW_FILE]
