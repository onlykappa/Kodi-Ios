"""Keep The Loop's background work off (owner, 2026-11-20: "ensure it stops doing all that work", the Loop integration comes later).

Build 615's log: the Loop add-on logged "Analytics poll: playback detected but no session synced yet" 56 times in 7 minutes, and its JetExtractors
scrapers failed to import (`cannot import name 'config'`) and retried in the background. Nothing in the app uses the Loop (Sports sources come from The Crew),
so while the setting "Pause The Loop's background work" is on the add-on is disabled; switching the setting off enables it again (and since 2026-11-29 off is the default: game pages ask the Loop for sources, and an add-on that is disabled is "Unknown addon id" to Kodi, so every game page got none), but only if
this app disabled it (an add-on the owner disabled themselves is left alone).
"""
import json

LOOP = 'plugin.video.the-loop'
# The Loop needs these (migration/loop-addons/source-lock.json); Kodi will not load it while one is disabled or unknown, and then xbmcaddon.Addon('plugin.video.the-loop') says
# "Unknown addon id" (owner logs 829-840: the Loop never showed under Sources and nothing said why).
FAMILY = ('script.module.defusedxml', 'script.module.pyamf', 'script.module.go', 'script.module.pyjsparser', 'script.module.tzdata', 'script.module.backports.zoneinfo',
          'script.module.tzlocal', 'script.module.pytz', 'script.module.jetextractors', 'plugin.video.jetproxy', 'plugin.video.dailymotion_com', 'plugin.video.loopguide',
          'plugin.video.looptv')
_said = {}


def say(log, key, text):
    """Each distinct line once per run of the app (the check repeats every 15 minutes)."""
    if _said.get(key) != text:
        _said[key] = text
        log(text)


def enable_family(rpc, log):
    """Switch on whatever of the Loop's own add-ons Kodi has switched off, dependencies first, and say what Kodi answered. Returns the list of ids switched on."""
    problems, switched = [], []
    for addon in FAMILY + (LOOP,):
        try:
            details = (rpc('Addons.GetAddonDetails', {'addonid': addon, 'properties': ['enabled']}) or {}).get('addon') or {}
        except Exception:
            details = {}
        if not details:
            problems.append('%s unknown to Kodi' % addon)
            continue
        if details.get('enabled'):
            continue
        try:
            answer = rpc('Addons.SetAddonEnabled', {'addonid': addon, 'enabled': True})
        except Exception as error:
            answer = type(error).__name__
        text = answer if isinstance(answer, str) else (answer or {}).get('result') or (answer or {}).get('error') or 'no answer'
        if text == 'OK':
            switched.append(addon)
        else:
            problems.append('%s: %s' % (addon, text))
    say(log, 'family', 'loop: %d switched on%s%s' % (len(switched), (' (%s)' % ', '.join(switched)) if switched else '', ('; problems: ' + '; '.join(problems)) if problems else ''))
    return switched


def apply(wanted, rpc, state_file, log=lambda text: None):
    """Make the Loop add-on match the setting. rpc(method, params) -> result dict; state_file is a path in the profile. Returns 'disabled', 'enabled' or ''."""
    say(log, 'wanted', 'loop: setting says %s' % ('pause it' if wanted else 'keep it on'))   # an older build's saved choice (id loop_quiet) kept the Loop switched off for good; the setting has a new id now
    try:
        details = (rpc('Addons.GetAddonDetails', {'addonid': LOOP, 'properties': ['enabled']}) or {}).get('addon') or {}
    except Exception as error:
        say(log, 'rpc', 'loop: could not ask Kodi about the add-on (%s)' % type(error).__name__)
        return ''
    if not details:   # Kodi does not know the add-on (not installed, or never registered): with the setting off say so in the log, once
        if not wanted:
            enable_family(rpc, log)
        return ''
    enabled = bool(details.get('enabled'))
    ours = _load(state_file).get('disabled')
    if wanted and enabled:
        rpc('Addons.SetAddonEnabled', {'addonid': LOOP, 'enabled': False})
        _save(state_file, {'disabled': True})
        log('loop: paused (its analytics poll and scraper retries were running in the background)')
        return 'disabled'
    if not wanted:
        # Owner, 2026-11-29 (logs 829-840: still "Unknown addon id 'plugin.video.the-loop'"): with the setting off the Loop and everything it needs are switched on, whoever turned
        # them off, and the log says what Kodi answered for each.
        switched = enable_family(rpc, log)
        if switched:
            _save(state_file, {})
            return 'enabled'
        say(log, 'state', 'loop: add-on %s' % ('enabled' if enabled else 'disabled'))
    return ''


def _load(path):
    try:
        with open(path) as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(path, data):
    try:
        with open(path, 'w') as handle:
            json.dump(data, handle)
    except OSError:
        pass
