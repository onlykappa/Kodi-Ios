# Reimagined startup and independent sources — active work

Branch: chatgpt/reimagined-first-launch, PR #78. Owner authorized one combined
independence-testing IPA on 2026-12-01, then clarified on 2026-12-02 that Claude's
already-coded approved launch page must be reused. No merge authorized.

## Source routing repaired

- Missing/disabled Umbrella no longer makes Stream a coming-soon row. The existing
  watch-choice sheet opens source_watch with title/episode identity, without invoking
  Umbrella. The existing source picker and first-party searches are reused.
- The integrated source request tries first-party sites before optional provider
  add-ons. A signed-in healthy AllDebrid resolves the verified hash, selects the
  matching video and unlocks it without Google Drive. Missing credentials or a
  confirmed service cooldown can reach the existing P2P stream dispatcher. Generic
  stream resolvers still reject magnets unless this explicit integrated route opted in.
- Pass service health through p2p_rules to direct_stream's eligibility check; otherwise
  a known debrid outage with a saved key could still be refused before its prompt.
- Signed-out manual downloads can pass through to Elementum with the existing torrent
  prompt/VPN hint. follow() owns the gate when it routes; direct plugin interception
  owns it otherwise. Quiet/automatic requests remain consumed and do not start peers.
- Update the season fixture to explicitly model installed Umbrella when its synthetic
  token lives in Umbrella settings. The new installed-add-on guard had exposed that
  stale fixture assumption in the previous PR review run.

These are controlled source/queue tests, not verified live peer or debrid playback.
No secrets, downloaded media or private logs are added to Git.

## Native build

The cached source reset omitted files created by a prior patch. Targeted cleanup
fixes that without deleting depends outputs. The first retry could not acquire an
ARM macOS runner and ran no native steps (GitHub capacity annotations). The documented
macos-15-intel runner progressed to dependency compilation. Subsequent failures and fixes: embedded OpenSSL implicit int (explicit type fix), then Meson quoting compiler arguments as a filename (command-array normalization). Run 46797099990 is compiling the corrected candidate; ISSUE-577 records the evidence. No candidate
has yet been pinned or published; the existing r36 pin remains intact.

## Scope correction — no new checklist

Owner clarified on 2026-12-02: no checklist page is needed. The replacement checklist,
controller and new onboarding-state module were removed before commit/publication;
its auto-open and reminder changes were removed as well. Keep Claude's existing
service sign-in pages, Settings setup card and Home reminders. Focus the testing IPA
on opening directly into Reimagined and using sources with Umbrella disabled.
TMDb Helper's separate Trakt code flow now reuses the branded sign-in-sheet design;
its own polling and credential ownership remain unchanged. No tokens are copied
between clients. Initialization recovery remains separate from account setup.

## Validation checkpoint

A broad host pass ran 300 registered no-argument suites (portrait separately), with
295 initially passing. Five failures: service import scoping, a direct-stream route
expectation, proxy-sensitive .invalid DNS fixture, generated-page navigation ownership,
and a source-string performance assertion. All five failures were corrected or removed with the discarded checklist and focused retests pass; the initial broad run itself remains 295/300. Final no-checklist portrait validation passed all 56 tests. CI import review 46791271309 passed, followed by native-only compiler normalization and its eight passing host checks.
Desktop Kodi 21.2 in an isolated container loaded the renamed skin, but its manual
fixture enable/selection and disabled service do not prove native first launch.

Next: finish the native compilation, inspect its actual artifact and the final IPA, then publish only the authorized testing candidate. There is no outstanding checklist design question. No physical
iPhone, iOS 15, signing-method or live-account success has been established.

## Superseding candidate scope — retain supported internal ID

Owner explicitly deferred the internal ID rename. The testing candidate now keeps
skin.arctic.fuse.3 and the existing r36 executable. Kodi iOS Reimagined remains the
public skin name. Native candidate patch/build-workflow/compiler changes and the
unused identity migration are removed from this PR. Required packaged dependencies,
both platform default-setting definitions, safe recovery, approved sign-in sheets
and Umbrella-independent streaming/download paths remain. No additional native
compilation is required: package an IPA with the independently pinned executable.

Project/UI guidance checks pass. Packaging22, bootstrap23 and focused registered
navigation/native UI/page/sign-in/watch checks pass. Rig8 passes after correcting
its missing-skin fixture. Additional unregistered settings/header suites reproduce
the same failures on clean main; no unrelated behavior changed. Portrait and final
actual archive checks remain pending. Explicit saved Estuary overrides still need
separate upgrade/device validation; do not claim defaults override those values.

