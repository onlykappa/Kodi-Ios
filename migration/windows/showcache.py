"""PC #122 (tester's prototype, made permanent by the coder; Windows package only, copied into TMDb Helper's resources by scripts/windows_payload.py): TMDb Helper show pages from a saved listing (a "stale while revalidate" cache of the SEASONS and EPISODES folders).

Why: a show page makes two plugin calls (seasons, then the season). Even with every TMDb Helper cache warm, each call is 0.3 to 0.6 s of Python start plus its own database work,
and an 830-episode season is 5 s (63 database reads per episode). Kodi's window cache only helps the second visit. This saves what the plugin handed to Kodi (the same data
TMDb Helper's ListItem objects hold) in the profile and replays it at once, before the heavy imports, then refreshes it in the background when it is older than REFRESH.

Hook (resources/plugin.py of plugin.video.themoviedb.helper, 4 lines, see HANDOFF): serve() first, install() before Router, nothing else changes.
Only info=seasons / info=episodes of tmdb_type=tv are cached, nothing with a container_update / container_refresh side effect. Compatible with Kodi's embedded Python 3.8.
"""
import hashlib
import json
import os
import time

KINDS = ('seasons', 'episodes')
REFRESH = 600           # seconds: older than this, the saved listing is still shown, and a refresh starts behind it
REFRESH_EPISODES = 30   # the episodes carry watched marks and resume points, so they are refreshed sooner (and cleared when a video stops, see forget_episodes)
MAX_ITEMS = 300         # a bigger season (830 episodes = 16 MB, a 13 s first write) is not saved; the live build is used
KEEP = 3 * 86400        # seconds: older than this it is not used at all
BYPASS = 'ShowCache.Bypass'
FOLDER = 'showcache'
MAX_FILES = 200         # the folder is trimmed to this many saved listings (oldest first)


def _params(paramstring):
    out = {}
    for part in (paramstring or '').split('&&')[0].lstrip('?').split('&'):
        if '=' in part:
            k, v = part.split('=', 1)
            out[k] = v
    return out


def cacheable(paramstring):
    p = _params(paramstring)
    return p.get('info') in KINDS and p.get('tmdb_type') == 'tv' and bool(p.get('tmdb_id')) and '&&' not in (paramstring or '')


def _path(paramstring):
    import xbmcvfs
    base = xbmcvfs.translatePath('special://profile/addon_data/plugin.video.themoviedb.helper/' + FOLDER)
    return os.path.join(base, hashlib.sha1(paramstring.encode('utf-8')).hexdigest()[:20] + '.json')


def _sig():
    """What a saved listing depends on besides its address: whether Trakt is signed in (watched marks, ratings) and Kodi's language. A change makes saved listings stale at once."""
    import xbmc
    return '%s|%s' % (_window().getProperty('TraktIsAuth') or '', xbmc.getLanguage(xbmc.ISO_639_1))


def _window():
    import xbmcgui
    return xbmcgui.Window(10000)


def _miss(reason):
    """Why a cacheable list was built live (PC #124: only hits were logged, so a slow open could not be explained)."""
    try:
        import xbmc
        xbmc.log('showcache: miss, built live (%s)' % reason, xbmc.LOGINFO)
    except Exception:
        pass


def serve(argv):
    """True when the saved listing was handed to Kodi (the plugin is then done). argv is sys.argv of the plugin."""
    try:
        handle, paramstring = int(argv[1]), argv[2][1:]
        if handle < 0 or not cacheable(paramstring):
            return False
        key = hashlib.sha1(paramstring.encode('utf-8')).hexdigest()[:20]
        win = _window()
        if win.getProperty(BYPASS) == key:      # the background refresh: build it live and save it
            win.clearProperty(BYPASS)
            return False
        path = _path(paramstring)
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        age = time.time() - data['t']
        if age > KEEP or not data.get('items') or data.get('sig') != _sig():
            _miss('stale (age %.0f s)' % age if age > KEEP else 'empty' if not data.get('items') else 'sign-in or language changed')
            return False
        t0 = time.perf_counter()
        replay(handle, data)
        import xbmc
        xbmc.log('showcache: served %d items in %.3f s (age %.0f s)' % (len(data['items']), time.perf_counter() - t0, age), xbmc.LOGINFO)
        if age > (REFRESH_EPISODES if _params(paramstring).get('info') == 'episodes' else REFRESH):
            win.setProperty(BYPASS, key)
            import xbmc
            xbmc.executebuiltin('RunPlugin(plugin://plugin.video.themoviedb.helper/?%s)' % paramstring)
        return True
    except Exception as error:
        _miss('no saved file' if isinstance(error, (IOError, OSError)) else 'unreadable (%s)' % type(error).__name__)
        return False


