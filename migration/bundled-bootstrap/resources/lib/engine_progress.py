"""What Elementum's buffer is doing, read from the engine's own log (owner iPhone 7 log 18efd33f: the buffering box the card reads stayed empty, so the card saw 0 % and the
driver dropped a swarm that was 28 % into its buffer after 30 s: the engine's line "Buffer. Pr: 28%, Sp: 758 kB / 0 B, Con: 1/8 + 0/25" was in the log all the time).

`Reader(paths)` remembers where each log ended when a try starts (`mark`), then `read()` gives the newest such line written since: {'pct', 'peers': (connected, known), 'speed': 0.0},
or None. Only the end of a file is read, never more than TAIL bytes."""
import os
import re

LINE = re.compile(r'Buffer\. Pr: (\d+)%, Sp: [^,]*, Con: (\d+)/(\d+)')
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
                pct, have, known = found[-1]
                return {'pct': int(pct), 'peers': (int(have), int(known)), 'seeds': None, 'speed': 0.0}
        return None
