# Windows application payload and background services

PR102, feature/windows-desktop. No merge, distribution or release approval.

`scripts/windows_payload.py --output /outside/repo/payload` acquires the existing
application's Kodi/Jurialmunkey, Google Drive, provider and Elementum locks. Every
archive retains its existing checksum/Git-tree verification. The Windows build
consumes shared source unchanged, applies existing authentication patches to staged
copies, generates application assets and applies the Windows landscape Home.
Native/core add-ons come from the official Windows installation, never an IPA.
No owner profile or runtime account tokens are inputs. Google desktop application
configuration uses the same build environment variables as existing packaging;
without those variables Google sign-in remains explicitly unconfigured.

The complete upstream Windows Elementum add-on includes the callback service and
native daemon. Its staged defaults select engine18220/callback18221 to match the
shared app's existing endpoints. No torrents are started by validation. Other
upstream dependencies retain their service entry points and attribution/licenses.

`scripts/windows_initialize.py --install /new/Kodi --addons /payload/addons`
checks actual Windows dependency closure before promoting the staged installation.
The iOS launcher extension is disabled only in its Windows copy. The Windows
initializer owns runtime lifetime and an exclusive profile lock. It imports the
shared service as a module and calls its transfer worker functions; it never
calls that module's iOS launch function or enables a fake iOS platform condition.

Seven supervised workers own transfers, Drive playback proxy, Continue Watching,
followed episodes, setup status, in-app notifications and playback pacing. The
shared transfer worker already owns debrid copies, uploads, Drive list refresh and
the library index; Windows does not start a second index owner. Each top-level
worker retries independently with bounded backoff. Kodi abort stops them. Receipts
contain worker names/state/exception classes, never account or media values.
The Windows browser adapter hands existing OAuth links to the default browser.

The application-native CI job installs official Kodi21.3, assembles this real
payload, stages it, and checks automatic startup, worker health after35seconds,
Elementum HTTP and clean exit on first launch and restart. It supplies no fixture
metadata/accounts/media, and uploads diagnostics only. It does not publish an
installable package. Native results and retained failures follow in
WINDOWS-NATIVE-RUNTIME.md.

Known platform boundaries: Apple AirPlay framework, preparation/conversion and
closed-application iOS notifications have no Windows equivalent in this change.
Preparation defaults off; this does not claim conversion or full feature parity.
Remaining landscape destinations and actual account-backed transfer/playback
acceptance still require their own validation. Home uses real shared metadata
routes; a failed external provider remains a separate integration failure.

Build Windows sources with core.autocrlf=false before checkout: licence/Git-tree
pins cover original bytes, including line endings. CI enforces this before both
application and nested module checkouts. Upstream provider SQLite validation uses
a scoped Windows build connection adapter to close each temporary DB explicitly;
all original integrity and schema checks are retained.
