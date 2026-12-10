"""Windows-only Live page header: every category is a tab across the page (no More sheet), a pill Edit and no Refresh.

The shared page (live_page.py, IOSLive.xml) has four tabs, For you, Local, News and More, and More opens a Categories sheet; Refresh and Edit are plain
blue words. On a wide screen the same ids are kept for For you, Local and News (9200-9202), More (9203) goes away, and one tab per remaining category
sits after them (9211-9216 = TAB_X + the category's place in live_page.CATS). A category tab is on screen while the For you page says it has channels
(`sec.cat.<key>`), its words come from `cat.<key>.title`, and the chosen one is told by `tabc` (set by live.py on Windows only). The row is a horizontal
group list, so Left / Right move between the tabs that are shown and a hidden category leaves no gap.
"""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

W, M = 1920, 72
CELL, TAB_TOP = 197, 350                 # one tab cell; the page's own tab row top (the body group sits 150 above the window)
TAB_X = 9210
KEYS = ('movies', 'series', 'kids', 'docs', 'music', 'ent')      # live_page.CATS after 'news'
EDIT_W, EDIT_H = 250, 78
FONT = 'wd_button'
ACCENT, GREY, WHITE = 'FF4FA8FF', 'FF99999F', 'FFFFFFFF'
OLD_TOPS = ('350', '391', '458', '466')


def _is(prop, value):
    return 'String.IsEqual(Window().Property(%s),%s)' % (prop, value)


def _tab(ident, name, selected, visible, downs, key=''):
    """One tab: a bare button (the tap area), the grey words while another tab is chosen and the white words with a line under them on this one.
    The words are labels, not the button's own text, which Kodi cuts short with dots inside a button this narrow."""
    label = name if not key else '$INFO[Window().Property(cat.%s.title)]' % key
    nodes = ''.join('<ondown%s>%s</ondown>' % (' condition="%s"' % c if c else '', t) for c, t in downs)
    words = ('<control type="label"><left>0</left><top>0</top><width>%d</width><height>118</height><label>%s</label><font>%s</font><textcolor>%s</textcolor>'
             '<align>center</align><aligny>center</aligny><scroll>false</scroll><visible>%s</visible></control>')
    return ('<control type="group"><width>%d</width><height>118</height>%s'
            '<control type="button" id="%d"><left>0</left><top>0</top><width>%d</width><height>118</height><label></label>'
            '<texturefocus /><texturenofocus /><onup>9001</onup>%s</control>%s%s'
            '<control type="image"><left>18</left><top>108</top><width>%d</width><height>8</height><texture>special://skin/extras/portrait/white.png</texture>'
            '<visible>%s</visible></control></control>'
            % (CELL, '<visible>%s</visible>' % visible if visible else '', ident, CELL, nodes,
               words % (CELL, label, FONT, GREY, '!' + selected), words % (CELL, label, FONT, WHITE, selected), CELL - 36, selected))


ORDER = ((9200, ''), (9201, ''), (9202, '')) + tuple((TAB_X + n, '!String.IsEmpty(Window().Property(sec.cat.%s))' % k) for n, k in enumerate(KEYS, start=1))


def _sideways(row):
    """Left / Right between the tabs that are shown: Kodi does not walk the buttons of groups inside a group list by itself."""
    for position, (ident, _shown) in enumerate(ORDER):
        button = next(b for b in row.iter('control') if b.get('id') == str(ident))
        for tag in ('onleft', 'onright'):
            for old in button.findall(tag):
                button.remove(old)
        for tag, others in (('onleft', list(reversed(ORDER[:position]))), ('onright', ORDER[position + 1:])):
            for target, shown in others:
                node = ET.SubElement(button, tag)
                if shown:
                    node.set('condition', shown)
                node.text = str(target)
            if not others or tag == 'onleft' and position == 0:
                node = ET.SubElement(button, tag)
                node.text = str(ident)
            elif tag == 'onright':
                node = ET.SubElement(button, tag)
                node.text = str(ident)


def _downs(button):
    return [(n.get('condition'), n.text) for n in button.findall('ondown')]


