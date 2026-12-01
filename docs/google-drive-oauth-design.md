# Google Drive OAuth and account lifecycle

The only authentication path is direct Google OAuth with PKCE and a one-time
`127.0.0.1` callback. See [direct sign-in](DRIVE-WITHOUT-SERVER.md) for build setup,
flow and limitations. Public authorization/token endpoints and the `drive.file`
scope are recorded in `migration/google-drive/source-lock.json`.

Google consent and token exchange occur with Google itself. The application never
collects a Google password. Desktop OAuth configuration is supplied at build time;
no credentials, account databases or tokens belong in Git or review artifacts.
Private writable Kodi account storage is not a claim of OS-keychain protection.

Only refresh tokens fingerprinted in `google-direct.json` can be refreshed. Other
saved grants require sign-in again through Settings > Accounts; no grant revocation
or media deletion is performed. Refused grants (400/401) use the existing signed-out
state; busy responses (429/5xx) use the existing bounded retry/hold policy. A known
still-valid cached access token may remain usable until refresh.

Retain original private backups before account migration. Removing a local account
must not silently revoke other devices' access or delete Drive content. Do not copy
account data between users. Reauthentication's narrower app-file scope may change
which previously existing files are visible.

Host tests and the fake-Google pinned-source harness cannot prove actual Google
consent, iPhone loopback reachability/background behavior, storage permissions or
playback. Validate those on the owner's phone after a separately authorized build.
Consult [Google OAuth](https://developers.google.com/identity/protocols/oauth2) and
[Drive scopes](https://developers.google.com/workspace/drive/api/guides/api-specific-auth)
for consent publishing, testing status, token expiry and access rules.
