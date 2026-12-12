"""Windows-only: toasts that only get in the way are not drawn.

PC tester, package #85, a first launch: "Magneto Module: Error cleaning Settings.xml. Old settings.xml files restored", "Elementum daemon has started" and
"Add-on updates available" popped up over the header tabs. The first two are Elementum's own housekeeping and the third is Kodi's: the app has its own update check
(updater.py). The toast window is the shared banner (heading in control 401, text in 402); here its drawn group is hidden for exactly these messages. Every other toast,
including errors and the app's own, is drawn as before.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

QUIET = (
    'String.Contains(Control.GetLabel(401),Magneto)',
    'String.Contains(Control.GetLabel(401),Elementum)',
    'String.Contains(Control.GetLabel(402),Elementum daemon)',
    'String.Contains(Control.GetLabel(402),updates available)',
)
CONDITION = '![%s]' % ' | '.join(QUIET)


def place(page_xml):
    root = ET.fromstring(page_xml)
    controls = root.find('controls')
    group = next((c for c in controls.findall('control') if c.get('type') == 'group'), None)
    if group is None:
        raise ValueError('The notification dialog has no banner group')
    if group.find('visible') is None:
        ET.SubElement(group, 'visible').text = CONDITION
    return ET.tostring(root, encoding='unicode')


def install(skin):
    target = Path(skin) / '1080i' / 'DialogNotification.xml'
    if not target.is_file():
        return []
    target.write_text(place(target.read_text(encoding='utf-8')), encoding='utf-8')
    return ['DialogNotification.xml']
