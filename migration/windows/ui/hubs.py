"""Windows-only: the app's Library hub (window 1103) and Search page (1105) replace the skin's stock hub screens.

The stock Kodi skin draws a top menu (Search, Home, TV Shows, Movies, Downloaded ...) over its hub windows from two dialogs: 1181 (submenu) and
1182 (top menu overlay). Both stay for the stock windows they list; here windows 1103, 1104 and 1105 are taken out of their conditions so the
app's own pages are not covered. The shared portrait pages are placed through `column.wrap` (centred column, same control ids and scripts) and
`wide` then spreads them. Originals are kept as `windows-original-<name>` in the skin root. The portrait folder is never edited.
"""
from pathlib import Path
import importlib.util
import re
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
PAGES = ('Custom_1103_Hub.xml', 'Custom_1105_Search.xml')
OVERLAYS = ('Custom_1181_Dialog_Submenu.xml', 'Custom_1182_Dialog_Topmenu_Overlay.xml')
TAKEN = (1103, 1104, 1105)
W, H = 1920, 1080
M = 72                                         # the page margin; the shared pages use 54
BLACK = 'special://skin/extras/portrait/white.png'
CARD = 'special://skin/extras/portrait/row_only.png'
GEAR = 1920 - M - 108


def _load(name):
    spec = importlib.util.spec_from_file_location('windows_' + name, HERE / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def free_overlay(text):
    """The dialog's window conditions without the windows the app draws itself."""
    for ident in TAKEN:
        text = re.sub(r'\s*\|\s*Window\.IsVisible\(%d\)' % ident, '', text)
        text = re.sub(r'Window\.IsVisible\(%d\)\s*\|\s*' % ident, '', text)
    return text


def _ctl(root, ident):
    return next(c for c in root.iter('control') if c.get('id') == str(ident))


def _gear(root):
    """The shared settings button with its ring, moved to the right margin; the bell is dropped (the bell belongs to Home only)."""
    parents = {c: q for q in root.iter() for c in q}
    bell = parents[_ctl(root, 9207)]
    parents[bell].remove(bell)
    gear = parents[_ctl(root, 9206)]
    while gear.findtext('left') != '918':
        gear = parents[gear]
    gear.find('left').text = str(GEAR)
    for node in _ctl(root, 9206).findall('onleft'):
        _ctl(root, 9206).remove(node)
    return gear


def _bar(root):
    """The Kodi-drawn tab bar and its fade, kept as a centred 1080 column (tabbar.place hides it until the mouse reaches the bottom)."""
    parents = {c: q for q in root.iter() for c in q}
    bar = next(c for c in root.iter('control') if c.get('id') == '9200' and 'tab bar' in (c.findtext('description') or ''))
    holder = parents[bar]
    kids = list(holder)
    fade = kids[kids.index(bar) - 1]
    holder.remove(bar)
    holder.remove(fade)
    wrapper = ET.fromstring('<control type="group"><left>420</left><top>0</top><width>1080</width><height>%d</height></control>' % H)
    wrapper.append(fade)
    wrapper.append(bar)
    return wrapper


def _page(root, body, bar):
    controls = root.find('controls')
    for child in list(controls):
        controls.remove(child)
    controls.append(ET.fromstring('<control type="image"><left>0</left><top>0</top><width>%d</width><height>%d</height><texture colordiffuse="FF000000">%s</texture></control>' % (W, H, BLACK)))
    column = ET.fromstring('<control type="group"><left>0</left><top>0</top><width>%d</width><height>%d</height></control>' % (W, H))
    column.extend(body)
    controls.append(column)
    controls.append(bar)
    return ET.tostring(root, encoding='unicode')


def library_xml(portrait):
    """Library: a wide grid of large cards (same list id 5000, same items and actions), the settings button at the right edge."""
    root = ET.fromstring(portrait)
    gear = _gear(root)
    bar = _bar(root)
    items = ET.tostring(_ctl(root, 5000).find('content'), encoding='unicode')
    card_w, card_h, gap = (W - 2 * M - 24) // 2, 190, 24
    def layout(tag, ring):
        return ('<%s width="%d" height="%d"><control type="image"><left>0</left><top>0</top><width>%d</width><height>%d</height><texture border="43" colordiffuse="FF1C1C1E">%s</texture></control>'
                '%s<control type="image"><left>40</left><top>47</top><width>96</width><height>96</height><aspectratio>keep</aspectratio><texture colordiffuse="FF4FA8FF">$INFO[ListItem.Icon]</texture></control>'
                '<control type="label"><left>168</left><top>0</top><width>%d</width><height>%d</height><font>wd_heading</font><textcolor>FFFFFFFF</textcolor><align>left</align><aligny>center</aligny><label>$INFO[ListItem.Label]</label></control>'
                '<control type="label"><left>%d</left><top>0</top><width>50</width><height>%d</height><font>wd_heading</font><textcolor>4DEBEBF5</textcolor><align>right</align><aligny>center</aligny><label>›</label></control></%s>'
                % (tag, card_w + gap, card_h + gap, card_w, card_h, CARD,
                   ('<control type="image"><left>0</left><top>0</top><width>%d</width><height>%d</height><texture border="43" colordiffuse="33FFFFFF">%s</texture><visible>Control.HasFocus(5000)</visible></control>' % (card_w, card_h, CARD)) if ring else '',
                   card_w - 260, card_h, card_w - 90, card_h, tag))
    panel = ('<control type="panel" id="5000"><left>%d</left><top>190</top><width>%d</width><height>700</height><orientation>vertical</orientation>'
             '<onup>9206</onup><ondown>9200</ondown>%s%s%s</control>' % (M, W - 2 * M + gap, layout('itemlayout', False), layout('focusedlayout', True), items))
    title = '<control type="label"><left>%d</left><top>40</top><width>900</width><height>110</height><font>wd_title</font><textcolor>FFFFFFFF</textcolor><align>left</align><aligny>center</aligny><label>Library</label></control>' % M
    return _page(root, [ET.fromstring(title), gear, ET.fromstring(panel)], bar)


def _scale(node, k):
    for tag in ('left', 'top', 'width', 'height'):
        for child in node.findall(tag):
            if child.text and child.text.lstrip('-').isdigit():
                child.text = str(round(int(child.text) * k))
    for child in node.findall('control'):
        _scale(child, k)


def _tiles(holder):
    """The genre tiles drawn smaller so six fill the screen width (the shared grid is three across at 308 wide)."""
    panel = _ctl(holder, 5100)
    k = ((W - 2 * M) / 6 - 24) / 308
    for layout in panel.findall('itemlayout') + panel.findall('focusedlayout'):
        layout.set('width', str(round(332 * k)))
        layout.set('height', str(round(486 * k)))
        for child in layout.findall('control'):
            _scale(child, k)


def search_xml(portrait):
    """Search: the shared page with the margin at 72, every content width stretched to the screen, no bell, tile grid five across."""
    root = ET.fromstring(portrait)
    gear = _gear(root)
    bar = _bar(root)
    column = root.find('controls').findall('control')[-1]
    body = [c for c in column if not (c.tag == 'control' and c.get('type') == 'image' and c.findtext('texture', '').endswith('white.png') and c.findtext('height') == '2090')]
    holder = ET.fromstring('<control type="group"><left>0</left><top>0</top><width>%d</width><height>%d</height></control>' % (W, H))
    holder.extend(body)
    for node in holder.iter('control'):
        if node is gear or node.get('type') == 'image' and node.findtext('width') in ('108', '128'):
            continue
        if node.findtext('left') == '54':
            node.find('left').text = str(M)
        if node.findtext('width') in ('972', '1026'):
            node.find('width').text = str(W - 2 * M)
    gear.find('left').text = str(GEAR)
    _tiles(holder)
    return _page(root, [holder], bar)


def _keep(skin, name):
    target = Path(skin) / '1080i' / name
    backup = Path(skin) / ('windows-original-' + name)
    if target.is_file() and not backup.is_file():
        backup.write_bytes(target.read_bytes())


def install(skin):
    skin = Path(skin)
    done = []
    for name in PAGES:
        source = skin / 'portrait' / name
        if not source.is_file():
            continue
        _keep(skin, name)
        build = library_xml if name == PAGES[0] else search_xml
        (skin / '1080i' / name).write_text(build(source.read_text(encoding='utf-8')), encoding='utf-8')
        done.append(name)
    for name in OVERLAYS:
        target = skin / '1080i' / name
        if target.is_file():
            _keep(skin, name)
            original = (skin / ('windows-original-' + name)).read_text(encoding='utf-8')   # always start from the stock file
            target.write_text(free_overlay(original), encoding='utf-8')
            done.append(name)
    return done
