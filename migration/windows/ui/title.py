"""Windows-only landscape title details (the page opened by a click on a movie or show).

Replaces Fuse's stock Video info dialog in this skin copy only. Keeps the shared page's contract: Play is control 8,
Episodes (shows) 9010, Close 9001, and the Info Page rows are the lists 5101+ filled from the shared
Portrait_Info_* variables (copied into a Windows include, because landscape does not read the portrait includes).
Reuses portrait.py tokens and helpers and home.py's desktop fonts. No new colour, radius or button style.
"""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
sys.path.insert(0, str(HERE))
import portrait as p
import home

W, H = 1920, 1080
LEFT, COLUMN = 72, 780
TOP = 300            # the art leads: the text block starts below the top third, as the phone page's logo sits low on its art
ROW_H = 330          # title line + poster/thumb + two text lines
CARD = (150, 225)    # cast and similar posters; trailers are landscape thumbs below


def meta():
    green = '[COLOR %s]$INFO[ListItem.Rating,★ ,  ][/COLOR]' % p.GREEN
    return green + '$INFO[ListItem.Year]$INFO[ListItem.Genre,  ·  ]$INFO[ListItem.Duration(mins),  ·  ,m]$INFO[ListItem.MPAA,  ·  ]'


def row(n, key, title, landscape, up='', down=''):
    ident = p.INFO_ID + n
    w, h = (320, 180) if landscape else CARD
    mask = 'thumb_mask.png' if landscape else 'poster_mask.png'
    art = 'thumb' if landscape else 'poster'

    def item(focused):
        zoom = '<animation effect="zoom" start="100" end="104" time="160" center="auto">Focus</animation>' if focused else ''
        return ('<control type="group"><left>0</left><top>8</top>%s' % zoom +
                p.image(0, 0, w, h, p.MEDIA + 'white.png', p.SURFACE, diffuse=p.MEDIA + mask) +
                p.image(0, 0, w, h, '$INFO[ListItem.Art(%s)]' % art, p.WHITE, '', '>scale', p.MEDIA + mask, background=True) +
                ('' if landscape else p.image(0, 0, w, h, '$INFO[ListItem.Art(thumb)]', p.WHITE,
                                              '<visible>String.IsEmpty(ListItem.Art(poster))</visible>', '>scale', p.MEDIA + mask, background=True)) +
                home.label(0, h + 8, w, 32, '$INFO[ListItem.Label]', 'wd_caption', p.WHITE, '<wrapmultiline>true</wrapmultiline><aligny>top</aligny>').replace('<height>32</height>', '<height>64</height>') +
                '</control>')
    shown = 'Integer.IsGreater(Container(%d).NumItems,0) | Container(%d).IsUpdating' % (ident, ident)
    gap = 24
    rows_h = h + 8 + 64 + 8
    return ('<control type="group"><visible>%s</visible><height>%d</height>' % (shown, 54 + rows_h) +
            home.label(LEFT, 0, 1200, 46, title, 'wd_heading', p.WHITE) +
            ('<control type="list" id="%d"><left>%d</left><top>54</top><width>%d</width><height>%d</height><orientation>horizontal</orientation>'
             '%s<scrolltime tween="cubic" easing="out">300</scrolltime>'
             '<itemlayout width="%d" height="%d">%s</itemlayout><focusedlayout width="%d" height="%d">%s</focusedlayout>'
             '<content target="videos">$VAR[Portrait_Info_%s]</content></control>') % (
                 ident, LEFT, W - LEFT, rows_h, up + down, w + gap, rows_h, item(False), w + gap, rows_h, item(True), key) +
            '</control>')


def _toward(tag, order, end):
    """The first of these rows that has something in it, else `end`: a row with nothing in it is hidden and skipped."""
    nodes = ''.join('<%s condition="Integer.IsGreater(Container(%d).NumItems,0)">%d</%s>' % (tag, i, i, tag) for i in order)
    return nodes + (end if isinstance(end, str) else '<%s>%d</%s>' % (tag, end, tag) if end else '')


