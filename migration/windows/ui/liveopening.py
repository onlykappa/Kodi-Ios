"""Windows-only live channel opening ring (1080i/IOSWinLiveOpening.xml), owner 2026-12-14: a channel opens in about a second, so no full card, only a turning ring.

The Live page's channel press showed no sign anything was happening (the page behind just sat there). This is the whole answer: the page behind is dimmed a little
and one blue ring turns in the middle until the first picture. The ring is shown by live_opening_ring.show (resources/lib) the moment a channel is pressed, before any
lookup, and closed by live.watch at the first picture or when nothing starts. Back or Esc cancels (the channel list stays where it was).
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import portrait as p

WINDOW = 'IOSWinLiveOpening.xml'
RING = 120
SHADE = '8C000000'                      # black at 55 %: the page behind stays readable, the ring stands out
BLUE = 'FF0A84FF'


def xml():
    x, y = (1920 - RING) // 2, (1080 - RING) // 2
    body = p.image(0, 0, 1920, 1080, p.MEDIA + 'white.png', SHADE)
    body += p.image(x, y, RING, RING, p.MEDIA + 'ring.png', BLUE,
                    '<animation effect="rotate" end="-360" center="auto" time="1000" loop="true" reversible="false" condition="true">Conditional</animation>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- Kodi-iOS desktop: Windows live channel opening ring -->\n'
            '<window><defaultcontrol always="true">9001</defaultcontrol>'
            '<animation effect="fade" start="0" end="100" time="120">WindowOpen</animation><animation effect="fade" start="100" end="0" time="120">WindowClose</animation>'
            '<controls>%s<control type="button" id="9001"><left>0</left><top>0</top><width>1</width><height>1</height><texturefocus /><texturenofocus /></control></controls></window>\n') % body


def install(skin):
    target = Path(skin) / '1080i' / WINDOW
    text = xml()
    if target.is_file() and target.read_text(encoding='utf-8') == text:
        return []
    target.write_text(text, encoding='utf-8')
    return [WINDOW]
