"""The stream quality picker (owner-approved mockup docs/design/stream-quality-mockups.html, DEC-096).

After Stream, with Auto select quality off, a full-screen page (the title's picture on top, mockup C3 of docs/design/stream-quality-sheet-v2-mockups.html) shows one big
Play button for the quality that fits best and the other qualities as a short list below; one tap on any of them plays that quality and the app picks the best source for it. Nothing here names a source, a site or a release. This module is pure Python (the Kodi window is in `Sheet`, built with an injected xbmcgui):

* `model(ranked, fit)`: the four cards from the ranked candidates (what is found, size of the best one, BEST FIT / MAY BUFFER, the short line);
* `props(...)`: the window properties IOSStreamQuality.xml reads;
* the two switches (Settings > Customisation > Streaming): Auto select quality, Keep my quality for a season;
* the season memory (stream-choice.json): the quality chosen for a show's season, so later episodes match it; movies are never remembered.
"""
import json
import os
import time

import own_pipeline

WINDOW = 'IOSStreamQuality.xml'
BUCKETS = own_pipeline.BUCKETS
LABELS = {'4k': '4K', '1080p': '1080p', '720p': '720p', 'sd': 'SD'}
AUTO = 'Stream.AutoQuality'        # skin setting: on = no sheet, Best match plays by itself
NO_KEEP = 'Stream.NoSeasonKeep'    # skin setting, inverted on the page: off by default, so keeping a season's quality is on by default
FILE = 'stream-choice.json'
KEEP_MAX = 200
ROW0, CANCEL, BACK = 9801, 9811, 9812        # the four slots are 9801-9804: 9801 is the Play button, 9802-9804 the list
BACK_KEYS = (9, 10, 92, 216, 247, 257, 275, 61467, 61448)
BUSY_NOTE = 'Finding the best %s source…'
NOTE = 'Tap a quality to play it. Always picking for you? Turn it on in Settings › Streaming.'


def label(bucket):
    return LABELS.get(bucket, str(bucket))


def gb_text(gb):
    return ('%.1f GB' % gb) if gb >= 0.1 else ''


def model(ranked, fit=None):
    """-> [{key, label, found, size, tag, kind, line}] for the four qualities, in order. `ranked` is the pipeline's automatic order, so the first row is what Best match
    would play: its quality carries BEST FIT. A quality whose best row is too heavy for the connection carries MAY BUFFER. A quality with nothing found stays in
    its place, greyed (found False)."""
    best = {}
    for item in ranked:
        best.setdefault(own_pipeline.bucket_of(item.get('quality')), item)
    top = own_pipeline.bucket_of(ranked[0].get('quality')) if ranked else None
    found = [k for k in BUCKETS if k in best]
    smallest = found[-1] if found else None
    cards = []
    for key in BUCKETS:
        item = best.get(key)
        card = {'key': key, 'label': label(key), 'found': item is not None, 'size': '', 'tag': '', 'kind': '', 'line': '', 'top': item is not None and key == top}
        if item is not None:
            card['size'] = gb_text(own_pipeline.size_gb(item))
            if own_pipeline.heavy(item, fit):
                card['tag'], card['kind'], card['line'] = 'MAY BUFFER', 'warn', 'Fast connection'
            elif key == top:
                card['tag'], card['kind'], card['line'] = 'BEST FIT', 'best', 'Good fit'
            elif key == smallest and len(found) > 1:
                card['line'] = 'Smallest'
            elif BUCKETS.index(key) > BUCKETS.index(top or key):
                card['line'] = 'Lighter'
            else:
                card['line'] = 'Good fit'
        cards.append(card)
    return cards


