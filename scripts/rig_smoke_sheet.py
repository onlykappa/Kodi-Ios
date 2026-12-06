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


if name == 'upnext':
    # The Up Next card (DEC-101) over the last seconds of an episode: sample show, a real poster from the rig's thumbnail cache as the picture. The rig screen is portrait, so
    # the landscape card shows squeezed: this checks the pieces (picture, texts, pills), not the phone's shape.
    import glob
    import up_next
    posters = sorted(glob.glob(os.path.join(xbmcvfs.translatePath('special://profile/Thumbnails'), '*', '*.jpg')))
    thumb = next((f for f in posters if os.path.getsize(f) > 20000), '')
    cards = up_next.Cards(__import__('xbmcgui'), xbmc, home=here)
    cards.show({'showtitle': 'Superstore', 'season': 2, 'episode': 4, 'art': {'fanart': thumb}}, 3, False)
    while cards.window is not None:
        xbmc.sleep(200)
    raise SystemExit
if name.startswith('stream'):
    # The stream quality picker (DEC-096): sample cards; 'stream_busy' shows the state right after a tap. Sample numbers, not real sources.
    import stream_quality
    import own_pipeline
    GB = 1 << 30
    case = name.split('_')[1] if '_' in name else ''
    best = {'4k': '4k', '720': '720p', 'sd': 'sd'}.get(case, '1080p')
    sizes = {'4k': 12.4, '1080p': 3.2, '720p': 1.4, 'sd': 0.7}
    rows = [{'provider': 'local', 'torrent_hash': str(n) * 40, 'quality': k, 'size': int(sizes[k] * GB), 'seeders': 9, 'name': 'Sample.%s' % k, 'site': 'a', 'cache': own_pipeline.CACHED}
            for n, k in enumerate(('4k', '1080p', '720p', 'sd')) if not (k == '4k' and case == '')]
    rows.sort(key=lambda r: r['quality'] != best)       # the first row is what Best match plays: the best fit
    cards = [] if case == 'finding' else stream_quality.model(rows)       # 'finding': the card as it opens, before anything is found
    # A real poster from the rig's own thumbnail cache stands in for the TMDb poster (no network in the rig).
    import glob
    posters = sorted(glob.glob(os.path.join(xbmcvfs.translatePath('special://profile/Thumbnails'), '*', '*.jpg')))
    poster = next((f for f in posters if os.path.getsize(f) > 20000), '')
    sheet = stream_quality.Sheet(cards, 'Dune: Part Two', '2024 \u00b7 2 h 46 min', {'poster': poster}, xbmc=xbmc, home=here)
    if name in ('stream_busy', 'stream_dlbusy'):
        sheet.state['tapped'] = '1080p'
    if name.startswith('stream_dl'):
        # DEC-103 proposal, wording only: the Download version of the same card (rig preview; nothing in the app changes yet).
        real = sheet.props
        def worded():
            out = real()
            out['head'] = out['head'].replace('to play', 'to download')
            out['hint'] = out['hint'].replace('Opening', 'Starting').replace('\u2026', ' download\u2026') if out.get('busy') else out['hint']
            return out
        sheet.props = worded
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