## Testing IPA build908 — published and archive-verified

Owner-approved run46920483455 passed on8506a5622bfb2efb0ddb5020379990edcfcd556b.
Release: https://github.com/onlykappa/Kodi-Ios/releases/tag/build-908
IPA SHA256: 4e4a1e1f1f2fbed215a0fe48f5b58a1d81c50d3f2411a4950e88ec186f803a40.
Downloaded the actual IPA and checked ZIP integrity, the supported original skin
ID/display name, both packaged defaults, all25 mandatory dependency entries,
current integrated source/TMDb modules, direct-Google configuration presence
(values never recorded), test-only disabled-Umbrella marker and absence of the
extra checklist. Compared the packaged binary byte-for-byte to the hash-pinned
r36 executable after the packer's signature removal; no new native build used.
The final retained-ID portrait run passed56 tests. Static native minimum OS is11;
this does not establish iOS15 or installation-method/runtime compatibility.
PR78 remains open and unmerged. Owner testing is required for startup, existing
saved skin overrides, signed-in/signed-out playback, downloads and cancellation.
Removed the build-ipa label after publication to prevent documentation updates
from publishing another candidate. without-umbrella remains as test provenance.

## Build908 owner install failure — signing repair

TrollStore2.0.15 on iPhone7/iOS15.4 rejected a bundled Python MH_OBJECT file during
recursive signing, leaving the following library without a usable bypass. See
ISSUE-579 for the actual-file ldid reproduction (exit1 before removal, exit0 after).
Packer now removes only that known build object and rejects other unsupported
native types.53 runtime images remain. This requires IPA repackaging, not native
compilation. Owner installation success and startup/playback tests remain pending.

Replacement-build dispatch: the build-ipa label was present on signing-fix514f8df6,
but no corresponding check suite or Actions run appeared. Explicit manual dispatch
is being used instead. Add an optional without_umbrella boolean to the manual
workflow so that route retains the candidate's disabled-Umbrella marker, and add
unsigned-packer source/tests to the workflow path filters. No replacement IPA is
claimed published until the actual run and asset are verified.

## Signing-repaired build912 — published and verified

Manual workflow46934918101 passed on4f740a83 and published build912:
https://github.com/onlykappa/Kodi-Ios/releases/tag/build-912
IPA SHA256:437055ca5eb977c86d7d3f6aa51baa94d28d385f46342fc012c01f36ca48be35.
Downloaded the actual published IPA. ZIP integrity passes; python.o is absent;
all53 runtime images remain,25 mandatory skin dependencies are registered, the
existing r36 executable matches after unsigned packaging, and the test-only
Umbrella-disabled marker remains. Extracted the actual native images and plists
and ran public opa334/ldid recursively on the host: exit0; all53 images then have
signature commands. Physical TrollStore/CoreTrust installation remains for the
owner's iPhone7/iOS15.4 test. No main merge or native recompilation occurred.
A separate local targeted repack was prepared while CI ran; direct GitHub asset
upload failed authentication. Build912 is the successful automated publication
and the candidate to distribute. Removed build-ipa after successful publication.

## Working baseline found — build885 on owner's iPhone16

Owner identifies build885 on iPhone16 as the working installation. Verified public
release build-885 and the retained actual IPA. The release annotation names
977975ee29b864b8ddbf8b6aa1f2d04b13e1c09b, while the packaged build.json identifies
d7b73949120f6e38f32799698335cc23797669db, source_ref diagnose-drive-tv-folders,
workflow46687147626. Use packaged metadata for runtime provenance. IPA SHA256:c75c0447fa2751daeaeb878d949ad587c54969ebb9c7fa43e0bc67a0e6d85996.
Compared actual885 and912 archives: the Kodi executable is byte-for-byte identical
(unsigned SHA256:11dd7bb52b5216a786e675a98efc0740e24fe4d9f9d4b14e95486163bbcf5164).
All packaged bootstrap Sports Python files are unchanged. Both include The Crew
and repository.loop; neither includes plugin.video.the-loop or Umbrella itself.
The iPhone16's writable profile/add-ons and completed setup are separate from the
IPA and have not been inspected. Do not infer a Sports code regression or complete
Loop installation from the working phone alone.

Owner's912 iPhone7 log confirms a fresh profile, direct Fuse startup, about133s
bootstrap, repeated skin reloads, repository updates temporarily shadowing patched
Drive modules before protection runs, missing Loop dependencies, and actual thread
creation failure when opening a game. The first Trakt sign-in screen does appear
about17s after process start; a separate automatic welcome flow is not demonstrated.
Investigate initialization ordering, early update protection, account-dependent row
requests and worker lifetime/bounds, while retaining885 as the known working code
comparison. These observations are not yet fixes or a new approved UI design.

