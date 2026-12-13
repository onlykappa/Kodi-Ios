# NEXT ROUND: everything that needs doing (PC tester, build #119, 2026-12-12)
Judged only on what was seen on the PC. "Not proven" = not seen working. Private data (logs, ids, tokens, screenshots) is not in Git.

## A. Coder: fixes that need a rebuild (most important first)
1. WINDOWS CONVERTER (titles open in 30+ s). Opening a Drive title takes about 32 s for an MKV and also for the phone-converted fragmented MP4 (Lanterns ep 1 and ep 3: 53 to 59 range reads across the whole file, then the picture). A plain MP4 with the index at the front (Ava) opens in about 5 s with one read. The converter is a native iPhone library (`kodi_airplay_prepare*`); none exists on Windows, so nothing is converted ("0 converting"). Build a Windows converter with the same interface as `prepare_downloads.Native` (probe, convert_to, verify) that writes a plain, non-fragmented MP4 with the moov box at the FRONT (ffmpeg `-c copy -movflags +faststart`), run while the file is copied AllDebrid -> Drive. Do NOT copy the iPhone output format. Existing phone-converted episodes need re-writing too (`fast_open.inspect` tells front_moov from fragmented).
2. DOWNLOAD DETAIL SHEET / TRANSFERS / other generated sheets are laid out for a 2090 px phone screen; on the 1080p window the Pause, Cancel and Delete buttons are off-screen (ids 9200 to 9203, top 1771/1932) and the Transfers page cuts off at the bottom. So a download cannot be cancelled, paused or deleted from the screen (T103 to T108, T112). Make these sheets size to the window (Windows branch of `library_page.item_sheet`, `transfers_page`). A test click on a quality tile queued a 720p download that could not be cancelled from the UI.
3. Shared-file change described in from-pc.md (HOT FIX 5, with diff): background poster prefetch (`library_art_prefetch` in `service.kodi.ios.bootstrap/service.py`) so Library posters (grey boxes) are fetched as soon as a title is in the Drive list, not only while the page is open. Worked on this PC: "Library posters fetched ahead: 2 asked, 2 stored, 0.6 s".
4. Exit behaviour: the Exit card "Close" hides the window but kodi.exe keeps running for minutes (services, Library refresh); no way back except starting kodi.exe again (T015). Closing like the X took 17.3 s to exit (target 15 s, T014). Decide: make Close really exit, or say on the card that it keeps running in the background and add a tray icon / way to reopen.
5. Export diagnostic log (T018): dialog text says "On My iPhone -> Kodi -> Kodi Logs" on a PC; it saves into the install folder; the OK dialog vanished after about 6 s. The saved file has 28 lines with the words token/api_key/access_token: check they are redacted.
6. Google Drive add-on shows "1.6.8 Update available" (T150 area).
7. Providers page (T129): Up/Down/Return/wheel do nothing, only Back works. A base-class `onAction` call did not help. Cause unknown.
8. Show page timing (T075 area): big shows are slow because TMDb Helper builds large season lists (Running Man: seasons 8.3 s, then a 200-episode season 19.7 s). Disabling the rows probe did not help.
9. Home key (T033): fixed on the Home tab by hot fix (SetFocus(4001)); Movies and TV tabs still do nothing (hero buttons 14001 and 24001). Needs a skin-side fix per tab.
10. Header buttons: first click often needs a hover first (tool quirk, not an app bug), and on the Search page the header pills ignored clicks until a key press (Search box keeps the keyboard).

## B. Hot fixes already made on the PC (apply in the repo; files under migration/windows)
- Hot fix 1 (T097): `keymaps/desktop.xml` FullscreenVideo: `<backspace>Stop</backspace>` and `<escape>Stop</escape>`. Back/Esc now stop the video and return to the page (retested).
- Hot fix 2 (T033): `keymaps/desktop.xml` Home: `<home>SetFocus(4001)</home>` (was 101). Works on the Home tab only.
- Diagnostic patch: `show_watch.py` timing log lines (keep or drop).
- NOT fixed after 3 tries: show page timing (T075), Providers scroll (T129).

## C. Failures still open (all tests that FAILED)
T051, T057, T075, T089, T092, T103, T104, T105, T106, T107, T108, T109 (Downloaded Movies posters only partly show), T112 (no on-screen Delete), T014, T015, T129, T157 (AirPlay native part fails to load, ISSUE-WIN-98), T169 (one crash).
Closed as NOT bugs: N4 (mouse clicks on cards, my hover problem), header gear/bell (the Claude chat window covered them), T022 (rechecked PASS).

## D. Not proven / partial (needs a retest, ideally by someone with the hardware or time)
T020, T039 (star favourite no visible change), T040 (hero never seen rotating in 15 min), T053, T056, T058 (wheel on the cast row and a click on a cast member did nothing), T067 (show from Search, Movies/TV, Favourites not done), T072, T085, T086, T117 (played through the app's own source, not an Elementum torrent), T119 (seek yes, pause no), T120, T128, T132, T137, T140, T142, T144, T152, T167, T168, T013 (F11 no visible change; resize not tried), T155 (search box only), T156 (one page only).

## E. Skipped: need things this PC does not have or must not change
T001, T003, T004, T007, T034, T037, T038, T055, T062, T065, T066, T069, T070, T074, T078, T081, T093, T096, T099, T124 to T126, T133, T134, T158 to T164, T165, T170 to T172 (no TV, second monitor, Trakt sign-in, and so on); T011 (needs offline), T012 (display scaling), T114 (disk full), T115 and T122 (real torrent / no-seeders title), T148 (dialog never came up).

## F. Passed this round (build #119)
T008, T009 (about 22 s to hero), T010 (about 25 s to all rows), T016, T017, T018, T049, T110, T111, T113, T116, T117 (see D), T118 (about 22 s tap to picture), T121, T135, T139, T141, T145, T146, T147 (No button), T150, T151, T022, T097 (after hot fix 1).

## G. Timings measured (for the speed work)
- Launch to Home skin about 10 s; hero about 22 s; all rows about 25 s.
- Drive library first refresh about 53 s after launch; page build 0.17 to 1.95 s.
- Start a Drive title: 32 to 40 s (see A1). Stream via the app's own source: about 22 s tap to picture (17 s of it finding the source).
- Closing like the X: 17.3 s.
- Uploads: already pause while a video opens and play slower while it plays; they are NOT the cause of slow opening.

## H. Housekeeping for the next tester
- The Odyssey 720p copy was cancelled with a back-end call (UI buttons off-screen). A half-uploaded temp file may be left in the owner's Drive: check and remove.
- Operation Kabul copy finished (T113).
- Kodi runs from "C:\Users\Balla\AppData\Local\Programs\Kodi Reimagined" with `kodi.exe -p`; it needs 75 to 90 s after launch before it is usable. UI often lags 3 to 25 s when busy: check the log line `Kodi Windows trail: window "X", focus N` to see what really happened. Hover the pointer in 2 or 3 small steps before a click.
- Hot-fixed files on this PC: keymaps (both copies), `show_watch.py` (diagnostic), `service.py` (poster prefetch, original saved). Never enter credentials; the owner signs in (AllDebrid and Drive are signed in, Trakt is not).
