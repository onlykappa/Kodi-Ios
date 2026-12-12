"""Show pages whose Episodes list stays empty (PC #102, NCIS: the season chips showed, the episodes never did, and no listing was logged).

The episode list (control 60) is fed by Kodi itself from the selected season's folder (`$INFO[Container(50).ListItem.FolderPath]`). When that does not fill, this watcher asks the same
folder through JSON-RPC, logs how many items came back and how long it took (counts only, no addresses), and, when the folder does hold episodes, opens that season as the page itself
(the way a tapped season already opens) so the episodes show whatever stopped the list. Compatible with Kodi's embedded Python 3.8.
"""
import json
import time

WINDOW = 10025          # Videos (MyVideoNav.xml)
WAIT = 4.0              # seconds the list gets after the seasons are there
LIMIT = 200


def decide(seen_for, seasons, episodes, updating, tried):
    """'wait', 'recover' or 'ok' from what the page shows. tried: this season folder was already recovered once."""
    if episodes > 0:
        return 'ok'
    if seasons <= 0 or updating or tried:
        return 'wait'
    return 'recover' if seen_for >= WAIT else 'wait'


def run(xbmc, monitor, log, clock=time.monotonic):
    """Runs for the life of Kodi on its own thread. Never raises."""
    state = {'since': None, 'tried': ''}

    def number(label):
        try:
            return int(xbmc.getInfoLabel(label) or 0)
        except ValueError:
            return 0

    def rpc(method, params):
        return json.loads(xbmc.executeJSONRPC(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params}))).get('result') or {}

    while not monitor.waitForAbort(1.0):
        try:
            if not xbmc.getCondVisibility('Window.IsActive(%d) + Container.Content(seasons)' % WINDOW):
                state['since'] = None
                continue
            seasons, episodes = number('Container(50).NumItems'), number('Container(60).NumItems')
            updating = xbmc.getCondVisibility('Container.IsUpdating')
            if state['since'] is None and seasons > 0:
                state['since'] = clock()
            path = xbmc.getInfoLabel('Container(50).ListItem.FolderPath')
            verdict = decide(clock() - state['since'] if state['since'] is not None else 0, seasons, episodes, updating, path == state['tried'])
            if verdict != 'recover' or not path:
                continue
            state['tried'] = path
            began = clock()
            files = rpc('Files.GetDirectory', {'directory': path, 'media': 'video', 'limits': {'start': 0, 'end': LIMIT}}).get('files') or []
            log('Kodi Windows show page: %d seasons, the episode list is empty; the season folder returned %d items in %.1f s' % (seasons, len(files), clock() - began))
            if files:
                xbmc.executebuiltin('Container.Update(%s,replace)' % path)
                log('Kodi Windows show page: opened the season as the page itself')
        except Exception as error:
            log('Kodi Windows show page watcher: ' + type(error).__name__)
