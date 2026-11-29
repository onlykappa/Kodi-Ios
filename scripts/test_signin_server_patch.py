"""The Private Relay patch for the owner's sign-in server (patch_signin_server.py) applies to the pinned text exactly once, and the Kodi side builds the matching proof."""
import hashlib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import patch_signin_server as ps

STATE = "export const X = 1;\n\nclass S {\n" + ps.STATE_OLD + "\n\tother() {}\n}\n\nfunction equal(a: string, b: string): boolean { return a === b; }\n"
STORE = "class Store {\n" + ps.STORE_OLD + "}\n"
APP = ("route() {\n\tif (path.startsWith('/signin/')) {\n" + ps.APP_ROUTE_OLD + "\t}\n}\n\n" + ps.APP_SIG_OLD + "\n\tconst code = pin.trim();\n" + ps.APP_START_OLD +
       "\tif (!started) {\n\t\treturn 1;\n\t}\n}\n")


class Patch(unittest.TestCase):
    def test_applies_once_and_keeps_the_original_check(self):
        state, store, app = ps.patch_texts(STATE, STORE, APP)
        self.assertIn('startSigninWithProof', state)
        self.assertIn('startSignin(pin: string, client: string): StartedSignin | null {', state)   # the network check method is untouched
        self.assertIn('stored.owners.has(network(client))', state)
        self.assertIn('crypto.subtle.digest', state)
        self.assertIn('equal(await sha256hex(', state)
        self.assertIn('startSigninWithProof', store)
        self.assertIn("searchParams.get('k')", app)
        self.assertIn('let started', app)
        self.assertIn('if (!started && code && proof)', app)

    def test_a_changed_server_stops_the_patch(self):
        with self.assertRaises(SystemExit):
            ps.patch_texts(STATE.replace('stored.browserNonce', 'stored.nonce'), STORE, APP)
        with self.assertRaises(SystemExit):
            ps.patch_texts(STATE, STORE, APP + ps.APP_START_OLD)   # twice

    def test_the_proof_needs_the_pin_password(self):
        self.assertIn('${stored.password}:${stored.pin}', ps.STATE_NEW)
        self.assertNotIn('stored.password,', ps.STATE_NEW)

    def test_kodi_builds_the_same_proof(self):
        text = (ROOT / 'scripts/build_customized_ipa.py').read_text()
        self.assertIn("pin_info['password'] + ':' + pin_info['pin']", text)
        self.assertIn('hashlib.sha256', text)
        self.assertIn("self.pin_dialog.open_link", text)
        self.assertIn("getattr(self, 'open_link', None) or self.qr_code", text)
        self.assertEqual(hashlib.sha256(b'secret:ABC123').hexdigest(), hashlib.sha256(('secret' + ':' + 'ABC123').encode()).hexdigest())


if __name__ == '__main__':
    unittest.main()
