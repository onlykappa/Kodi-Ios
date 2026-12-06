"""RunScript(service.kodi.ios.bootstrap,providers_page[,<scraper key>]): Settings > Providers (IOSProviders.xml, IOSProvider.xml in settings_page.py). With no key: our own scrapers as rows (tile, name,
what they covered or found, status), the totals and Check all; with a key: that scraper (on/off, check it, the numbers of its last check). Every number comes from
own_providers: the scraper list is own_sources.EXTRACTORS, the results are the stored results of checks the owner started, and the switch is the one the Sports
search reads. A check runs only when asked. Built on IOSSkinList.xml (title / switch / button rows), the same page Skin Settings uses.
Mockup: docs/design/providers-mockups.html (the page here is the plain list version of it: no capsules yet, see docs/PROGRESS.md)."""
import os
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'resources', 'lib'))
import own_providers as op

BACK = (9, 10, 92, 110)
LIST = 9310
PAUSE = 1.5          # seconds between two sites in Check all
LABELS = {'working': 'Working', 'listing': 'Listing works', 'broken': 'No stream', 'blocked': 'Blocked', 'failed': 'Needs a look',
          'unchecked': 'Not checked', 'off': 'Off', 'checking': 'Checking', 'waiting': 'Waiting'}


def ago(then, now):
    """'Today, 4:12 PM' style words for the last check; the clock is the phone's."""
    if not then:
        return 'Never'
    when = time.localtime(then)
    clock = time.strftime('%I:%M %p', when).lstrip('0')
    if time.strftime('%Y%m%d', when) == time.strftime('%Y%m%d', time.localtime(now)):
        return 'Today, ' + clock
    return time.strftime('%b %d', when).replace(' 0', ' ') + ', ' + clock


def line_of(row, now):
    """The second line of a row: what the last check really found, or nothing to claim."""
    record, state = row['record'], row['check']
    if state == 'unchecked':
        return 'Not checked yet'
    base = {'working': '%d of %d gave a stream' % (record.get('playable', 0), record.get('tried', 0)),
            'listing': '%d listed, none on now' % record.get('listed', 0),
            'broken': '%d on now, no stream' % record.get('on', 0)}.get(state, '')
    return base or ago(record.get('at'), now)       # the time is in the totals line and on the provider's own page: a long line here is cut off by the status


def summary(listed, now):
    t = op.totals(listed)
    stamps = [r['record'].get('at') for r in listed if r['record'].get('at')]
    parts = ['%d working' % t['working'], '%d need a look' % t['attention'], '%d not checked' % t['unchecked']]
    if t['listing']:
        parts.insert(1, '%d listed only' % t['listing'])
    if t['off']:
        parts.append('%d off' % t['off'])
    last = ('Last check: %s.' % ago(max(stamps), now)) if stamps else 'Nothing has been checked yet.'
    return '%d provider%s: %s. %s Checks run only when you tap Check.' % (t['all'], '' if t['all'] == 1 else 's', ', '.join(parts), last)


TINTS = ('FF2F6FDE', 'FF8E55E0', 'FFC73B3B', 'FF1F8F5A', 'FFC27A1C', 'FF2A93A8', 'FF6E6E73', 'FFB0486B')
TONE = {'working': 'ok', 'listing': 'dim', 'broken': 'warn', 'blocked': 'warn', 'failed': 'warn', 'unchecked': 'dim', 'off': 'dim'}
SLOTS = 20
FACTS = 5


def initials(name):
    """Two letters for the tile: the capitals of the name (StreamsCenter -> SC), else its first two letters."""
    caps = ''.join(c for c in name if c.isupper())
    return (caps[:2] if len(caps) >= 2 else name[:2]).upper()


def tint_of(key):
    return TINTS[sum(ord(c) for c in key) % len(TINTS)]


