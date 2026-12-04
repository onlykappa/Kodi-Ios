"""Upcoming game detail; reads and plays only through the shared Sports provider door."""
import os
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,'resources','lib'))
import choice_sheet
import page_wait
import sports_model as sm
import sports_source_rows as source_rows
import sports_rows as srow
import sports_provider
import sports_game_page as page
import sports_game_detail as gd
import sports_game_feed as feed
import sports_game_feed_page as feed_page
import sports_event_detail as ed
import sports_f1_map as fmap
import sports_reminders as sr

BACK_KEYS = (9,10,92,110)
LIVE_EVERY = 5   # seconds between score refreshes while a game is live


def start_worker(target, args=(), log=lambda text:None):
    """Optional work must not abort the game page when iOS refuses another thread."""
    try:
        worker = threading.Thread(target=target, args=args, daemon=True)
        worker.start()
        return worker
    except RuntimeError:
        log('sports: worker unavailable (%s)' % getattr(target, '__name__', 'background'))
        return None


def _lines(text, width):
    # Count long words too: a name such as Mönchengladbach wraps inside its team column.
    words = ' '.join(word[n:n+width] for word in text.split() for n in range(0,len(word),width))
    return choice_sheet.lines(words,width)


WHITE_B = '[COLOR FFFFFFFF][B]%s[/B][/COLOR]'   # "Best source:" is bold white inside its grey line (the owner's live mockup)
NEUTRAL,TINT = '445F6B7A','B8'   # a team without a colour gets a soft grey glow; ESPN's colours are 6 hex digits


def lighten(color, amount=.3):
    """ESPN's team colours are often very dark (navy, maroon): mix them toward white so the glow behind the crest is a colour, not black."""
    return ''.join('%02X' % round(int(color[i:i+2],16)+(255-int(color[i:i+2],16))*amount) for i in (0,2,4))


MAX_GLOW = .62   # the brightest a glow may be (relative luminance): above it the hero washes out to white


