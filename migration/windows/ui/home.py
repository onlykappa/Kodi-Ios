"""Windows-only landscape Home adapter over the existing Kodi/Fuse skin.

Imports shared palette, glyphs and capsule/image helpers unchanged. Does not run
or modify the iOS generator. Metadata paths remain shared backend contracts.
"""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import portrait as p

# Desktop coordinates: the portrait typography is about twice as dense in its
# safe-area canvas. These Inter sizes retain hierarchy on a 1920x1080 canvas.
FONTS = [('wd_title', 'Inter-Bold.ttf', 64), ('wd_heading', 'Inter-Bold.ttf', 34),
         ('wd_body', 'Inter-Regular.ttf', 26), ('wd_button', 'Inter-Bold.ttf', 26),
         ('wd_caption', 'Inter-Regular.ttf', 22),
         ('wd_action', 'Inter-Bold.ttf', 32), ('wd_page', 'Inter-Bold.ttf', 46)]


def label(x, y, w, h, text, font='wd_body', color=p.WHITE, extra=''):
    return p.label(x, y, w, h, text, font, color, 'left', extra)


def button(ident, x, y, w, text, action, primary=False, extra='', glyph=''):
    value = p.pill_button(ident, x, y, w, 72, text, [('', action)], 'primary' if primary else 'glass', extra=extra, glyph=glyph, inline=bool(glyph))
    # Same shared capsule; add desktop focus feedback without changing iOS.
    return value.replace('p_btn', 'wd_button').replace('</control></control>',
        '<animation effect="fade" start="100" end="75" time="100" condition="Control.HasFocus(%d)">Conditional</animation></control></control>' % ident)


def content(ident, x, y, width, height, source, item_w, item_h, item, up, down):
    return ('<control type="panel" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
        '<orientation>horizontal</orientation><onup>%d</onup><ondown>%d</ondown>'
        '<scrolltime tween="cubic" easing="out">220</scrolltime>'
        '<itemlayout width="%d" height="%d">%s</itemlayout>'
        '<focusedlayout width="%d" height="%d">%s</focusedlayout>'
        '<content target="videos">%s</content></control>') % (
        ident, x, y, width, height, up, down, item_w, item_h, item(False), item_w, item_h, item(True), p.e(source))


def card(focused=False):
    art = '$INFO[ListItem.Art(landscape)]'
    xml = p.surface(0, 0, 320, 292, 'round_s.png', p.SURFACE, 16)
    xml += p.image(0, 0, 320, 180, art, extra='', aspect='>scale', diffuse=p.MEDIA + 'card_mask.png', background=True)
    xml += label(18, 188, 284, 30, '$INFO[ListItem.Year]', 'wd_caption', p.GREY)
    xml += p.textbox(18, 219, 284, 66, '$INFO[ListItem.Label]', 'wd_button')      # whole title on two lines, never cut to "..."
    xml += ('<control type="progress"><left>12</left><top>168</top><width>296</width><height>5</height>'
            '<info>ListItem.PercentPlayed</info><texturebg colordiffuse="59FFFFFF">%swhite.png</texturebg>'
            '<midtexture colordiffuse="FFFFFFFF">%swhite.png</midtexture></control>') % (p.MEDIA, p.MEDIA)
    if focused:
        xml += p.image(0, 0, 320, 292, p.MEDIA + 'white.png', p.ACCENT,
            extra='<animation effect="fade" start="15" end="15" time="0">Focus</animation>', diffuse=p.MEDIA + 'card_mask.png')
    return xml


def poster(focused=False):
    xml = p.image(0, 0, 232, 348, '$INFO[ListItem.Art(poster)]', aspect='>scale', diffuse=p.MEDIA + 'poster_mask.png', background=True)
    xml += p.textbox(0, 359, 232, 84, '$INFO[ListItem.Label]', 'wd_caption')     # a list draws a label on one line: a textbox wraps, so no "..."
    if focused:
        xml += p.image(0, 0, 232, 348, p.MEDIA + 'white.png', '22FFFFFF', diffuse=p.MEDIA + 'poster_mask.png')
    return xml


