"""Playback that dies after a seek on a debrid link (owner log, build 1065): after two quick seeks kodi.log had "Requested range was not delivered by the server(33)" and
"source read didn't return any data before eof", Kodi hit end of file and the player closed with nothing said. Recovery, once per play and never a loop:
  1. reopen the same link at the last position;
  2. if that dies too, ask for a fresh link and reopen there;
  3. if that fails, one message: "Lost the stream, tap to retry".
Kodi-free: everything the phone does is passed in, so the rules are tested here. Nothing of an address or a log line is kept or logged, only counts and step names."""
import time

RANGE_ERROR = 'Requested range was not delivered by the server'
EARLY_EOF = "source read didn't return any data before eof"
WINDOW = 8.0          # seconds: playback that ends within this long after a range error / early EOF is a lost stream, not the person pressing stop
MESSAGE = 'Lost the stream. Tap Continue to retry.'      # the one line shown when both reopen attempts failed (short, as the Apple UI policy asks of a notice); a notice cannot be tapped, so it names the row that can
NEAR_END = 0.97      # a stop this far into the video is the end of it, not a lost stream


def last_failure(log_text, clock_offset=0.0):
    """Epoch seconds of the latest range error / early end of file in kodi.log text, or None. Never raises."""
    import re
    stamp = re.compile(r'^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)')
    for line in reversed(str(log_text or '').splitlines()):
        if RANGE_ERROR not in line and EARLY_EOF not in line:
            continue
        found = stamp.match(line)
        if not found:
            continue
        try:
            return time.mktime(time.strptime(found.group(1), '%Y-%m-%d %H:%M:%S')) + clock_offset
        except (ValueError, OverflowError):
            continue
    return None


def failure_since(log_text, since, clock_offset=0.0):
    """True when kodi.log text has a range error or an early end of file stamped at or after `since` (epoch seconds). Never raises."""
    when = last_failure(log_text, clock_offset)
    return when is not None and when >= since


def remote_link(url):
    """True for an http(s) link on another machine (a debrid link). Drive and peer streams go through 127.0.0.1 and are never touched."""
    import urllib.parse
    try:
        parts = urllib.parse.urlsplit(str(url or ''))
    except ValueError:
        return False
    return parts.scheme in ('http', 'https') and (parts.hostname or '') not in ('', 'localhost', '127.0.0.1', '::1', '0.0.0.0')


class Recovery(object):
    """One per played link. `ended(position, failed)` is called when playback stopped; it returns what it did: '' (nothing: a normal stop), 'reopen', 'fresh', 'message' or 'spent'.
    reopen(position) reopens the same link, fresh(position) asks for a new link and reopens (returns True when it started), tell(text) shows the message."""
    def __init__(self, reopen, fresh, tell, log=lambda text: None):
        self.reopen, self.fresh, self.tell, self.log = reopen, fresh, tell, log
        self.step = 0

    def ended(self, position, failed):
        if not failed:
            return ''
        position = max(0.0, float(position or 0))
        if self.step == 0:
            self.step = 1
            self.log('stream recovery: lost the stream at %d s; reopening the same link' % position)
            try:
                if self.reopen(position) is not False:
                    return 'reopen'
            except Exception as error:
                self.log('stream recovery: reopen failed (%s)' % type(error).__name__)
            self.step = 2
            return self._fresh(position)
        if self.step == 1:
            self.step = 2
            return self._fresh(position)
        return 'spent'          # a third loss in one play is not retried again: no loop

    def _fresh(self, position):
        self.log('stream recovery: asking for a fresh link at %d s' % position)
        try:
            if self.fresh(position):
                self.step = 3
                return 'fresh'
        except Exception as error:
            self.log('stream recovery: fresh link failed (%s)' % type(error).__name__)
        self.step = 3
        self.tell(MESSAGE)
        return 'message'


class Watcher(object):
    """Joins Recovery to Kodi's play notifications (the service passes these in): `started(url)` on Player.OnAVStart, `stopped(end, position, total)` on Player.OnStop.
    One Recovery per play of a remote link; a reopen or fresh link that this started keeps it (so the three steps are shared, never restarted). Nothing here polls."""
    def __init__(self, reopen, fresh, tell, log_tail, now=time.time, log=lambda text: None):
        self.reopen, self.fresh, self.tell, self.log_tail, self.now, self.log = reopen, fresh, tell, log_tail, now, log
        self.url, self.since, self.recovery, self.pending = '', 0.0, None, False

    def started(self, url):
        if not remote_link(url):
            self.url, self.recovery, self.pending = '', None, False
            return
        self.url, self.since = str(url), self.now()
        if self.pending and self.recovery is not None:
            self.pending = False                       # the reopen / fresh link this started: same Recovery, steps already counted
            return
        self.pending = False
        self.recovery = Recovery(lambda position: self._reopen(position), lambda position: self._fresh(position), self.tell, self.log)

    def _reopen(self, position):
        self.pending = True
        return self.reopen(self.url, position)

    def _fresh(self, position):
        self.pending = True
        return self.fresh(position)

    def stopped(self, end, position, total):
        """-> what Recovery did ('' for a normal stop). A stop that is the end of the video, or not close behind a range error / early end of file, is left alone."""
        if self.recovery is None or not self.url:
            return ''
        try:
            when = last_failure(self.log_tail())
        except Exception:
            when = None
        position, total = float(position or 0), float(total or 0)
        finished = bool(end) and (total <= 0 or position >= NEAR_END * total)
        failed = when is not None and when >= self.since - 1.0 and self.now() - when <= WINDOW and not finished
        result = self.recovery.ended(position, failed)
        if result in ('message', 'spent'):
            self.url, self.recovery, self.pending = '', None, False
        elif not result:
            self.pending = False
        return result
