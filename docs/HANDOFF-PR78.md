# PR 78 handoff — 2026-12-02

- PR: https://github.com/onlykappa/Kodi-Ios/pull/78
- Branch: `chatgpt/reimagined-first-launch`; workspace: `/workspace/Kodi-startup-investigation`.
- Runtime source commit: `177078e66b047e70a190aa773d688ebb3fa50034`.
- Do not merge main. Keep internal `skin.arctic.fuse.3` and native pin r36. Public skin name: Kodi iOS Reimagined.

## Done

Owner reconfirmed the existing first-run checklist screenshot, asking Allow to fit.
Implemented that design using existing helpers and account flows. Trailing action
column is inset; footer bottom anchoring keeps both buttons visible on the shorter
iPhone 7 canvas. Real desktop Kodi 21.2 renders at both portrait ratios verify fit;
not iPhone startup/authentication evidence. Fresh profiles show it before mutable
skin setup; shown/skip state is separate from accounts. Previously COMPLETE
upgrades bypass the welcome. Existing Home/Settings reminders remain.

Move the existing background keeper before the checklist so Google’s local Safari
callback can remain awake. Trakt optional auth now waits for a tap, and its explicit
dispatch preserves the checklist underneath. Fresh packaged add-on update default
is notify, matching later housekeeping. Patched-copy protection starts earlier;
notification bursts coalesce in one watchdog rather than one Timer per event.
Sports prioritizes Crew and recovers from worker-start refusal without stuck flags
or losing cached sources. Existing independent AllDebrid/confirmed P2P routes and
TrollStore object-file omission remain.

Confirmed a separate packaging slowdown: build912 had5093 plain Python caches,
while the phone runs PYTHONOPTIMIZE=1. Compile optimization1 caches explicitly.
An isolated CPython3.11 -O -B test proves cache use even if synthetic source raises.
Phone timing improvement is not yet measured.

Working baseline885 is on owner’s configured iPhone16. Actual885/912 native binary
and bootstrap Sports Python are identical; neither IPA contains The Loop itself.
Fresh912 iPhone7 log confirms installation/direct skin startup, initialization
races and actual thread refusal. Later failed stream-open trace is absent: do not
claim repaired live Sports playback without a device test.

## Immediate next step

Final testing candidate922, source177078e6:
https://github.com/onlykappa/Kodi-Ios/actions/runs/46961794620

At handoff the full “Test staged import and navigation safety” CI step passed;
“Build and validate full customized unsigned ARM64 IPA” is running. Earlier918
and920 were cancelled before publication to include the background-order/cache
fixes. Do not send those as the final candidate.

Wait for candidate922 to finish. Expected release tag: `build-922`. Download and
audit the actual published IPA before recommending it. In this environment,
`/tmp/finish-reimagined-922.py` is already polling CI and will download/audit on
success; its output is `/tmp/reimagined-build922-final-audit.log`.
The audit helper is `/tmp/audit-reimagined-922.py`; expected result:
`/tmp/kodi-build-922/verification.json`. Inspect its result rather than assuming it
finished. It verifies ZIP integrity, metadata/source, welcome/defaults/order,
optimized caches, all53 runtime images, unchanged unsigned native main SHA256
11dd7bb52b5216a786e675a98efc0740e24fe4d9f9d4b14e95486163bbcf5164,
absence of python.o, and host recursive ldid signing. Not an iPhone bypass test.

GitHub CLI status can lag. The GitHub connector’s workflow-jobs tool gave fresh
step results. If the helper/session was lost, resume the same audit manually.
After success, update REIMAGINED-STARTUP-PROGRESS.md with actual build hash/results
and share the verified testing IPA. A fresh test profile/install is required to
check automatic welcome; upgrading an already COMPLETE profile intentionally does
not replay it. Actual Google sign-in, startup timing and Sports playback still
need the owner’s iPhone evidence. No account or library reset was performed.

Detailed decisions, initial failures and regressions: DEC-078, ISSUE-580/581 and
REIMAGINED-STARTUP-PROGRESS.md. Project/UI checks and focused suites passed; current
CI supplies the full final regression result. No more source changes are planned
unless a concrete test or device failure requires one.
