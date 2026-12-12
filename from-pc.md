RESULTS: build #102 (commit eca7768), CI run 49019932538, zip hash matched. Clean install (new empty folder and profile) for item 4; second launch for the rest. Signed out at start; the owner signed in to AllDebrid and Drive on this install during the run.

## Closing / launch (items 1-4)
1. FAIL. Close took ~30 s (close request 12:23:31.9, process gone ~12:24:01). Log: "Application stopped" at 12:23:41.4 (~9 s) but the process stayed until the 20 s exit guard finished; no "did not stop" lines. kodi.exe not alive afterwards.
2. Second launch 12:24:13.4: Home skin loaded ~+2.6 s, black Home with a row heading at ~+9 s, hero visible ~+12 s (hero listing served 12:24:20.8 = +7.4 s), first row asked +7.9 s, last (14th) listing served 12:24:59 = +45 s.
   Log lines: 12:24:22.681 service entered | 12:24:27.659 set-up files checked in 4.75 s | 12:24:28.125 workers started 5.44 s after the service entered | exit guard (launch 1, after quit): 12:23:36.475 "armed (20 s)".
3. NOT TESTED. First screenshot at ~+4 s showed the desktop (Kodi not yet visible), next at ~+9 s showed Home with an empty hero area; I did not see "Find something to watch" but could not look at 2-3 s.
4. NOT SEEN. My first screenshot came ~25 s after launch, Home was already complete. Log: first-run checklist page at 12:20:32 (+35 s). Needs another clean install watched from second 1.

## Search (5-8)
5. NOT TESTED (Esc in the keyboard).
6. PASS. "ava" typed fast right after opening, all three letters kept.
7. PARTIAL. Genre tiles had colour gradients and NO pictures at ~+65 s on the second launch (opened Search 12:25). Not re-checked later.
8. FAIL. Results stayed put 30+ s. Clicking a result flipped the page back to genre tiles with a spinner for ~14 s before the get-it card opened (card still opened).
Also: first search "ava" took ~25 s (Enter 12:25:25 to results ~12:25:57), within ~100 s of launch.

## Settings windows (9-11, 18, 22)
9. PASS. Media, Player, System, Skin, Interface, Services: category chips on top, one wide column. Profiles is its own page; the Master user row gave no visible response when clicked (unclear if intended).
10, 11. NOT TESTED (no video played; no debrid copy tested for playback).
18. Favourites text size looks sensible; row height vs board not judged.
22. PASS. Icons on System, Services, Tools and help, Google Drive, Favourites, Check for updates, How it works, Add-ons, File manager, Event log, Export diagnostic log, Information.

## Pages (12-17, 19-21)
12. PARTIAL. My add-ons fills; "Available updates" dot shows 10; Back from the list went one level up per press (list -> categories -> root), not closed in one press. "Kodi folder" text NOT SEEN: Install from zip only showed "installation from unknown sources is disabled" (OK works).
13. PASS. Both panes have rows; highlight only in the focused pane.
14. PASS. Event log is one wide list; Information "Privacy policy" chip not clipped.
15. PARTIAL. Check all works (Checking N of 20, Torrentio "Working, 28 sources"). Could not scroll to the 10th/11th rows (wheel and Down keys did not move the list), NOT TESTED.
16. PASS. "TO" circle mid-grey with white letters, readable; no square stubs beside "Use for streaming".
17. PARTIAL. Drive account row opens (account page). Profiles Master user row: no visible response.
19. PASS. "Kodi Downloads on Google Drive..." line sits under the title.
20. PASS. Trakt sign-in sheet: rounded buttons and code box, code shown at once.
21. FAIL. Backspace on the Trakt sheet closed the sheet AND Accounts (landed on Settings). Also the page behind the sheet was Settings, not Accounts. (AllDebrid sheet not tested, it was already signed in.)

## Playing / downloading (23-25)
23. PASS. Download no longer freezes Kodi. Card -> our own quality sheet ("Tap a quality to download", sizes) -> 720p -> back to results; log "download result=queued quality=720p took=21.5s" (12:27:24). Library status then showed "Uploading to Google Drive, 3.8 MB/s". Takes ~14 s from Download to the tiles.
24, 25. NOT TESTED (no playback or episode menu on this run).

## Toasts / diagnostics (26-27)
26. NOT SEEN. No banner in my screenshots, but none taken in the first ~10 s.
27. FAIL. Every diagnostic line still says "build":"unknown","commit":"unknown" (235 lines).

## Other seen
- Search/header clicks: Search tab opened on first click this run.
- Google Drive and AllDebrid show as signed in after the owner signed in; Trakt "Sign in" opens its sheet over Settings.