def _luminance(rgb):
    return (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255


def glow(color):
    """The tint of a team's glow behind its crest: its colour, lightened a little, but never bright. Owner, 2026-11-20: "the colors seem to flash white
    ... then goes to all white": a team whose ESPN colour is white or very light (Cologne's is ffffff) lit the hero up white at 72 % opacity, and two
    light teams washed the whole hero out. A light colour is pulled down to MAX_GLOW and a colour that is nearly white gets the soft grey of a team with
    no colour at all."""
    rgb = [int(color[i:i + 2], 16) for i in (0, 2, 4)]
    if _luminance(rgb) > .85:
        return NEUTRAL
    mixed = [round(c + (255 - c) * .3) for c in rgb]
    light = _luminance(mixed)
    if light > MAX_GLOW:
        mixed = [round(c * MAX_GLOW / light) for c in mixed]
    return TINT + ''.join('%02X' % c for c in mixed)


HERO_KEYS = tuple(side + '.' + k for side in ('away', 'home') for k in ('tint', 'crest', 'name', 'code', 'record')) + ('hero.lines', 'league')


def keep_hero(props, kept):
    """The hero (team colours, crests, names) never goes back to blank or to the neutral grey once it has shown: a refresh that returns the game without them
    (or a moment with no game) used to redraw the glow grey and switch the hero's line-count group, which showed as a flash. Edits `props` in place; `kept` is the
    page's own memory of the last good values."""
    for key in HERO_KEYS:
        value = props.get(key, '')
        if value and value != NEUTRAL:
            kept[key] = value
        elif kept.get(key):
            props[key] = kept[key]
    return props


def _hex(value):
    value = str(value or '').strip().lstrip('#')
    return value if len(value) == 6 and all(c in '0123456789abcdefABCDEF' for c in value) else ''


def _far(a, b, gap=110):
    """True when two hex colours are different enough to tell apart on the hero (sum of channel differences)."""
    return sum(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (0, 2, 4)) >= gap


def pick_colors(away, home):
    """The colour behind each crest: the team's own ESPN colour, but when the two teams' colours are alike (Wizards red e31837 against Heat 98002e) the team whose
    crest is not that colour uses its second colour (Wizards navy 002b5c), so each glow matches its crest and the two sides read apart. A second colour that is
    near black or near white is never used. Owner, 2026-12-04: "the colors need to glow the team colors"."""
    ca, cb = _hex(away.get('color')), _hex(home.get('color'))
    aa, ab = _hex(away.get('alt')), _hex(home.get('alt'))
    usable = lambda c: bool(c) and .08 < _luminance([int(c[i:i + 2], 16) for i in (0, 2, 4)]) < .8
    if ca and cb and not _far(ca, cb):
        if usable(aa) and _far(aa, cb):
            ca = aa
        elif usable(ab) and _far(ab, ca):
            cb = ab
    return ca, cb


def checked_text(checked, now):
    """'Checked just now' / 'Checked 2 minutes ago' / 'Checked 1 hour ago' for the Sources card."""
    if checked is None:return ''
    minutes = max(0,int(now-checked)//60)
    if minutes < 1:return 'Checked just now'
    if minutes < 60:return 'Checked %d minute%s ago' % (minutes,'' if minutes==1 else 's')
    hours = minutes//60
    return 'Checked %d hour%s ago' % (hours,'' if hours==1 else 's')


def model(game, now, offset, state='ready', searching=False, reminder=None, checked=None, crests=None, health=None, checks=None, check=None, checking=False, progress=None):
    """Project the contract without losing source identities or opaque play values."""
    props = {'state':state,'hero.lines':'','league':'','starts':'','clock':'','day':'',
             'sources.count':'','error.title':'','play.error':'','empty.text':'','game.live':'',
             'play.best':'','remind.on':'true' if reminder else '','remind.note':'Reminders are set for this game.' if reminder else '',
             'other.text':'','when':'','checked':'','info.title':'','info.sub':'','away.record':'','home.record':'','away.tint':NEUTRAL,'home.tint':NEUTRAL,'event':'','event.sub':''}
    sources = sm.order_sources(game['sources']) if game else []
    infos = {}
    if sources:   # what each row says from what this phone has learned (sports_source_rows); with nothing learned yet the order stays as it was
        arranged = source_rows.arrange(sources, health, now, reorder=bool(health or checks), checks=checks)
        sources = [s for s, _ in arranged]
        infos = {id(s): i for s, i in arranged}
    props['sources.head'] = source_rows.heading_text(searching, checked, now) if sources else ''
    said = source_rows.check_heading(check, checking) if sources else None
    if said:
        props['sources.head'] = said
    props['sources.bar'], props['sources.bar.done'] = source_rows.check_bar(check, checking) if sources and (checking or (check or {}).get('checked')) else ('', '')
    if sources and progress and progress[0] < progress[1] and not said:   # Crew and The Loop's providers are still being asked: say how far it is
        props['sources.head'] = 'Searched %d of %d' % progress
        props['sources.bar'], props['sources.bar.done'] = str(max(0, min(10, int(round(10.0 * progress[0] / progress[1]))))), ''
    picked = dict(zip(('away', 'home'), pick_colors(game['away'], game['home']))) if game else {}
    for side in ('away','home'):
        props[side+'.code'] = game[side].get('code','') if game else ''
        crest = game[side].get('crest','') if game else ''
        # The team's real crest from the phone's own copy (sports_logos.crests); until it is there the code shows on a ring. No `crests` at all: the address as is.
        props[side+'.crest'] = crest if crests is None else crests.get(crest,'')
        if game:   # the short name on the hero ("Colts"), the record under it, the team's colour behind it
            props[side+'.name'] = game[side].get('short') or game[side].get('name','')
            props[side+'.record'] = game[side].get('record','')
            color = picked.get(side) or str(game[side].get('color') or '')
            if len(color) == 6 and all(c in '0123456789abcdefABCDEF' for c in color):props[side+'.tint'] = glow(color)
        else:props[side+'.name'] = ''
    if game and srow.is_event(game):   # ISSUE-508: a race or tournament: its league's logo where the team crest goes, drawn large and centred (sports_hero.event_hero)
        props['event'] = 'true'
        venue = game.get('venue') or ''
        props['event.sub'] = ' \u00b7 '.join(str(x) for x in venue if x) if isinstance(venue, (tuple, list)) else str(venue)   # ESPN's venue is (name, place)
        url = srow.league_url(game, False)
        props['away.crest'] = url if crests is None else crests.get(url,'')
    if game:
        until = sm.until_text(game['start'],now)
        week = game.get('week')
        props.update({'when':sm.day_label(game['start'],now,offset)+(' · '+until if until else ''),
                      'checked':checked_text(checked,now),
                      'info.title':game.get('league_name','')+(' · Week %d' % week if week else ''),
                      'info.sub':sm.day_label(game['start'],now,offset)+' at '+sm.clock_text(game['start'],offset)})
        props.update({'hero.lines':str(min(3,_lines(props['away.name'],24))) if props['event'] else str(min(3,max(_lines(props[side+'.name'],11) for side in ('away','home')))),
                      'league':game['league'],'starts':sm.start_text(game['start'],now,offset),
                      'clock':sm.clock_text(game['start'],offset),'day':sm.day_label(game['start'],now,offset),
                      'sources.count':str(len(sources)) if sources else '',
                      'state':'ready' if sources else 'searching' if searching else 'empty',
                      'game.live':'true' if game.get('state')=='live' else '',
                      'empty.text':'No sources available yet. Try again.' if game.get('state')=='live' else 'Check back closer to the start. Refresh looks again.'})
        if game.get('state')=='live':   # "● LIVE", the score, the clock (owner mockup C5); no score (golf, F1): just the clock
            scores = (game['away'].get('score'),game['home'].get('score'))
            live_clock = sm.live_clock(game,now)   # counted down second by second between ESPN answers
            if None not in scores:props.update({'clock':'%s – %s' % scores,'when':live_clock})
            else:props.update({'clock':live_clock,'when':'[COLOR FFFF453A][B]\u25cf LIVE[/B][/COLOR]' if props['event'] else ''})
    elif state=='error':props['error.title']="Can't load this game right now"
    elif state=='loading':props.update({'hero.lines':'1'})
    else:props.update(state='gone',**{'error.title':'This game is no longer listed'})
    if game and not sources and state != 'error' and not reminder and not game.get('state')=='live':
        props['remind.note'] = "No source yet. Tap Remind me for a notification when one is ready."
    if sources:   # the best source, named under Play (the same choice the Play button makes)
        try:
            import sports_loop_router
            best = sports_loop_router.automatic_source(sources)
            props['play.best'] = (WHITE_B % 'Best source:') + ' ' + ' · '.join(v for v in (best.get('addon'),best.get('quality'),best.get('language')) if v)
        except Exception:
            props['play.best'] = ''
        props['other.text'] = 'Other sources (%d)' % (len(sources)-1) if len(sources)>1 else ''
    for n in range(page.SLOTS):
        values = {}
        if n < len(sources):
            source = sources[n]
            info = infos.get(id(source)) or {'status': 'Checked when played', 'dot': 'grey', 'chips': [], 'best': False}
            tag = 'best' if info['best'] else 'plain'
            title = source['addon']
            status = info['status']
            if source.get('language') and source['language'] != 'English':status += ' \u00b7 ' + source['language']   # a commentary language other than English is still said
            if source.get('also'):status += ' \u00b7 Also on ' + ', '.join(source['also'])
            title_cols = 20 if tag == 'best' else 27
            title_lines = min(2,_lines(title,title_cols))
            status_lines = min(2,_lines(status,27))
            chips = {key:text for key,text,_ in info['chips']}
            mask = ''.join(k for k in source_rows.CHIP_KEYS if k in chips)
            values = {'title':title,'detail':status,'status':status,'dot':info['dot'],'tag':tag,'chips':mask,
                      'chipA':chips.get('A',''),'chipB':chips.get('B',''),'chipC':chips.get('C',''),
                      'chipAk':'strong' if any(k == 'A' and strong for k,_,strong in info['chips']) else 'plain',
                      'code':''.join(w[0] for w in title.split())[:2].upper(),
                      'form':str(page.FORMS.index((title_lines,status_lines,1 if mask else 0))),
                      'pos':'only' if len(sources)==1 else 'first' if n==0 else 'last' if n==len(sources)-1 else 'mid'}
        for key in ('title','detail','status','dot','tag','chips','chipA','chipB','chipC','chipAk','code','form','pos'):props['source.%d.%s' % (n,key)] = values.get(key,'')
    return props,sources


AUTO_SEARCH = 180   # seconds a live game's page keeps looking for sources by itself
AUTO_EVERY = 5      # seconds between those looks: a cheap read of what the service's own search has found (the page asks the provider for the game again)
AUTO_ASK = 90       # seconds between real searches while it waits: a search makes Crew walk its menus again, so one is not started every few seconds


def auto_wanted(live, has_sources, now, until, failed=False):
    """True while a live game's page should be looking for sources without being asked: it is live, has none, has not given up and was opened less than AUTO_SEARCH
    ago. Owner, build 646 log 317cd411: a live game tapped right after launch said "None yet" while Crew's first scan was still running; the sources came a
    moment later but only after "Check now"."""
    return bool(live and not has_sources and not failed and now < until)


def auto_due(now, last, searching, every=AUTO_EVERY):
    """True when another look is due (none running and `every` seconds since the last)."""
    return not searching and now - last >= every


def warm_best(sources, warm=None):
    """The best source is a Crew link: do Crew's folder listing for it now, while the page is open, so the Play tap does not (owner, build 639 log fd1d028c: two
    folder listings, 2.7 s, after every tap). Off the main thread; never raises. True when a link was warmed."""
    try:
        import json
        import sports_loop_router
        best = sports_loop_router.automatic_source(sources)
        value = json.loads(best['play'])
        if value.get('e') != 'TheCrewRoute':
            return False
        try:
            import xbmc
            if xbmc.Player().isPlayingVideo():
                return False
        except Exception:
            pass
        if warm is None:
            import sports_crew_routes
            warm = sports_crew_routes.warm
        return bool(warm(value['l']))
    except Exception:
        return False


def run(game, provider=None, clock=time.time, search=False):
    import xbmc
    import xbmcgui
    import xbmcvfs
    import diagnostics
    provider = provider or sports_provider.get()
    log = lambda text:xbmc.log(text,xbmc.LOGINFO)
    game_id = game['id']

    class Game(xbmcgui.WindowXMLDialog):
        def onInit(self):
            if hasattr(self,'stop'):
                return
            self.stop = threading.Event()
            self.lock = threading.Lock()
            self.fetching = False
            self.data = game
            self.search_token = None
            self.search_failed = False
            self.checked = clock()   # when the sources were last looked for (the Sources card says so)
            self.auto_until = clock() + AUTO_SEARCH   # a live game keeps looking for sources by itself for this long (auto_wanted)
            self.auto_last = 0.0
            self.auto_asked = time.monotonic()   # the page's own first search (find_sources at open) counts as the first ask
            self.sources = []
            self.crests = {}
            self.tab = 'stats'
            self.setProperty('tab','stats')
            self.detail = None
            self.detail_at = 0.0
            self.detail_busy = False
            self.pics = {}
            self.map_track = ''
            self.map_fit = None
            self.map_cars = {}
            self.map_at = 0.0
            self.map_busy = False
            self.map_shown = ''
            self.check_stop = threading.Event()   # the source checker (sports_source_check): one run per page, stopped by Play or by leaving
            self.check_thread = None
            self.sheet_source = None
            self.sheet_again = False
            self.check_results = {}
            self.check_snap = None
            self.checking = False
            self.load_checks()
            start_worker(self.load_crests, log=log)
            profile = xbmcvfs.translatePath('special://profile/')
            self.detail = gd.saved(profile,str((game or {}).get('path') or ''),game_id.rsplit(':',1)[-1])   # last time's details at once, fresh ones a moment later
            self.load_detail()
            if search:
                self.find_sources()
            self.draw()
            self.refresh(reload=False)
            def tick():
                monitor=xbmc.Monitor()
                last=clock()
                last_search=time.monotonic()
                while not page_wait.idle(self.stop,monitor,1):
                    token = self.search_token
                    if token and time.monotonic()-last_search>=3:
                        last_search=time.monotonic()
                        try:searching = getattr(provider,'searching_game',lambda *args:False)(game_id,token)
                        except Exception:searching = False;self.search_failed = True
                        if not searching and self.search_token == token:
                            try:self.search_failed = self.search_failed or getattr(provider,'game_search_failed',lambda value:False)(token)
                            except Exception:self.search_failed = True
                            self.search_token = None
                        self.refresh(reload=False)
                    if auto_wanted((self.data or {}).get('state') == 'live', bool(self.sources), clock(), self.auto_until, self.search_failed):
                        if auto_due(time.monotonic(), self.auto_asked, bool(self.search_token), AUTO_ASK):
                            self.auto_asked = self.auto_last = time.monotonic()
                            self.find_sources()   # a real search: Crew walks its menus
                        elif auto_due(time.monotonic(), self.auto_last, bool(self.search_token)):
                            self.auto_last = time.monotonic()
                            self.refresh(reload=False)   # only reads what the service's search has published for this game
                    # Every second: the clock and "in 1 h 14 min" are worked out again (only what changed is written). A live game asks for fresh
                    # scores every 5 s, any other every 30 s (owner: scores and times must be live).
                    with self.lock:
                        if self.stop.is_set():return
                        live=(self.data or {}).get('state')=='live'
                        self.draw()
                    if clock()-self.detail_at>=(gd.TTL_LIVE if live else gd.TTL_OTHER):
                        self.load_detail()
                    self.update_map()
                    if clock()-last>=(LIVE_EVERY if live else 30):
                        self.refresh(reload=False)
                        last=clock()
            start_worker(tick, log=log)

        def health(self):
            """What this phone has learned about each source (sports_stream_health's file), read again only when it changed: a source that was just played shows its record at once."""
            path = os.path.join(xbmcvfs.translatePath('special://profile/addon_data/service.kodi.ios.bootstrap'),'sports-source-health.json')
            try:stamp = os.path.getmtime(path)
            except OSError:return {}
            if getattr(self,'_health_stamp',None) != stamp:
                try:
                    import json
                    with open(path,encoding='utf-8') as handle:data = json.load(handle)
                    self._health_data = data if isinstance(data,dict) else {}
                except (OSError,ValueError):self._health_data = {}
                self._health_stamp = stamp
            return getattr(self,'_health_data',{})

        def check_store(self):
            import sports_source_check as sc
            return sc.Store(os.path.join(xbmcvfs.translatePath('special://profile/addon_data/service.kodi.ios.bootstrap'),'sports-source-checks.json'),clock)

        def load_checks(self):
            """Saved results at once (a page opened halfway through a check shows them and carries on from there)."""
            try:self.check_results = self.check_store().get(game_id)
            except Exception:self.check_results = {}

        def checks_wanted(self):
            """Only for a game that is on or about to start, when nothing plays, on Wi-Fi, and when the setting allows it (Settings > Activity > Check sources)."""
            try:
                import xbmcaddon
                if not xbmcaddon.Addon('service.kodi.ios.bootstrap').getSettingBool('source_check'):return False
            except Exception:pass
            data = self.data or {}
            if not (data.get('state') == 'live' or 0 <= (data.get('start') or 0) - clock() < 1800):return False
            try:
                if xbmc.Player().isPlaying():return False
            except Exception:return False
            try:
                import cache_tune
                if cache_tune.link_kind() == 'cellular':return False
            except Exception:pass
            return True

        def start_checks(self,only=None):
            """The page's own check of every source; `only` is one source re-tested because the person asked (Check again on its sheet)."""
            if only is not None:
                if self.check_thread is not None and self.check_thread.is_alive():return
                try:
                    if xbmc.Player().isPlaying():return
                except Exception:return
            elif self.check_thread is not None or not self.sources or self.stop.is_set() or not self.checks_wanted():return
            import sports_source_probe as probe_mod
            sources = [only] if only is not None else [s for s in self.sources if probe_mod.checkable(s)]
            if not sources:return   # Crew and Loop sources are only judged when played: nothing to check, no bar
            home = xbmcgui.Window(10000)
            running = home.getProperty('KodiIOS.SourceChecking')   # one check at a time on the phone: there is one player (owner log 96635bbe: pages opened in a row each started their own)
            try:busy = bool(running) and clock() - float(running.rsplit('@',1)[-1]) < 300
            except ValueError:busy = False
            if busy:return
            home.setProperty('KodiIOS.SourceChecking','%s@%d' % (game_id,clock()))
            def work():
                import sports_source_check as sc,sports_source_probe as sp,sports_stream_health as sh
                self.checking = True
                try:
                    store = self.check_store()
                    health = sh.open_health()
                    import sports_merge
                    history = lambda s:health.score(s.get('addon') or '',sports_merge.quality_rank(s.get('quality')))
                    checker = sc.Checker(store,sp.Resolver(xbmc,xbmcgui,log=log,play=only is not None),sp.fetch,clock,log,history=history,**({'target':1} if only is not None else {}))
                    def on_update(snap):
                        self.check_snap,self.check_results = snap,store.get(game_id)
                        if not self.stop.is_set():self.draw()
                    if only is None:
                        self.check_snap = checker.snapshot(game_id,sources)
                        log('sports: source check: %d of %d already checked' % (self.check_snap['checked'],self.check_snap['total']))
                    snap = checker.run(game_id,sources,self.check_stop,on_update if only is None else (lambda snap:None))
                    log('sports: source check: done, %d of %d checked, %d working' % (snap['checked'],snap['total'],snap['found']))
                except Exception as error:
                    log('sports: source check: %s: %s' % (type(error).__name__,diagnostics.error_text(error)))
                finally:
                    self.checking = False
                    if only is not None:
                        try:
                            self.check_results = self.check_store().get(game_id)
                            self.sheet_again = False
                            if self.sheet_source is only:self.show_sheet(only)
                        except Exception:pass
                    if home.getProperty('KodiIOS.SourceChecking').startswith(game_id+'@'):home.clearProperty('KodiIOS.SourceChecking')
                    if not self.stop.is_set():
                        try:self.draw()
                        except Exception:pass
            self.check_thread = start_worker(work, log=log)
            if self.check_thread is None:
                self.checking = False
                if home.getProperty('KodiIOS.SourceChecking').startswith(game_id+'@'):home.clearProperty('KodiIOS.SourceChecking')

        def end_checks(self,wait=0):
            """Stop the checker (a tap on Play, or leaving the page); `wait` lets a test-play in progress finish stopping first."""
            self.check_stop.set()
            if wait and self.check_thread is not None:self.check_thread.join(wait)

        def show_sheet(self,source):
            """The tap-a-source sheet: what was checked for this source (sports_source_rows.sheet_rows)."""
            import sports_source_check as sc
            self.sheet_source = source
            when,rows = source_rows.sheet_rows(self.check_results.get(sc.source_key(source)),clock())
            if when == 'Checked when you play it':   # a Crew or Loop source: what happened when it was played before
                past = source_rows.sheet_history((self.health() or {}).get(source.get('addon') or ''),clock())
                if past:when,rows = past
            if getattr(self,'sheet_again',False):when = 'Checking\u2026'
            self.setProperty('sheet.title',str(source.get('addon') or 'Source'))
            self.setProperty('sheet.when',when)
            import sports_source_probe as probe_mod
            self.setProperty('sheet.note','' if probe_mod.checkable(source) else 'Check again opens this stream in the player for a few seconds, then stops it.')
            for n,(tone,label,value) in enumerate(rows):
                self.setProperty('sheet.%d.tone' % n,tone);self.setProperty('sheet.%d.label' % n,label);self.setProperty('sheet.%d.value' % n,value)
            self.setProperty('sheet.on','true')

        def close_sheet(self):
            self.sheet_source = None
            self.setProperty('sheet.on','')

        def draw(self,error=False):
            searching = bool(self.search_token and getattr(provider,'searching_game',lambda *args:False)(game_id,self.search_token))
            # A live game with no source yet is still being looked for: "Searching for sources", not "None yet" (auto_wanted).
            searching = searching or auto_wanted((self.data or {}).get('state') == 'live', bool(self.sources), clock(), self.auto_until, self.search_failed)
            if self.check_snap is None and self.check_results and self.sources:   # saved results from an earlier visit: the count and bar show at once
                import sports_source_check as sc
                class _Saved:
                    get = staticmethod(lambda g:self.check_results)
                self.check_snap = sc.Checker(_Saved,None,None,clock).snapshot(game_id,[s for s in self.sources if __import__('sports_source_probe').checkable(s)])
            props,self.sources = model(self.data,clock(),sm.device_offset(clock()),'error' if error else 'ready',searching,
                                       sr.get(xbmcvfs.translatePath('special://profile/'),game_id),self.checked,self.crests,self.health(),self.check_results,self.check_snap,self.checking,
                                       getattr(provider,'search_progress',lambda *args:None)(game_id))
            keep_hero(props, self.__dict__.setdefault('_hero', {}))
            if self.search_failed and not self.sources:
                props['state']='error';props['error.title']="Can't search for sources right now"
            for key,value in props.items():
                # The tap handler also writes play.error; a refresh must still clear it.
                if key=='play.error' or getattr(self,'_shown',{}).get(key)!=value:self.setProperty(key,value)
            self._shown = props.copy()
            self.draw_feed(props.get('info.sub',''))
            self.start_checks()
            if self.sources:   # the best source's Crew folder is listed now, not at the tap
                best = str((self.sources[0] if self.sources else {}).get('play') or '')
                if getattr(self, '_warmed', None) != best:
                    self._warmed = best
                    start_worker(warm_best, args=(list(self.sources),), log=log)

        def draw_feed(self,when=''):
            """The rows under the tabs (sports_game_feed): written only where they changed; a stat bar is filled by script (a progress cannot read a property)."""
            stamp = (id(self.detail),self.tab,getattr(self,'quarter',''),when,len(self.pics),srow.is_event(self.data) if self.data else False)
            if getattr(self,'_fed_stamp',None) == stamp:return   # nothing it draws from has changed (draw runs every second)
            self._fed_stamp = stamp
            shown_tab = self.getProperty('tab')   # the tab buttons set it in the skin (SetProperty); the rows follow
            if shown_tab in feed.TABS:self.tab = shown_tab
            race = srow.is_event(self.data) if self.data else False
            labels = feed.RACE_LABELS if race or (self.detail or {}).get('kind') == 'racing' else feed.TAB_LABELS
            quarters = feed.periods(self.detail) if (self.detail and self.tab == 'plays') else []
            quarter = getattr(self,'quarter','')
            if quarters and quarter not in quarters:quarter = quarters[-1]   # the latest quarter until one is picked
            self.quarters = quarters
            rows = feed.rows(self.detail,self.tab,when,self.pics,self.when_text,quarter)
            shown = getattr(self,'_fed',{})
            values = {}
            values.update({'tablabel.'+key:text for key,text in labels.items()})
            values['qtr.on'] = 'true' if quarters else ''
            for n,key in enumerate(feed.PERIODS):
                values['qtr.%d.label' % n] = key if key in quarters else ''
                values['qtr.%d.sel' % n] = '1' if key == quarter and key in quarters else ''
            for n in range(feed_page.SLOTS):
                row = rows[n] if n < len(rows) else None
                for key in ('form','pos','t1','t2','r','img','ik','hi','glyph','ca','cb') + tuple('c%d' % i for i in range(1,feed.CELLS+1)):
                    values['feed.%d.%s' % (n,key)] = (row or {}).get(key,'')
            for key,value in values.items():
                if shown.get(key,'') != value:self.setProperty(key,value)   # a key never written is already empty: no write (each one takes Kodi's graphics lock)
            for n,row in enumerate(rows[:feed_page.SLOTS]):
                if row['form'] == 'stat' and shown.get('bar.%d' % n) != row['pct']:
                    try:self.getControl(feed_page.BAR_BASE+n).setPercent(float(row['pct'] or 0))
                    except Exception:pass
                values['bar.%d' % n] = row['pct'] if row['form'] == 'stat' else ''
            self._fed = values

        def update_map(self):
            """The live map of the cars (F1 only, while a session is on): every 3 s a new picture; with no session on the card is gone."""
            wanted = (self.detail or {}).get('map')
            if not wanted:
                if self.map_shown:
                    self.map_shown = ''
                    for key in ('map.on','map.image','map.sub','map.count'):self.setProperty(key,'')
                    self.map_cars = {}
                return
            if self.map_busy or time.monotonic()-self.map_at < 3:return
            self.map_busy = True
            self.map_at = time.monotonic()
            def work():
                try:
                    profile = xbmcvfs.translatePath('special://profile/')
                    folder = os.environ.get('KODI_IOS_F1_MAP')   # the rig cannot reach OpenF1: saved answers stand in
                    if folder:
                        import json
                        def get(url):
                            name = 'openf1_drivers.json' if 'drivers?' in url else 'openf1_outline_rows.json' if 'location' in url and 'driver_number' in url else 'openf1_cars.json' if 'location' in url else 'openf1_laps.json'
                            return json.load(open(os.path.join(folder,name),encoding='utf-8'))
                    else:
                        import sports_espn
                        get = sports_espn.fetch_json
                    if self.map_fit is None:   # the track, once: a picture; the cars are controls moved over it
                        points = fmap.outline(get,wanted['keys'],wanted.get('circuit'),profile)
                        if not points:return
                        fitting = fmap.fit(points)
                        data = fmap.png(fmap.track(points,fitting))
                        where = os.path.join(profile,'addon_data','service.kodi.ios.bootstrap','sports-map')
                        os.makedirs(where,exist_ok=True)
                        target = os.path.join(where,'track-%d.png' % int(time.time()))
                        with open(target,'wb') as handle:handle.write(data)
                        self.map_fit = fitting
                        self.map_track = target
                    from datetime import datetime, timedelta, timezone
                    since = (datetime.now(timezone.utc)-timedelta(seconds=6)).strftime('%Y-%m-%dT%H:%M:%S')
                    cars = fmap.cars(get,wanted['key'],since)[:feed_page.MAP_CARS]
                    if not cars:return
                    with self.lock:
                        if self.stop.is_set():return
                        self.setProperty('map.image',self.map_track)
                        for n,(code,color,xy) in enumerate(cars):
                            x,y = fmap.spot(xy,self.map_fit)
                            if self.map_cars.get(n) != (code,color):
                                self.map_cars[n] = (code,color)
                                self.setProperty('map.%d.code' % n,code);self.setProperty('map.%d.color' % n,'FF'+color.lstrip('#').upper())
                            try:self.getControl(feed_page.MAP_CAR_ID+n).setPosition(int(feed_page.MAP_X+x-feed_page.DOT/2+feed_page.SIDE),int(feed_page.MAP_Y+y-feed_page.DOT/2))
                            except Exception:pass
                        for n in range(len(cars),feed_page.MAP_CARS):
                            if self.map_cars.pop(n,None):self.setProperty('map.%d.code' % n,'')
                        if self.map_shown != 'on':
                            self.map_shown = 'on'
                            self.setProperty('map.on','true')
                        self.setProperty('map.sub',wanted['name'])
                        self.setProperty('map.count','%d cars' % len(cars))
                except Exception as error:log('sports: map: %s' % type(error).__name__)
                finally:self.map_busy = False
            if start_worker(work, log=log) is None:self.map_busy = False

        def when_text(self,start):
            """'Fri, Nov 27 · 5:30 AM' in the phone's time for a session's start."""
            offset = sm.device_offset(clock())
            return sm.day_label(start,clock(),offset) + ' \u00b7 ' + sm.clock_text(start,offset)

        def load_detail(self):
            """The game's details from ESPN (off the main thread), then their pictures; drawn when each arrives."""
            with self.lock:
                if self.detail_busy:return
                self.detail_busy = True
                current = self.data
            def work():
                try:
                    live = (current or {}).get('state') == 'live'
                    sample = os.environ.get('KODI_IOS_SPORTS_DETAIL')   # the rig cannot reach ESPN: a saved summary stands in
                    if sample and 'f1' in sample:
                        import json
                        board = json.load(open(sample,encoding='utf-8'))
                        detail = ed.build(board,json.load(open(sample.replace('scoreboard','standings'),encoding='utf-8')),board['events'][0]['id'])
                        folder = os.path.dirname(sample)
                        files = {'sessions?':'openf1_sessions.json','drivers?':'openf1_drivers.json','session_result':'openf1_result.json','stints':'openf1_stints.json','weather':'openf1_weather.json'}
                        ed.enrich(detail,lambda url:json.load(open(os.path.join(folder,next(f for k,f in files.items() if k in url)),encoding='utf-8')))   # OpenF1 stand-ins for the rig
                        if os.environ.get('KODI_IOS_F1_MAP'):detail['map'] = {'key':11424,'name':'Qualifying \u00b7 Q1','circuit':150,'keys':[11424]}   # the rig: a session is on
                    elif sample:
                        import json
                        with open(sample,encoding='utf-8') as handle:
                            detail = gd.build(json.load(handle),'basketball/nba' if 'nba' in sample else 'football/nfl')
                    elif current and srow.is_event(current):   # a race weekend (golf has no detail yet: the page shows its information only)
                        detail = ed.fetch(str(current.get('path') or ''),game_id.rsplit(':',1)[-1],live=live) if str(current.get('path') or '') in ed.PATHS else None
                        if detail is None and str(current.get('path') or '') not in ed.PATHS:   # another event: no results feed yet, so the tabs say so and the information shows
                            venue = current.get('venue') or ('','')
                            venue = venue if isinstance(venue,(tuple,list)) else (str(venue),'')
                            detail = {'kind':'racing','state':'pre','name':current.get('title') or '','sessions':[],'drivers':[],'teams':[],'info':{'tv':'','venue':venue[0],'place':venue[1]}}
                    else:
                        detail = gd.fetch(str((current or {}).get('path') or ''),game_id.rsplit(':',1)[-1],live=live)
                    if detail is not None:
                        gd.keep(xbmcvfs.translatePath('special://profile/'),str((current or {}).get('path') or ''),game_id.rsplit(':',1)[-1],detail)
                        with self.lock:
                            if self.stop.is_set():return
                            self.detail = detail
                            self.draw()
                        try:
                            import sports_logos
                            found = sports_logos.crests(xbmcvfs.translatePath('special://profile/'),ed.pictures(detail) if detail.get('kind') == 'racing' else gd.pictures(detail))
                        except Exception:found = {}
                        with self.lock:
                            if found and not self.stop.is_set():
                                self.pics = found
                                self.draw()
                except Exception as error:log('sports: detail: %s' % type(error).__name__)
                finally:
                    with self.lock:
                        self.detail_busy = False
                        self.detail_at = clock()
            if start_worker(work, log=log) is None:
                with self.lock:self.detail_busy = False

        def load_crests(self):
            """The teams' real crests, downloaded once and kept on the phone; the page draws first (a ring with the code) and gains them a moment later."""
            try:
                import sports_logos
                with self.lock:current=self.data
                urls = ([srow.league_url(current, False)] if srow.is_event(current) else [current[side].get('crest','') for side in ('away','home')]) if current else []
                found = sports_logos.crests(xbmcvfs.translatePath('special://profile/'),urls)
                with self.lock:
                    if found and not self.stop.is_set():
                        self.crests = found
                        self.draw()
            except Exception as error:log('sports: crests: %s' % type(error).__name__)

        def refresh(self, reload=True):
            with self.lock:
                if self.fetching:return
                self.fetching=True
            def fetch():
                try:
                    if reload: provider.refresh()
                    current=provider.game(game_id)
                    self.checked=clock()
                    with self.lock:
                        if self.stop.is_set():return
                        self.data=current
                        self.draw()
                except Exception as error:
                    log('sports: game refresh: %s: %s' % (type(error).__name__,diagnostics.error_text(error)))
                    with self.lock:
                        if not self.stop.is_set():self.draw(error=True)
                finally:
                    with self.lock:self.fetching=False
            try:
                threading.Thread(target=fetch,daemon=True).start()
            except RuntimeError:
                log('sports: game refresh worker unavailable')
                with self.lock:
                    self.fetching=False
                    if not self.stop.is_set():self.draw(error=True)

        def pick_quarter(self,ident,how):
            """A quarter pill (focus or click): the Play-By-Play shows that quarter."""
            key = next(k for k,v in feed_page.QTR_IDS.items() if v == ident)
            if key in getattr(self,'quarters',()) and key != getattr(self,'quarter',''):
                log('sports: quarter %s (%s)' % (key,how))
                with self.lock:
                    self.quarter = key
                    self.draw()

        def onFocus(self,ident):
            """A tap on a tab focuses it first; on the phone the click that should follow did not arrive (log 97b3e358: control 9022 "not handled", the page only scrolled), so the tab also
            changes when it gets focus."""
            if ident in feed_page.QTR_IDS.values():
                self.pick_quarter(ident,'focus')
            elif ident in feed_page.TAB_IDS.values():
                tab = next(k for k,v in feed_page.TAB_IDS.items() if v == ident)
                if tab != self.tab:
                    log('sports: tab %s (focus)' % tab)
                    with self.lock:
                        self.tab = tab
                        self.setProperty('tab',tab)
                        self.draw()

        def onClick(self,ident):
            if ident==page.BACK:self.finish()
            elif ident==page.RETRY and self.search_failed:
                self.find_sources(fresh=True)
                self.draw()
            elif ident in (page.REFRESH,page.RETRY):self.refresh()
            elif ident==page.SEARCH_RETRY:
                self.find_sources(fresh=True)   # "Check now": Crew's menus are walked again
                self.draw()
            elif ident in (page.REMIND,page.REMIND_ON):
                import sports_remind
                with self.lock: current=self.data
                if current is not None:
                    sports_remind.ask(current,xbmcvfs.translatePath('special://profile/'))
                    with self.lock: self.draw()
            elif ident==page.OTHER:   # jump to the first source (the list scrolls to the focused row)
                try:self.setFocusId(page.SOURCE+int(self.getProperty('source.0.form') or 0))
                except Exception:pass
            elif ident in feed_page.QTR_IDS.values():
                self.pick_quarter(ident,'click')
            elif ident in feed_page.TAB_IDS.values():
                with self.lock:
                    self.tab = next(k for k,v in feed_page.TAB_IDS.items() if v == ident)
                    self.setProperty('tab',self.tab)
                    log('sports: tab %s (click)' % self.tab)
                    self.draw()
            elif ident==page.AUTO:
                with self.lock: sources=list(self.sources)
                if sources:
                    import sports_loop_router
                    self.start_play(sports_loop_router.automatic_source(sources))
            elif ident in (page.SHEET_DIM,page.SHEET_CLOSE):self.close_sheet()
            elif ident==page.SHEET_PLAY and getattr(self,'sheet_source',None) is not None:
                # Only this button (and Play under the title, which picks the best) starts a stream: a source's own sheet, then its Play (owner, 2026-11-29).
                source = self.sheet_source
                with self.lock:every=list(self.sources)
                self.close_sheet()
                import sports_loop_router
                # That source first and, if it is dead or freezes, the game's other sources by itself (owner, 2026-11-20).
                self.start_play(sports_loop_router.tapped_source(source,every))
            elif ident==page.SHEET_AGAIN and getattr(self,'sheet_source',None) is not None:
                import sports_source_check as sc
                source = self.sheet_source
                self.end_checks(3.0)
                self.check_stop = threading.Event()
                try:self.check_store().forget(game_id,sc.source_key(source))
                except Exception:pass
                self.check_results.pop(sc.source_key(source),None)
                self.sheet_again = True
                self.show_sheet(source)
                self.start_checks(only=source)
                if self.check_thread is None or not self.check_thread.is_alive():
                    self.sheet_again = False;self.show_sheet(source)
            elif page.SOURCE<=ident<page.SOURCE+page.SLOTS*len(page.FORMS):
                n=(ident-page.SOURCE)//len(page.FORMS)
                with self.lock:source=self.sources[n] if n<len(self.sources) else None
                if source is not None:self.show_sheet(source)   # a tap on a row shows what was checked; it does not start a stream

        def start_play(self,source):
            self.setProperty('play.error','')
            import sports_match
            try:latest=provider.game(game_id) or self.data
            except Exception:latest=self.data
            if sports_match.blocked(latest,clock()):   # ESPN says it is over (or its state is stale): a source for it would only open a dead stream
                self.setProperty('play.error','This game is not live any more.')
                return
            self.end_checks(3.0)   # a test-play in progress ends before the real one starts
            source = dict(source, game=latest or {})   # the opening card names the teams and shows their crests even for a link that carries no game (the Loop's)
            if not sports_match.LAUNCH.begin(game_id):return   # a tap is already opening this game
            release=lambda:sports_match.LAUNCH.end(game_id)
            pending=[]
            try:sports_provider.play(source,log,launch=lambda *args:pending.append(args))
            except Exception as error:
                release()
                log('sports: play: %s: %s' % (type(error).__name__,diagnostics.error_text(error)))
                self.setProperty('play.error',"Can't play this source right now. Try another source.")
                return
            if not pending:release()   # nothing left to hand over: the start is done
            if pending:
                # Native Loop may open its own selector. Dismiss the Sports modal
                # stack before dispatch, instead of opening over this callback.
                self.finish()
                xbmc.executebuiltin('Dialog.Close(all,true)')
                def handoff():
                    xbmc.sleep(250)
                    import sports_jet
                    try:
                        for args in pending:sports_jet._launch(*args)
                    except Exception as error:
                        log('sports: player handoff failed (%s)' % type(error).__name__)
                        try:xbmcgui.Dialog().notification('Sports',"Can't open the player right now. Try again.",xbmcgui.NOTIFICATION_WARNING,4000)
                        except Exception:pass
                    finally:release()   # a second tap during the hand-off did nothing; later taps work again
                if start_worker(handoff, log=log) is None:
                    release()
                    try:xbmcgui.Dialog().notification('Sports',"Can't open the player right now. Try again.",xbmcgui.NOTIFICATION_WARNING,4000)
                    except Exception:pass

        def find_sources(self, fresh=False):
            self.checked = clock()
            try:
                try:
                    self.search_token = provider.request_game(game_id, fresh=True) if fresh else provider.request_game(game_id)
                except TypeError:   # a provider that has no such option (the sample one)
                    self.search_token = provider.request_game(game_id)
                self.search_failed = False
            except Exception as error:
                self.search_token = None
                self.search_failed = True
                log('sports: game search failed (%s)' % type(error).__name__)
                try:xbmcgui.Dialog().notification('Sports',"Can't search for sources right now. Try again.",xbmcgui.NOTIFICATION_WARNING,4000)
                except Exception:pass

        def onAction(self,action):
            if action.getId() in BACK_KEYS and self.getProperty('sheet.on'):   # Back closes the sheet first, then the page
                self.close_sheet();return
            import gesture_note
            if not hasattr(self,'_gestures'):self._gestures=gesture_note.Tracker(lambda text:__import__('xbmc').log(text,__import__('xbmc').LOGINFO))
            self._gestures.feed(action)
            if action.getId() in BACK_KEYS:self.finish()

        def finish(self):
            self.end_checks()
            with self.lock:
                self.stop.set()
                if self.search_token:
                    try:provider.cancel_game_search(self.search_token)
                    except Exception:pass
                self.close()

    try:window=Game(page.WINDOW,HERE,'Default','1080i')
    except RuntimeError:
        xbmcvfs.listdir(os.path.join(xbmcvfs.translatePath('special://skin/'),'portrait')+'/')
        window=Game(page.WINDOW,HERE,'Default','1080i')
    import page_cover
    with page_cover.covering():   # the window under this opaque page stops drawing while it is open
        window.doModal()
    if hasattr(window,'stop'):window.stop.set();window.end_checks()
    del window


def main(args):
    """RunScript(service.kodi.ios.bootstrap,sports_game,<URL-quoted game id>): the page a reminder's notification opens."""
    from urllib.parse import unquote
    provider = sports_provider.get()
    found = None
    try:
        found = provider.game(unquote(args[0])) if args else None
    except Exception:
        found = None
    if found is not None:
        run(found, provider=provider)


if __name__ == '__main__':
    main(sys.argv[1:])
