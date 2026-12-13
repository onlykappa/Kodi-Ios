# Windows edition: full status (read this first)

Branch `feature/windows-desktop`, draft PR #102. One page for the owner, the coder and the tester. Last updated with package **#119 (green, tested on the PC: see "PC test results" below)**, 2026-12-12.
Detail lives in `docs/ISSUES.md` (one entry per problem, ISSUE-WIN-n, newest at the bottom), `docs/DECISIONS.md` (DEC-WIN-001 to 004), `migration/windows/README.md` and the mockups in `migration/windows/mockups/`.

## How to read the status
| Mark | Meaning |
|---|---|
| **PROVEN** | Seen working on the owner's PC (tester report, owner photo or log) |
| **BUILT** | In the package, checked only on the Linux rig or by unit tests. Not proven. |
| **UNTESTED** | Exists in the app, nobody has reported on it from the PC |
| **BROKEN** | Reported failing on the PC, with the ISSUE it is tracked in |
| **NO** | Not supported on Windows by design (`capabilities.py`, DEC-WIN-003) |

"PROVEN" needs PC evidence. Rig screenshots and passing unit tests never count (APPLE-UI-POLICY section 9). If you are not sure, it is UNTESTED.

## Who does what
- **Owner**: decides, approves mockups, tests on their own PC.
- **Coder**: edits Windows-side files (`migration/windows/**`, `scripts/windows_*`, `scripts/test_windows_*`, `docs/ISSUES.md`); a shared iPhone file only for a clearly phone-safe fix, guarded (`sys.platform.startswith('win')`) and flagged. Never merges to main, never releases, never signs.
- **Tester** (a separate Claude session on the PC, or the owner): installs a package, checks it, reports in `from-pc.md` on the orphan branch `windows-test-comms`. No screenshots, logs or accounts in Git.
- A new page needs an owner-approved mockup before code.

## Get and test a build
1. Start a package: `gh api -X POST repos/onlykappa/Kodi-Ios/actions/workflows/windows-package.yml/dispatches -f ref=feature/windows-desktop` (workflow "Windows portable test package"; run number = package number). A new run cancels one still running.
2. Download the artifact `kodi-reimagined-windows-portable-zip` from the run page (GitHub sign-in; artifacts last 7 days). Unzip twice into an empty folder, run `kodi.exe`, "More info > Run anyway" (unsigned). `Kodi-Reimagined-Setup` is the installer, only for testing an install.
3. Logs: Settings > Tools and help > Export diagnostic log. Useful lines: `Kodi Windows trail`, `show page`, `skin includes`, `library watch`, `Library artwork`, `genre pictures`, `pointer nudge`, `airplay spike`, `windows download`, `exit`, `timing`. Debug logging is off by default.
4. Current package: **#119**. Each package contains everything before it.

## Package #119: ready, what it holds
Built green (run 49039892589, commit 6606510). Contains everything since #114: build the skin views early so show pages fill; Up and the wheel never reach the tab pills; rows reach the screen edge; right click uses the poster under the pointer; pointer nudge after Search reloads; library artwork watch (posters for downloaded titles); Audio and Subtitles buttons open the board 9 sheets; AirPlay spike packed for Python 3.11 and 3.8; Search genre pictures at once for 7 of 12 genres; fuller exit and trail logging. None of it is proven until the PC says so.

## Test checklist for #119 (short version; the full list is WINDOWS-TEST-LIST.md)
Mark each PASS/FAIL with a log line if it fails.
1. First launch, Skip for now: Home hero and rows appear, no empty Home.
2. Normal launch: time to hero and rows.
3. Home mouse: hover follows the pointer; left click opens the title.
4. Right click on a poster that is not highlighted opens that poster's menu.
5. Wheel on Home, Movies, TV scrolls and never selects a tab pill; rightmost poster is clickable.
6. Open a show from Home: chips and episodes fill (NCIS, Naruto, Star Wars: Visions).
7. Open a show from Search; Back returns to Search.
8. Search: type, wait for results, leave the pointer on a poster, results highlight follows it.
9. Search genre tiles show pictures at once (7 of 12); note the other 5.
10. Play a title: start time, buffering (note AV1 or H.264).
11. Player: gear icon visible; Audio and Subtitles buttons open the new sheets; sheet actions work with a real video.
12. Volume bar fades after muting.
13. Press Download on a title; then open Downloaded Movies and wait a minute: posters present?
14. Play a Drive-stored title: opens fast, no buffering.
15. P2P: play a torrent source through Elementum.
16. Tools > AirPlay test with an AirPlay TV on the network.
17. Close Kodi and time it (target under 15 s).
18. Wheel and click on Providers (stops at row 2?), Library hub, Add-ons, File manager, Event log, Information, Favourites, Profiles.
19. Trakt sign-in Backspace; header gear and Search clicks.
20. Installer and Check for updates (needs a newer package).
After the run: Export diagnostic log.

