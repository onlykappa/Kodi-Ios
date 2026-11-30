# Google Drive sign-in without the Cloudflare worker: feasibility (2026-11-30)

Owner request: "investigate option 2 to remove the Cloudflare; it's not needed; it makes it easier when I share."
This is an investigation only. Nothing is built, and nothing here was tried against Google or on the phone.

## How it works today
- The Drive add-on (`plugin.googledrive` 1.6.8, pinned) signs in through the owner's worker (`kodi-signin.<name>.workers.dev`,
  upstream `cguZZman/signin-server` at 5923ee4, deployed by `.github/workflows/signin-server.yml`).
- The worker holds the Google **web-application** client secret. The phone shows a code, the person signs in on a browser, the worker
  exchanges the code, and the phone picks the tokens up. Refresh also goes through the worker.
- Scopes asked for: `drive.readonly` (browse and play) plus `drive.file` (the files Kodi uploads).

## What "no server" would have to be
The phone talks to Google directly: the app opens Google's consent page, gets the answer back, and refreshes tokens itself.
There is no secret on the phone, so the protection is PKCE.

| Way | Works for `drive.readonly`? | Notes |
|---|---|---|
| Device flow (code on a TV, approve elsewhere) | **No, as far as I know** | Google limits the scopes of this flow to a short list (profile, `drive.file`, `drive.appdata`, YouTube). I could not confirm the list from the search results; check "Allowed scopes for installed apps or devices" in Google's documentation. `drive.file` alone would break browsing the existing library. |
| iOS-type OAuth client, custom URL scheme `com.googleusercontent.apps.<id>:/`, PKCE | **Yes, expected** | No client secret. Refresh needs only the client ID. This is the likely route. |
| Desktop-type client with a loopback address (`http://127.0.0.1:port`) | Yes | The browser has to reach a server inside the app while Safari is in front; iOS suspends background apps. Fragile. |

## What the iOS-client route would need
1. **Google Cloud (owner):** a second OAuth client of type *iOS* with the app's bundle ID. Its reversed ID is the redirect scheme.
2. **IPA build:** register that URL scheme in the app's Info.plist (`scripts/build_customized_ipa.py`). Nothing in the repo does this today.
3. **A native handler:** something has to receive the return link and hand it to Python. Options: Kodi's own `application:openURL:`
   (the repo uses a custom Kodi executable, so it can be added), or a small native piece that runs the sign-in session itself
   (`ASWebAuthenticationSession`, which returns the answer without an app-wide handler), called from Python like the AirPlay framework.
   This is the part that can only be proved on the phone.
4. **Python:** PKCE (verifier, challenge), the token exchange and the refresh against `oauth2.googleapis.com`, stored where the add-on keeps its
   accounts. The add-on's own refresh path currently calls the worker (`sign-in-server` setting, `resources/lib/signin_server.py`), so the
   pinned add-on needs a patch (like `scripts/patch_signin_server.py` does for the server) so it refreshes directly.
5. **Tests:** host tests for PKCE, the exchange and refresh with a fake Google; the real consent and refresh only on the phone.

## Things that do not change
- **Verification:** `drive.readonly` is a restricted scope. Being an installed app or having no server does not remove Google's review.
  An unpublished app stays limited (test users, 7-day refresh tokens). A published but unverified app can be used by up to 100 new users,
  with a warning screen, and its refresh tokens no longer expire after 7 days (to confirm in the Cloud Console).
- **Sharing:** a friend still signs in with their own Google account against the owner's Google app. They need no Google Cloud setup.
  With no worker they also no longer depend on the owner's Cloudflare account.
- **Existing sign-ins:** people already signed in through the worker keep working until they sign in again; both paths could coexist.

## Risks and open questions
- Whether the pinned add-on's refresh can be redirected to Google without breaking its token storage (to read in the add-on code).
- Whether Google allows `drive.readonly` for an iOS client in this app type (expected yes; confirm when the client is made).
- The native return path is the main unknown (item 3); it needs a build and the owner's phone.
- The worker can stay as a fallback behind a setting until the direct route is proven.

## Suggested order
1. Owner: publish the existing Google app (fixes the 7-day sign-out now) and note what Google says about verification.
2. Owner: create the iOS-type client and send the client ID (not a secret; it is public by design).
3. Build in small steps: PKCE and refresh as host-tested Python, then the URL scheme and the native return, then a phone test with the worker still available.
