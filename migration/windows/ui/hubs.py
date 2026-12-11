"""Windows-only: the app's Library hub (window 1103) and Search page (1105) replace the skin's stock hub screens.

The stock Kodi skin draws a top menu (Search, Home, TV Shows, Movies, Downloaded ...) over its hub windows from two dialogs: 1181 (submenu) and
1182 (top menu overlay). Both stay for the stock windows they list; here windows 1103, 1104 and 1105 are taken out of their conditions so the
app's own pages are not covered. The shared portrait pages are placed through `column.wrap` (centred column, same control ids and scripts) and
`wide` then spreads them. Originals are kept as `windows-original-<name>` in the skin root. The portrait folder is never edited.
"""
from pathlib import Path
import importlib.util
import copy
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


def _set(node, tag, value):
    child = node.find(tag)
    if child is None:
        child = ET.SubElement(node, tag)
    child.text = str(value)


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


FIELD_W = 920                                       # the Search box: a pill at the left margin, not the whole page width (approved mockup)
TILE_W, TILE_H, TILE_GAP = 331, 186, 24            # genre tiles: landscape, five across 1776 (approved mockup)


def _scale_xy(node, kx, ky):
    for tags, k in ((('left', 'width'), kx), (('top', 'height'), ky)):
        for tag in tags:
            for child in node.findall(tag):
                if child.text and child.text.lstrip('-').isdigit():
                    child.text = str(round(int(child.text) * k))
    for child in node.findall('control'):
        _scale_xy(child, kx, ky)


def _tiles(holder):
    """The genre tiles as landscape cards, five across (the shared grid is three portrait tiles across at 308 x 462). Pictures and tint scale to the card;
    the name is drawn bottom-left over the tint."""
    panel = _ctl(holder, 5100)
    kx, ky = TILE_W / 308, TILE_H / 462
    for layout in panel.findall('itemlayout') + panel.findall('focusedlayout'):
        layout.set('width', str(TILE_W + TILE_GAP))
        layout.set('height', str(TILE_H + TILE_GAP))
        for child in layout.findall('control'):
            _scale_xy(child, kx, ky)
        for text in layout.iter('control'):
            if text.get('type') == 'textbox':
                _set(text, 'left', 22)
                _set(text, 'top', TILE_H - 62)
                _set(text, 'width', TILE_W - 40)
                _set(text, 'height', 50)
    _set(panel, 'top', 320)


WATCH = 'plugin://plugin.video.kodi.ios.watch/?action=search&query='
TMDB = 'plugin://plugin.video.themoviedb.helper/?info=search&tmdb_type=%s&query='
TEXT = 'Skin.String(Windows.Search.Text)'
HAS = '!String.IsEmpty(%s)' % TEXT
RESULTS = '!String.IsEmpty(Window(Home).Property(Portrait.Search.Path))'
CHIP_TOP = 330
LIST_TOP = 444
EXTRA = 804                                         # what the results rows gain going from 972 to the screen width


def _clicks(button, items):
    for old in button.findall('onclick'):
        button.remove(old)
    for condition, action in items:
        node = ET.SubElement(button, 'onclick')
        if condition:
            node.set('condition', condition)
        node.text = action


def _search(kind):
    """What a search runs for the chips: All is the watch add-on's grouped search; Movies and TV are TMDb Helper's own."""
    return WATCH if not kind else TMDB % kind


def _run(prefix):
    """Set the query and the results path from what was typed. Kodi decides a click's conditions before the keyboard closes, so these carry none:
    $INFO prints the prefix only when the typed text is not empty, so an empty box gives an empty path and the categories come back."""
    return [('', 'SetProperty(Portrait.Search.Query,$INFO[%s],home)' % TEXT),
            ('', 'SetProperty(Portrait.Search.Path,$INFO[%s,%s,],home)' % (TEXT, prefix))]


SEARCH_BOX, SEARCH_COVER = 5101, 5102
HINT = 'Shows, Movies, and More'


