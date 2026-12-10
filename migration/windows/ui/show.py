"""Windows-only landscape show page (a tap on a show): hero with Play / Download Season, then Episodes.

The shared page (portrait.video_nav, MyVideoNav.xml) is a phone column. Here the same controls and the same
variables sit in a wide layout: art across the top with the logo, rating line, Play Season N and Download Season N
at the left, the plot under them, then the Episodes heading with the season link and one row per episode.
The shared page is read as it is generated (nothing in it is edited): Play 9002 / Download 9003 keep the shared
actions, visibility and navigation (grafted from the generated buttons), the season link 9005 keeps its menu actions,
the lists 50 / 60 / 52 keep their content, ids and navigation and get a wide row. Everything else in the page
(generic list 51, poster grid 53, Back 9001, the bell) stays as column.py placed it.
"""
from copy import deepcopy
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
sys.path.insert(0, str(HERE))
import portrait as p

W, H = 1920, 1080
X = 120                # left edge of text and rows
HERO = 560
ROW_H = 250
THUMB = (352, 198)
NAV = ('onup', 'ondown', 'onleft', 'onright', 'onclick', 'visible')


def parse(xml):
    return ET.fromstring('<root>%s</root>' % xml)


def find(root, ident):
    for node in root.iter('control'):
        if node.get('id') == str(ident):
            return node
    raise KeyError(ident)


def graft(source, target):
    """Copy navigation, click and visibility children of a generated button onto a new one (replacing its own)."""
    for tag in NAV:
        for old in target.findall(tag):
            target.remove(old)
    for tag in NAV:
        for item in source.findall(tag):
            target.append(deepcopy(item))


def capsule(shared, ident, x, y, w, h, text, style, glyph):
    xml = p.pill_button(ident, x, y, w, h, text, [], style, glyph, '', inline=True).replace('p_btn', 'wd_action')
    group = parse(xml)[0]
    button = find(group, ident)
    graft(find(shared, ident), button)
    visible = find(shared, ident).find('visible')
    if visible is not None:                                     # the whole capsule (glyph and label) follows the shared rule
        for old in group.findall('visible'):
            group.remove(old)
        group.insert(0, deepcopy(visible))
    return group


def hero(shared):
    art = '$VAR[Portrait_Show_Art]'
    logo = '$INFO[ListItem.Art(tvshow.clearlogo)]'
    xml = (p.image(0, 0, W, HERO, art, p.WHITE, '', '>scale', background=True) +
           p.image(0, 0, W, HERO, p.MEDIA + 'white.png', '55000000') +
           p.image(0, 0, 1300, HERO, 'special://skin/extras/windows/hero_left.png') +
           p.image(0, HERO - 260, W, 260, p.MEDIA + 'hero_fade.png') +
           '<control type="image"><left>%d</left><top>120</top><width>760</width><height>200</height><aspectratio align="left" aligny="bottom">keep</aspectratio><texture>%s</texture></control>' % (X, logo) +
           p.label(X, 120, 900, 200, '$VAR[Portrait_Show_Title]', 'wd_title', p.WHITE, 'left',
                   '<aligny>bottom</aligny><wrapmultiline>true</wrapmultiline><visible>String.IsEmpty(ListItem.Art(tvshow.clearlogo))</visible>') +
           p.label(X, 336, 900, 40, '[COLOR %s]$VAR[Portrait_Show_Rating,★ ]  [/COLOR]$VAR[Portrait_Show_Year]$VAR[Portrait_Show_Genres,  ·  ]' % p.GREEN,
                   'wd_body', p.GREY, 'left'))
    group = parse('<control type="group"><width>%d</width><height>%d</height>%s</control>' % (W, HERO, xml))[0]
    group.append(capsule(shared, 9002, X, 380, 420, 124, '$VAR[Portrait_Show_Play_Label]', 'primary', p.MEDIA + 'play.png'))
    group.append(capsule(shared, 9003, X + 444, 380, 540, 124, 'Download $VAR[Portrait_Season_Short]', 'glass', p.ICONS + 'download.png'))
    return group


def season_row(shared):
    original = find(shared, 9005)
    visible = None
    for node in shared.iter('control'):
        if node.get('type') == 'group' and any(c is original for c in node.iter('control')):
            visible = node.find('visible')
    xml = ('<control type="group"><width>%d</width><height>110</height>' % W +
           p.label(X, 10, 600, 90, 'Episodes', 'wd_heading', p.WHITE, 'left', '<scroll>false</scroll>') +
           p.label(W - X - 360, 10, 300, 90, '$VAR[Portrait_Season_Short]', 'wd_button', p.ACCENT, 'right', '<scroll>false</scroll>') +
           p.icon(W - X - 44, 35, 36, 'chevron-down.png', p.ACCENT) + '</control>')
    group = ET.fromstring(xml)
    if visible is not None:
        group.insert(0, deepcopy(visible))
    button = ET.fromstring('<control type="button" id="9005"><left>%d</left><top>0</top><width>440</width><height>110</height><label></label><texturefocus colordiffuse="14FFFFFF">%swhite.png</texturefocus><texturenofocus /></control>' % (W - X - 440, p.MEDIA))
    for item in original.findall('onclick'):
        button.append(deepcopy(item))
    group.append(button)
    return group


