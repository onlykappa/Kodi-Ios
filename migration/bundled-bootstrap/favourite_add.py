"""The star on a movie's page: add the title to Kodi's favourites (Kodi toggles, so a second press removes it).
RunScript(service.kodi.ios.bootstrap,favourite_add,title=...,path=...,thumb=...): the favourite plays the movie (type media). No title or path: nothing happens."""
import json
import sys

import xbmc
import xbmcgui


def parameters(args):
    values = dict(a.split('=', 1) for a in args if '=' in a)
    title, path = values.get('title', '').strip(), values.get('path', '').strip()
    if not title or not path:
        return None
    return {'title': title, 'type': 'media', 'path': path, 'thumbnail': values.get('thumb', '')}


def run(args):
    found = parameters(args)
    if found is None:
        return False
    answer = json.loads(xbmc.executeJSONRPC(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'Favourites.AddFavourite', 'params': found})))
    ok = 'error' not in answer
    xbmcgui.Dialog().notification('Favourites', found['title'] if ok else 'Could not change favourites', xbmcgui.NOTIFICATION_INFO, 3000)
    return ok


if __name__ == '__main__':
    run(sys.argv[1:])
