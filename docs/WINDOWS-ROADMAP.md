# Windows desktop roadmap

Owner authorization: 2026-12-09. Dedicated draft PR from main at 6d4c7a0016440966733797c5ceed44137d290c49. No merge or release approved.

## Goal

A downloadable Windows x64 edition of our Kodi 21.3 application, with the existing app's workflows and visual identity adapted to a landscape desktop, not a separate rewritten media backend. Use the existing desktop Kodi rig and upstream Windows Kodi foundation. Preserve iOS behavior and build paths.

## Phase 1 — Inventory and foundation
- [x] Identify existing Linux desktop rig (scripts/kodi_rig.py), bootstrap add-on, generated skin and native iOS boundaries from repository documentation.
- [ ] Audit full runtime and build code for platform dependencies, including native HTTP, notifications, account browser, AirPlay, Elementum, filesystem and preparation tools.
- [x] Establish pinned official Windows x64 Kodi 21.3 distribution, verified provenance and SHA-256; no iOS binary reuse. See migration/windows/foundation.json (download and official checksum matched 2026-12-09).
- [x] Validate an isolated portable Windows profile and first boot; no existing Kodi installation touched.

## Phase 2 — Shared application packaging
- [x] Reuse rig's approved add-on set, sanitized configuration, bootstrap and generator; resolve dependencies with Windows-compatible binaries only.
- [ ] Separate platform adapters from shared behavior; preserve existing add-on IDs and source contracts where feasible.
- [x] First-launch initialization, independent Windows profile, no account tokens or private data in package.
- [ ] Exercise Drive, authorized playback, library, Trakt, debrid, free Live TV and sports schedules against fixtures and permitted sources.
- [ ] Evaluate native Windows Elementum integration and explicit network/privacy controls for authorized content; no DRM or access-control bypass.

## Phase 3 — Desktop UI
- [ ] Review canonical UI policy and record Windows-specific design decisions before layout edits.
- [ ] Preserve approved rig pages and workflow; adapt shared generators for 1920x1080 and 1280x720, windowed and fullscreen, DPI scaling.
- [ ] Replace UIKit-only bar/search with Kodi-rendered desktop controls.
- [ ] Single left click selects/plays via existing watch-choice flow; right click opens existing context menu; keyboard navigation, Escape/back, scroll wheel and hover/focus states.
- [ ] Validate Home, Movies, TV, Live, Sports, Library, Settings, search, dialogs, player and account onboarding in landscape rig; compare with approved UI, not screenshots as proof of Windows.
- [ ] Preserve iOS portrait and touch behavior; regression tests for shared changes.

## Phase 4 — Downloadable artifact
- [ ] Build reproducible portable ZIP containing native Windows Kodi plus approved dependencies and isolated profile initialization.
- [ ] Add Windows installer with uninstall behavior and safe upgrade/data preservation; no administrator requirement for portable edition.
- [ ] Windows CI with project scanner, targeted host tests, package manifest, checksums, upstream licenses and artifact upload (not release).
- [ ] Validate clean-machine install, startup, click navigation, playback and uninstall on Windows 10/11 x64.

## Phase 5 — Acceptance and release readiness
- [ ] Compare feature parity and performance with iOS/rig baseline; log every failure, cause, fix and retest in issue/progress records.
- [ ] Owner tests actual Windows PC; label fixture, Linux rig, Windows CI and device results separately.
- [ ] Review all unresolved incompatibilities, including AirPlay alternatives; no claims of feature parity before evidence.
- [ ] Owner approves merge and release separately.

## Current checkpoint — 2026-12-09

