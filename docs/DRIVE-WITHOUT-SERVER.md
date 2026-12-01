# Google Drive sign-in without the Cloudflare worker (2026-11-30)

Owner: "build the no-server drive sign in". Built as host-tested code; nothing here has run against Google or on the phone.

## What changed
The Drive add-on (`plugin.googledrive` 1.6.8 with `script.module.clouddrive.common`, third-party and pinned) signs in through the owner's worker.
A new module, `migration/bundled-bootstrap/resources/lib/google_direct.py`, lets the phone do the worker's job itself:

1. **Sign-in starts:** a PKCE pair and a one-time state; a tiny web server on `127.0.0.1` (this phone only); Google's consent address whose
   return address is that server. The sign-in page's QR code and **Open link** button carry Google's address.
2. **Safari at Google:** the person signs in; Google sends Safari to `http://127.0.0.1:<port>/?code=...`; the one-time page answers "You are signed in. Go back to Kodi".
3. **Back in Kodi:** the page asks every 3 s; when the code has arrived it is traded at `oauth2.googleapis.com/token` with the PKCE verifier and the client secret.
4. **Refresh:** access tokens are refreshed straight from Google (the add-on's own calls and the app's uploads and library).

How it is wired (all patches check the pinned source and fail the build if it changes):
- `build_customized_ipa.py`: `DRIVE_PATCHES` redirect `Signin.create_pin / register_networks / fetch_tokens_info / refresh_tokens`, the sign-in page (no `/ip` call, Google's address for QR and Open link,
  5 minutes instead of 2) and the page's code line; `add_drive_direct()` copies `google_direct.py` into the add-on's common module and writes `google_direct.json` when a client is given.
  The patches were applied to the real pinned sources and compiled while writing this.
- `drivelibrary.py` and `service.py`: their own refresh calls ask Google for a token this phone got itself (a fingerprint of each refresh token is kept in
  `addon_data/service.kodi.ios.bootstrap/google-direct.json`; the token itself is not), and the server for every other token.
- `service.py`: while a sign-in is open the app stays awake (`KodiIOS.GoogleSignIn`), so Safari can reach the one-time page.
- `signin_dialogs.py`: the big line on the page says "SIGN IN WITH Google" instead of a code. A copy change only; not checked in the rig.

## One way to sign in (owner, 2026-11-30: "share it without any of my stuff used and no cap", "there is only one path")
Every new sign-in asks Google only for `drive.file`: Kodi sees only the files and folders it creates itself in the person's own Drive. No choice is shown, no page or setting was added.
Google lists `drive.file` as a non-sensitive scope, so this should mean no restricted-scope review and no 100-user cap (check the Audience page after the first friend signs in).
- A friend's library is their own downloads, uploaded by the app to their own Drive. None of the owner's files are involved.
- The owner's existing sign-in (through the server, full read access) is not touched and keeps refreshing through the server. A new sign-in by the owner would be the light one too.
- Files someone puts into Drive by hand do not show up. Open questions (need the phone): whether `drive.file` lists the folders and files the app created in an earlier session, and whether `/about` works with it (the add-on's sign-in reads it; shared-drive listing is allowed to fail).

## Safety nets
- **No client in the build = nothing changes.** `google_direct.json` only exists when the build had a client; otherwise the server path runs as before.
- **Automatic fallback.** If a direct attempt runs over 100 s without Google's answer reaching the phone, sign-ins use the server path for the next 20 minutes.
  "Get a new code" within the first 100 s stays direct.
- Tokens from the server keep refreshing through the server; tokens from the phone refresh through Google. They never mix.

## What the owner has to do
1. Google Cloud › APIs & Services › Credentials › Create credentials › OAuth client ID › application type **Desktop app**, in the same project as the existing web client.
2. Add the client id as the repository **variable** `GOOGLE_DESKTOP_CLIENT_ID` and the client secret as the repository **secret** `GOOGLE_DESKTOP_CLIENT_SECRET`.
   Google does not treat a desktop client's secret as confidential, and it ends up inside the published IPA; it is never committed to Git or put in the review ZIP.
3. Make sure the consent screen lists `drive.readonly` and `drive.file` (the web client already asks for both), then publish the app (see the earlier notes on verification).
4. Run a build. Sign in to Google Drive again on the phone (Settings › Accounts); the first sign-in on this build is the test.

## What is not known yet (needs the phone)
- Whether Safari reaches the one-time page while Kodi is in the background. The app stays awake with its silent audio, as for uploads; if iOS suspends it anyway, Safari shows
  "cannot connect to the server" and the attempt times out into the fallback.
- Whether Google accepts a loopback return for a desktop client with these scopes in your project (expected yes).
- The sign-in page text in the rig and on the phone.

## Host check (2026-11-30)
`scripts/rig_google_direct.py` runs the real pinned add-on's own sign-in (patched as the build patches it) against a fake Google on the machine: the page's link goes to the fake Google, the browser lands on the
one-time page on 127.0.0.1, the code is traded (the fake checks the PKCE verifier and the client secret), the account is saved with its tokens, and the add-on's own refresh asks Google. All steps passed.
This does not cover the real Google, Safari, or iOS keeping the app awake.
