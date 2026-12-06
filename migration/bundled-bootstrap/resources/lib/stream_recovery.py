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
MESSAGE = 'Lost the stream, tap to retry'      # the one line shown when both reopen attempts failed (short, as the Apple UI policy asks of a notice)


def failure_since(log_text, since, clock_offset=0.0):
    """True when kodi.log text has a range error or an early end of file stamped at or after `since` (epoch seconds). Never raises."""
    import re
    stamp = re.compile(r'^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)')
    for line in reversed(str(log_text or '').splitlines()):
        if RANGE_ERROR not in line and EARLY_EOF not in line:
            continue
        found = stamp.match(line)
        if not found:
            continue
        try:
            when = time.mktime(time.strptime(found.group(1), '%Y-%m-%d %H:%M:%S')) + clock_offset
        except (ValueError, OverflowError):
            continue
        return when >= since
    return False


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
