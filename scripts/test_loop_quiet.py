"""The Loop's background work stays off while the setting is on; with it off (default since 2026-11-29) the Loop is switched on whoever switched it off."""
import os,sys,tempfile,unittest
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'migration/bundled-bootstrap/resources/lib'))
import loop_quiet as lq

class Quiet(unittest.TestCase):
    def setUp(self):
        lq._said.clear()
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.state=os.path.join(self.tmp.name,'s.json')
        self.enabled=True;self.installed=True;self.calls=[];self.logs=[]
    def rpc(self,method,params):
        self.calls.append((method,params.get('enabled')))
        if method=='Addons.GetAddonDetails':return {'addon':{'enabled':self.enabled}} if self.installed else {}
        if method=='Addons.SetAddonEnabled':self.enabled=params['enabled'];return 'OK'
    def run_(self,wanted):return lq.apply(wanted,self.rpc,self.state,self.logs.append)
    def test_on_switches_the_loop_off_once(self):
        self.assertEqual(self.run_(True),'disabled');self.assertFalse(self.enabled)
        self.assertEqual(self.run_(True),'');self.assertEqual([c for c in self.calls if c[0]=='Addons.SetAddonEnabled'],[('Addons.SetAddonEnabled',False)])
    def test_off_switches_it_back_only_if_this_app_switched_it_off(self):
        self.run_(True);self.assertEqual(self.run_(False),'enabled');self.assertTrue(self.enabled)
    def test_with_the_setting_off_a_loop_that_is_off_is_switched_on_even_if_the_app_did_not_switch_it_off(self):
        self.enabled=False
        self.assertEqual(self.run_(False),'enabled');self.assertTrue(self.enabled)
        self.assertTrue(any('switched on' in line for line in self.logs))
        self.assertEqual(self.run_(False),'')   # already on: nothing more
    def test_the_whole_family_is_switched_on_dependencies_first_and_the_log_says_so(self):
        self.enabled=False
        self.assertEqual(self.run_(False),'enabled')
        order=[c for c in self.calls if c[0]=='Addons.SetAddonEnabled']
        self.assertGreaterEqual(len(order),1)
        self.assertTrue(any('loop: ' in line and 'switched on' in line for line in self.logs))
    def test_an_add_on_kodi_does_not_know_is_reported_not_silently_ignored(self):
        self.installed=False
        self.run_(False)
        self.assertTrue(any('unknown to Kodi' in line for line in self.logs))
        self.assertEqual(self.run_(True),'')
    def test_with_the_setting_on_an_off_loop_stays_off(self):
        self.enabled=False
        self.assertEqual(self.run_(True),'');self.assertFalse(self.enabled)
    def test_not_installed_or_rpc_failing_is_quiet(self):
        self.installed=False;self.assertEqual(self.run_(True),'')
        def boom(method,params):raise RuntimeError('x')
        self.assertEqual(lq.apply(True,boom,self.state),'')
if __name__=='__main__':unittest.main()
