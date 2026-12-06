"""The Loop and The Crew are retired (owner, 2026-12-06): nothing in the app reads, installs, patches or hides them any more.
A phone that still has them installed gets them switched off once, so their background work and pop-ups stay away; they are not uninstalled
(the owner can remove them in Kodi). The switch is a marker file in the app's profile folder; a person who turns one back on later is not overruled.
Pure Python; the caller gives the JSON-RPC function."""
import os

MARKER = 'retired_addons.done'
RETIRED = ('plugin.video.the-loop', 'plugin.video.looptv', 'plugin.video.loopguide', 'plugin.video.jetproxy', 'plugin.video.thecrew')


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
