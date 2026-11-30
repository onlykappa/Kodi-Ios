"""Google Drive sign-in straight from the phone, with no sign-in server (owner, 2026-11-30: "build the no-server drive sign in").

The Drive add-on's own sign-in asks a server (a Cloudflare worker) to trade the code Google sends back for tokens, because that server holds the
Google client secret. Here the phone does it itself, the way Google's "desktop app" clients are meant to work:

1. create_pin(): a PKCE pair and a one-time state, a tiny web server on 127.0.0.1 (this phone only), and Google's consent address that sends the
   browser back to it. The address goes to the sign-in page, whose Open link button opens it in Safari.
2. Safari signs in at Google and is sent to http://127.0.0.1:<port>/?code=...; this server answers with a small page saying to go back to Kodi.
3. fetch(): the add-on's page asks every few seconds; once the code arrived it is traded at Google's token address with the PKCE verifier.
4. refresh(): later access tokens come from Google the same way, with the refresh token.

The client id and secret come from google_direct.json, written into the add-on at build time from the owner's own settings (an installed-app
client's secret is not confidential by Google's rules, but it is not committed to Git). With no file the add-on's own server path is untouched.
The file also lives next to the add-on's copy of this module: build_customized_ipa.py copies this file into clouddrive/common/remote/, so it only
imports the standard library (Kodi's modules lazily, for the log and for the profile folder).
"""
import base64
import hashlib
import http.server
import json
import os
import secrets
import socket
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

AUTH = 'https://accounts.google.com/o/oauth2/v2/auth'
TOKEN = 'https://oauth2.googleapis.com/token'
FULL = 'https://www.googleapis.com/auth/drive.readonly https://www.googleapis.com/auth/drive.file'   # the owner: sees the whole Drive (a restricted scope: the app's 100-user cap counts these people)
LIGHT = 'https://www.googleapis.com/auth/drive.file'   # friends: only what the app itself creates in their own Drive (a non-sensitive scope: no cap, no review)
SCOPE = FULL
CHOICES = (('Full library', 'Kodi can see everything in this Drive. For your own Drive.', FULL),
           ('App files only', 'Private: Kodi sees only the files it uploads itself. No limits on friends.', LIGHT))
LIFETIME = 300          # seconds a sign-in may take at Google (the page's timer is set to this)
FAILED_AFTER = 100      # an attempt that ran this long without the code arriving counts as one that did not work
FALLBACK_FOR = 1200     # then the next sign-ins use the add-on's own server for this long
CONFIG_NAME = 'google_direct.json'
STATE_NAME = 'google-direct.json'

SIGNIN_MARK = 'KodiIOS.GoogleSignIn'   # window property: the time a sign-in began; while it is fresh the app stays awake (Safari needs the one-time page on this phone)

SESSIONS = {}           # pin -> {'server', 'verifier', 'state', 'code', 'error', 'redirect', 'began'}
LOCK = threading.RLock()

DONE_PAGE = ('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
             '<title>Kodi</title><style>body{font:-apple-system-body;font-family:-apple-system,sans-serif;background:#000;color:#fff;text-align:center;padding:18vh 24px}'
             'h1{font-size:28px}p{color:#aeaeb2;font-size:19px;line-height:1.4}</style></head><body><h1>%s</h1><p>%s</p></body></html>')


def mark(window, now=time.time):
    window.setProperty(SIGNIN_MARK, '%.0f' % now())


def active(window, now=time.time):
    """True while a sign-in is open (the app must not be suspended while the person is at Google in Safari)."""
    try:
        return 0 <= now() - float(window.getProperty(SIGNIN_MARK) or 0) < LIFETIME
    except (TypeError, ValueError):
        return False


def log(message):
    try:
        import xbmc
        xbmc.log('Kodi iOS Google sign-in: ' + message, xbmc.LOGINFO)
    except Exception:
        pass


# ---- settings ---------------------------------------------------------------------------------------------------------------------------------------------

def _here():
    return os.path.dirname(os.path.abspath(__file__))


def config(path=None):
    """(client id, client secret) from google_direct.json, or None when this build has none."""
    path = path or os.path.join(_here(), CONFIG_NAME)
    try:
        with open(path, encoding='utf-8') as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return None
    client, secret = str(data.get('client_id') or '').strip(), str(data.get('client_secret') or '').strip()
    return (client, secret) if client and secret else None