def home_xml(fixture=False):
    preview = 'plugin://plugin.video.kodi.windows.preview/?row='
    hero_path = preview + 'hero' if fixture else 'plugin://plugin.video.themoviedb.helper/?info=trending_week&tmdb_type=movie'
    continue_path = preview + 'continue' if fixture else p.CONTINUE + 'all' + p.CONTINUE_STAMP
    popular_path = preview + 'popular' if fixture else 'plugin://plugin.video.themoviedb.helper/?info=popular&tmdb_type=movie'
    info = 'Container(4000).ListItem'
    # Continue Watching is empty until something has been watched: its row (and the gap it left) goes, and Down skips it.
    has_continue = 'Integer.IsGreater(Container(5001).NumItems,0)'
    down = '<ondown condition="%s">5001</ondown><ondown>5002</ondown>' % has_continue
    art = p.image(0, 0, 1920, 440, '$INFO[%s.Art(fanart)]' % info, aspect='>scale', background=True)
    art += p.image(0, 0, 1920, 440, p.MEDIA + 'white.png', '45000000')
    art += p.image(0, 0, 1250, 440, 'special://skin/extras/windows/hero_left.png')
    art += p.image(0, 230, 1920, 210, p.MEDIA + 'hero_fade.png')
    ready = '<visible>Integer.IsGreater(Container(4000).NumItems,0)</visible>'
    empty = '<visible>Integer.IsEqual(Container(4000).NumItems,0)</visible>'
    hero = ('<control type="group"><height>440</height>' + art +
        content(4000, -4, -4, 1, 1, hero_path, 1, 1, lambda focused: '', 101, 4001) +
        label(72, 48, 820, 90, '$INFO[%s.Label]' % info, 'wd_title', extra=ready) +
        label(74, 146, 800, 42, '$INFO[%s.Genre]$INFO[%s.Year,  ·  ]$INFO[%s.MPAA,  ·  ]' % (info, info, info), color=p.GREY, extra=ready) +
        '<control type="group"><visible>%s</visible>%s</control>' % (ready[len('<visible>'):-len('</visible>')], p.textbox(74, 207, 900, 100, '$INFO[%s.Plot]' % info, 'wd_body', p.GREY)) +
        button(4001, 72, 325, 240, 'Play', 'PlayMedia($ESCINFO[%s.FileNameAndPath])' % info, True, ready + '<onup>101</onup><onright>4002</onright>' + down, glyph=p.MEDIA+'play.png') +
        button(4002, 330, 325, 240, 'Info', 'SetFocus(4000)', extra=ready + '<onclick>Action(Info)</onclick><onup>101</onup><onleft>4001</onleft>' + down, glyph='circle-info.png') +
        label(72, 90, 820, 90, 'Find something to watch', 'wd_heading', extra=empty) +
        label(72, 190, 820, 70, 'Browse Movies or TV to explore titles.', color=p.GREY, extra=empty) + '</control>')
    tv_path = preview + 'popular' if fixture else 'plugin://plugin.video.themoviedb.helper/?info=popular&tmdb_type=tv'
    rows = '<control type="group"><height>367</height><visible>%s</visible>' % has_continue + label(72, 12, 1200, 54, 'Continue Watching', 'wd_heading')
    rows += content(5001, 72, 75, 1776, 292, continue_path, 344, 292, card, 4001, 5002) + '</control>'
    rows += '<control type="group"><height>520</height>' + label(72, 12, 1200, 54, 'Popular Movies', 'wd_heading')
    rows += content(5002, 72, 75, 1776, 445, popular_path, 256, 445, poster, 5001, 5003).replace(
        '<onup>5001</onup>', '<onup condition="%s">5001</onup><onup>4001</onup>' % has_continue) + '</control>'
    rows += '<control type="group"><height>520</height>' + label(72, 12, 1200, 54, 'Popular TV Shows', 'wd_heading')
    rows += content(5003, 72, 75, 1776, 445, tv_path, 256, 445, poster, 5002, 101) + '</control>'
    # Reuse existing shared navigation contracts. The adapter owns Home; further
    # landscape pages retain the shared content routes until separately adapted.
    # The tab pill follows the phone's tab switches: Live only with a playlist (Portrait.HasLive), Movies / Live / TV also off with their
    # Settings > Tabs switch (Portrait.TabOff.<key>). The tabs sit in a horizontal grouplist so hidden ones leave no gap, and the pill is drawn
    # at the width of the tabs that are shown (one pill per combination, only the matching one visible).
    actions = {
        'home': 'SetFocus(4001)',
        'movies': 'ActivateWindow(Videos,plugin://plugin.video.themoviedb.helper/?info=popular&tmdb_type=movie,return)',
        'tv': 'ActivateWindow(Videos,plugin://plugin.video.themoviedb.helper/?info=popular&tmdb_type=tv,return)',
        'live': 'RunScript(service.kodi.ios.bootstrap,live)',
        'library': 'ActivateWindow(1103)',
        'search': 'ActivateWindow(1105)'}
    on = {'movies': '!Skin.HasSetting(Portrait.TabOff.movies)', 'tv': '!Skin.HasSetting(Portrait.TabOff.tv)',
          'live': '[Skin.HasSetting(Portrait.HasLive) + !Skin.HasSetting(Portrait.TabOff.live)]'}
    nav = ''
    for flags in range(8):
        shown = [key for bit, key in enumerate(('movies', 'tv', 'live')) if flags >> bit & 1]
        off = {'movies': on['movies'][1:], 'tv': on['tv'][1:], 'live': '!' + on['live']}
        cond = ' + '.join(on[key] if key in shown else off[key] for key in ('movies', 'tv', 'live'))
        width = (3 + len(shown)) * 154 + (2 + len(shown)) * 12 + 36
        nav += p.surface(410, 18, width, 88, 'glass_96.png', border=44, extra='<visible>%s</visible>' % cond)
    tabs = ''
    for index, (key, title, glyph) in enumerate(p.ios_tabs.ALL):
        ident = 101 + index
        tab = ET.fromstring(button(ident, 0, 0, 154, title, actions[key], False,
            '<ondown>4001</ondown>' + ('<visible>%s</visible>' % on[key] if key in on else '')))
        for control in tab.findall('.//control[@type="button"]'):
            control.find('texturenofocus').text = ''
            control.find('texturefocus').set('colordiffuse', p.SURFACE2)
            control.find('textcolor').text = p.ACCENT if key == 'home' else p.WHITE
        tabs += ET.tostring(tab, encoding='unicode')
    nav += '<control type="grouplist"><left>428</left><top>26</top><width>1000</width><height>72</height><orientation>horizontal</orientation><itemgap>12</itemgap>%s</control>' % tabs
    header = label(72, 25, 300, 70, 'Home', 'wd_heading') + nav
    header += p.circle_button(120, 1644, 26, 72, 'bell.png', p.NOTICES, '<onleft>106</onleft><onright>121</onright><ondown>4001</ondown>').replace('p_btn', 'wd_button')
    header += p.circle_button(121, 1740, 26, 72, 'user.png', 'RunScript(service.kodi.ios.bootstrap,accounts_page)', '<onleft>120</onleft><ondown>4001</ondown>').replace('p_btn', 'wd_button')
    body = p.image(0, 0, 1920, 1080, p.MEDIA + 'white.png', p.BG)
    body += '<control type="grouplist" id="9000"><left>0</left><top>120</top><width>1920</width><height>960</height><orientation>vertical</orientation><itemgap>20</itemgap><scrolltime>250</scrolltime>' + hero + rows + '</control>'
    body += p.image(0, 0, 1920, 120, p.MEDIA + 'white.png', p.BG) + header
    return '<window><defaultcontrol always="true">4001</defaultcontrol><controls>' + body + '</controls></window>'


