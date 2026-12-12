"""Windows-only: the Kodi-drawn tab bar hides until the mouse goes to the bottom of the screen (owner, 2026-12-10).

The shared pages end with a floating capsule (control group 9200, "tab bar") over a fade. On a PC that bar covers content all the time. Here it
is drawn only while one of its buttons has focus or the bottom strip (a transparent button, id 9899, 40 high across the screen) has focus: Kodi
focuses a control the mouse is over, so moving the mouse down to the edge slides the bar up, and moving onto page content hides it again.
Keyboard: the shared pages already point Down at the bar (`<ondown>9200</ondown>`), which focuses it and shows it. A click on the 40 high strip is
taken by the strip (it does nothing). Ids, actions and the tab list are the shared bar's; nothing is edited in the portrait folder.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

HOT = 9899
STRIP = 40
CANVAS = (1920, 1080)


def _bar_groups(root):
    for node in root.iter('control'):
        if node.get('type') == 'group' and node.get('id') == '9200' and 'tab bar' in (node.findtext('description') or ''):
            yield node


def _show_condition(bar):
    ids = [HOT] + [int(c.get('id')) for c in bar.iter('control') if c.get('type') == 'button' and c.get('id')]
    return ' | '.join('Control.HasFocus(%d)' % i for i in ids)


def place(page_xml):
    root = ET.fromstring(page_xml)
    parents = {child: parent for parent in root.iter() for child in parent}
    done = False
    for bar in list(_bar_groups(root)):
        show = _show_condition(bar)
        visible = bar.find('visible')
        if visible is None:
            ET.SubElement(bar, 'visible').text = show
        else:
            visible.text = '[%s] + [%s]' % (visible.text, show) if visible.text else show
        for anim in (('Visible', 'slide', '0,200', '0,0'), ('Hidden', 'slide', '0,0', '0,200')):
            node = ET.fromstring('<animation type="%s" reversible="false"><effect type="%s" start="%s" end="%s" time="220" tween="cubic" easing="out"/>'
                                 '<effect type="fade" start="%d" end="%d" time="180"/></animation>'
                                 % (anim[0], anim[1], anim[2], anim[3], 0 if anim[0] == 'Visible' else 100, 100 if anim[0] == 'Visible' else 0))
            bar.append(node)
        parent = parents[bar]
        siblings = list(parent)
        index = siblings.index(bar)
        fade = siblings[index - 1] if index else None
        if fade is not None and fade.tag == 'control' and fade.get('type') == 'image' and 'fade_up' in (fade.findtext('texture') or ''):
            fv = fade.find('visible')
            if fv is None:
                fv = ET.SubElement(fade, 'visible')
                fv.text = show
            else:
                fv.text = '[%s] + [%s]' % (fv.text, show)
            for kind, a, b in (('Visible', 0, 100), ('Hidden', 100, 0)):
                fade.append(ET.fromstring('<animation type="%s" reversible="false"><effect type="fade" start="%d" end="%d" time="200"/></animation>' % (kind, a, b)))
        done = True
    if not done:
        return page_xml
    controls = root.find('controls')
    back = (root.findtext('defaultcontrol') or '').strip()
    up = '<onup>%s</onup>' % back if back.isdigit() else ''
    controls.append(ET.fromstring('<control type="button" id="%d"><description>tab bar reveal strip</description><left>0</left><top>%d</top><width>%d</width><height>%d</height>'
                                  '<label></label><texturefocus /><texturenofocus /><onclick>noop</onclick>%s</control>' % (HOT, CANVAS[1] - STRIP, CANVAS[0], STRIP, up)))
    return ET.tostring(root, encoding='unicode')


def install(skin):
    done = []
    for path in sorted((Path(skin) / '1080i').glob('*.xml')):
        text = path.read_text(encoding='utf-8')
        if 'tab bar' not in text or 'id="9200"' not in text:
            continue
        try:
            new = place(text)
        except ET.ParseError:
            continue
        if new != text:
            path.write_text(new, encoding='utf-8')
            done.append(path.name)
    return done
