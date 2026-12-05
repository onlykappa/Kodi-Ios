"""Umbrella is packed in the app (owner, 2026-12-04): pinned like the other packed add-ons, and the app's hooks into it are applied while building (the app folder is
read-only on the phone). Uses the preserved Umbrella archive that is in the repository."""
import json,py_compile,sys,tempfile,unittest,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'));sys.dont_write_bytecode=True
import provider_addons as pa
import build_customized_ipa as build
ZIP=ROOT/'migration/addon-preserve/plugin.video.umbrella-6.8.02.zip'

class Bundled(unittest.TestCase):
 def test_umbrella_is_pinned_to_the_preserved_archive_and_installed_into_the_app(self):
  lock=json.loads(pa.LOCK.read_text());spec=next(s for s in lock['packages'] if s['id']=='plugin.video.umbrella')
  self.assertEqual(spec['install'],'app');self.assertEqual(spec['version'],'6.8.02');self.assertIn('plugin.video.umbrella',lock['sports_roots'])
  data=ZIP.read_bytes();self.assertEqual(pa.digest(data),spec['sha256'])
  pa.members(data,'plugin.video.umbrella/')   # no native code, no unsafe paths
  self.assertEqual(json.loads((ROOT/'migration/umbrella/source-lock.json').read_text())['package']['sha256'],spec['sha256'])
 def test_the_hooks_are_applied_at_build_time_and_the_files_still_compile(self):
  with tempfile.TemporaryDirectory() as tmp:
   zipfile.ZipFile(ZIP).extractall(tmp)
   entries=build.hook_umbrella(tmp)
   self.assertEqual({e['path'] for e in entries},{'resources/lib/windows/source_results.py','resources/lib/modules/sources.py','resources/lib/debrid/alldebrid.py','resources/settings.xml'})
   for e in entries:
    self.assertNotEqual(e['before_sha256'],e['after_sha256']);self.assertEqual(pa.digest((Path(tmp)/'plugin.video.umbrella'/e['path']).read_bytes()),e['after_sha256'])
    if e['path'].endswith('.xml'):continue
    py_compile.compile(str(Path(tmp)/'plugin.video.umbrella'/e['path']),cfile=str(Path(tmp)/'x.pyc'),doraise=True)
 def test_the_external_providers_notice_is_already_seen_in_the_packed_copy(self):
  import xml.etree.ElementTree as ET
  with tempfile.TemporaryDirectory() as tmp:
   zipfile.ZipFile(ZIP).extractall(tmp);build.hook_umbrella(tmp)
   node=next(x for x in ET.parse(Path(tmp)/'plugin.video.umbrella/resources/settings.xml').iter('setting') if x.get('id')=='umbrella.externalWarning')
   self.assertEqual(node.findtext('default'),'true')
 def test_a_build_without_umbrella_has_nothing_to_hook(self):
  with tempfile.TemporaryDirectory() as tmp:self.assertEqual(build.hook_umbrella(tmp),[])
if __name__=='__main__':unittest.main()
