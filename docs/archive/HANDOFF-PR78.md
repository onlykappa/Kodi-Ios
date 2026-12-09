# PR 78 handoff — 2026-12-02

- PR: https://github.com/onlykappa/Kodi-Ios/pull/78
- Branch: `chatgpt/reimagined-first-launch`; workspace: `/workspace/Kodi-startup-investigation`.
- Runtime source commit: `177078e66b047e70a190aa773d688ebb3fa50034`.
- Do not merge main. Keep internal `skin.arctic.fuse.3` and native pin r36. Public skin name: Kodi iOS Reimagined.

## Verified replacement available

Build925 passed the complete workflow and was published:
https://github.com/onlykappa/Kodi-Ios/releases/tag/build-925
Direct IPA:
https://github.com/onlykappa/Kodi-Ios/releases/download/build-925/Kodi-iOS-Customized-Touch-r10.ipa

Actual download audited: SHA256 e1c0ca0f707789d0014b449caa448ca6fb237197c204ff798acd4c720c52dbe1,
source1410762f; ZIP integrity, welcome/defaults/order and5096 optimization1 caches
verified. All53 runtime images remain; python.o is absent; native main matches885
and912. Host recursive ldid exits0 and all53 images then carry signatures. No
actual iPhone install/authentication/playback result for925 yet. Testing marker
keeps Umbrella disabled. No replacement build is needed merely to finish the old
packaging work; the failed/pending instructions below are historical.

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

Owner requested the replacement run after this handoff. ACTIVE candidate925:
https://github.com/onlykappa/Kodi-Ios/actions/runs/46965533957
Source:1410762fedf0758e7c8d31f17b2095f57657601e. Started successfully; CI and IPA
audit are pending. Check this run before triggering another. The922 instructions
below are historical; adapt the local audit helper to925/source1410762f.

Candidate922, source177078e6:
https://github.com/onlykappa/Kodi-Ios/actions/runs/46961794620

The full “Test staged import and navigation safety” CI step PASSED. Packaging then
FAILED at build_customized_ipa.py’s final archive assertion: it still expected
os.cpython-311.pyc after compilation was changed to opt-1. No922 IPA was published.
Corrected that guard to use a shared optimization-aware cache tag and added a
regression that the final required paths exist in the actual precompiler output.
All22 packaging tests pass after the final correction; project checks pass.
Earlier918/920 were cancelled before publication. Do not recommend any of these.

NEXT: trigger a new testing IPA from the latest branch after checking the final
correction’s commit/tests:
`gh workflow run import-review.yml --ref chatgpt/reimagined-first-launch -f without_umbrella=true`
Then wait for success, download and audit the actual published IPA. Do not merge.

Local helpers `/tmp/finish-reimagined-922.py` and `/tmp/audit-reimagined-922.py` refer
to the FAILED922 run. The watcher exited2; it did not download an IPA. Update run
ID, build number, expected source commit and artifact folder before reusing them.
`/tmp/reimagined-build922-final-audit.log` records the failed CI conclusion.
The audit checks ZIP integrity, metadata/source, welcome/defaults/order, optimized
caches, all53 runtime images, absence of python.o, unchanged unsigned native main
SHA25611dd7bb52b5216a786e675a98efc0740e24fe4d9f9d4b14e95486163bbcf5164,
and host recursive ldid signing. Not an iPhone bypass test.

GitHub CLI status can lag. The GitHub connector’s workflow-jobs tool gave fresh
step results. Use the helpers only after updating their failed-run references.
After success, update REIMAGINED-STARTUP-PROGRESS.md with actual build hash/results
and share the verified testing IPA. A fresh test profile/install is required to
check automatic welcome; upgrading an already COMPLETE profile intentionally does
not replay it. Actual Google sign-in, startup timing and Sports playback still
need the owner’s iPhone evidence. No account or library reset was performed.

Detailed decisions, initial failures and regressions: DEC-078, ISSUE-580/581 and
REIMAGINED-STARTUP-PROGRESS.md. Project/UI checks and focused suites passed; current
CI supplies the full final regression result. No more source changes are planned
unless a concrete test or device failure requires one.