def info_xml(original=''):
    # The column is a vertical grouplist, which does not walk down to a row list by itself (rig, review 2026-12-10: Down from Play did nothing, the
    # cast row could not be reached from the keyboard), so every row names the row above and below it, and Play / Episodes name the first row.
    ids = [p.INFO_ID + n for n in range(len(p.INFO_ROWS))]
    back = '<onup condition="String.IsEqual(ListItem.DBType,tvshow)">9010</onup><onup>8</onup>'   # a show has Episodes where a movie has Play
    rows = ''.join(row(n, key, title, land, _toward('onup', ids[:n][::-1], back), _toward('ondown', ids[n + 1:], 0))
                   for n, (key, title, _, _, _, land) in enumerate(p.INFO_ROWS))
    first = _toward('ondown', ids, 0)
    art = p.image(0, 0, W, H, '$INFO[ListItem.Art(fanart)]', p.WHITE, '', '>scale', background=True)
    art += p.image(0, 0, 1250, H, 'special://skin/extras/windows/hero_left.png')
    art += p.image(0, 0, 1000, H, 'special://skin/extras/windows/hero_left.png')   # a second pass keeps the text column readable over bright art
    art += p.image(0, 520, W, 560, p.MEDIA + 'hero_fade.png')
    close = p.circle_button(9001, LEFT, 26, 72, 'xmark.png', 'Close', '<ondown>8</ondown>').replace('p_btn', 'wd_button')
    # One vertical list: a long title or plot pushes the controls below it down instead of overlapping them, and the
    # whole column scrolls with the wheel. Kodi sizes a textbox with <height>auto</height>.
    auto = lambda ident, font, colour, text, visible='', maximum='': (
        '<control type="textbox"%s><left>%d</left><width>%d</width><height%s>auto</height><font>%s</font><textcolor>%s</textcolor>'
        '<label>%s</label>%s</control>' % (ident, LEFT, COLUMN, maximum, font, colour, p.e(text), visible))
    logo = ('<control type="image"><left>%d</left><width>760</width><height>200</height>'
            '<aspectratio aligny="bottom" align="left">keep</aspectratio><texture>$INFO[ListItem.Art(clearlogo)]</texture>'
            '<visible>!String.IsEmpty(ListItem.Art(clearlogo))</visible></control>' % LEFT)
    title = auto('', 'wd_title', p.WHITE, '$INFO[ListItem.Title]', '<visible>String.IsEmpty(ListItem.Art(clearlogo))</visible>', ' max="330"')
    meta_line = home.label(LEFT, 0, COLUMN, 40, meta(), 'wd_body', p.GREY)
    # Home's capsule, same sizes: one primary action per view.
    play = home.button(8, LEFT, 0, 240, 'Play', 'PlayMedia($ESCINFO[ListItem.FileNameAndPath])', True, '<onup>9001</onup>' + first, glyph=p.MEDIA + 'play.png')
    episodes = home.button(9010, LEFT, 0, 240, 'Episodes', 'ActivateWindow(Videos,$ESCINFO[ListItem.FolderPath],return)', True, '<onup>9001</onup>' + first, glyph='tv.png')
    actions = ('<control type="group"><height>72</height><visible>!String.IsEqual(ListItem.DBType,tvshow)</visible>%s</control>'
               '<control type="group"><height>72</height><visible>String.IsEqual(ListItem.DBType,tvshow)</visible>%s</control>') % (play, episodes)
    plot = auto(' id="4"', 'wd_body', p.GREY, '$INFO[ListItem.Plot]')
    director = home.label(LEFT, 0, COLUMN, 40, '$INFO[ListItem.Director,Director: ]', 'wd_caption', p.GREY)
    column = ('<control type="grouplist" id="5100"><left>0</left><top>%d</top><width>%d</width><bottom>0</bottom>'
              '<orientation>vertical</orientation><itemgap>18</itemgap><usecontrolcoords>true</usecontrolcoords>'
              '<scrolltime tween="cubic" easing="out">250</scrolltime>%s%s%s%s%s%s%s<control type="image"><height>120</height><texture /></control></control>') % (
                  TOP, W, logo, title, meta_line, actions, plot, director, rows)
    body = ('<controls>' + p.image(0, 0, W, H, p.MEDIA + 'white.png', p.BG) + art + column + close + '</controls>')
    # Movies have no title page (owner, 2026-12-11): any way in (search, library, a link) hands off to "How would you like to get it?" and closes. Only shows
    # keep this page, for their episodes.
    movie = '<onload condition="String.IsEqual(ListItem.DBType,movie)">PlayMedia($ESCINFO[ListItem.FileNameAndPath])</onload><onload condition="String.IsEqual(ListItem.DBType,movie)">Close</onload>'
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- Windows desktop title details -->\n<window><defaultcontrol always="true">8</defaultcontrol>' + movie +
           '<animation effect="fade" start="0" end="100" time="180" tween="sine" easing="out">WindowOpen</animation>'
           '<animation effect="fade" start="100" end="0" time="120" tween="sine" easing="in">WindowClose</animation>' + body + '</window>')
    ET.fromstring(xml)
    return xml


def variables_include():
    """The shared Info Page variables, which only the portrait includes carry."""
    return '<?xml version="1.0" encoding="UTF-8"?>\n<includes>%s</includes>\n' % p.info_variables()


def install(skin):
    skin = Path(skin)
    target = skin / '1080i'
    original = target / 'DialogVideoInfo.xml'
    backup = skin / 'windows-original-DialogVideoInfo.xml'
    if original.exists() and not backup.exists():
        backup.write_bytes(original.read_bytes())
    (target / 'DialogVideoInfo.xml').write_text(info_xml(), encoding='utf-8')
    (target / 'Includes_Windows.xml').write_text(variables_include(), encoding='utf-8')
    includes = ET.parse(target / 'Includes.xml')
    root = includes.getroot()
    if not any(n.tag == 'include' and n.get('file') == 'Includes_Windows.xml' for n in root):
        root.insert(0, ET.Element('include', {'file': 'Includes_Windows.xml'}))
        includes.write(target / 'Includes.xml', encoding='utf-8', xml_declaration=True)
    return ['DialogVideoInfo.xml', 'Includes_Windows.xml']
