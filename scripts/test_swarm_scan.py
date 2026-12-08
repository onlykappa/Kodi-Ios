"""swarm_scan: the quick tracker look before peers are tried (owner log 8b99f0e2): a real UDP tracker on localhost, the ranking and the short wait for a swarm nobody was seen in."""
import socket
import struct
import sys
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'migration/bundled-bootstrap/resources/lib'))
import p2p_rules  # noqa: E402
import swarm_scan  # noqa: E402
import ticker  # noqa: E402

A, B, C = 'a' * 40, 'b' * 40, 'c' * 40


def tracker(counts, silent=False):
    """A tiny UDP tracker on 127.0.0.1: answers connect and scrape from `counts` {hash: (seeders, leechers)}. -> (port, stop)."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(('127.0.0.1', 0))
    sock.settimeout(0.1)
    done = threading.Event()

    def serve():
        while not done.is_set():
            try:
                data, who = sock.recvfrom(2048)
            except socket.timeout:
                continue
            if silent:
                continue
            if len(data) == 16 and struct.unpack('>QI', data[:12]) == (swarm_scan.PROTOCOL, 0):
                sock.sendto(struct.pack('>II', 0, struct.unpack('>I', data[12:16])[0]) + b'CONNECT1', who)
            elif len(data) >= 36 and struct.unpack('>I', data[8:12])[0] == 2:
                out = struct.pack('>II', 2, struct.unpack('>I', data[12:16])[0])
                for n in range((len(data) - 16) // 20):
                    seeders, leechers = counts.get(data[16 + 20 * n:36 + 20 * n].hex(), (0, 0))
                    out += struct.pack('>III', seeders, 0, leechers)
                sock.sendto(out, who)
    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    return sock.getsockname()[1], lambda: (done.set(), thread.join(1), sock.close())


class Scan(unittest.TestCase):
    def setUp(self):
        swarm_scan._REMEMBERED.clear()

    def test_live_counts_come_back_from_a_real_udp_tracker(self):
        port, stop = tracker({A: (40, 7), B: (0, 0)})
        try:
            got = swarm_scan.scan([{'torrent_hash': A}, {'torrent_hash': B}], timeout=2, trackers=['udp://127.0.0.1:%d/announce' % port])
        finally:
            stop()
        self.assertEqual(got, {A: (40, 7), B: (0, 0)})

    def test_the_best_answer_over_trackers_wins_and_a_silent_one_costs_only_the_timeout(self):
        p1, s1 = tracker({A: (3, 1)})
        p2, s2 = tracker({A: (90, 4)})
        p3, s3 = tracker({A: (500, 500)}, silent=True)
        try:
            got = swarm_scan.scan([{'torrent_hash': A}], timeout=0.6, trackers=['udp://127.0.0.1:%d/a' % p for p in (p1, p2, p3)])
        finally:
            for s in (s1, s2, s3):
                s()
        self.assertEqual(got, {A: (90, 4)})

    def test_nothing_answering_is_an_empty_answer_not_an_error(self):
        port, stop = tracker({}, silent=True)
        try:
            self.assertEqual(swarm_scan.scan([{'torrent_hash': A}], timeout=0.3, trackers=['udp://127.0.0.1:%d/a' % port]), {})
        finally:
            stop()
        self.assertEqual(swarm_scan.scan([{'torrent_hash': ''}], timeout=0.1), {})

    def test_trackers_of_puts_the_known_ones_first_and_adds_the_magnets_udp_ones(self):
        got = swarm_scan.trackers_of([{'magnet': 'magnet:?xt=urn:btih:x&tr=udp%3A%2F%2Fmine.example%3A80%2Fannounce&tr=http%3A%2F%2Fno.example'}])
        self.assertEqual(got[0], swarm_scan.TRACKERS[0])
        self.assertIn('udp://mine.example:80/announce', got)
        self.assertFalse(any(u.startswith('http') for u in got))
        self.assertLessEqual(len(got), swarm_scan.MAX_TRACKERS)

    def test_apply_marks_live_and_dead(self):
        rows = [{'torrent_hash': A, 'seeders': 9}, {'torrent_hash': B, 'seeders': 8}, {'torrent_hash': C, 'seeders': 3}]
        self.assertEqual(swarm_scan.apply(rows, {A: (40, 7), B: (0, 0)}), (2, 1, 1))
        self.assertEqual((rows[0]['seeders'], rows[0]['dead']), (40, False))
        self.assertTrue(rows[1]['dead'])
        self.assertNotIn('dead', rows[2])                       # no tracker answered: unknown, unchanged


class Order(unittest.TestCase):
    def row(self, h, quality, seeders, dead=False):
        return {'torrent_hash': h, 'quality': quality, 'seeders': seeders, 'size': 3 << 30, 'name': 'Movie', 'dead': dead}

    def test_a_swarm_nobody_was_seen_in_goes_last_even_at_a_better_quality(self):
        rows = [self.row(A, '1080p', 9, dead=True), self.row(B, '720p', 6), self.row(C, '1080p', 5)]
        self.assertEqual([c['torrent_hash'][0] for c in p2p_rules.rank(rows)], ['c', 'b', 'a'])

    def test_a_dead_swarm_gets_the_short_wait_and_a_live_one_the_usual(self):
        class Home:
            def getProperty(self, name):
                return ''
        now = [0.0]
        dead, live = p2p_rules.Patience(Home(), 60, lambda: now[0], dead=True), p2p_rules.Patience(Home(), 60, lambda: now[0])
        self.assertEqual((dead(), live()), (p2p_rules.DEAD_WAIT, p2p_rules.NO_DATA_WAIT))


class Slow(unittest.TestCase):
    class Home:
        pct = 0

        def getProperty(self, name):
            return str(self.pct) if name == 'IOSTorrent.Pct' else ''

    def climb(self, spare, steps):
        home, now = self.Home(), [0.0]
        wait = p2p_rules.Patience(home, 60, lambda: now[0], spare=spare)
        wait()
        out = []
        for t, pct in steps:
            now[0], home.pct = float(t), pct
            out.append(wait())
        return wait, out

    def test_a_weak_peer_is_dropped_when_another_swarm_waits(self):
        # owner log 8b99f0e2 try 2: 1 % at 18 s, 5 % at 27 s, 12 % at 42 s: more than 90 s still to go
        wait, got = self.climb(True, [(18, 1), (27, 5), (33, 8)])
        self.assertEqual(got[-1], 0.001)
        self.assertIn('too slow', wait.reason())

    def test_the_same_pace_keeps_going_when_it_is_the_last_swarm(self):
        _, got = self.climb(False, [(18, 1), (27, 5), (33, 8)])
        self.assertEqual(got[-1], 60)

    def test_a_good_pace_is_never_dropped(self):
        _, got = self.climb(True, [(3, 4), (10, 30), (20, 60), (26, 85)])
        self.assertEqual(got[-1], 60)


class Stuck(unittest.TestCase):
    def test_the_stuck_log_names_where_each_thread_waits(self):
        gate = threading.Event()
        thread = threading.Thread(target=lambda: gate.wait(5), name='driver', daemon=True)
        thread.start()
        try:
            lines = ticker.stacks()
        finally:
            gate.set()
        mine = [x for x in lines if x.startswith('driver')]
        self.assertTrue(mine and 'wait' in mine[0] and 'threading.py' in mine[0], lines)


class Remembered(unittest.TestCase):
    def setUp(self):
        swarm_scan._REMEMBERED.clear()

    def run_two(self, second_at):
        calls = []

        def scrape(url, hashes, timeout):
            calls.append(url)
            return {A: (5, 2)}
        first = swarm_scan.scan([{'torrent_hash': A}], trackers=['udp://t/a'], scrape=scrape, clock=lambda: 10.0)
        second = swarm_scan.scan([{'torrent_hash': A}], trackers=['udp://t/a'], scrape=scrape, clock=lambda: second_at)
        return first, second, calls

    def test_a_second_scan_inside_the_window_asks_nobody(self):
        first, second, calls = self.run_two(60.0)
        self.assertEqual(first, {A: (5, 2)})
        self.assertEqual(second, first)
        self.assertEqual(len(calls), 1)

    def test_a_fresh_scan_asks_again_inside_the_window(self):
        calls = []

        def scrape(url, hashes, timeout):
            calls.append(url)
            return {A: (len(calls), 0)}
        swarm_scan.scan([{'torrent_hash': A}], trackers=['udp://t/a'], scrape=scrape, clock=lambda: 10.0)
        again = swarm_scan.scan([{'torrent_hash': A}], trackers=['udp://t/a'], scrape=scrape, clock=lambda: 11.0, fresh=True)
        self.assertEqual((len(calls), again), (2, {A: (2, 0)}))

    def test_after_the_window_it_asks_again(self):
        _, _, calls = self.run_two(10.0 + swarm_scan.REMEMBER + 1)
        self.assertEqual(len(calls), 2)


class ManyOpenSockets(unittest.TestCase):
    """The phone's service has over a hundred threads with their own sockets: a tracker socket numbered 1024 or more must still be read (select.select raises ValueError there, and the
    scan silently found nobody: owner iPhone 16 log c2d9ed2c, 0 of 22 answered)."""

    def test_a_high_numbered_socket_still_gets_its_answer(self):
        import resource
        soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
        if soft < 1300:
            resource.setrlimit(resource.RLIMIT_NOFILE, (min(hard, 1300) if hard > 0 else 1300, hard))
        filler = []
        try:
            while True:
                filler.append(socket.socket(socket.AF_INET, socket.SOCK_DGRAM))
                if filler[-1].fileno() > 1030:
                    break
            port, stop = tracker({A: (9, 3)})
            try:
                got = swarm_scan.scan([{'torrent_hash': A}], timeout=2, trackers=['udp://127.0.0.1:%d/announce' % port])
            finally:
                stop()
            self.assertEqual(got, {A: (9, 3)})
        finally:
            for f in filler:
                f.close()


if __name__ == '__main__':
    unittest.main()