def episode(focused):
    w = W - 2 * X
    tx = THUMB[0] + 40
    glow = (p.surface(-24, 6, w + 48, ROW_H - 12, 'round_s.png', '14FFFFFF', 26, '<visible>Control.HasFocus(60) | Control.HasFocus(52)</visible>') if focused else '')   # only while the list itself has focus
    return ('<control type="group"><left>%d</left><visible>String.IsEqual(ListItem.DBType,episode)</visible>' % X + glow +
            p.image(0, 18, THUMB[0], THUMB[1], p.MEDIA + 'white.png', p.SURFACE, diffuse=p.MEDIA + 'thumb_mask.png') +
            p.image(0, 18, THUMB[0], THUMB[1], '$VAR[Portrait_Thumb]', p.WHITE, '', '>scale', p.MEDIA + 'thumb_mask.png', background=True) +
            p.image(THUMB[0] // 2 - 34, 18 + THUMB[1] // 2 - 34, 68, 68, p.MEDIA + 'glass_72.png') +
            p.icon(THUMB[0] // 2 - 14, 18 + THUMB[1] // 2 - 16, 30, p.MEDIA + 'play.png') +
            p.episode_badges(0, 18, THUMB[0], THUMB[1]) +
            p.label(tx, 18, w - tx, 46, '$INFO[ListItem.Episode,,. ]$INFO[ListItem.Title]', 'wd_button', p.WHITE, 'left', '<scroll>false</scroll>') +
            p.label(tx, 66, w - tx, 34, '$INFO[ListItem.Duration(mins),,m]$INFO[ListItem.Premiered,  ·  ]$INFO[ListItem.Property(KodiIOS.EpisodeNote),  ·  ]', 'wd_caption', p.GREY) +
            p.label(tx, 100, w - tx, 30, '$INFO[Window(Home).Property(KodiIOS.ShowContinueLeft)]', 'wd_caption', p.ACCENT, 'left', '<visible>%s</visible>' % p.SHOW_CONTINUE) +
            p.textbox(tx, 106, w - tx - 40, 110, '$INFO[ListItem.Plot]', 'wd_caption', p.GREY) + '</control>')


def restyle_list(node):
    """A shared episode list keeps its id, content and navigation; the rows become wide."""
    for tag in ('itemlayout', 'focusedlayout'):
        for old in node.findall(tag):
            node.remove(old)
    node.find('left').text = '0'
    node.find('width').text = str(W)
    for tag, focused in (('itemlayout', False), ('focusedlayout', True)):
        layout = ET.fromstring('<%s height="%d">%s</%s>' % (tag, ROW_H, episode(focused), tag))
        node.append(layout)


def show_list(shared_page):
    """The wide replacement for the page's vertical scroller 9900 (same id, same visibility)."""
    shared = shared_page
    old = find(shared, 9900)
    lists = ET.Element('control', {'type': 'grouplist', 'id': '9900'})
    for tag, text in (('left', '-420'), ('top', '0'), ('width', str(W)), ('height', str(H)), ('orientation', 'vertical'), ('itemgap', '0'), ('usecontrolcoords', 'true')):
        ET.SubElement(lists, tag).text = text
    scroll = ET.SubElement(lists, 'scrolltime', {'tween': 'cubic', 'easing': 'out'})
    scroll.text = '300'
    lists.append(deepcopy(old.find('visible')))
    lists.append(hero(shared))
    lists.append(ET.fromstring('<control type="textbox"><left>%d</left><top>14</top><width>1100</width><height max="300">auto</height><font>wd_body</font><textcolor>%s</textcolor>'
                               '<label>$VAR[Portrait_Show_Plot]</label><autoscroll>false</autoscroll></control>' % (X, p.GREY)))
    lists.append(season_row(shared))
    for ident in (50, 60, 52):
        node = deepcopy(find(old, ident))
        if ident != 50:
            restyle_list(node)
            node.find('height').text = str(H)
        lists.append(node)
    return lists


def place(page_xml):
    """The column.py-placed MyVideoNav page with its show scroller replaced by the wide show page."""
    root = ET.fromstring(page_xml)
    column = None
    for node in root.iter('control'):
        for child in list(node):
            if child.tag == 'control' and child.get('id') == '9900':
                column, old = node, child
    if column is None:
        raise ValueError('The show scroller 9900 is missing from the generated page')
    new = show_list(column)
    for node in root.iter('control'):                      # Back sits at the page's left edge, not inside the phone column
        if node.get('type') == 'group' and any(c.get('id') == '9001' for c in node.findall('control')):
            node.find('left').text = str(72 - 420)
    column[list(column).index(old)] = new
    return ET.tostring(root, encoding='unicode')


def install(skin):
    skin = Path(skin)
    target = skin / '1080i' / 'MyVideoNav.xml'
    if not target.is_file():
        raise ValueError('Place the shared MyVideoNav page first (column.install)')
    target.write_text(place(target.read_text(encoding='utf-8')), encoding='utf-8')
    return ['MyVideoNav.xml']
