"""Windows-only landscape placement of the app's bottom sheets (the season download pages).

A bottom sheet (pages._sheet: grabber, rounded top, content, Cancel) is one picture that rises from the foot of a phone.
On a wide screen it becomes a centred card over a dimmed page: the shared sheet is drawn, unchanged, scaled to fit the
screen height about its own centre, and a click outside it closes the page (as Back does). Control ids, window
properties, actions and navigation stay the shared page's, so the scripts that fill and read it need no change.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

CANVAS = (1920, 1080)
PORTRAIT = (1080, 2090)
MAX_HEIGHT = 1020         # a card never taller than this on the 1080 canvas
MAX_SCALE = 0.72          # nor larger than this: a short sheet stays a card, not a wall
SCRIM = 9098
PAGES = ('IOSSeasonQuality.xml', 'IOSSeasonReady.xml', 'IOSSeasonEpisodes.xml', 'IOSSeasonMenu.xml')


def card_of(controls):
    """The sheet itself: the page's last group (the shared page lists a dim image, perhaps a scrim, then the sheet)."""
    groups = [c for c in controls if c.tag == 'control' and c.get('type') == 'group']
    if not groups:
        raise ValueError('The page has no sheet group')
    return groups[-1]


def wrap(xml):
    root = ET.fromstring(xml)
    controls = root.find('controls')
    if controls is None:
        raise ValueError('Window has no controls')
    card = card_of(list(controls))
    top, height = int(card.findtext('top')), int(card.findtext('height'))
    scale = min(MAX_SCALE, MAX_HEIGHT / float(height))
    for child in list(controls):
        controls.remove(child)
    for node in card.iter('control'):                 # the phone sheet's picture runs 140 below its foot, off the phone's screen
        if node.get('type') == 'image' and node.findtext('height') == str(height + 140):
            node.find('height').text = str(height)
    # The sheet's own centre goes to the screen centre, then the whole thing is scaled about that point.
    card.find('left').text = str(CANVAS[0] // 2 - PORTRAIT[0] // 2)
    card.find('top').text = str(CANVAS[1] // 2 - height // 2)
    card.append(ET.fromstring('<animation effect="zoom" start="%.2f" end="%.2f" time="0" center="%d,%d" condition="true">Conditional</animation>'
                              % (scale * 100, scale * 100, CANVAS[0] // 2, CANVAS[1] // 2)))
    dim = ET.fromstring('<control type="image"><left>0</left><top>0</top><width>%d</width><height>%d</height><texture colordiffuse="CC000000">'
                        'special://skin/extras/portrait/white.png</texture><animation effect="fade" start="0" end="100" time="200">WindowOpen</animation></control>' % CANVAS)
    scrim = ET.fromstring('<control type="button" id="%d"><left>0</left><top>0</top><width>%d</width><height>%d</height>'
                          '<texturefocus /><texturenofocus /><onclick>Close</onclick></control>' % (SCRIM, CANVAS[0], CANVAS[1]))
    controls.extend([dim, scrim, card])
    return ET.tostring(root, encoding='unicode')


def install(skin, pages=PAGES):
    skin = Path(skin)
    portrait, landscape = skin / 'portrait', skin / '1080i'
    if not portrait.is_dir() or not landscape.is_dir():
        raise ValueError('Stage the generated application skin first')
    done = []
    for name in pages:
        source = portrait / name
        if not source.is_file():
            raise ValueError('Generated page is missing: ' + name)
        (landscape / name).write_text(wrap(source.read_text(encoding='utf-8')), encoding='utf-8')
        done.append(name)
    return done