def install(skin, fixture=False):
    skin = Path(skin)
    if not (skin / 'extras/portrait/white.png').exists():
        raise ValueError('Stage existing generated application assets first')
    target = skin / '1080i'
    fonts = ET.parse(target / 'Font.xml')
    for fontset in fonts.getroot().findall('fontset'):
        for old in list(fontset.findall('font')):
            if (old.findtext('name') or '').startswith('wd_'):
                fontset.remove(old)
        for name, filename, size in FONTS:
            font = ET.SubElement(fontset, 'font')
            for key, value in [('name', name), ('filename', filename), ('size', str(size))]:
                ET.SubElement(font, key).text = value
    fonts.write(target / 'Font.xml', encoding='utf-8', xml_declaration=True)
    xml = home_xml(fixture)
    ET.fromstring(xml)
    original = skin / 'windows-original-Home.xml'
    if not original.exists():
        original.write_bytes((target / 'Home.xml').read_bytes())
    (target / 'Home.xml').write_text(xml)
    # Fuse's separate top-menu overlay otherwise draws a second navigation bar
    # over the Windows Home. Disable only that overlay on Home in this skin copy.
    overlay_path = target / 'Custom_1182_Dialog_Topmenu_Overlay.xml'
    if overlay_path.exists():
        overlay = ET.parse(overlay_path)
        visible = overlay.getroot().find('visible')
        if visible is not None and '!Window.IsVisible(Home)' not in (visible.text or ''):
            visible.text = '[%s] + !Window.IsVisible(Home)' % visible.text
            overlay.write(overlay_path, encoding='utf-8', xml_declaration=True)
    assets = skin / 'extras/windows'
    assets.mkdir(exist_ok=True)
    # Same shared PNG helper, a horizontal form of the hero's existing black fade.
    (assets / 'hero_left.png').write_bytes(p.png(256, 32, lambda x, y: (0, 0, 0, int(255 * (1 - x / 255) ** .45))))
