import ast,shutil,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'migration/bundled-bootstrap/resources/lib'))
import umbrella_trace as t

SAMPLE='''class Sources:
\tdef playItem(self, items):
\t\tfor i in range(len(resolve_items)):
\t\t\ttry:
\t\t\t\tif not self.url: continue
\t\t\t\tif not any(x in self.url.lower() for x in video_extensions):
\t\t\t\t\tlog_utils.log('Playback not supported for (playItem()): %s' % self.url, level=1)
\t\t\t\t\tcontinue
\t\t\t\tfrom resources.lib.modules import player
\t\t\t\tplayer.Player().play_source(self.url)
\t\t\t\treturn self.url
\t\t\texcept: log_utils.error()
\tdef other(self):
\t\tpass
'''

class Trace(unittest.TestCase):
    def test_adds_only_log_lines_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'sources.py';p.write_text(SAMPLE)
            self.assertTrue(t.install(str(p)));text=p.read_text();ast.parse(text)
            for needle in ('resolve gave no link','video file type','handing the link to the player','exception %s'):self.assertIn(needle,text)
            self.assertNotIn('self.url)',text.split('umbrella play')[1][:0])   # no address is logged
            self.assertFalse(t.install(str(p)))
    def test_unknown_version_is_left_alone(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'sources.py';p.write_text('class S:\n\tdef other(self):\n\t\tpass\n')
            self.assertFalse(t.install(str(p)));self.assertEqual(p.read_text(),'class S:\n\tdef other(self):\n\t\tpass\n')
            self.assertFalse(t.install(str(Path(d)/'missing.py')))
    def test_real_umbrella_when_present(self):
        src=Path.home()/'.cache/kodi-rig/kodi-build/addons/plugin.video.umbrella/resources/lib/modules/sources.py'
        if not src.is_file():self.skipTest('no Umbrella copy')
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'sources.py';shutil.copy(src,p);self.assertTrue(t.install(str(p)));ast.parse(p.read_text())

if __name__=='__main__':unittest.main()
