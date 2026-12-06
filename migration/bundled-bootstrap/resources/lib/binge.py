"""Auto-play the next episode (owner, 2026-12-06: "add the next episode feature and auto play").

The Next Episode button already exists (next_episode.py). This is the same thing started by the end of an episode: Kodi says `Player.OnAVStart` when a video
shows its first picture and `Player.OnStop` with {"end": true} when it ran to its natural end (a stop by the person says end false, so nothing starts). The
episode seen at the start is kept; at a natural end the next one is asked for through next_episode.play_after, so the own route, a downloaded copy and TMDb
Helper all behave as they do for the button. Switch: Settings > Customisation > Streaming > "Play the next episode automatically" (on by default, skin
setting Stream.NoAutoNext inverted). A film, a clip, a playlist that still has items and the last aired episode start nothing.
"""
import json
import threading
import time

NO_AUTO = 'Stream.NoAutoNext'
IN_A_ROW = 3             # episodes that play one after another without a touch; then the person is asked (DEC-097)
GAP_SECONDS = 20          # two starts closer than this are one (a duplicate notification)
PROPS = ['showtitle', 'season', 'episode', 'uniqueid', 'file', 'title']


def enabled(visible):
    try:
        return not visible('Skin.HasSetting(%s)' % NO_AUTO)
    except Exception:
        return True


def is_episode(item):
    item = item or {}
    try:
        return bool(str(item.get('showtitle') or '').strip()) and int(item.get('season')) >= 0 and int(item.get('episode')) >= 0
    except (TypeError, ValueError):
        return False


class Binge(object):
    """rpc(method, params) -> dict; visible = xbmc.getCondVisibility; start(item) does the play (next_episode.play_after on its own thread); log(text)."""
    def __init__(self, rpc, visible, start, log=None, clock=time.time, pause=None):
        self.rpc, self.visible, self.start, self.log, self.clock = rpc, visible, start, log or (lambda text: None), clock
        self.pause = pause or (lambda item: None)     # called instead of start() once IN_A_ROW episodes played without a touch
        self.item = None
        self.last = 0.0
        self.run = 0              # episodes played in this chain
        self.chained = False      # the video that just started was started by us

    def started(self):
        """A video showed its first picture: keep it when it is an episode, forget the last one otherwise."""
        self.item = None
        self.run = self.run + 1 if self.chained else 1       # a start we did not ask for is a person's: the count begins again
        self.chained = False
        try:
            players = (self.rpc('Player.GetActivePlayers', {}).get('result')) or []
            video = [p['playerid'] for p in players if p.get('type') == 'video']
            if not video:
                return
            item = ((self.rpc('Player.GetItem', {'playerid': video[0], 'properties': PROPS}).get('result')) or {}).get('item') or {}
            props = (self.rpc('Player.GetProperties', {'playerid': video[0], 'properties': ['playlistid', 'position']}).get('result')) or {}
            more = False
            if props.get('playlistid', -1) >= 0:
                size = int(((self.rpc('Playlist.GetProperties', {'playlistid': props['playlistid'], 'properties': ['size']}).get('result')) or {}).get('size') or 0)
                more = bool(size and 0 <= int(props.get('position', -1)) < size - 1)
            if is_episode(item) and not more:
                self.item = item
        except Exception as error:
            self.log('Kodi iOS binge: could not read the video (%s)' % type(error).__name__)

    def stopped(self, data):
        """Player.OnStop. -> True when the next episode was asked for."""
        try:
            ended = bool((json.loads(data) if isinstance(data, str) else data or {}).get('end'))
        except (TypeError, ValueError):
            ended = False
        item, self.item = self.item, None
        if not ended or item is None:
            return False
        if not enabled(self.visible):
            self.log('Kodi iOS binge: the episode ended; auto-play is off')
            return False
        now = self.clock()
        if now - self.last < GAP_SECONDS:
            return False
        self.last = now
        if self.run >= IN_A_ROW:
            self.log('Kodi iOS binge: %d episodes in a row; asking if still watching' % self.run)
            self.run = 0
            self.pause(item)
            return False
        self.log('Kodi iOS binge: the episode ended; asking for the next one')
        self.chained = True
        self.start(item)
        return True
