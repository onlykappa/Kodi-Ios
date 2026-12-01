import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('skin_identity', ROOT/'migration/bundled-bootstrap/resources/lib/skin_identity.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


class SkinIdentityTests(unittest.TestCase):
 def test_native_transition_patch_keeps_old_and_new_ids(self):
  base=(ROOT/'migration/ios-portrait/kodi-21.3-portrait.patch').read_text()
  transition=(ROOT/'migration/ios-portrait/reimagined-skin-id.patch').read_text()
  self.assertIn('g_SkinInfo->ID() == "'+m.LEGACY_ID+'"',base)
  self.assertIn('g_SkinInfo->ID() == "'+m.LEGACY_ID+'"',transition)
  self.assertIn('g_SkinInfo->ID() == "'+m.SKIN_ID+'"',transition)
  self.assertIn('const std::string iosSkin = "'+m.SKIN_ID+'"',transition)
  self.assertIn('SETTING_LOOKANDFEEL_SKINTHEME, theme',transition)
  self.assertIn('SETTING_LOOKANDFEEL_SKINCOLORS, colors',transition)
  self.assertIn('SETTING_LOOKANDFEEL_FONT, font',transition)
 def test_copy_preserves_originals_and_newer_preferences_and_can_resume(self):
  with tempfile.TemporaryDirectory() as t:
   profile=Path(t);old=profile/'addon_data'/m.LEGACY_ID;old.mkdir(parents=True)
   (old/'settings.xml').write_text('old preferences')
   nodes=profile/'addon_data/script.skinvariables/nodes'/m.LEGACY_ID;nodes.mkdir(parents=True)
   (nodes/'menu.json').write_text('old menu')
   view=profile/'addon_data/script.skinvariables'/(m.LEGACY_ID+'-viewtypes.json');view.write_text('old views')
   self.assertEqual(len(m.copy_preferences(profile)),3)
   self.assertEqual(view.with_name(m.SKIN_ID+'-viewtypes.json').read_text(),'old views')
   new=profile/'addon_data'/m.SKIN_ID
   self.assertEqual((new/'settings.xml').read_text(),'old preferences')
   (new/'settings.xml').write_text('new preferences')
   (old/'another.xml').write_text('additional preference')
   self.assertEqual(len(m.copy_preferences(profile)),1)
   self.assertEqual((new/'settings.xml').read_text(),'new preferences')
   self.assertEqual((old/'settings.xml').read_text(),'old preferences')
 def test_refuses_symlinks(self):
  with tempfile.TemporaryDirectory() as t:
   profile=Path(t);old=profile/'addon_data'/m.LEGACY_ID;old.mkdir(parents=True)
   (old/'settings.xml').symlink_to(profile/'external')
   with self.assertRaises(ValueError):m.copy_preferences(profile)
 def test_absent_profile_is_noop(self):
  with tempfile.TemporaryDirectory() as t:self.assertEqual(m.copy_preferences(Path(t)),[])

if __name__=='__main__':unittest.main()
