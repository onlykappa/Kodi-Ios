"""Windows-only: the Home top bar uses the app's own refresh, bell and settings controls (owner, 2026-12-10: "fix the top bar on home").

The phone's Home header has three ring buttons: refresh (9208), the bell with its progress ring and count badge (9207) and settings with its red
dot (9206). The desktop Home drew two plain circles (bell and a person). Here the shared controls are copied from the generated portrait Home page
(same ids, scripts and badge/ring properties) into the desktop header, right-aligned beside the tab pill; the person circle goes (accounts live under
Settings). Focus: tabs -> refresh -> bell -> settings, Down goes to the hero. The portrait folder is never edited.
"""
from pathlib import Path
import copy
import xml.etree.ElementTree as ET

RIGHT = 1920 - 72
SHARED = ('9208', '9207', '9206')
SIZE = 84                                  # the ring (the phone draws 108): a little smaller, centred on the tab pill's line
TOP = 20
STEP = 96
DOWN = '4001'


def _group_of(root, ident, lefts):
    parents = {c: p for p in root.iter() for c in p}
    node = next(c for c in root.iter('control') if c.get('id') == ident)
    while node.findtext('left') not in lefts:
        node = parents[node]
    return node


def _num(node, tag):
    try:
        return float(node.findtext(tag))
    except (TypeError, ValueError):
        return None


def _leftover(parents, image):
    """True when the glyph sits in an old, id-less group on the right of the bar (not the shared bell copy, which is added after)."""
    node = parents.get(image)
    return node is not None and node.get('type') == 'group' and node.get('id') is None and (_num(node, 'left') or 0) > 1500


def _scale(group, factor):
    """The ring button drawn smaller: every position and size inside the group follows (the group's own place is set by the caller)."""
    for node in group.iter('control'):
        for tag in ('left', 'top', 'width', 'height'):
            value = _num(node, tag)
            if value is not None:
                _set(node, tag, int(round(value * factor)))


def _set(node, tag, value):
    child = node.find(tag)
    if child is None:
        child = ET.SubElement(node, tag)
    child.text = str(value)


def place(home_xml, portrait_xml):
    home = ET.fromstring(home_xml)
    shared = ET.fromstring(portrait_xml)
    parents = {c: p for p in home.iter() for c in p}
    for ident in ('120', '121'):
        button = next((c for c in home.iter('control') if c.get('id') == ident), None)
        if button is None:
            continue
        node = button
        while parents[node].tag == 'control' and parents[node].get('type') == 'group' and parents[node].get('id') is None and len(list(parents[node])) <= 3:
            node = parents[node]
        parents[node].remove(node)
    # The old person circle is drawn as a group of its own (ring, glyph, button): the glyph stays when only the button goes, and shows behind Settings.
    parents = {c: p for p in home.iter() for c in p}
    for image in [c for c in home.iter('control') if (c.findtext('texture') or '').endswith(('icons/user.png', 'icons/bell.png')) and c.get('id') is None and _leftover(parents, c)]:
        node = image
        while parents[node].tag == 'control' and parents[node].get('type') == 'group' and parents[node].get('id') is None and _num(parents[node], 'left') is not None and _num(parents[node], 'left') > 1500:
            node = parents[node]
        parents[node].remove(node)
    holder = home.find('controls')
    lefts = {'9208': '654', '9207': '786', '9206': '918'}
    for index, ident in enumerate(SHARED):
        group = copy.deepcopy(_group_of(shared, ident, (lefts[ident],)))
        _scale(group, SIZE / 108.0)
        _set(group, 'left', RIGHT - SIZE - (len(SHARED) - 1 - index) * STEP)
        _set(group, 'top', TOP)
        button = next(c for c in group.iter('control') if c.get('id') == ident)
        for tag in ('onleft', 'onright', 'ondown', 'onup'):
            for old in button.findall(tag):
                button.remove(old)
        left = '106' if index == 0 else SHARED[index - 1]
        ET.SubElement(button, 'onleft').text = left
        if index < len(SHARED) - 1:
            ET.SubElement(button, 'onright').text = SHARED[index + 1]
        ET.SubElement(button, 'ondown').text = DOWN
        holder.append(group)
    last = next((c for c in home.iter('control') if c.get('id') == '106'), None)
    if last is not None:
        for old in last.findall('onright'):
            last.remove(old)
        ET.SubElement(last, 'onright').text = SHARED[0]
    return ET.tostring(home, encoding='unicode')


def install(skin):
    skin = Path(skin)
    target = skin / '1080i' / 'Home.xml'
    source = skin / 'portrait' / 'Home.xml'
    if not target.is_file() or not source.is_file():
        return []
    text = target.read_text(encoding='utf-8')
    if 'id="9208"' in text:
        return []
    target.write_text(place(text, source.read_text(encoding='utf-8')), encoding='utf-8')
    return ['Home.xml']