## Reconfirmed approved checklist and fresh-profile repairs

Owner explicitly approved the existing screenshot/board1 on2026-12-02, including
an Allow-fit adjustment (DEC-078). It is now implemented using existing portrait
helpers, not a new design. The service presents it before starting mutable-skin
setup; a separate receipt records shown/skip, and already COMPLETE upgrades bypass
it. The action column is inset and separate from text; footer bottom anchoring
keeps Skip visible on iPhone7's1920-unit canvas too. Existing account actions are
resolved by key rather than positional Settings-card order.

Additional confirmed-path fixes: fresh Kodi default is notify-about-add-on-updates
from process start; early patched-copy rules; one coalescing watchdog rather than
one Timer per notification; optional Trakt auth only when explicitly requested;
Crew search starts before optional providers, with thread-refusal cleanup on the
game page/search/handoff. No native rebuild, skin-ID rename, Loop auto-install,
account reset or new source resolver. These do not yet prove the reported later
stream-open failure is repaired.

Host checks so far: onboarding6, pinned5, hybrid19, game38, setup29, IPA22,
bootstrap23, startup9, sign-in17, pages36, settings24, nativeUI7, performance13 and
service-scoping1 pass. Real pinned packaged Trakt files patch and parse successfully.
Project and UI guidance pass. Initial pages/portrait idempotence failures came from
the new fallback window being treated as an input by navigation/generation; added
the existing app-owned marker/exclusion and pages36 now pass. Full portrait retest
and automated candidate build are pending below.

Desktop Kodi21.2 fixture render: approved checklist visible with all labels fitting;
Allow is inset at the trailing edge, no overlap. Private render kept outside Git.
Bootstrap service is disabled in this rig; the automatic fresh-launch prefix is
exercised with a synthetic Kodi SDK, not claimed as iPhone proof. Owner's912 log
confirms installation and direct skin startup; no fresh device test of these new
repairs or real Sports playback is claimed.

Pre-publication follow-up: candidate918/workflow46959516481 was cancelled before
publishing. Code review found that the existing background keeper must start
before the welcome, so Google's local Safari callback stays reachable while that
modal pauses initialization. Moved the existing owner earlier, without a duplicate
keeper. Launch-prefix fixture now verifies the native keep request for a recent
Google sign-in marker. Background recovery8, performance13, scoping1 and onboarding6
pass. The initial full portrait run finished53/56 on the earlier loaded module;
all three failures were the documented new-window ownership/idempotence defect.
The two focused startup/idempotence retests pass after the marker/exclusion fix;
final CI runs the complete current suite.

Further packaging evidence (ISSUE-581): build912 runs with PYTHONOPTIMIZE=1 but
ships5093 plain cpython-311.pyc caches and no opt-1 files. Compileall now explicitly
writes optimization1 caches; an isolated CPython3.11 -O -B import proves they are
used even when synthetic source would raise. Candidate920/workflow46960176319 was
cancelled before publication to include this fix. Packaging22 passes. Phone timing
improvement is unmeasured; repeated widget/auth work and iPhone7 hardware remain
separate factors. Only one final replacement IPA is intended for the owner.

Handoff update: workflow46961794620 (build922) passed the full CI regression step.
Packaging failed at the final stale plain-cache filename assertion, not at the
precompiler or unit suite. No922 IPA was published. Updated that audit to use the
shared optimization-aware cache tag and added an actual-output regression. See
archive/HANDOFF-PR78.md for continuation; a replacement IPA still needs building/auditing.


## Build925 — final replacement published and downloaded audit passed

Workflow46965533957 passed on1410762fedf0758e7c8d31f17b2095f57657601e.
https://github.com/onlykappa/Kodi-Ios/releases/tag/build-925
Actual IPA SHA256:e1c0ca0f707789d0014b449caa448ca6fb237197c204ff798acd4c720c52dbe1.
ZIP integrity, source identity, both skin defaults, notify-about-updates default,
approved welcome/order,5096 opt-1 caches, absence of python.o and53 retained runtime
images verified. Native main remains the compared885/912 unsigned r36 hash.
Host recursive ldid exits0 and signs all53 images. Umbrella-disabled test marker
is present. These are host/archive checks; actual iPhone startup, Google sign-in,
performance and Sports playback still need owner evidence. Welcome is fresh-only;
a COMPLETE upgrade does not replay it. No main merge or account/library reset.
