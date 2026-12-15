"""The Windows live channel opening ring: shown at once when a channel is pressed, closed at the first picture (see migration/windows/ui/liveopening.py).
Only used where os.name == 'nt' (live.py asks); the phone has its own opening and never loads this."""
WINDOW = 'IOSWinLiveOpening.xml'
BACK_ACTIONS = (9, 10, 92)           # ACTION_PREVIOUS_MENU, ACTION_NAV_BACK, ACTION_BACKSPACE-like back keys


def show(xbmcgui, home):
    """Open the ring (not modal) and return it, or None when the page could not be made: a missing ring must never stop a channel from playing."""
    try:
        class Ring(xbmcgui.WindowXMLDialog):
            cancelled = False

            def onAction(self, action):
                if action.getId() in BACK_ACTIONS:
                    self.cancelled = True
                    self.close()

        ring = Ring(WINDOW, home, 'Default', '1080i')
        ring.show()
        return ring
    except Exception:
        return None


def cancelled(ring):
    return bool(ring is not None and getattr(ring, 'cancelled', False))


def close(ring, xbmc=None):
    """Close the ring and, when `xbmc` is given, the pages still open behind it (the Live and Sports pages stay up while the ring shows; Dialog.Close(all,true) is what lets the picture come to the front)."""
    if ring is None:
        return
    try:
        ring.close()
    except Exception:
        pass
    if xbmc is not None:
        try:
            xbmc.executebuiltin('Dialog.Close(all,true)')
        except Exception:
            pass