def replay(handle, data):
    import xbmcgui
    import xbmcplugin
    from infotagger.listitem import ListItemInfoTag
    items = []
    for d in data['items']:
        li = xbmcgui.ListItem(label=d['label'], label2=d['label2'], path=d['url'], offscreen=True)
        li.setArt(d['art'])
        tag = ListItemInfoTag(li)
        tag.set_info(d['infolabels'])
        tag.set_unique_ids(d['unique_ids'])
        tag.set_cast(d['cast'])
        tag.set_stream_details(d['stream_details'])
        tag.set_resume_point(d['infoproperties'])
        li.setProperties({k: '%s' % v for k, v in d['infoproperties'].items() if v not in (None, '')})
        li.addContextMenuItems([tuple(x) for x in d['context_menu']])
        items.append((d['url'], li, d['is_folder']))
    for k, v in (data.get('props') or {}).items():
        xbmcplugin.setProperty(handle, k, v)
    xbmcplugin.addDirectoryItems(handle, items)
    xbmcplugin.setPluginCategory(handle, data.get('category') or '')
    xbmcplugin.setContent(handle, data.get('content') or '')
    for s in data.get('sort') or []:
        xbmcplugin.addSortMethod(handle, **s)
    xbmcplugin.endOfDirectory(handle, updateListing=bool(data.get('update')))


def install(paramstring):
    """Make the live run save its listing. Call before Router(...).run()."""
    if not cacheable(paramstring):
        return
    from tmdbhelper.lib.items.container import ContainerDirectoryCommon as C
    original_add, original_finish = C.add_items, C.finish_container

    def add_items(self, items):
        try:
            self._showcache = [{
                'label': li.label, 'label2': li.label2, 'url': li.url, 'art': li.art, 'infolabels': li.infolabels, 'unique_ids': li.unique_ids,
                'cast': li.cast, 'stream_details': li.stream_details, 'infoproperties': li.infoproperties, 'context_menu': [list(x) for x in li.context_menu],
                'is_folder': li.is_folder} for li in items if li]
            json.dumps(self._showcache)     # must be plain data
        except Exception:
            self._showcache = None
        original_add(self, items)

    def finish_container(self):
        original_finish(self)
        try:
            if getattr(self, '_showcache', None) and len(self._showcache) <= MAX_ITEMS and not (self.container_update or self.container_refresh):
                path = _path(paramstring)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                data = {'t': time.time(), 'sig': _sig(), 'kind': _params(paramstring).get('info'), 'items': self._showcache, 'category': self.plugin_category, 'content': self.container_content,
                        'sort': self.sort_methods, 'update': self.update_listing, 'props': self.property_params}
                tmp = path + '.tmp'
                with open(tmp, 'w', encoding='utf-8') as f:
                    json.dump(data, f)
                os.replace(tmp, path)
                prune(os.path.dirname(path))
        except Exception:
            pass

    C.add_items, C.finish_container = add_items, finish_container


def forget_episodes(base):
    """Delete the saved episode listings under `base` (the showcache folder). Called by the service when a video stops, so watched marks and resume points show at the next open."""
    gone = 0
    try:
        for name in os.listdir(base):
            path = os.path.join(base, name)
            if not name.endswith('.json'):
                continue
            try:
                with open(path, encoding='utf-8') as f:
                    kind = json.load(f).get('kind')
            except (OSError, ValueError):
                kind = 'episodes'       # unreadable: drop it
            if kind == 'episodes':
                os.remove(path)
                gone += 1
    except OSError:
        pass
    return gone


def prune(base, keep=MAX_FILES):
    """Keep only the `keep` newest saved listings in `base`. Returns how many were removed."""
    gone = 0
    try:
        files = sorted((os.path.getmtime(os.path.join(base, n)), n) for n in os.listdir(base) if n.endswith('.json'))
        for _, name in files[:max(0, len(files) - keep)]:
            os.remove(os.path.join(base, name))
            gone += 1
    except OSError:
        pass
    return gone