def sub_line(values, runtime=0):
    """'S02 · E03' for an episode, 'Movie · 1995' (and the length when it is really known) for a film."""
    if values.get('type') == 'episode':
        try:
            return 'S%02d · E%02d' % (int(values.get('season') or 0), int(values.get('episode') or 0))
        except (TypeError, ValueError):
            return 'Episode'
    parts = ['Movie']
    if values.get('year'):
        parts.append(str(values['year']))
    if runtime and runtime >= 60:
        minutes = int(runtime // 60)
        parts.append(('%d h %d min' % (minutes // 60, minutes % 60)) if minutes >= 60 else '%d min' % minutes)
    return ' · '.join(parts)


def arrange(cards):
    """The cards in screen order: the one Best match would play first (the Play button), then the others in quality order. With no top card the first found one leads."""
    lead = next((c for c in cards if c.get('top')), None) or next((c for c in cards if c.get('found')), None)
    return ([lead] if lead else []) + [c for c in cards if c is not lead]


def meta_line(info):
    """'★ 8.1 · 2018 · Crime / Drama' from what is known (any part may be missing), or ''."""
    info = info or {}
    parts = []
    try:
        if float(info.get('rating') or 0) > 0:
            parts.append('\u2605 %.1f' % float(info['rating']))
    except (TypeError, ValueError):
        pass
    if info.get('year'):
        parts.append(str(info['year']))
    genres = [g for g in (info.get('genres') or [])[:2] if g]
    if genres:
        parts.append(' / '.join(genres))
    return ' \u00b7 '.join(parts)


def props(cards, title, sub, auto=False, tapped=None, art=None, meta=''):
    """The window's properties; slot N (q.N.*) is the Nth card of `arrange(cards)`. `tapped` is a quality key once the person tapped it: that slot lights up, the others stop
    answering, the note says what is happening. `art`: {'fanart', 'clearlogo'} (any may be missing)."""
    art = art or {}
    out = {'title': title, 'sub': sub, 'fanart': art.get('fanart', ''), 'clearlogo': art.get('clearlogo', ''), 'meta': meta, 'note': NOTE, 'auto': 'on' if auto else ''}
    miss = 'film' if sub.startswith('Movie') else 'episode'
    for number, card in enumerate(arrange(cards), 1):
        base = 'q.%d.' % number
        out[base + 'label'] = card['label']
        out[base + 'off'] = '' if card['found'] else '1'
        out[base + 'tag'] = card.get('tag', '')
        out[base + 'kind'] = card.get('kind', '')
        out[base + 'size'] = card.get('size', '') if card['found'] else 'Not found'
        out[base + 'line'] = card.get('line', '') if card['found'] else 'Nothing for this %s' % miss
        out[base + 'on'] = '1' if tapped == card['key'] else ''
    if tapped:
        out['busy'] = '1'
        out['note'] = BUSY_NOTE % label(tapped)
    else:
        out['busy'] = ''
    return out


# ---- the switches and the season memory -------------------------------------------------------------------------------------------------------------

def skin_on(setting, visible=None):
    try:
        if visible is None:
            import xbmc
            visible = xbmc.getCondVisibility
        return bool(visible('Skin.HasSetting(%s)' % setting))
    except Exception:
        return False


def auto_on(visible=None):
    return skin_on(AUTO, visible)


def keep_on(visible=None):
    """Keeping a season's quality is on unless the person switched it off (the page shows the inverse of the stored flag)."""
    return not skin_on(NO_KEEP, visible)


def path(profile):
    return os.path.join(str(profile), 'addon_data', 'service.kodi.ios.bootstrap', FILE)


def _load(profile):
    try:
        with open(path(profile), encoding='utf-8') as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in data.items() if isinstance(v, dict)} if isinstance(data, dict) else {}


def _key(values):
    if values.get('type') != 'episode' or not values.get('tmdb') or not values.get('season'):
        return ''
    return '%s:%s' % (values['tmdb'], values['season'])


def recall(profile, values):
    """The quality chosen earlier for this episode's season, or ''. A film never has one."""
    key = _key(values)
    if not key or not profile:
        return ''
    quality = _load(profile).get(key, {}).get('q')
    return quality if quality in BUCKETS else ''


def remember(profile, values, quality, now=None):
    """Store the quality for this episode's season. Best effort; a film is never stored. The oldest entries go past KEEP_MAX."""
    key = _key(values)
    if not key or not profile or quality not in BUCKETS:
        return False
    try:
        data = _load(profile)
        data[key] = {'q': quality, 'at': int(time.time() if now is None else now)}
        for old in sorted(data, key=lambda k: data[k].get('at', 0))[:max(0, len(data) - KEEP_MAX)]:
            del data[old]
        target = path(profile)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target + '.tmp', 'w', encoding='utf-8') as handle:
            json.dump(data, handle, separators=(',', ':'))
        os.replace(target + '.tmp', target)
        return True
    except Exception:
        return False


def banner(played, wanted='', how=''):
    """The short line shown when a play starts. how: 'auto' (Auto select), 'kept' (matched the last episode), 'picked' (tapped). '' when nothing needs saying."""
    if not played:
        return ''
    if how == 'picked':
        return '' if played == wanted or not wanted else "Couldn't start %s. Playing in %s" % (label(wanted), label(played))
    if how == 'kept':
        return 'Playing in %s, like the last episode' % label(played) if played == wanted else 'Playing in %s' % label(played)
    return 'Playing in %s' % label(played)


# ---- the Kodi window ---------------------------------------------------------------------------------------------------------------------------------

class Sheet(object):
    """The sheet while a play is prepared. `ask()` shows it and waits for a tap -> a quality key, or
    None when cancelled. The sheet stays open on the tapped card (spinner) until `close()`. xbmcgui, xbmc and wait are injected so the rig can drive it."""
    def __init__(self, cards, title, sub, art=None, xbmcgui=None, xbmc=None, home=None, meta=''):
        if xbmcgui is None:
            import xbmcgui
        if xbmc is None:
            import xbmc
        self.xbmcgui, self.xbmc = xbmcgui, xbmc
        self.cards, self.title, self.sub, self.art, self.meta = cards, title, sub, art or {}, meta
        self.home = home or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.state = {'answer': None, 'closed': False, 'tapped': None, 'auto': auto_on(xbmc.getCondVisibility)}
        self.window = None

    def props(self):
        return props(self.cards, self.title, self.sub, self.state['auto'], self.state['tapped'], self.art, self.meta)

    def apply(self):
        if self.window is None:
            return
        for key, value in self.props().items():
            try:
                self.window.setProperty(key, value)
            except Exception:
                pass

    def ask(self, wait=None, tick=0.1):
        import threading
        state, me = self.state, self

        class Window(self.xbmcgui.WindowXMLDialog):
            def onInit(self):
                me.apply()
                try:
                    self.setFocusId(next((ROW0 + n for n, c in enumerate(arrange(me.cards)) if c['found']), CANCEL))
                except Exception:
                    pass

            def onClick(self, control):
                if control in (CANCEL, BACK):
                    state['closed'] = True
                    self.close()
                    return
                if state['tapped']:
                    return
                if ROW0 <= control < ROW0 + len(me.cards):
                    card = arrange(me.cards)[control - ROW0]
                    if not card['found']:
                        return
                    state['tapped'] = card['key']
                    state['answer'] = card['key']
                    me.apply()

            def onAction(self, action):
                if action.getId() in BACK_KEYS:      # also after a tap: Back while a source is being found stops the play
                    state['closed'] = True
                    self.close()

        self.window = Window(WINDOW, self.home, 'Default', '1080i')
        threading.Thread(target=self.window.doModal, daemon=True).start()
        pause = wait or (lambda seconds: self.xbmc.sleep(int(seconds * 1000)))
        while state['answer'] is None and not state['closed']:
            pause(tick)
        return state['answer']

    def cancelled(self):
        return self.state['closed']

    def close(self):
        try:
            if self.window is not None:
                self.window.close()
        except Exception:
            pass
        self.window = None
