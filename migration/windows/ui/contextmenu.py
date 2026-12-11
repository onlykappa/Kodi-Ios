"""Windows-only placement of the phone's long-press menu (approved board 07, docs/design/fuse-windows-mockups.html).

The phone draws the menu on a 1080 x 2090 screen: the page dims, the pressed item is lifted as a card and a rounded menu
(name on the left, glyph on the right, hairlines, destructive rows in red) opens under it. On the PC the same window was
Fuse's stock 17-item box, which is not the approved design. The phone's window is placed, unchanged, as one centred
column scaled to the screen height; the dim and a click outside the menu cover the whole screen. Control ids, variables,
actions and the rows Kodi fills (list 996, button 1000) stay the shared window's, so nothing that opens or reads it changes.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

CANVAS = (1920, 1080)
PORTRAIT = (1080, 2090)
PAGE = 'DialogContextMenu.xml'
MEDIA = 'special://skin/extras/portrait/'
BACKDROP = '9099'


def wrap(xml):
    root = ET.fromstring(xml)
    controls = root.find('controls')
    if controls is None:
        raise ValueError('Window has no controls')
    kids = list(controls)
    backdrop = next((c for c in kids if c.get('id') == BACKDROP), None)
    if backdrop is None:
        raise ValueError('The phone menu has no backdrop button')
    scale = CANVAS[1] / float(PORTRAIT[1])
    column = ET.Element('control', {'type': 'group'})
    for tag, value in (('left', (CANVAS[0] - PORTRAIT[0]) // 2), ('top', 0), ('width', PORTRAIT[0]), ('height', PORTRAIT[1])):
        ET.SubElement(column, tag).text = str(value)
    ET.SubElement(column, 'animation', {'effect': 'zoom', 'start': '%.2f' % (scale * 100), 'end': '%.2f' % (scale * 100),
                                        'time': '0', 'center': '%d,0' % (CANVAS[0] // 2), 'condition': 'true'}).text = 'Conditional'
    for node in kids:
        if node.get('id') == BACKDROP or (node.get('type') == 'image' and node.findtext('width') == str(PORTRAIT[0])
                                          and node.findtext('height') == str(PORTRAIT[1])):
            continue                                              # the phone-sized dim and backdrop are redrawn at screen size
        controls.remove(node)
        column.append(node)
    for node in kids:
        if node in list(controls):
            controls.remove(node)
    dim = ET.fromstring('<control type="image"><left>0</left><top>0</top><width>%d</width><height>%d</height>'
                        '<texture colordiffuse="99000000">%swhite.png</texture>'
                        '<animation effect="fade" start="0" end="100" time="200">WindowOpen</animation></control>' % (CANVAS[0], CANVAS[1], MEDIA))
    scrim = ET.fromstring('<control type="button" id="%s"><left>0</left><top>0</top><width>%d</width><height>%d</height>'
                          '<texturefocus /><texturenofocus /><onclick>Dialog.Close(contextmenu)</onclick>'
                          '<onfocus>SetFocus(996)</onfocus></control>' % (BACKDROP, CANVAS[0], CANVAS[1]))
    controls.extend([dim, scrim, column])
    return ET.tostring(root, encoding='unicode')


def install(skin):
    skin = Path(skin)
    source, landscape = skin / 'portrait' / PAGE, skin / '1080i'
    if not source.is_file() or not landscape.is_dir():
        raise ValueError('Stage the generated application skin first')
    (landscape / PAGE).write_text(wrap(source.read_text(encoding='utf-8')), encoding='utf-8')
    return [PAGE]
