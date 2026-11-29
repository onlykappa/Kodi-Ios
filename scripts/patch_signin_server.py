#!/usr/bin/env python3
"""Lets a sign-in link opened by the Kodi app itself work behind iCloud Private Relay (owner, 2026-11-29: "fix private relay so it doesn't need to be turned off").

The pinned cguZZman/signin-server only starts a sign-in for a browser whose network address is one the Kodi device registered. Safari behind Private Relay arrives from a
different address, so "That code didn't work ... same network as Kodi". The Kodi app knows a secret no one else does (the pin's `password`), so the link it opens carries
`?k=` + SHA-256(password + ":" + pin). A browser that opens that link is accepted whatever its address, and its address is then added to the code's networks. A code typed in by
hand, or a link without the proof, is checked exactly as before. The proof is a one-way hash: it does not let anyone poll for the tokens (that still needs the password).

Usage: patch_signin_server.py SERVER_DIR. Every replacement must match exactly once (verbatim text of commit 5923ee409dec93f7c749ccb91b7a2fe5a22519b3), or nothing is written and the deploy stops.
"""
import os
import sys

STATE_OLD = """\tstartSignin(pin: string, client: string): StartedSignin | null {
\t\tconst stored = this.get(pin);
\t\tif (!stored || !stored.owners.has(network(client))) {
\t\t\treturn null;
\t\t}
\t\tstored.browserNonce = base64url(32);
\t\tstored.codeVerifier = base64url(32);
\t\treturn { provider: stored.provider, browserNonce: stored.browserNonce, codeVerifier: stored.codeVerifier };
\t}
"""
STATE_NEW = STATE_OLD + """
\t/** Kodi app link: the proof (SHA-256 of password:pin, made only by the Kodi device) stands in for the network check; this browser's network is then one of the code's networks. */
\tasync startSigninWithProof(pin: string, client: string, proof: string): Promise<StartedSignin | null> {
\t\tconst stored = this.get(pin);
\t\tif (!stored || !proof || !equal(await sha256hex(`${stored.password}:${stored.pin}`), proof.toLowerCase())) {
\t\t\treturn null;
\t\t}
\t\tstored.owners.add(network(client));
\t\treturn this.startSignin(pin, client);
\t}
"""
STATE_TAIL = """

async function sha256hex(text: string): Promise<string> {
\tconst digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
\treturn Array.from(new Uint8Array(digest), (b) => b.toString(16).padStart(2, '0')).join('');
}
"""
STORE_OLD = """\tstartSignin(pin: string, client: string) {
\t\treturn this.state.startSignin(pin, client);
\t}
"""
STORE_NEW = STORE_OLD + """
\tstartSigninWithProof(pin: string, client: string, proof: string) {
\t\treturn this.state.startSigninWithProof(pin, client, proof);
\t}
"""
APP_ROUTE_OLD = """\t\treturn signin(env, store, t, track, client, path.slice('/signin/'.length));
"""
APP_ROUTE_NEW = """\t\treturn signin(env, store, t, track, client, path.slice('/signin/'.length), false, new URL(request.url).searchParams.get('k') ?? '');
"""
APP_SIG_OLD = "async function signin(env: Env, store: Store, t: Messages, track: Track, client: string, pin: string, fromForm = false): Promise<Response> {"
APP_SIG_NEW = "async function signin(env: Env, store: Store, t: Messages, track: Track, client: string, pin: string, fromForm = false, proof = ''): Promise<Response> {"
APP_START_OLD = "\tconst started = code ? await store.startSignin(code, client) : null;\n"
APP_START_NEW = """\tlet started = code ? await store.startSignin(code, client) : null;
\tif (!started && code && proof) {
\t\t// Opened by the Kodi app itself: the link carries a proof only that Kodi can make, so the browser may come from another address (iCloud Private Relay).
\t\tstarted = await (store as any).startSigninWithProof(code, client, proof);
\t}
"""


def once(text, old, new, name):
    if text.count(old) != 1:
        raise SystemExit('signin-server patch: %s: expected the pinned text once, found %d' % (name, text.count(old)))
    return text.replace(old, new)


def patch_texts(state, store, app):
    state = once(state, STATE_OLD, STATE_NEW, 'src/state.ts')
    if 'async function sha256hex' in state:
        raise SystemExit('signin-server patch: src/state.ts: already has sha256hex')
    state = state.rstrip('\n') + STATE_TAIL
    store = once(store, STORE_OLD, STORE_NEW, 'src/store.ts')
    app = once(app, APP_ROUTE_OLD, APP_ROUTE_NEW, 'src/app.ts (route)')
    app = once(app, APP_SIG_OLD, APP_SIG_NEW, 'src/app.ts (signature)')
    app = once(app, APP_START_OLD, APP_START_NEW, 'src/app.ts (start)')
    return state, store, app


def main(root):
    paths = [os.path.join(root, 'src', name) for name in ('state.ts', 'store.ts', 'app.ts')]
    texts = [open(path, encoding='utf-8').read() for path in paths]
    out = patch_texts(*texts)   # all three checked before any file is written
    for path, text in zip(paths, out):
        with open(path, 'w', encoding='utf-8') as handle:
            handle.write(text)
    print('signin-server patched: Kodi app links work behind iCloud Private Relay')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
