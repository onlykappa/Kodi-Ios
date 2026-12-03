"""Keep the app's own background work off the phone's CPU while the person is opening pages (owner, 2026-12-03: "startup work should be done upon opening, no?").

Logs b36e1e9e (iPhone 16) and 983388ce (iPhone 7): a game opened 10 s after launch took 29-36 s to find its sources because the library scan, the Drive list
refresh, One Pace, the episode check, the AllDebrid-to-Drive pass and the bell all started in the same seconds. Each of those now starts through `after`: it
waits until set-up and the first-run checklist are over, then until the screen has been quiet for `delay` seconds, and for as long as a Sports page was
opened in the last `HOLD` seconds. After `LIMIT` seconds it starts anyway, so nothing is skipped for good. Pure apart from the callables it is given.
"""
HOLD = 90      # seconds after a Sports page opens during which deferred work keeps waiting
LIMIT = 600    # the longest a start is put off


def settled(wait, ready, sports_age, delay, limit=LIMIT, step=1.0, hold=HOLD):
    """Block until the app is quiet; False if the app is ending. wait(seconds) -> True when it is ending (Monitor.waitForAbort)."""
    quiet = waited = 0.0
    while waited < limit:
        if wait(step):
            return False
        waited += step
        age = sports_age()
        if ready() and (age is None or age >= hold):
            quiet += step
            if quiet >= delay:
                return True
        else:
            quiet = 0.0
    return True


def after(wait, ready, sports_age, delay, target, limit=LIMIT, step=1.0):
    """target, started only once `settled`."""
    def run(*args, **kwargs):
        if settled(wait, ready, sports_age, delay, limit, step):
            return target(*args, **kwargs)
    return run