def covers_of(record):
    """What the site was seen to list at the last check (the leagues its games named); '' before any check."""
    out = ''
    for league in record.get('leagues') or []:      # short names first come, as many as fit one line (a long one would be cut off)
        if len(league) <= 12 and not any(c.isdigit() or c == ':' for c in league) and len(out) + len(league) + 2 <= 24:
            out += (', ' if out else '') + league
    return out


def positions(count):
    return ['only'] if count == 1 else ['first'] + ['mid'] * (count - 2) + ['last']


def list_properties(rows, now, state):
    """Window properties for IOSProviders.xml: only what is known."""
    t = op.totals(rows)
    stamps = [r['record'].get('at') for r in rows if r['record'].get('at')]
    foot = ('Last full check: %s. ' % ago(max(stamps), now).lower() if stamps else 'Nothing has been checked yet. ') + 'Providers are checked only when you tap Check. Nothing runs on its own.'
    if t['off']:
        foot = '%d turned off. ' % t['off'] + foot
    props = {'lead': 'Where Kodi looks for streams.', 'n.total': str(t['all']), 'n.working': str(t['working']), 'n.attention': str(t['attention']),
             'n.unchecked': str(t['unchecked'] + t['listing']), 'foot': foot, 'count': str(len(rows)),
             'running': '1' if state['running'] else '', 'run.title': '', 'run.note': '', 'run.bar': ''}
    doing = state['doing']
    if state['running']:
        props['run.title'] = 'Checking %d of %d' % (doing.get('n', 1), doing.get('of', 1)) if doing else 'Checking'
        props['run.note'] = 'One at a time, with a short pause between sites, so none of them is hammered. You can leave this page; the check carries on.'
        props['run.bar'] = str(max(1, min(10, int(round(10.0 * doing.get('n', 1) / max(1, doing.get('of', 1)))))))
    shape = positions(len(rows)) if rows else []
    for n in range(1, SLOTS + 1):
        r = rows[n - 1] if n <= len(rows) else None
        k = 'prov.%d.' % n
        if r is None:
            for name in ('name', 'sub', 'initial', 'tint', 'status', 'tone', 'pos'):
                props[k + name] = ''
            continue
        checking = doing.get('key') == r['key']
        covers = covers_of(r['record']) if r['state'] in ('working', 'listing') else ''
        props.update({k + 'name': r['name'], k + 'initial': initials(r['name']), k + 'tint': tint_of(r['key']), k + 'pos': shape[n - 1],
                      k + 'sub': 'Kodi does not ask it' if r['state'] == 'off' else (covers or line_of(r, now)),
                      k + 'status': 'Checking' if checking else LABELS.get(r['state'], 'Needs a look'), k + 'tone': 'dim' if checking else TONE.get(r['state'], 'warn')})
    return props


def detail_properties(row, now, state, key):
    rec = row['record']
    props = {'name': row['name'], 'initial': initials(row['name']), 'tint': tint_of(row['key']), 'head.status': LABELS.get(row['state'], 'Needs a look'),
             'head.tone': TONE.get(row['state'], 'warn'), 'covers': covers_of(rec), 'on': '' if row['off'] else '1', 'busy': '1' if state['running'] in (key, 'all') else '',
             'when': ago(rec['at'], now).upper() if rec.get('at') else '', 'note': rec.get('reason', '') if row['state'] != 'working' else ''}
    facts = []
    if rec.get('at'):
        facts.append(('Games', '%d listed%s' % (rec.get('listed', 0), ', %d on now' % rec.get('on', 0) if rec.get('dated', True) else '')))
        if rec.get('tried'):
            facts.append(('Playable', '%d of %d tried' % (rec.get('playable', 0), rec['tried'])))
        if rec.get('first'):
            facts.append(('First stream in', '%.1f s' % rec['first']))
    props['facts'] = str(len(facts)) if facts else ''
    for n in range(1, FACTS + 1):
        label, value = facts[n - 1] if n <= len(facts) else ('', '')
        props['fact.%d.label' % n], props['fact.%d.value' % n] = label, value
    if not rec.get('at'):
        props['note'] = 'Not checked yet. A check opens the site a few times, like a browser would, and stops. It never runs by itself.'
    return props


