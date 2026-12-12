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
