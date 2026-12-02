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
macos-15-intel runner is now compiling the candidate in run 46775066853. No candidate
has yet been pinned or published; the existing r36 pin remains intact.

## Launch page correction

Do not treat the replacement checklist developed during this session as the approved
implementation. It is uncommitted and must not be packaged. Claude's existing sign-in
sheets/setup card have been found; the owner is being asked for the branch/PR/file of
his coded launch page. Existing persistent-state/recovery work is separate and remains
under validation. No launch-page redesign is approved by the latest clarification.

## Validation checkpoint

A broad host pass ran 300 registered no-argument suites (portrait separately), with
295 initially passing. Five failures: service import scoping, a direct-stream route
expectation, proxy-sensitive .invalid DNS fixture, generated-page navigation ownership,
and a source-string performance assertion. Relevant fixes/retests are in progress;
never describe that initial run as fully passing. Full portrait validation is running.
Desktop Kodi 21.2 in an isolated container loaded the renamed skin, but its manual
fixture enable/selection and disabled service do not prove native first launch.

Next: identify/reuse Claude's page, finish tests/rig checks, inspect the actual native
artifact and final IPA, then publish only the authorized testing candidate. No physical
iPhone, iOS 15, signing-method or live-account success has been established.