def make_fetch():
    import own_sources
    return lambda url, headers=None: own_sources.real_fetch(url, headers, own_sources.STEP)


def run_check(extractor, fetch, profile, now=None):
    """Check one scraper and store what came back. Never raises."""
    record = op.check(extractor, fetch, now=now)
    data = op.load(profile)
    off = bool(data.get(extractor.key, {}).get('off'))
    record['off'] = off
    data[extractor.key] = record
    op.save(profile, data)
    return record


def run(key=''):
    import xbmc
    import xbmcgui
    import own_sources

    profile = op.profile_dir()
    extractors = [e() for e in own_sources.EXTRACTORS]
    state = {'running': '', 'stop': False, 'doing': {}}

    def listed():
        return op.rows(extractors, profile)

    def start(keys):
        """Check these scrapers one at a time in a background thread; the page refreshes as each finishes."""
        if state['running'] or not keys:
            return
        state['running'], state['stop'] = 'all' if len(keys) > 1 else keys[0], False

        def work():
            fetch = make_fetch()
            try:
                for n, k in enumerate(keys):
                    if state['stop']:
                        break
                    state['doing'] = {'key': k, 'n': n + 1, 'of': len(keys)}
                    ext = next(e for e in extractors if e.key == k)
                    run_check(ext, fetch, profile)
                    if len(keys) > 1 and n + 1 < len(keys):
                        time.sleep(PAUSE)
            finally:
                state['running'], state['doing'] = '', {}

        threading.Thread(target=work, daemon=True).start()

    window = 'IOSProvider.xml' if key else 'IOSProviders.xml'

    class Page(xbmcgui.WindowXMLDialog):
        def onInit(self):
            self.stopped = False
            self.shown = {}
            self.rows = []
            self.fill()
            threading.Thread(target=self.watch, daemon=True).start()

        def watch(self):
            """Redraw while a check runs and once more when it ends, so rows show results as they arrive."""
            seen = None
            while not self.stopped:
                stamp = os.path.getmtime(op.path(profile)) if os.path.exists(op.path(profile)) else 0
                snapshot = (state['running'], tuple(sorted(state['doing'].items())), stamp)
                if snapshot != seen:
                    seen = snapshot
                    try:
                        self.fill()
                    except Exception:
                        pass
                xbmc.sleep(500)

        def fill(self):
            now = time.time()
            rows = listed()
            if key:
                row = next((r for r in rows if r['key'] == key), None)
                if row is None:
                    self.close()
                    return
                props = detail_properties(row, now, state, key)
            else:
                props = list_properties(rows, now, state)
            for name, value in props.items():
                if self.shown.get(name) != value:         # a property is written only when it changed (each write takes Kodi's graphics lock)
                    self.setProperty(name, value)
            self.shown = props
            self.rows = rows

        def onAction(self, action):
            if action.getId() in BACK:
                self.stopped = True
                self.close()

        def onClick(self, control):
            if control == 9001:
                self.stopped = True
                self.close()
            elif not key and control == 9620:
                start([e.key for e in extractors if e.key not in op.off_keys(profile)])
            elif not key and control == 9621:
                state['stop'] = True
            elif not key and 9611 <= control <= 9610 + len(self.rows):
                xbmc.executebuiltin('RunScript(service.kodi.ios.bootstrap,providers_page,%s)' % self.rows[control - 9611]['key'])
            elif key and control == 9611:
                row = next(x for x in listed() if x['key'] == key)
                op.set_off(profile, key, not row['off'])
                self.fill()
            elif key and control == 9612:
                start([key])

    page = Page(window, HERE, 'Default', '1080i')
    page.doModal()
    del page


if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else '')
