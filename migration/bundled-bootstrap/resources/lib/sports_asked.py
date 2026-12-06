"""Which scrapers already looked at a game, shared by every Kodi script (owner, 2026-12-06: "have the system remember what sources it has checked, so it only checks them once
when a game opens, then continues where it was"). Logs 3d2571b0 and 772eee7e: each game page started its own full search (17, 54, then 70 threads alive on the iPhone 7).
One record per game on the Home window: the scrapers that have answered, when the search started, and its last sign of life.
`plan` says what a page should do: skip the search (everything was checked lately), wait (another script is searching right now), or run it for the scrapers not yet asked."""
import json

KEY = 'KodiIOS.SportsAsked'
TTL = 30 * 60      # seconds a record is trusted (the same as the found-sources list: links are made again when played)
BEAT = 45          # seconds a running search may go without any answer before another script takes it over (one scraper is allowed 12 s in all)
KEEP = 12          # games kept


class Asked:
    def __init__(self, read, write, clock):
        self.read, self.write, self.clock = read, write, clock

    def _all(self):
        try:
            data = json.loads(self.read() or '{}') if self.read else {}
        except (ValueError, TypeError):
            return {}
        return data if isinstance(data, dict) else {}

    def _save(self, data):
        if not self.write:
            return
        now = self.clock()
        data = {g: r for g, r in data.items() if isinstance(r, dict) and now - float(r.get('at') or 0) <= TTL}
        for g in sorted(data, key=lambda g: -float(data[g].get('at') or 0))[KEEP:]:
            del data[g]
        try:
            self.write(json.dumps(data, separators=(',', ':')))
        except Exception:
            pass

    def _fresh(self, game_id):
        record = self._all().get(game_id)
        try:
            if isinstance(record, dict) and self.clock() - float(record.get('at') or 0) <= TTL:
                return record
        except (TypeError, ValueError):
            pass
        return None

    def plan(self, game_id):
        """('wait', None): another script is searching this game now. ('run', keys): search, leaving out the scrapers in `keys` (already answered)."""
        record = self._fresh(game_id)
        if record is None:
            return 'run', set()
        try:
            alive = record.get('state') == 'running' and self.clock() - float(record.get('beat') or 0) < BEAT
        except (TypeError, ValueError):
            alive = False
        if alive:
            return 'wait', None
        return 'run', set(record.get('done') or [])

    def running(self, game_id):
        """True while a search for this game shows a sign of life (a page that is waiting for another script's search asks this)."""
        return self.plan(game_id)[0] == 'wait'

    def start(self, game_id):
        data = self._all()
        record = self._fresh(game_id) or {'at': self.clock(), 'done': []}
        record.update(state='running', beat=self.clock())
        data[game_id] = record
        self._save(data)

    def checked(self, game_id, key):
        data = self._all()
        record = data.get(game_id)
        if not isinstance(record, dict):
            return
        if key not in record.setdefault('done', []):
            record['done'].append(key)
        record['beat'] = self.clock()
        self._save(data)

    def finish(self, game_id):
        data = self._all()
        record = data.get(game_id)
        if isinstance(record, dict):
            record.update(state='done', beat=self.clock())
            self._save(data)
