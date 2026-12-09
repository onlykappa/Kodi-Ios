"""What Elementum's buffer is doing, read from the engine's own log (owner iPhone 7 log 18efd33f: the buffering box the card reads stayed empty, so the card saw 0 % and the
driver dropped a swarm that was 28 % into its buffer after 30 s: the engine's line "Buffer. Pr: 28%, Sp: 758 kB / 0 B, Con: 1/8 + 0/25" was in the log all the time).

`Reader(paths)` remembers where each log ended when a try starts (`mark`), then `read()` gives the newest such line written since: {'pct', 'peers': (connected, known), 'speed': 0.0},
or None ('connected' is seeds + other peers connected). Only the end of a file is read, never more than TAIL bytes."""
import os
import re

LINE = re.compile(r'Buffer\. Pr: (\d+)%, Sp: [^,]*, Con: (\d+)/(\d+)(?: \+ (\d+)/(\d+))?')
TAIL = 65536


class Reader:
    def __init__(self, paths):
        self.paths = paths            # callable -> list of log file paths, the engine's own log first
        self.since = {}

    def _list(self):
        try:
            return [p for p in self.paths() if p]
        except Exception:
            return []

    def mark(self):
        for path in self._list():
            try:
                self.since[path] = os.path.getsize(path)
            except OSError:
                self.since[path] = 0

    def read(self):
        for path in self._list():
            try:
                size = os.path.getsize(path)
                start = self.since.get(path, 0)
                if size < start:
                    start = 0                 # the log was truncated (the engine started again)
                start = max(start, size - TAIL)
                with open(path, 'rb') as f:
                    f.seek(start)
                    text = f.read().decode('utf-8', 'replace')
            except OSError:
                continue
            found = LINE.findall(text)
            if found:
                pct, seeds_have, seeds_known, peers_have, peers_known = found[-1]
                # "Con: a/b + c/d" is the seeds connected of those known, plus the other peers connected of those known (owner log 9d43f6bd: "Con: 0/6 + 7/9" was read as
                # "nobody connected" while seven people were; the card then said no peers and the wait ended early). Both count as people sharing.
                have, known = int(seeds_have) + int(peers_have or 0), int(seeds_known) + int(peers_known or 0)
                return {'pct': int(pct), 'peers': (have, known), 'seeds': (int(seeds_have), int(seeds_known)), 'speed': 0.0, 'connected': have}
        return None