def state_path():
    try:
        import xbmcvfs
        folder = xbmcvfs.translatePath('special://profile/addon_data/service.kodi.ios.bootstrap/')
    except Exception:
        folder = os.path.join(_here(), 'profile')
    return os.path.join(folder, STATE_NAME)


def load_state(path=None):
    try:
        with open(path or state_path(), encoding='utf-8') as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_state(state, path=None):
    path = path or state_path()
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as handle:
            json.dump(state, handle)
    except OSError:
        pass


def fingerprint(refresh_token):
    return hashlib.sha256(str(refresh_token).encode()).hexdigest()[:32]


def owns(refresh_token, path=None):
    """True for a refresh token this phone got from Google itself (it only works with this client; the server's tokens only with the server's)."""
    return fingerprint(refresh_token) in (load_state(path).get('tokens') or [])


def enabled(cfg=None, now=time.time, path=None):
    """True when this build has a client and the last attempt did not fail (then the add-on's own server is used for FALLBACK_FOR seconds)."""
    if (cfg or config()) is None:
        return False
    state = load_state(path)
    began, finished = float(state.get('began') or 0), float(state.get('finished') or 0)
    failed = began and finished < began and now() - began > FAILED_AFTER
    return not (failed and now() - began < FALLBACK_FOR)


# ---- the flow ---------------------------------------------------------------------------------------------------------------------------------------------

def b64url(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b'=').decode()


def pkce():
    verifier = b64url(secrets.token_bytes(48))
    return verifier, b64url(hashlib.sha256(verifier.encode()).digest())


def auth_url(client, redirect, state, challenge, scope=FULL):
    return AUTH + '?' + urllib.parse.urlencode({
        'client_id': client, 'redirect_uri': redirect, 'response_type': 'code', 'scope': scope, 'state': state,
        'code_challenge': challenge, 'code_challenge_method': 'S256', 'access_type': 'offline', 'prompt': 'consent'})


def _handler(session):
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, status, title, text):
            body = (DONE_PAGE % (title, text)).encode()
            self.send_response(status)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            parts = urllib.parse.urlsplit(self.path)
            if parts.path != '/':
                return self._send(404, 'Not here', 'Go back to Kodi.')
            query = urllib.parse.parse_qs(parts.query)
            if (query.get('state') or [''])[0] != session['state']:   # a stray visit, not the answer to this sign-in
                return self._send(400, 'Not this sign-in', 'Go back to Kodi and open the link again.')
            if query.get('error'):
                session['error'] = (query['error'][0] or 'denied')[:60]
                return self._send(200, 'Sign-in stopped', 'Go back to Kodi. Nothing was changed.')
            if not query.get('code'):
                return self._send(400, 'No code', 'Go back to Kodi and open the link again.')
            session['code'] = query['code'][0]
            self._send(200, 'You are signed in', 'Go back to Kodi. It finishes by itself.')
    return Handler


def choose_scope(select=None):
    """The scope the person picks (owner, 2026-11-30: "share it without any of my stuff used and no cap"): the full library for their own Drive, or only the files the app makes.
    None when they back out. select(heading, labels) -> index or -1 (Kodi's list dialog by default)."""
    if select is None:
        try:
            import xbmcgui
            select = lambda heading, labels: xbmcgui.Dialog().select(heading, labels)
        except Exception:
            return FULL
    index = select('Google Drive access', ['%s: %s' % (name, text) for name, text, _ in CHOICES])
    return CHOICES[index][2] if 0 <= index < len(CHOICES) else None


