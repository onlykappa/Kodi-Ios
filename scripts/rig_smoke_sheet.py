"""Run inside the desktop Kodi rig by rig_smoke.py (RunScript with this file's path): opens the choice sheet the way the
watch menu and the resume question do, with sample rows, and waits until the smoke runner closes it (Input.Back).

usage (inside Kodi): RunScript(/path/to/rig_smoke_sheet.py, watch|resume|quality|bell)"""
import os
import sys

import xbmc
import xbmcaddon
import xbmcvfs

here = xbmcaddon.Addon('service.kodi.ios.bootstrap').getAddonInfo('path')
sys.path.insert(0, os.path.join(here, 'resources', 'lib'))
import anticipated
import choice_sheet

SPECS = {
    'watch': {'badge': 'MOVIE · 2014', 'art_title': 'Sample Film', 'heading': 'Sample Film', 'sub': 'How would you like to watch?',
              'rows': [{'label': 'Download', 'detail': 'Saved to Google Drive · watch any time'},
                       {'label': 'Stream', 'detail': 'Plays now from your AllDebrid account'}]},
    'resume': {'heading': 'Sample Film', 'rows': [{'label': 'Continue from 0:42:10', 'detail': 'Where you stopped'},
                                                   {'label': 'Start from beginning', 'detail': ''}]},
    'quality': {'heading': 'Sample Film', 'sub': 'Pick a quality · 25 versions found',
                'rows': [{'label': '4K', 'detail': '3 versions', 'tag': 'BEST', 'tag_kind': 'best', 'cover': 90},
                         {'label': '1080p', 'detail': '12 versions', 'cover': 60},
                         {'label': '720p', 'detail': '10 versions', 'cover': 30}],
                'link': 'Show All 25 Links', 'foot': 'Your choice is remembered for this title.'},
    'bell': {'heading': 'New episodes \u00b7 Black Clover', 'sub': 'Next: Season 5 \u00b7 Episode 1 \u00b7 Fri 21 Nov',
             'rows': anticipated.rows({'alert': True, 'auto': False, 'on': True}), 'button': 'Done',
             'foot': 'Switch on only Alert to be told without downloading anything.'},
    'report': {'heading': 'Import finished', 'sub': '48 added to Favourites \u00b7 56 lines read',
               'rows': [{'label': 'Duplicates', 'detail': 'Tap to see which', 'tag': '3'},
                        {'label': 'Needs your answer', 'detail': 'Misspellings and several matches', 'tag': '4', 'tag_kind': 'warn'},
                        {'label': 'Not found', 'detail': 'Tap to see which', 'tag': '1', 'tag_kind': 'warn'}],
               'foot': 'Nothing was removed from your list.'},
}

name = sys.argv[1] if len(sys.argv) > 1 else 'watch'
xbmc.log('Kodi iOS rig smoke: sheet %s opened' % name, xbmc.LOGINFO)
state = [True, False]


def flip(index):
    """The bell sheet's switches flip in place (G3), as anticipated_bell.py does with the saved choice."""
    state[index] = not state[index]
    return state[index]


if name.startswith('stream'):
    # The stream quality picker (DEC-096): sample cards; 'stream_busy' shows the state right after a tap. Sample numbers, not real sources.
    import stream_quality
    cards = [{'key': '720p', 'label': '720p', 'found': True, 'size': '1.1 GB', 'tag': '', 'kind': '', 'line': 'Lighter', 'top': False},
             {'key': '1080p', 'label': '1080p', 'found': True, 'size': '2.1 GB', 'tag': 'BEST FIT', 'kind': 'best', 'line': 'Good fit', 'top': True},
             {'key': '4k', 'label': '4K', 'found': True, 'size': '9.8 GB', 'tag': 'MAY BUFFER', 'kind': 'warn', 'line': 'Fast connection', 'top': False}][::-1] + [{'key': 'sd', 'label': 'SD', 'found': False}]
    # A stand-in picture (no network in the rig): warm light with two soft shapes, written once to a temp file.
    import portrait
    import tempfile
    picture = os.path.join(tempfile.gettempdir(), 'rig-stream-fanart.png')
    if not os.path.exists(picture):
        import math

        def pixel(x, y):
            glow = max(0.0, 1 - math.hypot((x - 380) / 760, (y - 140) / 520))
            left = 1 if ((x - 330) / 150) ** 2 + ((y - 330) / 330) ** 2 < 1 else 0
            right = 1 if ((x - 900) / 160) ** 2 + ((y - 320) / 330) ** 2 < 1 else 0
            base = (int(24 + 90 * glow), int(18 + 70 * glow), int(12 + 40 * glow))
            if left:
                base = (34, 24, 18)
            if right:
                base = (150, 112, 86)
            return base + (255,)
        with open(picture, 'wb') as handle:
            handle.write(portrait._draw_png(1280, 720, pixel))
    sheet = stream_quality.Sheet(cards, 'The Bear', 'S02 \u00b7 E03', {'fanart': picture}, xbmc=xbmc, home=here, meta='\u2605 8.1 \u00b7 2018 \u00b7 Drama')
    if name == 'stream_busy':
        sheet.state['tapped'] = '1080p'
    import threading
    window = None

    def shut():
        sheet.close()
    answer = sheet.ask(wait=lambda seconds: xbmc.sleep(int(seconds * 1000)))
    xbmc.log('Kodi iOS rig smoke: sheet %s answered %s' % (name, answer), xbmc.LOGINFO)
    while not sheet.cancelled():
        xbmc.sleep(200)
    raise SystemExit
answer = choice_sheet.choose(SPECS.get(name, SPECS['watch']), path=here, toggle=flip if name == 'bell' else None)
xbmc.log('Kodi iOS rig smoke: sheet %s answered %s' % (name, answer), xbmc.LOGINFO)
