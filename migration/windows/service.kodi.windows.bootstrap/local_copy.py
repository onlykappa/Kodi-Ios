"""WIN-152: a copy of each Drive title on the PC's disk, so a second open reads from disk (about 1-3 s) instead of hopping through Drive.

Windows only: the runtime installs one Store as `drive_proxy.LOCAL`; the proxy asks it before it asks Drive. A title's file is filled by 4 parallel
ranged reads, in this order: the first 256 MB and the last 4 MB, then 1 MB at every moof (the mfra map), then the rest in file order. A read that
lands on a gap moves that stretch to the front. Copies stay across restarts (a map of finished ranges sits beside each file), the total is capped,
the oldest-used copy goes first and never one in use, and nothing starts when the disk would drop below the free-space reserve."""
import collections
import hashlib
import json
import os
import re
import shutil
import threading
import time
import traceback

CHUNK = 4 << 20
HEAD = 256 << 20
TAIL = 4 << 20
MOOF = 1 << 20
WORKERS = 4
CAP = 40 << 30
RESERVE = 10 << 30
IN_USE = 90          # seconds a copy counts as in use after its last read or request
LOG_EVERY = 10


def where(error):
    return ' at ' + ' < '.join('%s:%d %s' % (os.path.basename(f.filename), f.lineno, f.name) for f in traceback.extract_tb(error.__traceback__)[-3:][::-1])


class Job(object):
    def __init__(self, file_id, name, size, folder):
        self.file_id, self.name, self.size = file_id, name, size
        key = '%s-%d' % (hashlib.sha1(file_id.encode()).hexdigest()[:16], size)
        self.data, self.meta = os.path.join(folder, key + '.dat'), os.path.join(folder, key + '.json')
        self.lock = threading.Lock()
        self.ranges = []                 # merged [start, end) that are on disk
        self.tiers = [collections.deque(), collections.deque(), collections.deque()]   # head and tail, moofs, the rest
        self.demand = collections.deque()
        self.busy = 0
        self.failures = 0
        self.used = time.time()
        self.hits = self.misses = 0
        self.mark = (time.time(), 0)     # the last log line: when, bytes on disk
        self.saved = 0.0
        self.handle = None

    def add(self, start, end):
        with self.lock:
            out, placed = [], False
            for a, b in self.ranges:
                if b < start or a > end:
                    out.append([a, b])
                else:
                    start, end = min(start, a), max(end, b)
            out.append([start, end])
            out.sort()
            self.ranges = out

    def covered(self, pos, limit):
        with self.lock:
            for a, b in self.ranges:
                if a <= pos < b:
                    return min(b, limit) - pos
            return 0

    def have(self):
        with self.lock:
            return sum(b - a for a, b in self.ranges)

    def done(self):
        with self.lock:
            return self.ranges == [[0, self.size]]


