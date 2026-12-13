"""Windows-only first-run checklist "Set up Kodi" (IOSOnboarding.xml), drawn to fit a 1080-high desktop window.

The phone's page (onboarding_page.py) is a 1500 units tall column: a 216-high row for each of four steps, a note, a white button and Skip pinned to the bottom of
a 2090-high canvas. In a wide 1080-high window it landed on top of itself, and in a centred column it left black bars. This draws the same page (five rows in two groups (Recommended, Optional), ids 9100-9104, button 9200,
Skip 9201, same window properties done.N, sub.N and primary) as two panes across the whole window: the mark, title, note and buttons on the left, the four steps
in one wide card on the right.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
sys.path.insert(0, str(HERE))
import portrait as p
import status_ui as u

NAME = 'IOSOnboarding.xml'
# Recommended: Google Drive, Streaming. Optional: Trakt, Subtitles, Notifications (on the PC a Windows notice, no permission to ask for: the row sends a test notice) (owner-approved mockup docs/design/windows-accounts-subtitles-mockups.html, board 0, 2026-12-13).
# Ids 9100-9104 follow KEYS_WINDOWS in the shared onboarding_page.py: drive, alldebrid, trakt, subtitles, notify.
ROWS = (('Google Drive', 'Your media library', 'Sign in ›'),
        ('Streaming', 'AllDebrid or TorBox', 'Add ›'),
        ('Trakt', 'History and picks', 'Sign in ›'),
        ('Subtitles', 'A free key, copied once', 'Add key ›'),
        ('Notifications', 'Episodes, games and downloads', 'Try it ›'))
GROUPS = (('RECOMMENDED', 0, 2), ('OPTIONAL', 2, 5))
MARGIN = 90
LEFT_W = 640                                   # the title, note and buttons
CARD_L, CARD_W, ROW_H, TILE = 860, 970, 140, 92
HEAD_H, GROUP_GAP, TOP = 44, 40, 110
BUTTON_H, SKIP_H = 96, 64


def _tile(n, tx, ty):
    if n == 0:
        return p.image(tx, ty, TILE, TILE, p.MEDIA + 'brand_drive.png')
    if n == 2:
        return p.image(tx, ty, TILE, TILE, p.MEDIA + 'brand_trakt.png')
    tint = {1: 'FFFF9F0A', 3: 'FF5E5CE6', 4: 'FF30B0C7'}[n]
    out = p.surface(tx, ty, TILE, TILE, 'tile84.png', tint, 24)
    glyph = {1: None, 3: 'closed-captioning.png', 4: 'bell.png'}[n]
    if glyph is None:
        return out + p.image(tx + 30, ty + 24, 38, 44, p.MEDIA + 'play.png', 'FF000000')
    return out + p.icon(tx + 22, ty + 22, 48, p.ICONS + glyph, p.WHITE)


def page():
    body = p.image(0, 0, 1920, 1080, p.MEDIA + 'white.png', p.BG)
    # Left pane: the mark, the title, what this is, the no-streaming note, the main button and Skip.
    body += p.image(MARGIN, 200, 110, 109, p.MEDIA + 'kodi_k.png')
    body += p.label(MARGIN, 340, LEFT_W, 90, 'Set up Kodi', 'wd_title')
    body += p.textbox(MARGIN, 430, LEFT_W, 124, 'Two things are recommended: a place for your library and a streaming account. The rest is optional and can wait.', 'wd_body', p.GREY)
    body += p.textbox(MARGIN, 560, LEFT_W, 90, '[B]No streaming service?[/B] A P2P VPN works too. Sources start a little slower.', 'wd_body', p.GREY)
    body += p.textbox(MARGIN, 660, LEFT_W, 80, 'Windows may ask to let Kodi use the network. Choose Allow.', 'wd_caption', p.GREY)
    body += p.pill_button(9200, MARGIN, 760, LEFT_W, BUTTON_H, '$INFO[Window.Property(primary)]', [], 'primary')
    body += p.label(MARGIN, 870, LEFT_W, SKIP_H, 'Skip for now', 'wd_body', p.GREY, 'center')
    body += u.tap(p, 9201, MARGIN, 870, LEFT_W, SKIP_H)
    # Right pane: RECOMMENDED card, then OPTIONAL card.
    y = TOP
    for title, first, last in GROUPS:
        body += p.label(CARD_L + 24, y, 700, HEAD_H, title, 'wd_caption', p.GREY, 'left', '<aligny>center</aligny>')
        y += HEAD_H + 6
        body += u.card(p, CARD_L, y, CARD_W, ROW_H * (last - first))
        for n in range(first, last):
            name, sub, action = ROWS[n]
            top = y + (n - first) * ROW_H
            if n > first:
                body += p.image(CARD_L + 40, top, CARD_W - 80, 2, p.MEDIA + 'white.png', '1FEBEBF5')
            tx, ty = CARD_L + 32, top + (ROW_H - TILE) // 2
            body += _tile(n, tx, ty)
            text_x, action_x = tx + TILE + 28, CARD_L + CARD_W - 40 - 260
            body += p.label(text_x, top + 26, 520, 46, '[B]' + name + '[/B]', 'wd_page')
            body += p.label(text_x, top + 76, 520, 38, sub, 'wd_body', p.GREY, 'left', '<visible>!String.IsEqual(Window.Property(sub.%d),true)</visible>' % n)
            body += p.label(text_x, top + 76, 520, 38, 'Signed in, but needs a subscription', 'wd_body', p.GREY, 'left',
                            '<visible>String.IsEqual(Window.Property(sub.%d),true)</visible>' % n)
            for text, color, visible in ((action, p.ACCENT, '!String.IsEqual(Window.Property(done.%d),true) + !String.IsEqual(Window.Property(sub.%d),true)' % (n, n)),
                                         ('Subscribe ›', p.ACCENT, 'String.IsEqual(Window.Property(sub.%d),true)' % n),
                                         ('\u2713', p.GREEN, 'String.IsEqual(Window.Property(done.%d),true)' % n)):
                body += p.label(action_x, top + (ROW_H - 50) // 2, 260, 50, '[B]%s[/B]' % text, 'wd_heading', color, 'right', '<visible>%s</visible>' % visible)
            body += u.tap(p, 9100 + n, CARD_L, top, CARD_W, ROW_H)
        y += ROW_H * (last - first) + GROUP_GAP
    return ('<?xml version="1.0" encoding="UTF-8"?><!-- Kodi-iOS player controls: approved first-run checklist, desktop (wide) -->'
            '<window type="dialog"><defaultcontrol always="true">9100</defaultcontrol><controls>' + body + '</controls></window>')


ORDER = (9100, 9101, 9102, 9103, 9104, 9200, 9201)


def navigate(xml):
    """Up and Down walk the five steps, and the main button and Skip; Left from a step goes to the main button, Right from either button to the first step."""
    import xml.etree.ElementTree as ET
    steps, buttons = ORDER[:5], ORDER[5:]
    root = ET.fromstring(xml)
    for node in root.iter('control'):
        ident = node.get('id')
        if not (ident and ident.isdigit() and int(ident) in ORDER):
            continue
        ident = int(ident)
        group = steps if ident in steps else buttons
        at = group.index(ident)
        wanted = {'onup': group[at - 1] if at else None, 'ondown': group[at + 1] if at + 1 < len(group) else None,
                  'onleft': 9200 if ident in steps else None, 'onright': 9100 if ident in buttons else None}
        for tag, target in wanted.items():
            if target and node.find(tag) is None:
                ET.SubElement(node, tag).text = str(target)
    return ET.tostring(root, encoding='unicode')


def install(skin):
    text = navigate(page())
    text = '<?xml version="1.0" encoding="UTF-8"?>\n' + text if not text.startswith('<?xml') else text
    target = Path(skin) / '1080i' / NAME
    if target.is_file() and target.read_text(encoding='utf-8') == text:
        return []
    target.write_text(text, encoding='utf-8')
    return [NAME]
