"""The Loop and The Crew are retired (owner, 2026-12-06): nothing in the app reads, installs, patches or hides them any more.
A phone that still has them installed gets them removed once (owner, 2026-12-06: "we can uninstall them"): each is switched off, its folder in the add-ons
directory and its saved data are deleted, and Kodi is asked to rescan. The IPA no longer carries them, so a fresh install never has them. The step is
recorded by a marker file in the app's profile folder, so it never runs twice. `disable_once` (switch off only, its own marker) stays for the tests and as the
gentler step. Pure Python; the caller gives the JSON-RPC function, the folders and the rescan.
"""
import os
import shutil

MARKER = 'retired_addons.done'
RETIRED = ('plugin.video.the-loop', 'plugin.video.looptv', 'plugin.video.loopguide', 'plugin.video.jetproxy', 'plugin.video.thecrew')
REMOVED_MARKER = 'retired_addons.removed'
# Their helpers and repositories go with them. NOT listed: script.module.jetextractors (Sports code still imports its link model), umbrella, elementum.
LEFTOVERS = ('repository.loop', 'script.loop.sportshub', 'script.module.thecrew', 'script.thecrew.artwork', 'repository.thecrew')


def disable_once(rpc, folder, log):
    """-> 'done' (switched off the ones that were on), 'already done', or 'skipped' (no profile folder)."""
    folder = str(folder or '')
    if not folder:
        return 'skipped'
    marker = os.path.join(folder, MARKER)
    if os.path.exists(marker):
        return 'already done'
    off = []
    for addon in RETIRED:
        try:
            info = rpc('Addons.GetAddonDetails', {'addonid': addon, 'properties': ['enabled']})
            if (info.get('addon') or {}).get('enabled') and rpc('Addons.SetAddonEnabled', {'addonid': addon, 'enabled': False}) == 'OK':
                off.append(addon)
        except Exception:
            continue
    os.makedirs(folder, exist_ok=True)
    with open(marker, 'w', encoding='utf-8') as handle:
        handle.write('done\n')
    log('retired add-ons: switched off %d (%s)' % (len(off), ', '.join(a.split('.')[-1] for a in off) or 'none was on'))
    return 'done'


def remove_once(rpc, folder, log, addons_dir, data_dir, rescan=lambda: None):
    """-> 'removed' (the add-ons found were switched off and deleted), 'already done' or 'skipped' (no folder to keep the marker in).
    Only folders named in RETIRED and LEFTOVERS are touched; a name is never built from anything but those constants."""
    folder = str(folder or '')
    if not folder or not addons_dir:
        return 'skipped'
    marker = os.path.join(folder, REMOVED_MARKER)
    if os.path.exists(marker):
        return 'already done'
    gone = []
    for addon in RETIRED + LEFTOVERS:
        target = os.path.join(str(addons_dir), addon)
        if not os.path.isdir(target):
            continue
        try:
            rpc('Addons.SetAddonEnabled', {'addonid': addon, 'enabled': False})
        except Exception:
            pass
        try:
            shutil.rmtree(target)
            gone.append(addon)
        except OSError:
            continue
        saved = os.path.join(str(data_dir), addon) if data_dir else ''
        if saved and os.path.isdir(saved):
            shutil.rmtree(saved, ignore_errors=True)
    if gone:
        try:
            rescan()
        except Exception:
            pass
    os.makedirs(folder, exist_ok=True)
    with open(marker, 'w', encoding='utf-8') as handle:
        handle.write('done\n')
    log('retired add-ons: removed %d (%s)' % (len(gone), ', '.join(a.split('.')[-1] for a in gone) or 'none was installed'))
    return 'removed'