## Addendum (build #102, later in the run)
- BUG, STILL OPEN: Library > Downloaded Movies shows NO metadata. Every card is a plain grey tile with only the title text: no poster, no year, no rating, no plot. Seen at every look (12:29, 12:36, after playback, ~15 s each, never a full minute). Titles are right (Ava, Avengers Infinity War, Buddy, Fall, Home Alone, Inception, Interstellar...). Log: no "Kodi iOS Library details:" or "refresh unavailable" lines, only "Library: movie page in 1.20 s" (12:36:03); drive-library-art.json exists with 1 entry; TMDb Helper's own API key setting is empty.
- PASS: mouse wheel in a video changes volume and shows the volume bar (98 shown); picture fills the width (small 1280x534 file).
- PASS: F8 video settings is one centred column, no side "Close" panel (the "Video stream" value is clipped at the left).
- Gear icon: the Picture button shows a gear. It opens the small Picture panel (Saturation, "All videos"), not full video settings. The panel closes by itself when playback stops. After stopping, a bare "Kodi iOS Watch Options" page with a spinner shows for ~10 s before the library returns.
- Genre pictures: tiles stayed coloured gradients with no pictures at +57 s and still ~13 min after the second launch; there is no genre_photos folder.
- Esc in the Search keyboard: no keyboard dialog opens (Return on the box moves focus to a genre tile), so nothing to cancel.

## Addendum 2 (build #102): clean first launch watched on screen (items 3, 4, 7, 26) and other checks
Setup note: my first "clean" attempt was invalid (I deleted the shipped portable_data, so Kodi started on stock Estuary with a "Magneto Module" toast; ignore it). Redone with the zip's own portable_data restored. Launch 12:51:33.2, exact clean first launch.
- Item 4: PARTIAL / FAIL. 
  - +2..+22 s: "Getting Kodi ready" cover with progress (Preparing 0%, Checking app files 10%, Setting up add-ons 31..41%, Loading your first rows ~46%). PASS.
  - ~+22 s (12:51:55): "Set up Kodi" sheet (Google Drive, Streaming, Trakt, Notifications; Start with Google Drive; Skip for now). Never an empty Home before it. PASS.
  - Pressed "Skip for now" at 12:52:24.9: the cover came back ("Loading posters and details 81%") for ~13 s, then SCREEN WENT FULLY BLACK and stayed black for over 2 minutes (to 12:54:40+). Mouse move, click, Down and Home keys changed nothing. Kodi is running, in front, "Responding". Log at 12:52:38.570: "Kodi Windows first launch: skin reloaded behind the screen once the sheet was closed" then win_rows/win_art, then only rows probe / update check HTTPError / listing cache (28 copies, 2 failed). No "home state" lines after the skip. So after Skip the hero and rows are NOT there. FAIL.
  - A skin reload also happened before the sheet: "skin includes: views and shortcuts built in 19.6 s, skin reloaded once" (12:51:59.6).
- Item 26 toasts: in the first, invalid run a "Magneto Module" banner showed within seconds of launch ("...Settings.xml. Old settings.xml fil..."). Not seen in the valid run (cover on top of it).
- Item 7 genre pictures: not reachable (black screen).
- Item 3: not seen (no "Find something to watch" because Home never showed).
- Close time again: 25.4 s, 24.6 s, 26.8 s (three more closes, all over 20 s).
- Item 25: PASS. Season chips stay dark with the episode menu open (right-click an episode: menu to the right of the row).
- Item 15 (10th/11th provider rows): still NOT TESTED, could not scroll to them.

## CORRECTION (build #102): the black screen after "Skip for now" was MY mistake, retract it
The earlier black screen happened on a folder where I had deleted and re-extracted portable_data by hand. I then did a fully fresh install (old test folders deleted, new empty folder, plain unzip of the same zip, hash already verified). Launch 12:58:05.6:
- ~+9 s: brief EMPTY Home (tab bar over a black page) for a moment, then the "Getting Kodi ready" cover (Setting up add-ons ~34%). Item 4 says never an empty Home: small FAIL (a flash).
- ~+22 s: "Set up Kodi" sheet. Log: service entered 12:58:11.8, set-up files checked 2.08 s, workers started 2.62 s after, skin includes built 7.3 s "skin reloaded once" 12:58:23.4, first-run checklist page 12:58:27.4.
- "Skip for now" pressed 12:58:34.4: Home with the hero and the Netflix Originals row was showing within 8 s (log 12:58:35.3 "first launch: skin reloaded behind the screen once the sheet was closed"). PASS, no black screen.
- No "Magneto Module" toast in this clean launch (0 log hits, none on screen).
- Item 4 therefore: cover PASS, sheet PASS, after Skip hero+rows PASS; the only miss is the short empty-Home flash at ~+9 s, before the cover.

## Item 15 update (build #102, fresh install): PASS
Tapping the 10th provider (Pirate Bay, first row under "Sites") and the 11th (Bitsearch) opens each provider's detail page ("Not checked", Covers Movies and TV, Use for streaming on, Check this provider). Neither tap started a check. "Check all" also works (earlier). Note: the Providers list does not scroll with the mouse wheel or the Down key (it stays on the first rows); only Page Down moves it, so keyboard users cannot reach rows 6+ by arrowing down.

## Item 7 update (build #102, FRESH install, launch 12:58:05): FAIL
Search first opened 13:02:09 (~4 min after launch) and again 13:02:42 (~4.6 min): all 15 genre tiles are coloured gradients, NO pictures. No genre_photos folder exists in service.kodi.windows.bootstrap (it holds only capabilities.json, parent_rows.json, runtime.lock, skin_includes.json, skin_seed.json, startup.json, tmdb-context-r1, workers.json). No log line mentions genre pictures. Same as the earlier used install (still gradients ~13 min in). So the pictures neither appear within ~20 s nor later on this PC.