def edit_pill(x, y):
    """The Edit capsule the Sports pages use (a blue-tinted pill, "Edit" in blue), around the page's own button 9003."""
    return ET.fromstring(
        '<control type="group"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
        '<control type="image"><left>0</left><top>0</top><width>%d</width><height>%d</height><texture border="39" colordiffuse="2A0A84FF">'
        'special://skin/extras/portrait/pill_72.png</texture></control>'
        '<control type="label"><left>0</left><top>0</top><width>%d</width><height>%d</height><label>Edit</label><font>wd_button</font><textcolor>%s</textcolor>'
        '<align>center</align><aligny>center</aligny><scroll>false</scroll></control>'
        '<control type="button" id="9003"><left>0</left><top>0</top><width>%d</width><height>%d</height><label></label><texturefocus /><texturenofocus />'
        '<animation effect="fade" start="100" end="65" time="0" condition="Control.HasFocus(9003)">Conditional</animation>'
        '<onleft>9001</onleft><ondown>9200</ondown></control></control>'
        % (x, y, EDIT_W, EDIT_H, EDIT_W, EDIT_H, EDIT_W, EDIT_H, ACCENT, EDIT_W, EDIT_H))


def place(page_xml):
    root = ET.fromstring(page_xml)
    parent = next((p for p in root.iter() if any(k.get('id') == '9200' for k in p)), None)
    if parent is None:
        raise ValueError('The Live page has no tab row')
    kids = list(parent)
    old = {k.get('id'): k for k in kids if k.tag == 'control' and k.get('id') in ('9200', '9201', '9202', '9203')}
    news_downs = _downs(old['9202'])
    downs = {i: _downs(b) for i, b in old.items()}
    index = kids.index(old['9200'])
    separator = next((k for k in kids if k.tag == 'control' and k.get('type') == 'image' and k.findtext('top') == '466'), None)
    for k in kids:
        if k.tag == 'control' and k.findtext('top') in OLD_TOPS and (k.get('id') is None or k.get('id') in old):
            parent.remove(k)
    row = ET.fromstring('<control type="grouplist" id="9199"><left>%d</left><top>%d</top><width>%d</width><height>118</height><orientation>horizontal</orientation>'
                        '<itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords></control>' % (M, TAB_TOP, W - 2 * M))
    row.append(ET.fromstring(_tab(9200, 'For you', _is('tabi', 0), '', downs['9200'])))
    row.append(ET.fromstring(_tab(9201, 'Local', _is('tabi', 1), '', downs['9201'])))
    row.append(ET.fromstring(_tab(9202, 'News', _is('tabi', 2), '', news_downs)))
    for n, key in enumerate(KEYS, start=1):
        row.append(ET.fromstring(_tab(TAB_X + n, '', _is('tabc', key), '!String.IsEmpty(Window().Property(sec.cat.%s))' % key, news_downs, key)))
    _sideways(row)
    parent.insert(min(index, len(list(parent))), row)
    if separator is not None:
        parent.insert(list(parent).index(row), ET.fromstring(
            '<control type="image"><left>0</left><top>466</top><width>%d</width><height>2</height><texture colordiffuse="%s">special://skin/extras/portrait/white.png</texture></control>'
            % (W, separator.find('texture').get('colordiffuse') or '33FFFFFF')))
    for node in list(root.iter('control')):
        if node.get('id') == '9002':                      # Refresh: the page already refreshes itself
            for holder in root.iter():
                if node in list(holder):
                    holder.remove(node)
    edit = next(c for c in root.iter('control') if c.get('id') == '9003')
    holder = next(h for h in root.iter() if edit in list(h))
    at = list(holder).index(edit)
    holder.remove(edit)
    holder.insert(at, edit_pill(W - M - EDIT_W, 31))
    for button in root.iter('control'):
        if button.get('id') == '9001':
            for tag in ('onright',):
                for n in button.findall(tag):
                    n.text = '9003'
    _centre_local_empty(root)
    return ET.tostring(root, encoding='unicode')


def _centre_local_empty(root):
    """Local with no area chosen: the antenna, the words and the button sit in the middle of the screen and fully on it (the phone's column
    put them a third of the way across and the button below the foot of the window)."""
    group = next((g for g in root.iter('control') if g.get('type') == 'group' and 'local.empty' in (g.findtext('visible') or '')), None)
    if group is None:
        return
    for node in group.iter('control'):
        top, left, width = (node.findtext(k) for k in ('top', 'left', 'width'))
        if top is None or left is None:
            continue
        node.find('top').text = str(int(top) - 230)
        if node.get('type') == 'image':
            node.find('left').text = str(960 - int(width) // 2)
        elif node.get('type') == 'label' and int(width) < 1000:
            node.find('left').text = str(960 - int(width) // 2)
        elif node.get('type') == 'group':
            node.find('left').text = str(960 - int(width) // 2)


def install(skin):
    target = Path(skin) / '1080i' / 'IOSLive.xml'
    if not target.is_file():
        raise ValueError('Place the shared page first (column.install): IOSLive.xml')
    text = target.read_text(encoding='utf-8')
    if 'id="9199"' in text:
        return []
    target.write_text(place(text), encoding='utf-8')
    return ['IOSLive.xml']