## Status by area

### Install, start-up, exit
| Item | Status | Notes |
|---|---|---|
| Portable zip runs, build id in the log ("Installed build: N") | PROVEN | |
| Installer (`Kodi-Reimagined-Setup`) | UNTESTED | built by CI; nobody has reported installing it on the PC |
| In-app "Check for updates" (updates in place) | UNTESTED | `updater.py`; needs a newer package to update to |
| First launch: loading screen, setup sheet, no empty Home | PROVEN | ISSUE-WIN-64, -69; #95 first launch passed |
| First launch after "Skip for now": hero and rows present | BUILT | reload moved behind the loading screen (ISSUE-WIN-75); #95 PASS, recheck on #119 |
| Normal launch is instant | BROKEN | hero at about 4 s, rows about 5 s; about 1.6 s is Kodi itself before our service runs, cause not found (open item 1) |
| Close time under 15 s | BUILT | exit guard now 6 s (ISSUE-WIN-90); #105 measured 21 s |
| Skin views built before the first library window opens | BUILT | ISSUE-WIN-95; this was why show pages broke (skin reloaded under them) |
| Windows 200 % scaling (2880 x 1920 tester PC) | UNTESTED beyond layout looking right | |
| Code signing / SmartScreen warning | NO | unsigned test build; options discussed, nothing set up |