class Store(object):
    def __init__(self, folder, upstream, fragments, log=lambda text: None, cap=CAP, reserve=RESERVE, free=None, workers=WORKERS, clock=time.time):
        self.folder, self.upstream, self.fragments, self.log = folder, upstream, fragments, log
        self.cap, self.reserve, self.clock = cap, reserve, clock
        self.free = free or (lambda: shutil.disk_usage(folder).free)
        self.jobs = collections.OrderedDict()    # file id -> Job, the most recently started last
        self.opening = set()
        self.cv = threading.Condition()
        self.closed = False
        os.makedirs(folder, exist_ok=True)
        for _ in range(workers):
            threading.Thread(target=self._work, name='kodi-windows-local-copy', daemon=True).start()

    # -- what the proxy asks ---------------------------------------------------------------------------------------------------------
    def start(self, file_id, name=''):
        """A title's page opened or its first read came: make sure its copy is being filled (a thread finds the size first)."""
        with self.cv:
            job = self.jobs.get(file_id)
            if job:
                job.used = self.clock()
                self.jobs.move_to_end(file_id)
                self.cv.notify_all()
            else:
                job = None
            if job:
                self._save(job, True)   # touches the map: the copy was used just now
                return
            if file_id in self.opening or self.closed:
                return
            self.opening.add(file_id)
        threading.Thread(target=self._open, args=(file_id, name), daemon=True).start()

    def size(self, file_id):
        job = self.jobs.get(file_id)
        return job.size if job else None

    def covered(self, file_id, pos, limit):
        """Bytes in a row on disk from pos, up to limit (exclusive end)."""
        job = self.jobs.get(file_id)
        if not job:
            return 0
        n = job.covered(pos, limit)
        job.used = self.clock()
        job.hits += 1 if n else 0
        if not n:
            job.misses += 1
            self._demand(job, pos)
        return n

    def read(self, file_id, pos, n):
        job = self.jobs.get(file_id)
        with job.lock:
            job.handle.seek(pos)
            return job.handle.read(n)

    def close(self):
        with self.cv:
            self.closed = True
            self.cv.notify_all()
        for job in list(self.jobs.values()):
            self._save(job, True)
            try:
                job.handle.close()
            except Exception:
                pass

    # -- opening a title ---------------------------------------------------------------------------------------------------------------
    def _open(self, file_id, name):
        try:
            resp = self.upstream.get(file_id, 'bytes=0-0')
            try:
                match = re.fullmatch(r'bytes 0-0/([1-9][0-9]*)', resp.getheader('Content-Range') or '')
                resp.read(1)
            finally:
                resp.close()
            if resp.status != 206 or not match:
                self.log('Kodi Windows local copy: no size, no copy')
                return
            job = Job(file_id, name, int(match.group(1)), self.folder)
            if os.path.exists(job.meta) and os.path.exists(job.data):
                try:
                    saved = json.load(open(job.meta))
                    job.ranges = [list(r) for r in saved['ranges'] if 0 <= r[0] < r[1] <= job.size]
                except (OSError, ValueError, KeyError, TypeError):
                    job.ranges = []
            need = job.size - job.have()
            if need > 0 and not self._room(job, need):
                return
            mode = 'r+b' if os.path.exists(job.data) else 'w+b'
            job.handle = open(job.data, mode)
            if os.path.getsize(job.data) != job.size:
                job.handle.truncate(job.size)
            self._plan(job)
            with self.cv:
                self.jobs[file_id] = job
                self.cv.notify_all()
            self.log('Kodi Windows local copy: %s %d%% on disk, %d MB to fetch' % (name, job.have() * 100 // job.size, need >> 20))
        except Exception as error:
            self.log('Kodi Windows local copy: could not open%s: %s' % (where(error), type(error).__name__))
        finally:
            with self.cv:
                self.opening.discard(file_id)

    def _plan(self, job):
        size = job.size
        for start in range(0, min(HEAD, size), CHUNK):
            job.tiers[0].append((start, min(size, start + CHUNK, HEAD)))
        job.tiers[0].append((max(0, size - TAIL), size))
        for start in range(HEAD, size, CHUNK):
            job.tiers[2].append((start, min(size, start + CHUNK)))

    def _room(self, job, need):
        """Free space for a copy: drop the oldest-used copies not in use until it fits under the cap and the reserve."""
        def copies():
            found = []
            for entry in os.listdir(self.folder):
                if entry.endswith('.json'):
                    path = os.path.join(self.folder, entry)
                    try:
                        found.append((os.path.getmtime(path), path, os.path.getsize(path[:-5] + '.dat')))
                    except OSError:
                        pass
            return sorted(found)
        mine = {job.meta}
        now = self.clock()
        busy = {j.meta for j in self.jobs.values() if now - j.used < IN_USE} | mine
        for _, meta, length in copies():
            total = sum(c[2] for c in copies() if c[1] not in mine) + job.size
            if total <= self.cap and self.free() - need >= self.reserve:
                break
            if meta in busy:
                continue
            for path in (meta, meta[:-5] + '.dat'):
                try:
                    os.unlink(path)
                except OSError:
                    pass
            for other in [k for k, j in self.jobs.items() if j.meta == meta]:
                del self.jobs[other]
        total = sum(c[2] for c in copies() if c[1] not in mine) + job.size
        if total > self.cap or self.free() - need < self.reserve:
            self.log('Kodi Windows local copy: %s skipped, the disk has no room (cap or %d GB free reserve)' % (job.name, self.reserve >> 30))
            return False
        return True

    # -- filling -----------------------------------------------------------------------------------------------------------------------
    def _demand(self, job, pos):
        start = pos // CHUNK * CHUNK
        item = (start, min(job.size, start + CHUNK))
        with self.cv:
            if item not in job.demand and job.covered(item[0], item[1]) < item[1] - item[0]:
                job.demand.append(item)
                self.cv.notify_all()

    def _next(self):
        for job in reversed(list(self.jobs.values())):
            if job.failures >= 20:
                continue
            for queue in [job.demand] + job.tiers:
                while queue:
                    start, end = queue.popleft()
                    if job.covered(start, end) < end - start:
                        job.busy += 1
                        return job, start, end
        return None

    def _work(self):
        while True:
            with self.cv:
                task = self._next()
                while task is None and not self.closed:
                    self.cv.wait(1.0)
                    task = self._next()
                if self.closed:
                    return
            job, start, end = task
            try:
                resp = self.upstream.get(job.file_id, 'bytes=%d-%d' % (start, end - 1))
                try:
                    data = resp.read() if resp.status == 206 else b''
                finally:
                    resp.close()
                if len(data) != end - start:
                    raise IOError('short read')
                with job.lock:
                    job.handle.seek(start)
                    job.handle.write(data)
                    job.handle.flush()
                job.add(start, end)
                job.failures = 0
                if start == max(0, job.size - TAIL) and end == job.size:
                    self._moofs(job, data)
            except Exception as error:
                job.failures += 1
                job.tiers[2].append((start, end))
                self.log('Kodi Windows local copy: read failed%s: %s' % (where(error), type(error).__name__))
                time.sleep(min(5, job.failures))
            finally:
                job.busy -= 1
            self._report(job)

    def _moofs(self, job, tail):
        """The mfra at the end of a fragmented mp4 names every fragment: their headers are fetched right after the head."""
        for offset in self.fragments(tail, job.size - len(tail), job.size):
            start = offset // MOOF * MOOF
            job.tiers[1].append((start, min(job.size, start + 2 * MOOF)))

    def _report(self, job):
        now = time.time()
        if now - job.mark[0] >= LOG_EVERY or job.done():
            have = job.have()
            self.log('Kodi Windows local copy: %s %d%% (%.1f MB/s) hit %d miss %d%s' % (
                job.name, have * 100 // job.size, (have - job.mark[1]) / max(0.1, now - job.mark[0]) / 1048576.0, job.hits, job.misses,
                ' complete' if job.done() else ''))
            job.mark = (now, have)
            self._save(job, True)

    def _save(self, job, force=False):
        if not job.handle or (not force and time.time() - job.saved < 5):
            return
        try:
            tmp = job.meta + '.tmp'
            with job.lock:
                job.handle.flush()
                snapshot = [list(r) for r in job.ranges]
            with open(tmp, 'w') as out:
                json.dump({'size': job.size, 'ranges': snapshot}, out)
            os.replace(tmp, job.meta)
            job.saved = time.time()
        except Exception as error:
            self.log('Kodi Windows local copy: map not saved%s: %s' % (where(error), type(error).__name__))
