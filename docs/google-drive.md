# Google Drive integration

Kodi uses the pinned `plugin.googledrive` add-on and common module with direct Google
PKCE authentication. No separate media host or external authentication service is
required. [Sign-in flow and build setup](DRIVE-WITHOUT-SERVER.md) describe the current
architecture; [account lifecycle](google-drive-oauth-design.md) describes private state
and refresh behavior. Source/file identities remain in
`migration/google-drive/source-lock.json`.

The signed-in user's app-created/authorized files are accessed using `drive.file`.
Media requests go to Google Drive through the existing Kodi download/playback paths.
Unknown older refresh tokens require signing in again; files are not deleted or grants
revoked. Do not assume a new grant can list an entire pre-existing Drive library.

Preserve source licenses, account isolation, optional exports and playback/resume
behavior. Alternative architectures such as a separate rclone/WebDAV media host are
outside this task. Real iPhone behavior is not established by host tests.

Upstream sources: [Drive add-on](https://github.com/cguZZman/plugin.googledrive),
[common module](https://github.com/cguZZman/script.module.clouddrive.common).
