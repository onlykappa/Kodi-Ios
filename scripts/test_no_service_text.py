"""The no-streaming-service notification follows the VPN check (ISSUE-698)."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'migration/bundled-bootstrap/resources/lib'))
import own_play
class Text(unittest.TestCase):
 def test_with_a_vpn_it_never_asks_for_one(self):
  for why,key in (('',True),('',False),('service_refused',True)):
   t=own_play.no_service_text(why,'tunnel',key);self.assertNotIn('VPN',t);self.assertTrue(t.endswith('Trying peers'),t)
 def test_without_a_vpn_it_says_so(self):
  self.assertEqual(own_play.no_service_text('','direct',True),'No streaming service could play this. A VPN is needed to stream from peers')
 def test_unknown_state_is_soft(self):
  self.assertIn('Use a VPN',own_play.no_service_text('','unknown',True))
 def test_no_key_and_refused_are_named(self):
  self.assertTrue(own_play.no_service_text('','tunnel',False).startswith('No streaming service is signed in'))
  self.assertTrue(own_play.no_service_text('service_refused','tunnel',True).startswith('Your streaming service said no'))
 def test_a_slow_fetch_is_named(self):
  self.assertEqual(own_play.no_service_text('slow_fetch','tunnel',True),'Your streaming service is still fetching this. Trying peers')
if __name__=='__main__':unittest.main()
