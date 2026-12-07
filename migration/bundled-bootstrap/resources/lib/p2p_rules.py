"""Peer-to-peer start-up, seeder and health rules (roadmap step 19). Plain Python.

rank() orders verified torrent candidates for direct streaming (seeders first, a size a phone can start quickly, the quality the person asked
for); stream_best() tries them one at a time, each with a bounded wait and a visible "Waiting for peers" state, records each swarm in the shared
source health so a dead one is not retried until its cooldown ends, stops on cancel, and gives a typed outcome when nothing starts.
"""
import time

import direct_stream
import source_contract

MIN_SEEDERS = 2            # one lonely seeder rarely sustains a stream start
MAX_STREAM_BYTES = 30 << 30
FIRST_WAIT = 90
NEXT_WAIT = 60
TOTAL_WAIT = 240           # the whole direct attempt, however many swarms
MAX_TRIES = 3
MORE_WAIT = 30             # seconds a swarm may take while another one is waiting its turn
QUALITY_ORDER = {'4k': 0, '2160p': 0, '1080p': 1, '720p': 2, '480p': 3, 'sd': 4}
STATUS = 'KodiIOS.DirectStream.Status'


def key(candidate):
    return 'swarm:' + str(candidate.get('torrent_hash') or '').lower()


def viable(candidate):
    size = float(candidate.get('size') or 0)
    seeders = int(candidate.get('seeders') or 0)
    # 0 means the site did not say (several of our search sites list hashes without a count): tried last, after every source with a known count. 1 is a known lonely seeder: out.
    return (seeders >= MIN_SEEDERS or seeders == 0) and (size <= MAX_STREAM_BYTES or not size) and bool(candidate.get('torrent_hash'))


def _lonely(candidate):
    return not (int(candidate.get('seeders') or 0) >= MIN_SEEDERS or int(candidate.get('seeders') or 0) == 0)


def rank(candidates, wanted_quality='', health=None):
    """Viable candidates, swarms in cooldown left out, best first: asked-for quality, then seeders (capped so a huge count does not beat a sane size), then smaller.
    When every row is only too big (season and series packs, the usual answer for an anime episode) the smallest of those are tried rather than nothing: the engine
    fetches only the pieces of the one episode, so a pack's size is not what the phone downloads (owner log 62675475: Naruto, 11 sources, 0 worth trying)."""
    cooling = lambda c: health is not None and health.state(key(c)) == 'cooldown'
    out = [c for c in candidates if viable(c) and not cooling(c)]
    if not out:
        out = sorted((c for c in candidates if c.get('torrent_hash') and not _lonely(c) and not cooling(c)), key=lambda c: float(c.get('size') or 0))
    return sorted(out, key=lambda c: (str(c.get('quality') or '').lower() != str(wanted_quality or '').lower() if wanted_quality else 0,
                                      QUALITY_ORDER.get(str(c.get('quality') or '').lower(), 5), -min(int(c.get('seeders') or 0), 200), float(c.get('size') or 0)))


def explain(candidates, health=None):
    """Why rows are out, as counts for the log: 'no_hash', 'lonely' (one seeder), 'cooling' (a swarm resting after failing), 'big' (over the size cap), 'ok'."""
    counts = {'no_hash': 0, 'lonely': 0, 'cooling': 0, 'big': 0, 'ok': 0}
    for c in candidates:
        if not c.get('torrent_hash'):
            counts['no_hash'] += 1
        elif _lonely(c):
            counts['lonely'] += 1
        elif health is not None and health.state(key(c)) == 'cooldown':
            counts['cooling'] += 1
        elif not viable(c):
            counts['big'] += 1
        else:
            counts['ok'] += 1
    return counts


def filling(home):
    """True while Elementum's buffer for the swarm being tried has started to fill (the app's torrent card publishes its percentage as IOSTorrent.Pct)."""
    try:
        return int(home.getProperty('IOSTorrent.Pct') or 0) > 0
    except Exception:
        return False


def status_text(elapsed, wait):
    wait = wait() if callable(wait) else wait
    left = max(0, int(wait - elapsed))
    return 'Waiting for peers · %d s' % left


def stream_best(candidates, request, playback, home, gate, health=None, force=False, cancel=None, wanted_quality='', clock=time.monotonic, show=None):
    """-> (candidate, 'playing'). Raises Outcome: empty (nothing viable), canceled, refused (prompt declined), timeout/offline (every try failed)."""
    ranked = rank(candidates, wanted_quality, health)[:MAX_TRIES]
    if not ranked:
        raise source_contract.Outcome(source_contract.EMPTY)
    began, last, asked = clock(), None, False
    for number, candidate in enumerate(ranked):
        left = TOTAL_WAIT - (clock() - began)
        if left <= 5:
            break
        if cancel and cancel():
            raise source_contract.Outcome(source_contract.CANCELED)
        # Owner log e7fb2f19 (iPhone 16): one swarm sat on "Waiting for peers" with no metadata for 58 s of its 90 until Cancel. While other swarms are still to try, a swarm gets MORE_WAIT
        # seconds to show any metadata; the last one keeps the long wait.
        more = number < len(ranked) - 1
        full = min(FIRST_WAIT if number == 0 else NEXT_WAIT, left)
        # Owner log 092b390f (build 1077, iPhone 16): at 30 s the first swarm was 25 % into its buffer; it was dropped for the next one and finished 9 s later with nobody to play it, and the
        # screen froze on "Connecting to peers". A swarm that is filling its buffer keeps the long wait; only one that shows nothing is left after MORE_WAIT.
        wait = (lambda full=full: full if filling(home) else min(MORE_WAIT, full)) if more else full
        if show:
            show(status_text(0, wait), 0)
        try:
            result = direct_stream.stream(candidate, request, playback, home, (lambda: None) if asked else gate, health=health, force=force, cancel=cancel, wait=wait,
                                          tick=(lambda elapsed, wait=wait: show(status_text(elapsed, wait), int(min(100, 100 * elapsed / max(1, wait() if callable(wait) else wait))))) if show else None)
            asked = True
        except source_contract.Outcome as outcome:
            if outcome.kind in (source_contract.CANCELED, source_contract.REFUSED):
                raise                               # the person said no: never advance on a cancel or a declined prompt
            asked = asked or outcome.kind == source_contract.TIMEOUT
            last = outcome
            if health is not None and outcome.kind != source_contract.UNSUPPORTED:
                health.record(key(candidate), outcome.kind)
            continue
        if health is not None:
            health.record(key(candidate), source_contract.OK)
        if show:
            show('')
        return candidate, result
    if show:
        show('')
    raise last or source_contract.Outcome(source_contract.TIMEOUT)
