"""Windows-only landscape placement for existing portrait pages (interim, not a desktop redesign).

Portrait custom windows live only in the skin's `portrait` resolution folder, so Kodi in landscape says
"XML File for Window is missing". This copies a page into the landscape `1080i` folder inside one group,
centred on the 1920x1080 canvas at the page's own width (1080 units). Control IDs, window properties,
fonts and geometry stay exactly the shared page's, so the shared script that fills it (which moves and
sizes controls by absolute number, relative to their group) keeps working unchanged. Nothing is scaled.

What it is not: a two-column desktop layout. Pages that need one get their own generator later.
Compatible with the shared generators; never edits them or the portrait folder.
"""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

CANVAS = (1920, 1080)
COLUMN = 1080
LEFT = (CANVAS[0] - COLUMN) // 2
BLACK = 'special://skin/extras/portrait/white.png'


def wrap(xml):
    """The portrait window XML placed in a centred column over a full-canvas black backdrop."""
    root = ET.fromstring(xml)
    controls = root.find('controls')
    if controls is None:
        raise ValueError('Window has no controls')
    children = list(controls)
    for child in children:
        controls.remove(child)
    backdrop = ET.fromstring('<control type="image"><left>0</left><top>0</top><width>%d</width><height>%d</height>'
                             '<texture colordiffuse="FF000000">%s</texture></control>' % (CANVAS[0], CANVAS[1], BLACK))
    column = ET.fromstring('<control type="group"><left>%d</left><top>0</top><width>%d</width><height>%d</height></control>'
                           % (LEFT, COLUMN, CANVAS[1]))
    column.extend(children)
    controls.extend([backdrop, column])
    return ET.tostring(root, encoding='unicode')


def control_ids(xml):
    return [int(c.get('id')) for c in ET.fromstring(xml).iter('control') if c.get('id')]


def portrait_fonts(font_xml):
    """The portrait fontset's p_* fonts (name, filename, size) from the skin's portrait Font.xml text."""
    out = []
    for font in ET.fromstring(font_xml).iter('font'):
        name = font.findtext('name') or ''
        if name.startswith('p_'):
            out.append((name, font.findtext('filename'), font.findtext('size')))
    return out


def add_fonts(target, fonts):
    """Append missing p_* fonts to every fontset of the landscape Font.xml; idempotent."""
    tree = ET.parse(target)
    for fontset in tree.getroot().findall('fontset'):
        have = {(f.findtext('name') or '') for f in fontset.findall('font')}
        for name, filename, size in fonts:
            if name in have:
                continue
            font = ET.SubElement(fontset, 'font')
            for key, value in (('name', name), ('filename', filename), ('size', size)):
                ET.SubElement(font, key).text = value
    tree.write(target, encoding='utf-8', xml_declaration=True)


PAGES = ('IOSLibraryStatus.xml',)   # grows page by page, each with a rig render


def install(skin, pages=PAGES):
    """Place the generated portrait pages beside the landscape ones. The portrait folder is read only."""
    skin = Path(skin)
    portrait, landscape = skin / 'portrait', skin / '1080i'
    if not portrait.is_dir() or not landscape.is_dir():
        raise ValueError('Stage the generated application skin first')
    add_fonts(landscape / 'Font.xml', portrait_fonts((portrait / 'Font.xml').read_text(encoding='utf-8')))
    done = []
    for name in pages:
        source = portrait / name
        if not source.is_file():
            raise ValueError('Generated page is missing: ' + name)
        (landscape / name).write_text(wrap(source.read_text(encoding='utf-8')), encoding='utf-8')
        done.append(name)
    return done
