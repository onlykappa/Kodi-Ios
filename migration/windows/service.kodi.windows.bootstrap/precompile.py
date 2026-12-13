"""Compile TMDb Helper and the script modules to bytecode in the background (PC #122).

Kodi never writes .pyc files for add-ons, so `addons/` had no `__pycache__` at all and every TMDb Helper call (a show page makes two: the seasons, then the season) compiled its 371 files from
source before doing anything: 1.8 to 7 s per call, 0.3 to 0.7 s once compiled (tester, measured). An explicit compileall run works with Kodi's own interpreter. The first run takes about 22 s,
later ones about 7 s (stale files only). Compatible with Kodi's embedded Python 3.8 (one worker).
"""
import os
import time


def names(addons):
    return sorted(n for n in os.listdir(addons) if n == 'plugin.video.themoviedb.helper' or n.startswith('script.module.'))


def run(addons, abort, log, clock=time.time, compile_dir=None):
    """Compile each add-on folder; stops when abort() says Kodi is closing. Returns how many were compiled. Never raises."""
    try:
        if compile_dir is None:
            import compileall
            compile_dir = lambda folder: compileall.compile_dir(folder, quiet=2, workers=1)
        began, done = clock(), 0
        for name in names(addons):
            folder = os.path.join(addons, name)
            if os.path.isdir(folder) and not abort():
                compile_dir(folder)
                done += 1
        log('Kodi Windows precompile: %d add-ons compiled in %.1f s' % (done, clock() - began))
        return done
    except Exception as error:
        log('Kodi Windows precompile failed: ' + type(error).__name__)
        return 0
