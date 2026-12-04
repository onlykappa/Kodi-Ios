"""Hide the Loop's JetExtractors progress boxes ("JetExtractor: LiveFeeds - Fetching feeds..." with a Cancel button).

Owner, build 843 log: with the Loop switched on, every provider it asks raises a modal progress box over whatever page is open, and taps land on it (`Click ... in
DialogConfirm.xml ... control 0 (not handled)`: Kodi's progress dialog uses the DialogConfirm skin file). Only a box whose heading starts with "JetExtractor" is closed; every other
progress box (copying, preparing, update downloads) is left alone. Free of Kodi so it is tested here.
"""
PREFIX = 'jetextractor'


class Hider:
    def __init__(self, visible, heading, close, log=lambda text: None):
        self.visible, self.heading, self.close, self.log = visible, heading, close, log
        self.closed = 0

    def tick(self):
        """One look; True when a JetExtractors box was closed."""
        try:
            if not self.visible():
                return False
            if str(self.heading() or '').strip().lower().startswith(PREFIX):
                self.close()
                self.closed += 1
                if self.closed in (1, 10, 100, 1000):
                    self.log('loop: hid %d JetExtractors progress box(es)' % self.closed)
                return True
        except Exception:
            pass
        return False


class OriginBoxHider:
    """The Loop's own "This addon was installed by an unofficial repository. Repo Used: ..." OK box (owner photo IMG_1067, 2026-12-04). The app writes the repository
    origin The Loop wants before it runs (sports_loop.stamp_origin), so this should never show; if Kodi gives the add-on another origin it is closed within 50 ms, the same way.
    Only a box headed "The Loop" whose text says "unofficial repository" is closed."""
    def __init__(self, visible, heading, text, close, log=lambda text: None):
        self.visible, self.heading, self.text, self.close, self.log = visible, heading, text, close, log
        self.closed = 0

    def tick(self):
        try:
            if not self.visible():
                return False
            if str(self.heading() or '').strip().lower() == 'the loop' and 'unofficial repository' in str(self.text() or '').lower():
                self.close()
                self.closed += 1
                if self.closed in (1, 10, 100):
                    self.log('loop: hid the "unofficial repository" box (%d)' % self.closed)
                return True
        except Exception:
            pass
        return False


def watch(hider, wait, every=0.05):   # a box is gone within 50 ms, like Crew's busy box
    while not wait(every):
        hider.tick()