Dedicated draft PR [#102](https://github.com/onlykappa/Kodi-Ios/pull/102) created after confirming none existed.
Full checkout and LFS archives recovered; project scanner passes. Audit and feature
parity gaps: [WINDOWS-PORT-AUDIT.md](WINDOWS-PORT-AUDIT.md). Phase 1 remains in progress.

Implemented the first shared backend adaptation: POSIX/Windows process locks for
Drive transfer ownership, download queue updates, preparation rescans and episode
tracking. Linux fixture regressions pass; Windows CI added, results pending.
No iOS UI or native code changed. No Windows runtime or Linux Kodi rig result claimed.

Next: collect Windows regression results; resolve native preparation and Elementum
service boundaries; assemble a sanitized production profile with Windows dependency
closure; adapt landscape UI through the existing generators and rig. Installer and
portable artifacts, actual feature parity, performance and stability are still pending.


### Windows CI follow-up — 2026-12-09

Runs 48392580931 / 48392819089 / 48393107439 provide actual Windows Python
runner evidence, not Windows Kodi runtime evidence. Windows passes four lock
checks, 62 preparation fixtures and (after explicit UTF-8 source reads) all 75
debrid fixtures. Linux matrix passes. Windows episode suite fails three of 37
checks: fixture dialogs show the unsigned-account path instead of queuing.
Root cause found in debrid_token._write and torbox_token._write: unconditional
os.fchmod is unavailable on Windows; service discovery catches the resulting
exception and treats the account as unavailable. This also affects real account
persistence. Secure Windows token persistence/ACL semantics remain BLOCKED and
must be implemented and tested before account parity or packaging acceptance.
Do not bypass file permissions to make fixtures green. Diagnostic assertions now
include only synthetic fixture dialog calls. No account data was used.

Windows upload-piece step was skipped after episode failure; its two Linux
fixtures pass. Installer/portable ZIP and full Windows build remain unavailable.
Next work: Windows private token-file adapter and regression, then native
preparation/Elementum adapters and production profile assembly. Complete existing
Windows regression workflow before broadening to packaging. No merge or release.


### Windows account persistence resolved — 2026-12-09

Supersedes the account persistence blocker above. Shared private_file now writes
POSIX 0600 files or Windows files with a protected DACL granting only the current
user SID full control. Permissions are set before secret bytes are written, and
atomic replacement retains them. Failures preserve the previous file and clean up.

[CI run 48394455619](https://github.com/onlykappa/Kodi-Ios/actions/runs/48394455619)
passed on Windows and Linux at f46f5a25: private-file 4, process-lock 4,
preparation 62, debrid 75, episode-watch 37 and upload-piece 2 (184 checks per OS).
Windows independently inspected ACL protection, principal, rights and lack of
inherited ACEs after both initial write and replacement. All three prior episode
failures are resolved. Linux project scanner passes. Additional Linux account
suites: debrid-token 13, TorBox 39, debrid-account 20, account-switch 3 passing.
Only synthetic credentials were used. This is Windows Python runner evidence;
interactive sign-in in Kodi, Google Drive account storage, application packaging,
native playback and owner device acceptance remain pending.


### Shared-backend regression gate complete — 2026-12-09

[Run 48397532973](https://github.com/onlykappa/Kodi-Ios/actions/runs/48397532973)
passes on Windows and Linux at 83d4316d: all 16 existing suites, 319 checks per OS,
638 total fixture checks, plus Linux project scanner. Earlier Linux cache leakage
from run 48397218136 is fixed by fixture cache isolation; all assertions retained.
The Windows account, download, upload, Drive ownership and episode regression gate
is now green. Suite inventory and execution instructions: [WINDOWS-REGRESSION.md](WINDOWS-REGRESSION.md).
This completes the current shared-backend fixture gate, not Windows application
acceptance or the entire Windows roadmap. Native Kodi startup/UI, actual sign-ins,
provider playback, native preparation and Elementum, installer/portable testing,
performance and owner PC acceptance remain pending.


### Native Windows investigation — 2026-12-09

Actual native Kodi 21.3 launches on a disposable Windows runner and answers
JSON-RPC. Embedded Python 3.8.15 loads SSL, SQLite, ctypes and sockets. Automatic
application setup fails: iOS platform guard, missing generated seed and no enabled
Windows initializer. Upstream Windows Elementum executable loads and identifies
libtorrent, but the direct-launch probe cannot fetch configuration without its
Python add-on callback/service. Engine HTTP and integrated Elementum acceptance
remain unproven; this is not a Windows binary incompatibility finding. Runner
also has no DirectSound audio endpoint (DSERR_NODRIVER).

Evidence and diagnostic failure history: [WINDOWS-NATIVE-RUNTIME.md](WINDOWS-NATIVE-RUNTIME.md),
run 48399694932. Native acceptance remains red; both 319-check fixture jobs pass.
Owner requires Windows-only launcher/initialization adapters from this point;
new work is confined to Windows paths and its existing dedicated PR, consuming
shared code unchanged. No iOS source changes during native investigation.
Next: stage complete native upstream Elementum add-on dependencies/callback,
implement Windows-only initializer/profile seed, retest actual startup, then use
a Windows PC with audio for playback acceptance. No merge or release.


### Desktop interaction rig — 2026-12-09

Six bounded native input/mode checks pass in Linux Kodi 21.3 with the packaged
Fuse landscape file browser: right-click context menu (Windows-only keymap),
left-click dismissal, keyboard focus, mouse-wheel movement, native 1280x720 windowed
and 1920x1080 fullscreen. Reproducer: scripts/windows_desktop_rig.py. Evidence:
reports/windows-desktop-rig.json and docs/WINDOWS-DESKTOP-RIG.md. Actual screenshots
stay outside Git and were inspected. No iOS source changed.

Full desktop acceptance stays OPEN: custom Library Status fails in landscape with
"XML File for Window is missing" because its generated XML lives in the portrait
resolution folder. Needs a Windows-only layout adapter. First-run/generation and
window-ID/mode-check setup failures and diagnoses are retained in the evidence doc.
No Windows, DPI, playback or full application UI parity is claimed by these captures.


### Windows Home visual iteration — 2026-12-09

Applied the application's visual system to a Windows-only Home generator using
shared helpers unchanged: hero artwork, title metadata, white Play/dark Info
capsules, Continue Watching progress cards, Popular Movies posters and a compact
top tab capsule. Real Linux Kodi 21.3 captures inspected at 1080p and 720p, with
explicit fixture metadata and runtime TMDb artwork outside Git. Arrow navigation
scrolls into the poster row. This is a Home visual candidate, not Windows parity.

New Windows staging tests: 3 pass. Original portrait XML-generation smoke: 1 pass.
Existing pages 37, settings 25, notices 23, glassbar 31 and native UI 7 pass (127
focused UI checks total). UI guidance check passes. Full legacy portrait suite
was interrupted by the wrapper's 120s limit; do not claim it passed. First-render
legacy-header overlap was traced to Fuse's auto-visible overlay and corrected
only in the Windows skin copy; rerender confirmed one header. Fixture backdrop
bindings also corrected. Details: docs/WINDOWS-HOME-UI.md; DEC-WIN-001.

Shared/iOS source files unchanged. Remaining pages, live content integration,
long-label/localization/DPI acceptance, and actual Windows rendering remain open.

Windows item1 implementation: standalone staging and initialization adapter added.
Host recovery/preservation tests pass; native automatic-start/restart smoke added.
Complete application dependency assembly and background worker startup still
required before checking off production first-launch acceptance.


Real payload/background checkpoint: native run48429200837/47bb6558 passes actual
Windows Kodi21.3 fresh/restart,7 supervised workers, complete Elementum callback
and JSON API, and clean exits. Both334-check matrix jobs pass. Payload includes65
source add-ons and72 registered dependencies including native/core providers and
the Windows service. Full import-review remains running; account-backed feature,
audio, UI and installer acceptance remain open. Details: WINDOWS-PAYLOAD.md.
