"""Windows-only landscape start-up: Fuse's "Arctic Fuse - Reticulating Splines" screen is gone, the app's own loader replaces it.

On the phone the shared generator writes an empty Custom_1198_Dialog_Startup.xml and a Startup.xml that goes straight to Home
(or shows the "Getting Kodi ready" cover on the first open) into the `portrait` folder. Windows reads `1080i`, which still held
Fuse's own two files, so its splash showed. This places the same shared files there; the cover is centred like every other
shared page (column.wrap). Kodi's own "KODI 21.3" picture is turned off by the initializer (advancedsettings splash=false).
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
sys.path.insert(0, str(HERE))
import portrait as p
import column

SPLASH = 'Custom_1198_Dialog_Startup.xml'
STARTUP = 'Startup.xml'


def files():
    return {SPLASH: p.SPLASH.decode(), STARTUP: column.wrap(p.startup_xml().decode())}


def install(skin):
    out = []
    for name, xml in files().items():
        (Path(skin) / '1080i' / name).write_text(xml, encoding='utf-8')
        out.append(name)
    return out
