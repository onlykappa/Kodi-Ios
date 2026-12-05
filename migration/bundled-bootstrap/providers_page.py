"""RunScript(service.kodi.ios.bootstrap,providers_page[,<scraper key>]): Settings > Providers. With no key: our own scrapers as rows (name, what the last check
found, status), a Check all button and the totals; with a key: that scraper (on/off, check it, the numbers of its last check). Every number comes from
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


def item(xbmcgui, kind, label='', sub='', value='', note='', on=False, pos=''):
    entry = xbmcgui.ListItem(label or note)
    label = label or note       # a note is drawn from the label property (IOSSkinList.xml)
    for key, text in (('kind', kind), ('label', label), ('sub', sub), ('value', value), ('note', note), ('pos', pos)):
        entry.setProperty(key, text)
    entry.setProperty('on', 'true' if on else '')
    return entry


def positions(count):
    return ['only'] if count == 1 else ['first'] + ['mid'] * (count - 2) + ['last']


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
        if state['running']:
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

    class Page(xbmcgui.WindowXMLDialog):
        def onInit(self):
            self.entries = []
            self.stopped = False
            self.fill()
            threading.Thread(target=self.watch, daemon=True).start()

        def watch(self):
            """Redraw while a check is running and once more when it ends, so the rows show results as they arrive."""
            seen = None
            while not self.stopped:
                snapshot = (state['running'], tuple(sorted(state['doing'].items())), os.path.getmtime(op.path(profile)) if os.path.exists(op.path(profile)) else 0)
                if snapshot != seen:
                    seen = snapshot
                    try:
                        self.fill(keep=True)
                    except Exception:
                        pass
                xbmc.sleep(500)

        def fill(self, keep=False):
            now = time.time()
            rows = listed()
            doing = state['doing']
            self.setProperty('title', 'Providers' if not key else next((r['name'] for r in rows if r['key'] == key), 'Provider'))
            items, entries = [], []
            if not key:
                items.append(item(xbmcgui, 'title', 'Streaming'))
                entries.append(('title', ''))
                if state['running']:
                    items.append(item(xbmcgui, 'button', 'Checking %d of %d' % (doing.get('n', 1), doing.get('of', 1)) if doing else 'Checking',
                                      'One site at a time', 'Stop', pos='only'))
                    entries.append(('stop', ''))
                else:
                    items.append(item(xbmcgui, 'button', 'Check all', 'One site at a time', '', pos='only'))
                    entries.append(('all', ''))
                items.append(item(xbmcgui, 'title', note=summary(rows, now)))
                entries.append(('title', ''))
                shape = positions(len(rows))
                for r, pos in zip(rows, shape):
                    status = 'Checking' if doing.get('key') == r['key'] else LABELS.get(r['state'], 'Needs a look')
                    items.append(item(xbmcgui, 'button', r['name'], line_of(r, now) if r['state'] != 'off' else 'Kodi does not ask it', status, pos=pos))
                    entries.append(('open', r['key']))
            else:
                r = next((x for x in rows if x['key'] == key), None)
                if r is None:
                    self.close()
                    return
                rec = r['record']
                items.append(item(xbmcgui, 'title', LABELS.get(r['state'], 'Needs a look')))
                entries.append(('title', ''))
                items.append(item(xbmcgui, 'switch', 'Use this provider', on=not r['off'], pos='first'))
                entries.append(('toggle', ''))
                busy = state['running'] in (key, 'all')
                items.append(item(xbmcgui, 'button', 'Checking…' if busy else ('Check again' if rec.get('at') else 'Check this provider'),
                                  'Opens the site a few times and stops', pos='last'))
                entries.append(('check', ''))
                items.append(item(xbmcgui, 'title', 'Last check'))
                entries.append(('title', ''))
                facts = []
                if rec.get('at'):
                    facts.append(('When', ago(rec['at'], now)))
                    facts.append(('Games listed', str(rec.get('listed', 0))))
                    facts.append(('On now', str(rec.get('on', 0)) if rec.get('dated', True) else 'Not listed by the site'))
                    if rec.get('tried'):
                        facts.append(('Gave a stream', '%d of %d tried' % (rec.get('playable', 0), rec['tried'])))
                    if rec.get('first'):
                        facts.append(('First stream in', '%.1f s' % rec['first']))
                else:
                    facts.append(('Never checked', 'Tap Check this provider'))
                for (name, value), pos in zip(facts, positions(len(facts))):
                    items.append(item(xbmcgui, 'button', name, '', value, pos=pos))
                    entries.append(('fact', ''))
                if rec.get('reason'):
                    items.append(item(xbmcgui, 'title', note=rec['reason']))
                    entries.append(('title', ''))
            self.entries = entries
            lst = self.getControl(LIST)
            at = lst.getSelectedPosition() if keep else -1
            lst.reset()
            lst.addItems(items)
            if 0 <= at < len(items):
                lst.selectItem(at)
            else:
                lst.selectItem(next((i for i, e in enumerate(entries) if e[0] not in ('title', 'fact')), 0))

        def onAction(self, action):
            if action.getId() in BACK:
                self.stopped = True
                self.close()

        def onClick(self, control):
            if control == 9001:
                self.stopped = True
                self.close()
                return
            if control != LIST:
                return
            n = self.getControl(LIST).getSelectedPosition()
            if not 0 <= n < len(self.entries):
                return
            kind, which = self.entries[n]
            if kind == 'all':
                start([e.key for e in extractors if e.key not in op.off_keys(profile)])
            elif kind == 'stop':
                state['stop'] = True
            elif kind == 'open':
                xbmc.executebuiltin('RunScript(service.kodi.ios.bootstrap,providers_page,%s)' % which)
            elif kind == 'toggle':
                row = next(x for x in listed() if x['key'] == key)
                op.set_off(profile, key, not row['off'])
                self.fill(keep=True)
            elif kind == 'check':
                start([key])

    page = Page('IOSSkinList.xml', HERE, 'Default', '1080i')
    page.doModal()
    del page


if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else '')
