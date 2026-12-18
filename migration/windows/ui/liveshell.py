"""Windows-only: the Live page wears the same top bar as Home, Movies, TV, Library and Search (stage 1 of the Live tab, owner order 2026-12-17).

The page keeps its own controls and ids (tab list 9210, Edit 9003, the sections, the shared scripts). What changes is the frame: the back arrow's picture is gone (Esc and
Backspace still go back; the button 9001 stays as an invisible target so every `onup` / `onleft` that names it still lands), the title is the big page title at the left like
Library, the Home pill of tabs (Home, Movies, Live in blue, TV, Library, Search) and the four rings (refresh, bell, settings, exit) are drawn on top, and Edit sits at the right
end of the tab row. Windows only: it runs in windows_apply_ui, the phone page is not touched.
"""
from pathlib import Path
import importlib.util
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
M = 72
TABS = 9210
EDIT = 9003
EDIT_W = 250
NAV_LIVE = 9303        # NAV_BASE + the place of Live in the shared tab list (Home, Movies, Live, ...): home.NAV_BASE + index
TITLE_FONT = 'wd_s_title'


def _load(name):
    spec = importlib.util.spec_from_file_location('windows_' + name, HERE / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _ctl(root, ident):
    return next((c for c in root.iter('control') if c.get('id') == str(ident)), None)


def _parent(root, node):
    return next(h for h in root.iter() if node in list(h))


def _set(node, tag, value):
    child = node.find(tag)
    if child is None:
        child = ET.SubElement(node, tag)
    child.text = str(value)


def place(page_xml, home_xml=None):
    """The shell on the page (livetabs.place first). `home_xml` is the generated portrait Home page the rings are copied from; without it only the pills are added."""
    if 'windows-live-shell' in page_xml:
        return page_xml
    home = _load('home')
    header = _load('header')
    root = ET.fromstring(page_xml)
    back = _ctl(root, 9001)
    holder = _parent(root, back)
    for pic in [c for c in holder.findall('control') if c.get('type') == 'image']:
        holder.remove(pic)                                        # the arrow's circle and glyph; the button stays, invisible
    for tag in ('texturefocus', 'texturenofocus'):
        for node in back.findall(tag):
            node.text = ''
    _set(holder, 'left', M)
    _set(holder, 'top', 56)
    controls = root.find('controls')
    column = [c for c in controls.findall('control') if c.get('type') == 'group'][-1]
    labels = [c for c in root.iter('control') if c.get('type') == 'label']
    title = next(c for c in labels if '$INFO[Window().Property(title)' in (c.findtext('label') or ''))
    for tag, value in (('left', M), ('top', 56), ('width', 700), ('height', 64), ('font', TITLE_FONT)):
        _set(title, tag, value)
    sub = next((c for c in labels if 'Property(sub)' in (c.findtext('label') or '')), None)
    if sub is not None:
        for tag, value in (('left', M), ('top', 116), ('width', 700), ('height', 36), ('font', 'wd_caption')):
            _set(sub, tag, value)
    edit = _ctl(root, EDIT)
    edit_group = _parent(root, edit)
    _set(edit_group, 'left', 1920 - M - EDIT_W)
    _set(edit_group, 'top', 221)                                  # on the tab row (the body is lifted 150, the row sits at 200 to 318)
    tabs = _ctl(root, TABS)
    _set(tabs, 'width', 1920 - 2 * M - EDIT_W - 24)
    for tag in ('onup',):
        for node in tabs.findall(tag):
            tabs.remove(node)
    ET.SubElement(tabs, 'onup').text = str(NAV_LIVE)
    for tag in ('onup',):
        for node in edit.findall(tag):
            edit.remove(node)
    ET.SubElement(edit, 'onup').text = str(NAV_LIVE)
    for node in edit.findall('onleft'):
        edit.remove(node)
    ET.SubElement(edit, 'onleft').text = str(TABS)
    nav = list(ET.fromstring('<g>%s</g>' % home.top_nav('live', TABS)))
    rings = header.rings(home_xml, TABS, home.NAV_BASE + len(home.p.ios_tabs.ALL) - 1) if home_xml else []
    for node in nav + rings:
        column.append(node)
    marker = ET.Comment('windows-live-shell')
    controls.insert(0, marker)
    return ET.tostring(root, encoding='unicode')


def install(skin):
    skin = Path(skin)
    target = skin / '1080i' / 'IOSLive.xml'
    if not target.is_file():
        raise ValueError('Place the shared page first (column.install): IOSLive.xml')
    text = target.read_text(encoding='utf-8')
    if 'windows-live-shell' in text:
        return []
    if 'id="9003"' not in text or 'special://skin/extras/portrait/pill_72.png' not in text.split('id="9003"')[0][-900:]:
        raise ValueError('Run livetabs first: the Edit pill is not placed')
    home = skin / 'portrait' / 'Home.xml'
    target.write_text(place(text, home.read_text(encoding='utf-8') if home.is_file() else None), encoding='utf-8')
    return ['IOSLive.xml']
