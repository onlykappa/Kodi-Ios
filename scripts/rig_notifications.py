"""Seeds the desktop Kodi rig with sample notifications (the shapes in docs/design/notifications-redesign-mockups.html) and colour-gradient poster files,
so the Notifications page and its detail sheets can be looked at (kodi_rig.py open notifications). Rig only; nothing here goes into the app. Evidence class: desktop Kodi rig.
usage: KODI_RIG_HOME=... python3 -B scripts/rig_notifications.py"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
RIG = Path(os.environ.get('KODI_RIG_HOME', Path.home() / '.cache/kodi-rig'))
DATA = RIG / 'home/.kodi/userdata/addon_data/service.kodi.ios.bootstrap'
POSTERS = {'movie:man of steel:2013': ('#1d4e89', '#0b1f3a'), 'movie:the further mis-adventures of cliff booth:2026': ('#8c6d1f', '#2b2208'),
           'movie:the hunger games: sunrise on the reaping:2026': ('#7a1f1f', '#250909'), 'movie:dune: part two:2024': ('#9b5a1a', '#2d1a08')}


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    art = {}
    for n, (key, (a, b)) in enumerate(POSTERS.items()):
        path = DATA / ('poster%d.png' % n)
        subprocess.run(['convert', '-size', '200x300', 'gradient:%s-%s' % (a, b), str(path)], check=True)
        art[key] = {'poster': str(path)}
    (DATA / 'drive-library-art.json').write_text(json.dumps(art))
    now = time.time()

    def n(minutes, kind, title, text, action='', read=False):
        return {'id': '%d-%d' % (now * 1000, minutes), 'time': now - minutes * 60, 'kind': kind, 'title': title, 'text': text, 'action': action, 'read': read}
    items = [n(13, 'general', 'Elementum', 'Not Found'),
             n(16, 'problem', 'Sign in to Google Drive again', 'Copies and preparation wait for it'),
             n(17, 'problem', 'Sign in to Google Drive again', 'Copies and preparation wait for it'),
             n(29, 'update', 'Kodi-iOS-Customized-Touch-r10 (build 827) is available', 'Tap to update', 'RunScript(service.kodi.ios.bootstrap,check_updates)'),
             n(180, 'general', 'Add-ons', 'Add-on updates available', read=True),
             n(181, 'general', 'Add-ons', 'Add-on updates available', read=True),
             n(840, 'general', '[COLOR yellow]THE FURTHER MIS-ADVENTURES OF CLIFF BOOTH (2026)[/COLOR]', 'Removed 2 duplicate sources from list', read=True),
             n(842, 'general', '[COLOR yellow]The Hunger Games: Sunrise on the Reaping (2026)[/COLOR]', '', read=True),
             n(900, 'problem', "Couldn't download to Google Drive", 'Man Of Steel: AllDebrid blocked this sign-in; open the AllDebrid email', read=True),
             n(1500, 'drive', 'Uploaded to Google Drive', '3 videos in Kodi Downloads', read=True)]
    (DATA / 'notices.json').write_text(json.dumps(items))
    print('seeded %d notices in %s' % (len(items), DATA))


if __name__ == '__main__':
    main()
