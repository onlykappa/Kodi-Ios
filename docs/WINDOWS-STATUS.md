# Windows edition: where we are (read this first)

Branch `feature/windows-desktop`, draft PR #102. This file is the one-page status for everyone working on the Windows edition (owner, coder, tester). It is kept short on purpose. The detail lives in
`docs/ISSUES.md` (one entry per problem, ISSUE-WIN-n, newest at the bottom), `docs/DECISIONS.md`, `migration/windows/README.md` and the mockups in `migration/windows/mockups/`.
Last updated with package #119 (2026-12-12). Anything marked "not proven" has only been checked on the Linux rig or in unit tests, never on the owner's PC.

## Who does what
- **Owner** decides, approves mockups, and tests on their own Windows PC.
- **Coder** edits Windows-side files (`migration/windows/**`, `scripts/windows_*`, `scripts/test_windows_*`, `docs/ISSUES.md`); a shared iPhone file only for a clearly phone-safe fix, guarded (`sys.platform.startswith('win')`) and flagged. Never merges to main, never releases.
- **Tester** (a separate Claude session on the PC, or the owner) installs a package, checks it, reports in `from-pc.md` on the orphan branch `windows-test-comms`. No screenshots, logs or accounts in Git.
- A new page needs an owner-approved mockup before code. Evidence from the PC is the only proof; rig screenshots and unit tests are not.

## How to get and test a build
1. Packages come from the workflow "Windows portable test package" (run number = package number). Start one: `gh api -X POST repos/onlykappa/Kodi-Ios/actions/workflows/windows-package.yml/dispatches -f ref=feature/windows-desktop`. A new run cancels one still running.
2. Download the artifact `kodi-reimagined-windows-portable-zip` from the run page (sign in to GitHub; artifacts last 7 days). Unzip twice into a new empty folder, run `kodi.exe`, "More info > Run anyway" (unsigned test build). Use `Kodi-Reimagined-Setup` only to test installing.
3. Log: Settings > Tools and help > Export diagnostic log (or `portable_data\kodi.log`). Useful lines: `Kodi Windows trail`, `show page`, `skin includes`, `library watch`, `Library artwork`, `genre pictures`, `pointer nudge`, `airplay spike`, `exit`, `timing`. Check for private data before sharing.

## Current package
#119 (run 49039892589 when queued). #118 had the AirPlay library fix and the Audio/Subtitles sheets from the player buttons. Each package includes everything before it.

## Done and shown working on the PC (tester or owner)
First launch with no empty Home, AllDebrid Back stays on Accounts, season chips with the right-click menu, round buttons on the sign-in sheet, File manager panes, Add-ons lists and Back, provider detail page, pointer nudge on Search (log lines seen), Home no-wrap.

## Built, waiting for a PC check (not proven)
- Show pages with no episodes: the skin's one-time view build now runs early (6 s, then every 2 s; any page after 40 s) so Fuse no longer reloads the skin under a show page (ISSUE-WIN-95).
- Wheel and Up never reach the tab pills (Home key or a click does); Home rows reach the screen edge (ISSUE-WIN-95).
- Right click opens the menu of the item under the pointer in the poster windows (ISSUE-WIN-92).
- Posters for downloaded movies and shows: the library watch is now started on Windows (ISSUE-WIN-96). Needs a TMDb key in TMDb Helper.
- Search genre tiles: 7 of 12 get pictures at once from the shipped lists (ISSUE-WIN-99). The live lookup for the rest hangs (cause unknown).
- Kodi settings windows from the approved boards (black page, one card, switches, flat dialogs, Yes/No buttons under the text); our own Subtitle and Audio sheets (board 9); Event log, File manager, Add-ons, provider detail pages (ISSUE-WIN-87..89, -76, -73).
- Video settings sheet and saturation (ISSUE-WIN-83/84), stuck volume bar, exit guard 6 s, F8 steppers (ISSUE-WIN-90).
- AirPlay sending spike: Tools > "AirPlay test" with pyatv for Kodi's Python 3.11 and 3.8 (ISSUE-WIN-91, -98). The first build failed with an ImportError (wrong Python); retest needs an AirPlay TV on the same network.

## Open, in order of what the owner wants most
1. **Instant launch.** Normal launch shows the hero at about 4 s and rows at about 5 s. Kodi itself takes about 1.6 s between loading Home and starting its first plugin, before our service runs; cause not found.
2. **Genre tiles** other than the seven seeded ones, and why the live lookups never return.
3. **Slow start of a Drive title and stalls:** the test file was AV1 decoded in software ("timeout waiting for buffer"). Trying Microsoft's free AV1 Video Extension; the app could prefer H.264 on the PC (not built).
4. **Downloads:** no download attempt has been in any log yet; needs one with "windows download" lines.
5. **Trakt sign-in Backspace** lands on Settings (needs a log around the key press); **Providers list** stops at row 2 (needs slot properties); **header clicks ignored** sometimes (the trail log should say why).
6. **Not matched to boards yet:** 7 Profile settings form and 10 Add-on information (Kodi drives those; Add-on info crashed the Linux rig, check with a real add-on on the PC), small dialogs have no red destructive button, rows 80 high vs 68 on the boards, Favourites desktop page, Information chip row (unseen), Playback speed sheet (no board).
7. **AirPlay sending for real:** after the spike, a mockup of Play on TV for Windows and reuse of the phone's converter.

## Rules that keep biting
- Run `cd scripts; for t in test_windows_*.py; do python3 -B $t; done` before every push (the package probe also runs the real install, which the unit tests do not). No `__pycache__` in the tree (the package audit rejects it).
- Dispatching a package cancels one that is still running. Wait for it, or accept the replacement.
- Never put private data in Git or chat. Never merge, release or sign anything without the owner.
