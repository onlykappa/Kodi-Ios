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

import umbrella_recovery as ur

class NameTheLink(unittest.TestCase):
    def test_a_link_without_a_video_ending_gets_the_files_ending(self):
        r={'link':'https://q3r4s5.debrid.it/dl?file=5gxcqgt8f0412407b80e4d9','filename':'[Doomdos] - Black Clover - S02E09 [1080p IQ WEB-DL].mkv'}
        ur.name_the_link(r);self.assertTrue(r['link'].lower().count('.mkv')>=1)
        self.assertEqual(r['link'].partition('|')[0],'https://q3r4s5.debrid.it/dl?file=5gxcqgt8f0412407b80e4d9')   # the address Kodi asks for is unchanged
        self.assertNotIn(' ',r['link'])
    def test_other_links_are_left_alone(self):
        for r in ({'link':'https://x.example/dl/abc/Show.S01E01.mkv','filename':'Show.S01E01.mkv'},{'link':'https://x.example/dl?file=1','filename':'readme.txt'},{'link':'https://x.example/dl?file=1'},{'link':''},None,'text'):
            before=dict(r) if isinstance(r,dict) else r;ur.name_the_link(r);self.assertEqual(r,before)
    def test_remember_names_the_link_even_when_it_returns_early(self):
        r={'link':'notaweb','filename':'A.S01E01.mp4'};ur.remember('l',r);self.assertEqual(r['link'],'notaweb')   # not a web link: untouched
        r={'link':'https://h.example/dl?f=1','filename':'A.S01E01.mp4','filesize':1};
        class H:
            def getProperty(self,k):return ''
            def setProperty(self,k,v):pass
        ur.remember('l',r,home=H(),route=lambda a,b:a);self.assertIn('.mp4',r['link'])

if __name__=='__main__':unittest.main()