def _field(holder):
    """The Search box is a real text box: you type in it, no popup (owner, 2026-12-11: "why can't it just type in the box like iOS, we do not need a popup"). The shared page
    draws a button that ran Kodi's Skin.SetString, whose popup is always titled "Enter the new label". An `edit` control takes typing from the PC keyboard in place and
    draws its own hint and text; the service (`startup_loader.SearchWatch`) reads it, waits for a pause in typing and sets the query and results path, as the phone's
    native field does, and keeps Skin.String(Windows.Search.Text) the All / Movies / TV chips read. A transparent button over it sends a mouse click to the box as focus,
    because a click on an edit control itself would open Kodi's keyboard popup."""
    box = _ctl(holder, SEARCH_BOX)
    box.set('type', 'edit')
    for tag in ('onclick', 'label'):
        for old in box.findall(tag):
            box.remove(old)
    ET.SubElement(box, 'label')
    for tag, value in (('hinttext', HINT), ('heading', 'Search'), ('font', 'p_body'), ('textcolor', 'FFFFFFFF'), ('focusedcolor', 'FFFFFFFF'),
                       ('align', 'left'), ('aligny', 'center'), ('textoffsetx', 110)):
        _set(box, tag, value)
    placeholder = next(c for c in holder.iter('control') if c.findtext('label') == HINT)     # the grey words the old button needed drawn over it
    next(q for q in holder.iter() if placeholder in list(q)).remove(placeholder)
    cover = ET.fromstring('<control type="button" id="%d"><texturefocus /><texturenofocus /><label /></control>' % SEARCH_COVER)
    for tag in ('left', 'top', 'width', 'height'):
        _set(cover, tag, box.findtext(tag))
    ET.SubElement(cover, 'onclick').text = 'SetFocus(%d)' % SEARCH_BOX
    for node in (box, cover, parent_of(holder, box)):
        _set(node, 'width', FIELD_W)
    parent = next(q for q in holder.iter() if box in list(q))
    parent.insert(list(parent).index(box) + 1, cover)


def parent_of(holder, node):
    return next(q for q in holder.iter() if node in list(q))


def _chips(holder):
    """All / Movies / TV under the box while results show; each re-runs the search for its kind."""
    group = next(g for g in holder.iter('control') if g.get('type') == 'group' and g.find('control') is not None and g.find('control').get('id') == '5210')
    _set(group, 'top', CHIP_TOP)
    group.find('visible').text = RESULTS
    for ident, kind in (('5210', ''), ('5211', 'movie'), ('5212', 'tv')):
        chip = _ctl(holder, ident)
        old = [n.text for n in chip.findall('onclick')]
        _clicks(chip, [('', old[0])] + _run(_search(kind))[1:])
        _set(chip, 'ondown', 5200)
        _set(chip, 'onup', 5101)


def _results(holder):
    """The results list from the box down to the bottom edge, rows as wide as the screen, no label above it."""
    lst = _ctl(holder, 5200)
    _set(lst, 'top', LIST_TOP)
    _set(lst, 'height', H - LIST_TOP)
    for tag in ('bottom',):
        for node in lst.findall(tag):
            lst.remove(node)
    for anim in lst.findall('animation'):
        lst.remove(anim)
    _set(lst, 'onup', 5210)
    for layout in lst.findall('itemlayout') + lst.findall('focusedlayout'):
        for node in layout.iter('control'):
            left, width = node.findtext('left'), node.findtext('width')
            if left and left.lstrip('-').isdigit() and int(left) >= 800:
                node.find('left').text = str(int(left) + EXTRA)
            elif width and width.isdigit() and int(width) >= 700:
                node.find('width').text = str(int(width) + EXTRA)
    for label in holder.iter('control'):
        if label.get('type') == 'label' and label.findtext('label') == 'Results':
            label.find('visible').text = 'false'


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
    _field(holder)
    _results(holder)
    _chips(holder)
    focus = root.find('defaultcontrol')
    if focus is not None:
        focus.text = str(SEARCH_BOX)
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
