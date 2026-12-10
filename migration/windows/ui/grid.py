"""Windows-only desktop poster grid for the shared MyVideoNav page (Movies, TV, Library, search results).

The shared page draws its movie / TV grid (panel 53) three posters wide for a phone. On the desktop canvas it is a seven-wide grid of
the same poster items (every shared indicator, label and visible condition kept, sizes scaled to 3/4) with the title under each
poster in the desktop font (a whole title on up to three lines, never "..."), the heading in the desktop title font at the left edge,
and the refresh and bell buttons at the right edge. Runs after show.place on the column-placed page; ids and actions are untouched.
"""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
COLUMN = 420            # column.py's left edge of the centred page group
SCALE = 0.75
SIDE = 72
CANVAS = 1920
POSTER = (231, 346)
ITEM = (248, 440)
TOP = 190
BAR_CENTRE = 70         # the back arrow and the heading share this line on every desktop page


def scaled(node):
    for tag in ('left', 'top', 'width', 'height'):
        for child in node.iter(tag):
            if child.text and child.text.lstrip('-').isdigit():
                child.text = str(int(round(int(child.text) * SCALE)))


def restyle_layout(layout, title):
    for control in layout.findall('control'):
        scaled(control)
    for font in layout.iter('font'):
        if font.text == 'p_foot_b':
            font.text = 'wd_caption'
    layout.set('width', str(ITEM[0]))
    layout.set('height', str(ITEM[1]))
    layout.append(ET.fromstring(
        '<control type="textbox"><left>0</left><top>%d</top><width>%d</width><height>84</height><font>wd_caption</font>'
        '<textcolor>FFFFFFFF</textcolor><label>%s</label><autoscroll>false</autoscroll></control>' % (POSTER[1] + 8, POSTER[0], title)))


def place(page_xml):
    root = ET.fromstring(page_xml)
    for node in root.iter('control'):
        kind, ident = node.get('type'), node.get('id')
        if kind == 'panel' and ident == '53':
            node.find('left').text = str(SIDE - COLUMN)
            node.find('top').text = str(TOP)
            node.find('width').text = str(CANVAS - 2 * SIDE)
            for name in ('itemlayout', 'focusedlayout'):
                restyle_layout(node.find(name), '$INFO[ListItem.Label]')
        elif kind == 'label' and (node.findtext('label') or '').startswith('$VAR[Portrait_Page_Title]') and 'movies' in (node.findtext('visible') or ''):
            node.find('left').text = str(SIDE + 90 - COLUMN)
            node.find('height').text = '80'
            node.find('top').text = str(BAR_CENTRE - 40)
            node.find('width').text = '1200'
            node.find('font').text = 'wd_page'
        elif kind == 'group' and any(c.get('id') == '9001' for c in node.findall('control')):
            node.find('top').text = str(BAR_CENTRE - 54)       # the 108-high back group is centred on the same line as the heading
        elif kind == 'group' and any(c.get('id') in ('9010', '9004') for c in node.findall('control')):
            node.find('top').text = str(BAR_CENTRE - 54)
            node.find('left').text = str(CANVAS - SIDE - 108 - COLUMN)
    return ET.tostring(root, encoding='unicode')


def install(skin):
    target = Path(skin) / '1080i' / 'MyVideoNav.xml'
    if not target.is_file():
        raise ValueError('Place the shared MyVideoNav page first (column.install)')
    target.write_text(place(target.read_text(encoding='utf-8')), encoding='utf-8')
    return ['MyVideoNav.xml']
