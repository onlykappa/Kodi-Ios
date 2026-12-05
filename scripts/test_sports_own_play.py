"""A tap on one of our own sources plays it (build 1041 log 062ab662: the tap fell through to JetExtractors and was refused)."""
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import own_sources as o  # noqa: E402
import sports_jet as sj  # noqa: E402


def play(link):
    played, logs = [], []
    fake = NS(Player=lambda: NS(play=lambda *a: played.append(a)), log=lambda *a: None, LOGINFO=1)
    value = json.dumps({'e': o.NAME, 'l': link})
    with patch.object(sj, 'import_jet', side_effect=AssertionError('JetExtractors was called for one of our own sources')), \
            patch.dict(sys.modules, {'xbmc': fake, 'xbmcgui': NS()}):
        ok = sj.play_one(value, logs.append)
    return ok, played, logs


class OwnPlay(unittest.TestCase):
    def test_a_plain_playlist_address_plays_directly_with_its_headers(self):
        address = 'https://host.example.net/live/index.m3u8|User-Agent=x&Referer=https%3A%2F%2Fsite.example.net%2F'
        ok, played, logs = play({'address': address, 'embed': '', 'embed_referer': ''})
        self.assertTrue(ok)
        self.assertEqual(played, [(address,)])
        self.assertTrue(any('directly' in line for line in logs))

    def test_an_embed_goes_through_our_local_proxy_and_the_script_holds_it(self):
        class Proxy:
            def open(self, embed, referer):
                self.seen = (embed, referer)
                return 'http://127.0.0.1:5555/p/abc/index.m3u8'
        proxy = Proxy()
        import own_proxy
        with patch.object(own_proxy, 'shared', return_value=proxy):
            ok, played, logs = play({'address': 'https://x.example.net/a.m3u8', 'embed': 'https://gooz.example.net/embed/9', 'embed_referer': 'https://golygoals.com/'})
        self.assertTrue(ok)
        self.assertEqual(proxy.seen, ('https://gooz.example.net/embed/9', 'https://golygoals.com/'))
        self.assertEqual(played, [('http://127.0.0.1:5555/p/abc/index.m3u8',)])
        self.assertEqual(sj._play_session.proxy_url, 'http://127.0.0.1:5555/p/abc/index.m3u8')   # the script stays alive while the proxy is used
        sj._play_session.proxy_url = None

    def test_the_branch_is_before_jet_in_play_one(self):
        text = (ROOT / 'migration/bundled-bootstrap/resources/lib/sports_jet.py').read_text()
        self.assertLess(text.index('own_sources.NAME'), text.index("module, reason = import_jet()\n    if module is None:\n        raise RuntimeError('JetExtractors missing"))


if __name__ == '__main__':
    unittest.main()