def create_pin(provider_name='googledrive', cfg=None, now=time.time, path=None, scope=None):
    """The add-on's pin_info for this sign-in: {'pin', 'password', 'url' (Google's page), 'expires_in'}, or None when the person backs out of the choice. Starts the one-time web server on this phone."""
    cfg = cfg or config()
    if cfg is None:
        raise RuntimeError('No Google client in this build')
    scope = scope or choose_scope()
    if scope is None:
        return None
    verifier, challenge = pkce()
    session = {'verifier': verifier, 'state': b64url(secrets.token_bytes(18)), 'code': '', 'error': '', 'began': now()}
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), _handler(session))
    server.daemon_threads = True
    session['server'] = server
    session['redirect'] = 'http://127.0.0.1:%d' % server.server_address[1]
    threading.Thread(target=server.serve_forever, kwargs={'poll_interval': 0.2}, daemon=True).start()
    pin = b64url(secrets.token_bytes(6))
    with LOCK:
        for old in [k for k, v in SESSIONS.items() if now() - v['began'] > LIFETIME]:
            _close(old)
        SESSIONS[pin] = session
    state = load_state(path)
    state['began'] = now()
    save_state(state, path)
    try:
        import xbmcgui
        mark(xbmcgui.Window(10000), now)
    except Exception:
        pass
    log('opened the one-time page on this phone (port %d, %s)' % (server.server_address[1], 'full library' if scope == FULL else 'app files only'))
    return {'pin': pin, 'password': b64url(secrets.token_bytes(8)), 'expires_in': LIFETIME, 'provider': provider_name,
            'url': auth_url(cfg[0], session['redirect'], session['state'], challenge, scope)}


def _close(pin):
    with LOCK:
        session = SESSIONS.pop(pin, None)
    if session:
        try:
            session['server'].shutdown()
            session['server'].server_close()
        except Exception:
            pass


def _post(url, fields, context=None, timeout=20):
    """(status, parsed JSON) of a form POST; an HTTP error is an answer, not an exception."""
    request = urllib.request.Request(url, data=urllib.parse.urlencode(fields).encode(), headers={'Content-Type': 'application/x-www-form-urlencoded', 'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=context or tls()) as reply:
            return reply.status, json.loads(reply.read().decode() or '{}')
    except urllib.error.HTTPError as error:
        try:
            return error.code, json.loads(error.read().decode() or '{}')
        except ValueError:
            return error.code, {}


def tls():
    try:
        from clouddrive.common.remote.request import tls_context
        return tls_context()
    except Exception:
        import ssl
        return ssl.create_default_context()


def fetch(pin_info, cfg=None, post=None, now=time.time, path=None):
    """{} while the person has not finished; the tokens once Google's answer arrived and was traded. Raises when Google refused."""
    pin = pin_info.get('pin')
    with LOCK:
        session = SESSIONS.get(pin)
    if session is None:
        raise RuntimeError('This sign-in is not open any more')
    if session['error']:
        _close(pin)
        raise RuntimeError('Google sign-in stopped (%s)' % session['error'])
    if not session['code']:
        return {}
    cfg = cfg or config()
    status, answer = (post or _post)(TOKEN, {'grant_type': 'authorization_code', 'code': session['code'], 'client_id': cfg[0], 'client_secret': cfg[1],
                                             'redirect_uri': session['redirect'], 'code_verifier': session['verifier']})
    _close(pin)
    if status != 200 or not answer.get('access_token') or not answer.get('refresh_token'):
        raise RuntimeError('Google did not give the sign-in tokens (HTTP %s %s)' % (status, str(answer.get('error') or '')[:40]))
    state = load_state(path)
    state['tokens'] = ([fingerprint(answer['refresh_token'])] + [t for t in state.get('tokens') or [] if t != fingerprint(answer['refresh_token'])])[:8]
    state['finished'] = now()
    save_state(state, path)
    try:
        import xbmcgui
        xbmcgui.Window(10000).clearProperty(SIGNIN_MARK)
    except Exception:
        pass
    log('signed in')
    return {'access_token': answer['access_token'], 'refresh_token': answer['refresh_token'], 'expires_in': int(answer.get('expires_in') or 3600),
            'token_type': answer.get('token_type') or 'Bearer', 'scope': answer.get('scope') or ''}


def refresh(refresh_token, cfg=None, post=None):
    """A new access token from Google. Raises urllib.error.HTTPError(code) for a refused (400/401) or busy answer, as the sign-in server's did."""
    cfg = cfg or config()
    status, answer = (post or _post)(TOKEN, {'grant_type': 'refresh_token', 'refresh_token': refresh_token, 'client_id': cfg[0], 'client_secret': cfg[1]})
    if status != 200 or not answer.get('access_token'):
        raise urllib.error.HTTPError(TOKEN, status, str(answer.get('error') or 'refresh failed')[:60], {}, None)
    return {'access_token': answer['access_token'], 'expires_in': int(answer.get('expires_in') or 3600)}