### Mouse, pointer, scrolling (all pages)
| Item | Status | Notes |
|---|---|---|
| Hover highlight follows the pointer (Home rows, Movies, TV) | BROKEN/BUILT | works on movement; stays on the old item when the pointer does not move (touchpad tap, reloaded grid). ISSUE-WIN-92, -94 |
| Right click opens the menu of the poster under the pointer | BUILT | Home, Videos, Library hub, Search use Kodi's own right click now (ISSUE-WIN-92); a tap without movement needs two right clicks |
| Left click on poster tiles | BROKEN/BUILT | reported "sometimes does nothing until hovered" (ISSUE-WIN-43, #105 note); rightmost poster could not be hit, rows now reach the screen edge (ISSUE-WIN-95) |
| Search results: highlight under the pointer after a reload | BUILT | pointer nudge works (log lines seen); the highlight effect itself not rechecked |
| Mouse wheel on Home, Movies, TV | PROVEN scrolls; BUILT no longer selects the tab pills | ISSUE-WIN-45, -95. The wheel is mapped to Up/Down; Up no longer leaves the page for the pills (Home key or a click does) |
| Wheel on Settings | PROVEN | #105 |
| Wheel on Providers | BROKEN | list stays on row 2 (needs the slot properties from the PC) |
| Wheel on Search, Library hub, show pages, Add-ons, File manager, Event log, Information, Downloaded pages, Favourites, Profiles, Drive accounts | UNTESTED | |
| Wheel in a video = volume | PROVEN | #105 (the muted volume bar then stayed on screen; fix BUILT, ISSUE-WIN-90) |
| Arrow keys on Home, Movies, TV (no wrap at the ends) | PROVEN | #105 |
| Up never dead-ends on a hidden hero button | BUILT | ISSUE-WIN-93, -95 |
| Header (Settings gear, Search tab) clicks | BROKEN | sometimes ignored; `trail` log lines added to explain it (ISSUE-WIN-90 follow-up) |
| Click opens a folder in File manager, Backspace goes up | BUILT | keymap `FileManager` (ISSUE-WIN-90) |
| Scrollbars (Home slim bar, lists) | PROVEN on Home | other pages UNTESTED |

### Home, Movies, TV, Library, Search
| Item | Status | Notes |
|---|---|---|
| Home hero and rows (from the listing cache) | PROVEN | row cache answers in about 16 ms |
| Long-press / right-click menu content | PROVEN (board 07 menu) | ISSUE-WIN-28/29/47 |
| Library hub page (sectioned list) | UNTESTED recently | ISSUE-WIN-37, -39 |
| Downloaded Movies / Shows page | BROKEN | cards with no posters; the poster job was never started on Windows (ISSUE-WIN-96), fixed in #116+ (BUILT); needs a TMDb key in TMDb Helper |
| Library status page (desktop) | BUILT | compared with board 2 (ISSUE-WIN-80), no PC check |
| Favourites page (stretched phone page) | UNTESTED | manager pages not redrawn |
| Search: typing, results, first search about 10 s | PROVEN | typing PASS (#94); results timing still slow |
| Search genre tiles with pictures | BUILT (7 of 12) | 7 genres get a picture at once from the shipped lists (ISSUE-WIN-99); the live lookup for the other 5 never returns, cause unknown |
| Search keyboard: Esc cancels | BROKEN | does not close; Cancel does |
| Live TV, Sports (Windows adapters) | UNTESTED | |
| Notifications / Library activity / Queue pages | UNTESTED | |

### Title pages
| Item | Status | Notes |
|---|---|---|
| Movie details page (board 1 to 3) | PROVEN (layout) | ISSUE-WIN-48, -50 |
| Show page: chips and episodes appear | BROKEN | episodes missing on NCIS, Naruto, Star Wars: Visions in #105/#114; skin reload under the page was the cause in the #114 log; fix BUILT (ISSUE-WIN-95), retest on #119. The "show page state" log line is now written every 10 s |
| Back from a show page keeps the TV page | PROVEN | |
| Quality picker, "How would you like to get it" card | UNTESTED recently | ISSUE-WIN-55 |
| Season sheets (quality, ready, episodes, menu), chips white with menu open | BUILT | chips fix (ISSUE-WIN-90); FAIL on #90, not rechecked |
| Cast, crew, More Like This, trailers (Details) | PROVEN stepped wheel | collection lookup logs a harmless error |
| Watched/Favourite/Source buttons | UNTESTED on the PC | |

### Playback
| Item | Status | Notes |
|---|---|---|
| Play a link through the app's own source search (own_play, debrid link) | PROVEN plays | a test episode played; start took about 12 s (5 s to find the link) |
| Slow start / "Buffering" with an AV1 file | BROKEN | Kodi decodes AV1 in software (log "timeout waiting for buffer"). Try Microsoft's AV1 Video Extension; the app does not yet prefer H.264 on the PC (ISSUE-WIN-97) |
| Drive-stored ("downloaded") title opens instantly | BROKEN | owner reports a long start and buffering; not diagnosed from a log yet |
| **P2P streaming (Elementum, torrents)** | UNTESTED | the Elementum daemon starts and listens on the PC (log), but no torrent stream has been tested; no router port map (UPnP "no router found") |
| Debrid streaming (AllDebrid, TorBox) | UNTESTED for playback | sign-in PROVEN, cached-link playback not reported |
| Google Drive playback | UNTESTED | |
| Resume points, Continue Watching, Up Next, Still watching | UNTESTED | |
| Player controls (desktop layout), seek bar, back, 10 s skips | PROVEN layout | |
| Gear icon (Video settings) | UNTESTED | tester could not find it in #105; layout puts it left of the speed icon; `trail` logs "player controls visible ... 7124" |
| Video settings sheet (F8), Saturation | PROVEN opens, saturation steps | #105; the +/- steppers with Left/Right fixed in BUILT (ISSUE-WIN-90) |
| Audio and Subtitle sheets (board 9) from the player buttons | BUILT | #118/#119 route the buttons to them; Download and apply = the app's own subtitle download |
| Playback speed sheet | UNTESTED | phone sheet, no Windows board |
| Subtitle delay, audio delay, volume slider in the new sheets | BUILT | |
| Hardware decoding of H.264/HEVC | UNTESTED | |
| Volume bar fades after muting | BUILT | ISSUE-WIN-90 |

### Downloads and the library
| Item | Status | Notes |
|---|---|---|
| **Own downloads** (search, quality card, queue, Drive upload) | UNTESTED | no download attempt has ever been in a PC log; the log will show "windows download: own route ..." |
| Download from the movie page, from the get-it card, from the context menu | UNTESTED | guarded Windows route in `ios_watch_dialog.windows_download` |
| Elementum's own downloads | UNTESTED | |
| Download queue / history / problems pages | UNTESTED | |
| Convert / prepare downloads (ffmpeg) | NO | DEC-WIN-003 says unsupported; DEC-WIN-004 allows bundling ffmpeg later, not done |
| AI Upscale | NO | removed from the Windows rows (capability `preparation_conversion`) |
| Downloaded library refresh when a download finishes | BUILT | library watch started on Windows (ISSUE-WIN-96) |
| Poster art for downloaded titles | BUILT | needs a TMDb key; log "TMDb key found|missing" |
| Notifications when the app is closed | NO | |

### Accounts, providers, profiles
| Item | Status | Notes |
|---|---|---|
| Accounts page (board) | PROVEN | |
| AllDebrid sign-in sheet; Backspace stays on Accounts | PROVEN | ISSUE-WIN-70 |
| Trakt sign-in sheet; Backspace | BROKEN | lands on Settings (the sheet is script.trakt's own dialog); needs a log around the key press |
| TorBox, TMDb, Google Drive sign-in | UNTESTED end to end | sheets built; Drive account rows and "Save downloads to" untested |
| Providers page (tiles, rows, Check all) | PROVEN | list scrolling BROKEN (stops at row 2); "TO" initials white on white BROKEN |
| Provider detail page | BUILT | centred column; #96 PASS for layout |
| Profiles page | PROVEN | "Add Profile" opens Kodi's old form |
| Profile settings form (board 7) | NO restyle | Kodi's own dialog code; flat card only |
| Setup checklist sheet | PROVEN | |

### Settings and Kodi's own windows
| Item | Status | Notes |
|---|---|---|
| Settings home, Tools and help | PROVEN | |
| Player, System, Skin, Interface, Media, Services settings (black page, one card, switches) | BUILT | ISSUE-WIN-87; rig only |
| Small dialogs (Yes/No, OK, progress) with buttons under the text | BUILT | no red destructive button (Kodi gives no hint) |
| Add-on settings dialog (board 8) | BUILT as flat card only | chips layout not built |
| Add-on information (board 10) | NOT BUILT | crashed the Linux rig while loading; check with a real add-on on the PC |
| Add-ons window | PROVEN lists, sub-folders, Back | root rows and update count BUILT |
| File manager, Event log, Information | BUILT | File manager PASS #96; Event log and Information chips unseen |
| Keyboard dialog (PC keyboard typing) | PROVEN | |

### AirPlay and casting
| Item | Status | Notes |
|---|---|---|
| **AirPlay sending** (Play on TV, like the phone) | NO natively | Kodi has no AirPlay sender; spike BUILT: Tools > "AirPlay test" (pyatv for Kodi's Python 3.11 and 3.8). First PC try failed with an ImportError (wrong Python version packed); fixed in #118, retest needs an AirPlay TV on the same network |
| AirPlay receiving (iPhone sends to Kodi) | UNTESTED | Kodi's own Services > AirPlay; needs Bonjour and a firewall allowance |
| Chromecast / Google Cast / DLNA sending | NO | not started |

### Diagnostics and tooling
| Item | Status | Notes |
|---|---|---|
| Diagnostic log export, build and commit in the log | PROVEN | |
| `trail` log (window and focus changes), genre, exit, show page, pointer nudge lines | BUILT | |
| Debug logging | off | the tester can switch it on if a plugin call must be seen |

## Open work, in the owner's order
1. **Instant launch**: find what Kodi does between loading Home and starting its first plugin (about 1.6 s), then load rows in parallel and refresh visible rows first.
2. **Show pages** retest (#119) with the new skin-build timing; **right click, wheel and Up** retest.
3. **Downloads**: run one on the PC and read the "windows download" lines; then Elementum/P2P and debrid playback tests.
4. **Playback speed for Drive titles and AV1**: install the AV1 extension; decide whether to prefer H.264 on the PC.
5. **AirPlay sending**: retest the spike; if it works, mockup of Play on TV for Windows, then build it with the phone's converter.
6. **Genre tiles** (5 genres) and why the live lookup never returns; **Providers list** scroll; **Trakt Backspace**; **header clicks**.
7. Boards not matched: Profile settings form, Add-on information, red destructive button, 68 px rows, Favourites desktop page.

## Test lists
The last full lists are in the conversation history and in `from-pc.md`. For a new package the minimum pass is: first launch and Skip; Home mouse and wheel and Up; right click on a poster that is not highlighted; open a show from Home and from Search; play a title and open the Audio and Subtitles sheets; press Download once; open Downloaded Movies and wait a minute; Search with the pointer left on a poster; close Kodi and time it; Tools > AirPlay test if an AirPlay TV is on the network.

## Rules that keep biting
- Run `cd scripts; for t in test_windows_*.py; do python3 -B $t; done` before every push. The package probe also runs the real install, which the unit tests do not. No `__pycache__` in the tree (the package audit rejects it).
- Dispatching a package cancels one that is still running.
- Never put private data in Git or chat. Never merge, release or sign without the owner.

## PC test results, package #119 (tester, owner's PC, live section; copy this over docs/WINDOWS-STATUS.md)

Updated while testing. PROVEN = seen on this PC. Details per test are in from-pc.md. Sections A to K run (L needs an AirPlay TV, M partly).

| Area | Status | What was seen on #119 |
|---|---|---|
| Install / start (T002, T005, T006) | PROVEN | "Installed build: 119"; cover then Set up sheet about 55 s after first launch; Skip then Home with hero within about 14 s |
| Hover rim follows pointer (T019, T043) | PROVEN | works with small pointer steps; big single jumps left the rim behind (T020, maybe tool-made) |
| Click a poster opens its page (T021) | PROVEN, slow | cold first show page took 32 s; later ones 15 to 20 s |
| Rightmost partly visible poster (T022) | BROKEN | click opens the highlighted neighbour (The Witcher), not the poster under the pointer |
| Right click menus (T023-T025) | PROVEN | menu opens for the poster under the pointer, also when not highlighted; empty space does nothing |
| Wheel on Home (T026-T029) | PROVEN | scrolls rows, never selects a tab pill, stops cleanly top and bottom, no wrap (T031, T032) |
| Home key (T033) | BROKEN | does not jump to top |
| Tab pills, gear, Search (T030, T035, T036) | PROVEN | all five pills 5/5; gear 10/10; Search 5/5 |
| Search (T041-T048, T050, T052) | PROVEN | results in about 3 s, full in about 7 s; filter pill works; Esc leaves to Home; no-results text after about 15 s; accents not proven (tool limit) |
| Wheel on genre list and genre tiles (T051) | BROKEN | no movement after 30 ticks (list had focus 53 in the log) |
| Movie page (T054, T056, T059, T061, T063) | PROVEN | opens from hero Info; favourite toggles; More Like This opens the get-it card; Back returns to Movies |
| Trailer (T057) | BROKEN | asks to download the YouTube add-on; package lacks it (rebuild) |
| Movie page wheel (N3) | SLOW | about 40 ticks for two rows |
| Show page opens, chips, episodes (T064, T068) | PROVEN | NCIS episodes in 20 s; Season 3 chip switches list. Page jumps to a season view by itself on a cold open |
| Show page wheel (T073) | PROVEN | moves the episode row by row, never selects a chip |
| Episode right click (T071) | PROVEN | full menu shown |
| Mark as watched (T072) | NOT PROVEN | no visible change after choosing it |
| Back from a show page (T075) | BROKEN | first Back lands on the raw "TMDb Helper" menu, second returns (Lucifer, Witcher, Avatar) |
| Debrid playback (T077, T079, T098) | PROVEN, slow start | Clayface 4K HEVC: Enter on 4K to first frame about 18 s; hardware decoding (d3d11va, Intel Iris Xe) |
| Drive playback (T080) | PROVEN | Ava: click to video about 5 s, no buffering |
| Player controls (T082-T084, T087, T088, T090, T091) | PROVEN | seek click, 10 s skip, Space, hide/show, gear, Audio and Subtitle sheets open |
| Mute / wheel volume (T085, T086) | NOT PROVEN | nothing visible changed |
| Video settings steppers (T089) | BROKEN | Saturation only; key steps display late and unevenly |
| Subtitles Download and apply (T092) | BROKEN | nothing happened in 12 s |
| Back from fullscreen video (T097) | BROKEN | leaves video playing in the background (NEW-back-keeps-playing) |
| Mouse clicks on sheet/card buttons (N4) | BROKEN | quality tiles, Download and apply, card Download do not take mouse clicks; keyboard works; card rim does not redraw while "Finding sources" spins |
| Download from Operation Kabul card (T100-T102) | PROVEN (queued) | keyboard: queued 720p in 17 s; Notifications and Library status show "AllDebrid is fetching it" |
| Downloaded Movies posters (T109) | BROKEN (partial) | only some Drive titles show posters |
| Providers (T129, T130) | wheel BROKEN, rest PROVEN | wheel/Down do not scroll past row 1; Check all and detail page work |
| Accounts (T123) | PROVEN | AllDebrid, Drive signed in; Trakt not |
| Settings/Tools pages (T143, T149, T151-T154) | PROVEN | Tools, Add-ons, add-on info (no crash), event log, information chips |
| AirPlay test (T157) | BROKEN | ImportError DLL load failed while importing _cache (rebuild) |
| Elementum daemon (T116) | PROVEN | starts, jsonrpc up |
| Crash (NEW) | BROKEN | kodi.exe 0xc0000409 once, 25 s after Back on a loading show page |

## PC bugs and hot fixes for the coder (package #119, tester, 2026-12-12)
Details, log lines and diffs are in `from-pc.md` (same branch). Nothing here was pushed to a code branch; the diffs are for the coder to apply and rebuild.

### Hot fixes that WORKED on the installed copy (apply to the repo)
| # | Test | Fix | File (repo path) | Result |
|---|---|---|---|---|
| 1 | T097 Back keeps video playing in the background | in `<FullscreenVideo>` add `<backspace>Stop</backspace>` and `<escape>Stop</escape>` | `migration/windows/keymaps/desktop.xml` | PASS: Backspace stops the video and returns to the page. Dialogs (Subtitle sheet) still take Back first. |
| 2 | T033 Home key does nothing | in `<Home>` change `<home>SetFocus(101)</home>` to `SetFocus(4001)` | `migration/windows/keymaps/desktop.xml` | PASS on the Home tab only. Movies/TV tabs still do nothing (hero buttons are 14001 / 24001; a keymap takes one action). Needs a skin-side fix per tab. |

### Hot fixes tried and NOT fixed (reverted)
- **Show page opening time:** switching off the 45 s rows probe did not help. Running Man: seasons 8.3 s, then the 200-episode season folder 19.7 s (TMDb Helper builds it). Idea: cache season-1 episodes after first open, or ask for the first ~30 episodes first.
- **T129 Providers page does not scroll (Down, Up, Return, wheel do nothing; only Back works):** tried calling `xbmcgui.WindowXMLDialog.onAction(self, action)` for non-Back keys in `service.kodi.ios.bootstrap/providers_page.py` (shared iPhone file) -> no change, reverted. Log shows focus stays on row 1 (control 9611). Theory: the dialog gets key actions but navigation is not handled; compare with Settings, whose list scrolls. Not solved.

### Open bugs (need a code change or a rebuild)
- T022 RESOLVED (PASS on recheck): rightmost poster opens the right title; the earlier fail was the chat window covering Kodi's right edge.
- Low: after a card closes (focus "-") mouse hover/click on posters does nothing until a key press restores focus to a row.
- T051 wheel does nothing on the genre list and tiles page.
- T075 / N1 first Back from a show page lands on the raw TMDb Helper menu (log: folder changed to the plugin root after the watcher's `Container.Update(...,replace)`).
- T020 / T072 not proven.
- T089 saturation steps uneven and late; T092 nothing happened.
- T102 download shows "AllDebrid is fetching it" for 10+ minutes with no percent or bar.
- T109 only some Downloaded Movies posters show.
- T157 AirPlay: ImportError DLL load failed while importing `_cache` (ISSUE-WIN-98), needs a rebuild.
- T057 YouTube add-on missing, trailers do not play, needs a rebuild.
- T169 one crash (kodi.exe 0xc0000409 in ucrtbase) about 25 s after two Backspaces on a loading show page, during TMDb Helper sync; not reproduced.
- N3 slow wheel on movie pages; card rim does not redraw while "Finding sources" spins (focus does move, see log). N4 (mouse clicks on cards/sheets) is CLOSED: not a bug, it was the tester's click tool and the chat window covering Kodi's top-right corner.
- Audio sheet ignores Backspace/Esc (only its X closes it); Subtitle sheet closes.
- Keyboard and clicks are often applied 3 to 10 s late while Kodi is busy (Drive copy, TMDb sync); (the gear ignoring clicks was the chat window covering it, not a bug).
- Download via the Continue Watching card menu: "This item has no TMDb id, so Elementum cannot look it up."
- Not run: T008 to T018 (relaunch/close timing), T065/T066, T093, T103 to T108 (download cancel/pause/etc.).

- T103 to T108 FAIL: the download detail sheet (Library status > tap a working download) is laid out for a 2090-high phone screen, so its Pause/Cancel capsules (top=1932 / 1771 in `IOSLibraryItem.xml`) are below the 1080-high Windows screen and can't be seen. Needs a desktop layout (generated by `library_page.item_sheet`, shared iPhone code). Other generated sheets with the same ids (IOSLibraryFiles, IOSLibraryFreeUp, IOSLibrarySelect, IOSQueueList, IOSDownloadProblems, IOSUpscale) should be checked too.

### Added 18:25 (tester): hot fix 5 and the converter
- HOT FIX 5 WORKED: Drive posters are fetched in the background (service.kodi.ios.bootstrap/service.py, new `library_art_prefetch`), so no grey boxes; log "Library posters fetched ahead: 2 asked, 2 stored, 0.6 s". Diff in from-pc.md (shared iPhone file, coder to apply).
- NEEDS A WINDOWS CONVERTER (rebuild): Drive titles that are MKV (or MP4 with the index at the end) take 30 to 40 s to open every time (59 range reads across the whole file); only a plain MP4 with the index at the FRONT opens in about 5 s (Ava); the phone-converted fragmented MP4s (Lanterns ep 2 to 8) also take about 32 s (53 range reads), so a Windows converter must write front-moov, non-fragmented MP4, not the phone format. The converter that fixes this is a native iPhone library (`kodi_airplay_prepare*`), absent on Windows, so nothing is converted here ("0 converting"). Plan in from-pc.md: ffmpeg.exe remux (`-c copy -movflags +faststart`) behind the same `Native` interface.
- Uploads are NOT the cause of slow opens: they already pause while a video opens.


(See NEXT-ROUND.md on this branch for the full list of what to do next, written 2026-12-12 after build #119.)

## PC build #122: hot fixes to make permanent (tester, 2026-12-12 evening)
All were applied to the installed copy of #122 and verified on the PC. A new build overwrites them, so each needs the repo change. Details, diffs and logs are in from-pc.md (headings "bottom-row", "show-page speed", "precompile", "AUDIO / SUBTITLE SHEETS", "download").

| # | Problem seen | Installed file changed | Fix to put in the repo | Verified |
|---|---|---|---|---|
| 1 | Home/Movies/TV: mouse dead on the row second from the bottom when scrolled to the end | skin `Home.xml`: all 37 row wrapper groups | each wrapper 24 px shorter (494 to 470, 366 to 342) so the last two rows plus the 20 px gap fit the 960 column; in `migration/windows/ui/home.py` use `ROW_GAP + height - 24` | real pointer: upper row 5009/15011/25010, last row 5010/15012/25011 |
| 2 | Audio and Subtitle sheets need 3 Back presses, 4th leaves the picture, 5th stops the video | skin `VideoOSD.xml`, buttons 7122 and 7123 | each has 3 `<onclick>` running the same `RunScript(service.kodi.windows.bootstrap,audiosettings or subtitlesettings)` (2 conditional copies plus the plain one): delete the 2 conditional copies (fix the generator that adds them). One Enter opened 3 stacked sheets | fresh start, video playing: sheet opens once, one Backspace or Esc closes it, video keeps playing |
| 3 | Show page 7 to 15 s for big shows (Running Man, 830 episodes) | `service.kodi.windows.bootstrap/show_watch.py` | `WAIT = 3.0` to `20.0` (3 s made the show be fetched twice) | Running Man 15 s to 7.5 s |
| 4 | Every TMDb Helper call recompiled its Python (Kodi never writes .pyc): 1.8 to 7 s per call | `service.kodi.windows.bootstrap/service.py` | add a thread in `settle()` that runs `compileall` for `plugin.video.themoviedb.helper` and `script.module.*`, log `Kodi Windows precompile: N add-ons compiled in S s` (or ship the `__pycache__` in the build) | calls 0.5 s |
| 5 | Show pages still 2 to 5 s cold | `plugin.video.themoviedb.helper/resources/plugin.py` plus new `showcache.py` | saved-listing prototype in `hotfix-pack/showcache/` (HANDOFF.md lists the gaps: watched state, cold first open, stale after sign-in) | real click on Home poster 0.6 s |
| 6 | (optional) track_pages.py `onAction` | `service.kodi.windows.bootstrap/track_pages.py` | I added action ids 13 and 110 to the close list and a log line `Kodi Windows track sheet: action N`. Not needed once fix 2 is in; drop both | n/a |

Open bugs found on #122 that I could NOT fix with a hot fix (need code):
- Subtitles: "Download and apply" does nothing on a fresh profile: log `tracks: search ... via ` (empty source list), `auto: nothing found`. It needs a free SubDL or OpenSubtitles key in `addon_data/service.kodi.ios.bootstrap/subtitle-keys.json`, and the sheet stays silent. Ask: show "Add a subtitle key first" (or open the key page). Not proven on the PC: downloading a subtitle, or switching an embedded subtitle stream (the test file had none).
- "Playback failed" box appears after every queued download (`Playlist Player: skipping unplayable item ... info=play&tmdb_type=movie`): the app tries to play the title it just queued.
- Download sheet: "Started" shows the current time each time it is opened; the Cancel confirm text is cut off ("What has been copied so far is").
- Library status page: the job stays on "AllDebrid is fetching it" at 0% for 12+ minutes when the quality is not cached (SD); no timeout or hint.
- Drive upload speed on this connection about 0.6 MB/s (1.7 GB takes about 45 min), so converter and Delete are not yet tested.
- Export diagnostic log: the Windows user name is in 199 lines as part of C:\Users\<name>\ paths; mask it.
- Keyboard: no key path from the hero row up to the top pills (Up on the hero does nothing; Home key goes to the hero).
- `show warm:` log lines never appear; listing cache logs "0 copies made or refreshed, 2 failed (Invalid params)" at each launch.
- Debug and test tools I used are in the tester's scratch folder only, nothing private was committed.

### Added 22:25 (tester, #122): more hot fixes and speed numbers
- Hot fix 7 (service.py `settle()`, new thread `kodi-windows-show-warm`): show_warm never ran on the PC (it only runs after the listing cache makes copies, which logs "0 copies"). It now reads the first 5 items of Home rows 5004 to 5013 (`DBType == tvshow`, `Property(tmdb_id)`), every 10 min, only with Home on top and no video, up to 12 shows, with `properties: [season, episode]` in its Files.GetDirectory call (without it season 1 is never found: "(0 episodes)"). Diff in `hotfix-pack/showcache/service-warm-shows.diff`. Result: warmed show opens 0.6 to 0.7 s; not warmed 2 to 3 s.
- Speed on #122 (PC): Search results 1.7 s list fetch, whole grid with posters at 4 s, no grey boxes; episode list 0.87 s; Enter on an episode to the Stream/Download sheet 1.65 s; quality sheet 0.85 s later but its rows are not ready for 1 to 2 s (an early Enter does nothing); quality tap to picture about 6 s (movie, uncached 13 s); Close (X) to `Application stopped` 8 s, process gone 12.7 s.
- Open: Breaking Bad page header says "0 Seasons"; Exit card PASS (Backspace, Esc, Cancel all close it); uploads pause while a video plays (by design?) and resume after; Drive upload at 0.6 MB/s means a 1.7 GB copy takes about 45 min on this link.
