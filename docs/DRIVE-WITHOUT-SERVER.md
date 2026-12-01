# Direct Google Drive sign-in

Google Drive authentication uses `google_direct.py` only. The app connects directly
to Google; no external authentication service is deployed or required by this project.
These changes have host-test coverage, not verification on the owner's iPhone.

## How sign-in works

1. Kodi creates a PKCE verifier/challenge and unpredictable OAuth state, then starts
   a one-time HTTP listener bound to `127.0.0.1` on an ephemeral port.
2. The existing sign-in page opens Google's consent address in Safari. Google
   returns the authorization code to that loopback listener with the expected state.
3. Kodi exchanges the code directly at `https://oauth2.googleapis.com/token`, using
   the same redirect URI, PKCE verifier and configured Desktop OAuth client.
4. The add-on saves tokens privately. `google-direct.json` saves only ownership
   fingerprints, so the app knows which refresh tokens belong to its direct client.
5. Refresh requests go directly to Google. Unknown tokens are rejected before any
   network request and trigger the existing account-specific sign-in-again state.

New consent asks only for `https://www.googleapis.com/auth/drive.file`: the app's
created/authorized files, not general read access to every file in Drive. File
visibility across earlier sessions needs real Google/device testing; do not promise
access to an arbitrary existing library. Metadata and media still use Google's APIs.

## Build configuration

Supply the Desktop application OAuth client ID through `GOOGLE_DESKTOP_CLIENT_ID`
and client secret through `GOOGLE_DESKTOP_CLIENT_SECRET` using the existing build
configuration. `add_drive_direct()` writes `google_direct.json` into the packaged
common module. Never commit credentials or include them in review artifacts/logs.
A Desktop client's secret is distributed inside the IPA; it is not a confidential
backend secret. Configure the consent audience/publishing status in Google Cloud
according to Google's current requirements; the scope alone does not establish
production eligibility or remove testing-user restrictions.

Without a complete built-in client, sign-in stops with one message:
**Google Drive sign-in is not configured in this build.** There is no alternate path.
The build's exact source patches stop on unexpected pinned upstream content.

## Existing accounts

Accounts without a matching ownership fingerprint cannot refresh. They must sign
in again through Settings > Accounts. The app sets `KodiIOS.DriveSignedOut` using
an account-specific fingerprint; the existing playback error note says Google Drive
needs sign-in again. It does not send an unknown refresh token to another endpoint,
expose raw errors, revoke grants or delete files. A still-valid cached access token
may work until its first refresh is needed. A new direct grant can have narrower
file visibility than an older grant.

## One-time listener lifecycle

`KodiIOS.GoogleSignIn` is a bounded wake marker while consent is open so Safari
can reach the phone's listener. It does not choose an authentication route. The
old attempt-timing route switch is removed. A canceled/timed-out attempt does not
change the next attempt's direct route. Whether iOS keeps the listener reachable
while Safari is foreground remains a phone acceptance test.

## Verification

Unit tests cover PKCE/state, one-time callbacks, Google token exchange, ownership,
unknown-token rejection without network access, service/Library sign-out behavior,
missing build configuration, pinned build guards and retired-auth source hygiene.
`scripts/rig_google_direct.py` additionally applies patches to the real pinned
third-party source and exercises its sign-in/account-save/refresh flow against a
local fake Google. That is a host check; it does not exercise real Google, Safari,
Apple background suspension, or an owner's account. No IPA publication is implied.
