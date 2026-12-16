# PC test results (Windows tester)

RESULTS: build #119 (commit 6606510)
Tested on the owner's PC (2880x1920, 200%). The owner had already INSTALLED the build with Kodi-Reimagined-Setup (to AppData\Local\Programs\Kodi Reimagined); I ran that copy with -p. One line per test. Nothing here is proven unless it says PASS.

## A. Install, start, exit
T001 SKIP: not done as written (no zip unzipped; the owner had already installed with the Setup exe). The installed kodi.exe did start.
T002 PASS: log says "Installed build: 119 | commit: ...".
T003 SKIP: installer was run by the owner before I started; I did not check the Start menu shortcut. Not proven.
T004 SKIP: not tested (no uninstall run).
T005 PASS: first launch shows "Getting Kodi ready" cover with progress, then the Set up sheet at about 55 s after launch (skin views took 16.0 s on first launch: "views and shortcuts built in 16.0 s, skin reloaded once").
T006 PASS: Skip for now (pressed 16:11:51) -> cover again, then Home with hero and Netflix Originals row within about 14 s. No empty Home.
T007 SKIP: needs the owner to sign in (Drive, AllDebrid/TorBox, Trakt).

## B. Mouse and keyboard on Home, Movies, TV
T019 PASS: hover rim follows the pointer when moved in small steps (Blue Eye Samurai > Lucifer).
T020 FAIL (not proven either way): after three big pointer jumps (one event each, 430>700>1000>570 px) the rim stayed on the first poster; 10 px steps followed. My tool moves in single jumps, so this may be tool-made; the rim sticks on the old poster until the pointer moves a little more (ISSUE-WIN-92/94 style).
T021 PASS: left click on Lucifer (cold, first show page of the session) opened its page, but only after 32 s of spinner (click 16:12:50, page 16:13:22); episodes were then empty and the watcher logged "show page: 8 seasons, the episode list is empty; the season folder returned 13 items in 6.9 s" then "opened the season as the page itself" (16:13:33). Episodes then showed; the page had jumped to a season view by itself.
T022 FAIL: clicking the rightmost, partly visible poster (BoJack, at the screen edge) opened The Witcher, the highlighted neighbour, not the poster under the pointer; the rim never moved onto it. Middle and first poster clicks not tried separately beyond Lucifer.
T023 PASS: right click on the poster under the pointer (Blue Eye Samurai) opens its menu (Choose default player, Add to library, Episodes, Add to favourites, Download).
T024 PASS: right click on a poster that was NOT highlighted (The Loud House) moved the rim to it and opened its menu beside it.
T025 PASS: right click on empty space does nothing.
T026 PASS: wheel scrolls rows down and up on Home (slow: about 1 row per 70-100 ticks).
T027 PASS: wheel never highlighted a tab pill.
T028 PASS: wheel at the top stays on the page (hero Play).
T029 PASS: wheel at the bottom stops cleanly on the last row (Max Originals) after 500+ ticks, no wrap.
T030 PASS: Home, Movies, TV, Library, Search pills all switch page on click.
T031 PASS: Down at the last row does not wrap (10 presses stay on Max Originals).
T032 PASS: Up from the first row reaches the hero Play; 6 more Up presses stay on the hero.
T033 FAIL: Home key did NOT jump to the top; pressed at the bottom row the page stayed on the bottom row. Esc/Backspace goes back fine (see T075 for the odd Back from a show page).
T034 SKIP: not tested yet.
T035 PASS: Settings gear click opened Settings 10 of 10 times.
T036 PASS: Search tab click opened Search 5 of 5 times (alternating with Home).
T037 SKIP: no touchpad on this rig.
T038 SKIP: a slim bar is at the right edge on Home; not checked that it follows the wheel.

## Extra findings so far
N1 (T075): Back from a show page lands first on a raw "TMDb Helper" menu (Movies, TV shows, People, Search), a second Back reaches Home. Seen on Lucifer and The Witcher.
N2 (T064/T066): first show page of a session is slow: 32 s (Lucifer); The Witcher, opened later, filled its episodes in under 20 s.

## C. Search
T041 PASS: opening Search puts the cursor in the box (blue ring, blinking cursor) with genre tiles below.
T042 PASS: "ava" + Enter showed results in about 3 s and a full set in about 7 s.
T043 PASS: rim follows the pointer across results.
T044 PASS: click on a movie result (Infrared Dreams) opens the Stream / Download / Cancel card; "Finding sources" spinner shown (not pressed Stream; needs the owner's accounts).
T045 PASS: click on a TV result (Avatar) opened the show page, episodes in about 15 s.
T046 PASS with note: Cancel returns to Search with text and results kept. From a show page it needs Back twice (first Back lands on the raw TMDb Helper menu, N1).
T047 PASS: Esc in the box leaves Search for Home.
T048 PASS: Movies filter pill narrows to movies only.
T049 SKIP: TV pill not pressed.
T050 PASS: Drama genre tile opened a poster list in under 6 s.
T051 FAIL: mouse wheel does nothing on the Drama list (30 ticks, no movement) and on the genre tiles page (20 ticks).
T052 PASS: nonsense search shows "No results for ..." after about 15 s; old results stay on screen for the first ~8 s with a faint "Searching" overlay.
T053 SKIP/PARTIAL: plain letters work ("amelie" finds Amelie). My tool could not type the accented letter (the box ignored it), so accents not proven.

## D. Movie page
T054 PASS: movie page (opened with hero Info on Avengers: Doomsday) shows logo, rating, genres, runtime, plot, studio, release, poster, then Starring / Crew / Collection / More Like This / Videos & Trailers rows. Note: clicking a poster on Movies opens the "How would you like to get it" card, not the page; the page opens from hero Info.
T055 SKIP: Play needs the owner's accounts and would start a stream; not pressed.
T056 PASS (partial): favourite star toggles (filled, then back). Watched and More (...) buttons not pressed.
T057 FAIL: clicking "Final Trailer" shows "Add-on required: YouTube. Would you like to download this add-on?" The package has no YouTube add-on, so no trailer can play. Needs a rebuild (bundle plugin.video.youtube); not a hot fix. I answered No.
T058 PASS (partial): cast/crew rows show; wheel scrolls the page down (but see N3). Cast member click not tried.
T059 PASS: More Like This row shows; click on Avengers: Infinity War opened the get-it card.
T060 SKIP: quality picker needs sources.
T061 PASS: "How would you like to get it" card (Stream / Download / Cancel) opens and Cancel closes it. "Finding sources..." spinner stays while it searches.
T062 SKIP: Download is covered in section G.
T063 PASS: Back from the movie page returns straight to the Movies page.
N3: wheel on the movie page is slow: 10 ticks moved nothing visible, about 40 ticks moved two rows.

## Reply to coder (log lines, build #119; times are log clock, no ids)
Drama list (T051): window "Videos", focus 53 at 16:21:57.5 (that is the list). The wheel was turned right after; the next trail line is 16:22:00.8 window "-" focus 5101 (that is after my Backspace to the genre page). No error lines for the wheel itself. So the list had focus 53 when the wheel did nothing.
Genre tiles page (T051): window "-", focus 5101 at 16:22:00.8, then focus 5100 at 16:22:05.0 and 5101 again at 16:22:13.9 (the wheel ticks there did not change focus).
Around opening a genre/show from search: "Control 51 in window 10025 has been asked to focus, but it can't" at 16:20:39.4 and 16:21:38.9, and "Control 9002 in window 10025 has been asked to focus, but it can't" at 16:21:42.9 (then focus "-" at 16:21:43.0).
Right-edge poster (T022) around 16:13: no pointer/trail line for the click itself; the trail shows window "Home", focus 5004 at 16:13:49.6 (rim position on Home), then "Control 51 in window 10025 ... can't focus" at 16:14:04.5 and Videos focus 50 at 16:14:14.4 (the Witcher page).
Home key (T033): done at the bottom row of Home just before 16:17; the trail has no line for it (no focus change logged); at 16:17:01 focus was 104 then 24001 (tab clicks).

## E. Show page
T064 PASS: NCIS (from Search) opened with Play Season 1, Download, season chips and episodes with thumbnails within 20 s of the click (16:27:43).
T065 SKIP: Naruto not tried yet.
T066 SKIP: Star Wars: Visions not tried yet.
T067 PASS (partial): from Search (Avatar, NCIS) and from Home (Lucifer, The Witcher); not from Movies/TV page or Favourites.
T068 PASS: Season 3 chip click turned it white and the list switched to season 3 episodes (Kill Ari, Mind Games) within 10 s. Chips with a menu not tried.
T069 SKIP: season sheet not tried.
T070 SKIP: Play needs owner accounts.
T071 PASS: right click on an episode opens a menu (Select player, Choose default player, Add to library, Play, Play next, Queue item, Details, Mark as watched, Add to favourites, Download, Choose source).
T072 FAIL (not proven): chose Mark as watched on episode 3; no tick or other visible change on the row within 4 s. Season-level and unwatched not tried.
T073 PASS: wheel moves the highlighted episode row by row (20 ticks = 3 rows down, 40 ticks up back); the Season 3 chip stayed selected.
T074 SKIP: not tried.
T075 FAIL: Back from a show page lands on the raw "TMDb Helper" menu first (Lucifer, The Witcher, Avatar); second Back returns.
T076 PASS: "show page state" line is in the log (also "opened the season as the page itself").

## Show page timing (hot-fix task, build #119, debug logging off)
MEASURED. No fix attempted that helps yet; one diagnostic patch below (logging only).

Probe: a temporary thread ran Files.GetDirectory on TMDb Helper's seasons and season-1 episodes routes about 75 s after launch, cold then warm, three shows:
- NCIS seasons 2.67 s cold / 2.01 s warm; episodes 2.24 / 1.89 s
- Lucifer seasons 1.59 / 2.03; episodes 1.42 / 2.12
- Witcher seasons 1.48 / 1.44; episodes 1.59 / 1.25
So warm is NOT faster than cold: every plugin listing costs about 1.5 to 2.5 s no matter what TMDb Helper has cached. That is the floor for any approach that calls the plugin (pre-warming TMDb Helper's cache would not help; only serving the listing from our own cache, like the Home rows served in 15 to 30 ms, would).

Real clicks (log clock):
1. Steady state (Kodi up about 4 min, Witcher): click 16:40:53.9 -> seasons list 16:40:56.8 (2.9 s) -> episodes appeared 2.67 s after the seasons (16:40:59.5). Total about 5.6 s. Two plugin calls in series (seasons, then season 1 episodes) = the floor above. The watcher recovery did not fire.
2. Cold, 40 s after launch (Lucifer): click 16:33:45.5 -> seasons 16:33:59.0 (13.5 s) -> episodes never filled by themselves; watcher recovery RPC took 19.2 s (16:34:21.4). Total about 36 s.
3. First click of the first session (Lucifer, 2.5 min after launch): click 16:12:50.5 -> page 16:13:22.9 (32 s) -> recovery RPC 6.9 s. 
Start-up contention is what makes 2 and 3 slow: in the same minutes TMDb Helper's own Trakt sync logs 5.8 s / 15.4 s ("SyncWatched get_response_sync watched movie ... sec", HTTP 401 from Trakt because no sign-in), the Home rows probe logs 2.2 to 17.4 s per call, Elementum is starting. At 4 min the same call costs 2 s. So: (a) plugin calls are serialized/slowed by TMDb Helper's own Trakt sync and our rows probe; (b) in the first minutes the list on the show page does not fill by itself.
Ideas, in the order I would try (NOT tried, need your call because they change shared behaviour): 1) hold the "rows probe" and the Trakt 401 sync back until the first show page has loaded (or skip the sync while Trakt is not signed in); 2) cache the seasons + season-1 episodes listings in the existing listing cache (copies served in 15 to 30 ms) for the shows in the hero and the first row, refreshed in the background (needs a patch to the loader, not a hot fix); 3) once the seasons listing is there, ask the season-1 folder at once instead of waiting 3 s (WAIT) and then recovering.

N1 (Back lands on raw TMDb Helper menu), log view (no debug, so builtins are not logged): after the watcher's "opened the season as the page itself" (Container.Update(...,replace)), the next lines are:
  16:20:54 Kodi iOS page: folder changed from "plugin.video.themoviedb.helper" to "plugin.video.themoviedb.helper season=1" (episodes)
  Back (16:21:00.5): folder changed from "plugin.video.themoviedb.helper season=1" to "plugin.video.themoviedb.helper" (-)
  i.e. the history entry under the season page is the plugin ROOT folder (the TMDb Helper menu with Movies, TV shows, People, Search), not Search/Home. The show page was opened as a folder of that plugin and its parent is the root.

NEW crash: Kodi (kodi.exe 21.3, faulting module ucrtbase.dll, exception 0xc0000409) crashed at 16:34:45, about 25 s after two Backspaces on the Lucifer page (Back was still spinning). The last log lines were TMDb Helper "SyncWatched ... 15.442 sec", an XFILE::CDirectory::GetDirectory error for a trakt_becauseyouwatched listing, and "Kodi Windows rows probe ... 5 items in 17.4s". No shutdown lines. Not reproduced yet. NEW-crash-back-on-slow-listing.

Diagnostic patch I left on the installed copy (log lines only, polls every 0.25 s instead of 1 s; safe to keep):
```diff
--- a/migration/windows/service.kodi.windows.bootstrap/show_watch.py
+++ b/migration/windows/service.kodi.windows.bootstrap/show_watch.py
@@ -35,7 +35,8 @@
         return json.loads(xbmc.executeJSONRPC(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params}))).get('result') or {}
 
     last_state = [0.0]
-    while not monitor.waitForAbort(1.0):
+    arrived = [False]
+    while not monitor.waitForAbort(0.25):
         try:
             # PC #105: this watcher never logged anything, so its test (the page's content being "seasons" from a service thread) was never true. It now looks at the two lists
             # by id, whichever container Kodi counts as the current one, and says what it sees every 10 s while a show page is open (counts and flags only).
@@ -47,10 +48,16 @@
                 episodes = 0        # the list has items but nothing shows them: the same as empty for the person looking
             if seasons <= 0:
                 state['since'] = None
+                arrived[0] = False
                 continue
             updating = xbmc.getCondVisibility('Container.IsUpdating')
             if state['since'] is None:
                 state['since'] = clock()
+                arrived[0] = False
+                log('Kodi Windows show page timing: seasons list appeared (%d seasons, %d episodes)' % (seasons, episodes))
+            if episodes > 0 and not arrived[0]:
+                arrived[0] = True
+                log('Kodi Windows show page timing: episodes appeared %.2f s after the seasons' % (clock() - state['since']))
             if clock() - last_state[0] >= 10:
                 last_state[0] = clock()
                 import re
```

## F. Playback (AllDebrid and Drive now signed in by the owner; Clayface, 4K HEVC, debrid)
T060 PASS: quality picker (4K best fit, 1080p, 720p, SD with sizes) appears about 3 s after Stream is pressed ("find total=73 took=1.5s", rank in the log).
T077 PASS: debrid title: Enter on 4K at 16:52:03, "play result=play took=12.0s", fullscreen video 16:52:21 = about 18 s to first frame. Slow compared to the iPhone but worked, no buffering seen.
T078 SKIP: no H.264 / AV1 file tried.
T079 PASS: video settings sheet shows "hevc, 3840x1396"; plays smoothly in screenshots.
T080 SKIP: no Drive title tried yet.
T081 SKIP: local file not tried yet.
T082 PASS (partial): click on the seek bar jumped to the middle (00:57:05). Arrow seeks not tried.
T083 PASS: the 10 s forward button moved the time on.
T084 PASS (partial): Space pauses (frame frozen 5 s) and resumes. F and Esc not tried.
T085 NOT PROVEN: wheel and M were pressed but the volume bar looked unchanged (full) in the screenshots and nothing showed on mute.
T086 NOT PROVEN (see T085).
T087 PASS: controls hide within about 5 s and return on mouse move.
T088 PASS: gear icon visible top right next to speed, audio, subtitles; opens "Video settings".
T089 FAIL (partial): the sheet has Saturation only (no brightness or contrast). Right/Left key steps display late (up to 3 s) and unevenly: three Right presses showed +16, three Left presses showed +15, then Left showed -1 then -7. I put it back to 0.
T090 PASS: Audio sheet opens (volume 99%, stream, delay). Note: default audio stream was "pol Polski lektor DDP5.1", a Polish dub, not the original/English one. Escape did not close this sheet; the X button and Backspace did (T-note ISSUE: Escape closes Video settings but not Audio).
T091 PASS: Subtitle sheet opens (switch, stream "pol Napisy PL", delay, Download and apply).
T092 FAIL: "Download and apply" pressed with Return: nothing shown and no subtitle download line in the log within 12 s.
T093 SKIP: speed sheet not tried.
T094 PASS: stopped at about 59 min, played again: no picker, resumed at 1:00:12.
T095 PASS: Continue Watching row on Home shows Clayface after stopping.
T096 SKIP: needs an episode to the end.
T097 PASS: Backspace stops and returns to the Movies page where I started.
T098 PASS: log "DXVA::CContext::CreateContext: creating discrete d3d11va device ... Intel(R) Iris(R) Xe Graphics", conversion P010 (10 bit HEVC).
T099 SKIP: one monitor.
N4 (mouse on sheets): mouse clicks on the quality tiles (1080p) and on "Download and apply" and on the Subtitles row did NOT activate them (focus only moved, the tile click ended up as Cancel once: "quality sheet answer=cancel"). Keyboard Return/Down works. Same for the tile at 930,408 after hover steps. Mouse click works on the gear / audio / CC icons and the X button.

## F (more), G, I, J: owner now signed in to AllDebrid and Google Drive; Wi-Fi was switched mid-run (about 16:57 to 17:01: a stalled stream and "timeout waiting for buffer" lines were the network dropping, not an app bug)
T080 PASS: Google Drive title (Ava) from Library > Movies: click 17:09:32 -> fullscreen video 17:09:36.8 (about 5 s), no buffering over 30 s, d3d11va hardware decoding. Log: "Drive copy opened through the app proxy", range reads 206 in 0.25 to 0.5 s.
T097 PASS: Backspace from the Drive video returns to the Downloaded Movies page.
T100 PASS (keyboard only): Download on Operation Kabul card shows "Tap a quality to download" (4K 1.5 GB, 1080p 2.2 GB, 720p 0.8 GB with "4 seeders", SD 1.5 GB). The card showed "Finding sources..." and the highlight did not move on screen when I used Down (log focus 9821 -> 9822 -> 9811 shows it did move): the card does not redraw the focus rim while the spinner shows (new NEW-card-rim-lag). Mouse hover/click on card buttons does nothing (see N4).
T101 PASS: picked 720p: "download result=queued quality=720p took=17.3s" (17:04:57 -> 17:05:14). No confirmation message on screen that I could see.
T102 PASS (partial): Notifications page (bell) > "Running now: Operation Kabul, AllDebrid is fetching it", "Queued for Google Drive". Library status page: "0 of 1 ready, 1 working: AllDebrid is fetching it". Still fetching at 17:10 (5 min), the torrent had 4 seeders.
T103/T104/T105 SKIP: not finished yet / not tried.
T106-T108 PARTIAL: Notifications has All / General / Downloads / Problems tabs; Downloads tab opens. Problems tab not opened.
T109 FAIL (slow): Downloaded Movies page: posters of the owner's Drive titles show only for some (Ava, Fall at first; Avengers, Buddy, Fall 2, Hell House about 30 s later); the second row (Inception, Interstellar, Iron Man, Man of Steel ...) stays dark tiles with titles. Counts as ISSUE-WIN-96 still open.
T111 PASS (see T080).
T112-T115 SKIP.
T123 PASS: Accounts page lists AllDebrid (Signed in), Add a service, Add a playlist, Google Drive (signed in), Trakt (Not signed in, Sign in button), Profiles & Login Screen.
T128 PARTIAL: Drive accounts page shows the account with "Downloads go here" and "Add an account".
T129 FAIL: Providers page (22 providers): wheel (20, 50, 30 ticks) and Down key (8 presses) do not scroll past the first rows; only "Torrentio" gets the rim.
T130 PASS: "Check all" ran ("Checking 7 of 20", then 10 of 20, providers show Working and source counts, e.g. Torrentio 26 sources); a provider detail page opens (Working, Covers Movies and TV, last check, sources found, first source in, Use for streaming switch).
T131 PASS: provider tiles show "TO", "KN", "ME" initials readable.
T132 PASS (partial): Profiles page shows Master user (signed in now) and Add Profile; not added.
T136 PASS: Library status page opens (counts, Working now list, Check now button).
T137 PARTIAL: Favourites page opens, empty state "No favourites yet" with Import a List.
T138 PASS: Notifications page opens (All / General / Downloads / Problems).
T140 PARTIAL: Sports page opens (Live now 12 live, Upcoming 75 games, Leagues 18, Up next). Live TV not found in the tabs.

## K and corrections
T097 CORRECTION (FAIL for "Stop"): Backspace from a fullscreen video (Clayface, then Ava from Drive) goes back to the page but the video KEEPS PLAYING in the background: the Player Settings page later showed an "Ava" mini player with a play icon until I pressed X (stop). Earlier "stop and play again resumes" (T094) was therefore a resume of the same still-running player or a resume point; the stalled-stream log lines at 16:56 to 17:00 came from a player left running while the Wi-Fi dropped. NEW-back-keeps-playing: Back/Esc in fullscreen video should stop playback (iPhone behaviour) or at least show a clear way to stop.
T142 PARTIAL: Settings home lists Accounts, Profiles, Skin, Interface, Player, Media, Providers, Library status, System, Services, Tools and help; Profiles, Providers, Library status, Tools and help, Player opened by mouse click.
T143 PASS: Tools and help lists Google Drive, Favourites, Check for updates, How it works, Add-ons, File manager, Event log, Export diagnostic log, AirPlay test, Information.
T144 PARTIAL: Player settings is Kodi's own page (tabs Videos, Music, Discs, Pictures, Language, one card, black background). Others not opened.
T149 PASS: Add-ons: tabs My add-ons / Install from repository / Install from zip file / Search; root rows incl. "Available updates" with a red count badge; All lists add-ons with version and Enabled.
T151 PASS: Add-on information dialog (Black) opens with summary, description, Versions and Use buttons; no crash.
T152 PARTIAL: File manager opens with two panes (Profile directory, Add source); no copy tested.
T153 PASS: Event log opens ("Kodi successfully started").
T154 PASS: Information page chips (Summary, Storage, Network, Video, Hardware, Live TV / PVR, Privacy policy) are visible and not clipped; memory 75%, free space shown.
T157 FAIL: Tools > AirPlay test: "AirPlay test failed while importing _cache: The specified module could not be found." (log: "airplay spike: library did not load: ImportError DLL load failed while importing _cache", Python 3.8.15). Still ISSUE-WIN-98 on #119: the compiled part is not loading; needs a rebuild (wheel/DLL), not a hot fix.
T116 PASS: log shows Elementum daemon starting ("starting elementumd", jsonrpc service 127.0.0.1:18221, "Service started in 1.05 s"), plus a WARN "Unable to acquire lock" at 16:36 (the daemon from the crashed run was still alive).

## G (progress), M, L at 17:16
T102 FAIL (partial): after 10 minutes Notifications still says "Running now: Operation Kabul, AllDebrid is fetching it" with no percent or bar, while the log already says "1 working (1 copying)" since 17:09. No progress is visible to the user (iPhone shows progress).
T103 NOT YET: Operation Kabul 720p still copying to Drive at 17:16 (about 11 min). Will report when it finishes.
T127 PASS: log "Kodi iOS Library artwork: TMDb key found".
T166 PASS: 21 rapid tab/Settings clicks and Backs in a row: no freeze, ends on Home (Continue Watching now shows Ava and Clayface).
T167 PARTIAL: kodi.exe working set 618 MB after about 40 minutes of use; Information page shows system memory 75%.
T168 PARTIAL: log has "trail" (342 Kodi Windows lines), "skin includes", "library watch", "Library artwork", "genre pictures" (started, "asking TMDb Helper for 12 genres, 6 at a time", no finished line), "windows download", "airplay spike". "pointer nudge": 0 lines.
T169 FAIL: one crash (kodi.exe 0xc0000409, 16:34:45, 25 s after two Backs on a loading show page). No other crash dialogs.
T126 SKIP: Trakt sign-in is the owner's. T124/T125 SKIP: AllDebrid already signed in; TorBox not tried.
T158-T163 SKIP: no AirPlay TV. T164 SKIP. T165 SKIP (not left 1 hour). T170 SKIP (the Wi-Fi switch at about 16:57 happened during a playing video: stalled, recovered on its own, see T097 correction). T171, T172 SKIP.

## HOT FIX 1: NEW-back-keeps-playing (T097), build #119
T097 attempt 1: in `FullscreenVideo` map Backspace and Esc to `Stop` -> FIXED. Installed copies edited: portable_data/userdata/keymaps/windows-desktop.xml and system/keymaps/zz-windows-desktop.xml (same text), Kodi restarted.
Retest (Drive title Ava, 17:22): Backspace in fullscreen video -> log "VideoPlayer: waiting for threads to exit / finished waiting", back on Downloaded Movies, no mini player. Played again, opened the Audio sheet and pressed Backspace: video kept playing (sheet not closed, see below); opened the Subtitle sheet and pressed Backspace: sheet closed, video kept playing; a second Backspace then stopped the video and returned to the page. So dialogs still take Back first.
Neighbours: T084 Space still pauses, T087 controls still hide/show.
Open, not fixed: the Audio sheet ignores Backspace and Esc (focus is on the Volume slider 9910; the Subtitle sheet closes). Video settings sheet has the same slider as default focus and Esc closed it before. Not investigated further.
Not pushed to git (per your message: diff only). Repo file changes (migration/windows/keymaps/desktop.xml; the repo copy is LF, the installed one CRLF):
```diff
--- a/migration/windows/keymaps/desktop.xml
+++ b/migration/windows/keymaps/desktop.xml
@@ -17,6 +17,9 @@
     </mouse>
     <keyboard>
       <f8>ActivateWindow(osdvideosettings)</f8>
+      <!-- PC #119 T097: Back / Esc in a video only left full screen and the video kept playing in the background. They stop it, like the iPhone. -->
+      <backspace>Stop</backspace>
+      <escape>Stop</escape>
     </keyboard>
   </FullscreenVideo>
   <FullscreenLiveTV>
```

## HOT FIX 2: T033 Home key does not go to the top (build #119)
Cause (log): the keymap's `<home>SetFocus(101)</home>` in the Home window does fire (trail "focus 101" at 17:24:57) but 101 is the "Home" tab pill in the header, so focus moves up there and the page stays scrolled where it was (nothing visible changes).
T033 attempt 1: `SetFocus(4001)` (hero Play button of the Home tab; Home.xml: grouplist 9000 > list 4000, buttons 4001 Play / 4002 Info) -> FIXED on the Home tab: from the bottom rows the page jumps to the hero (17:27). NOT fixed on the Movies and TV tabs: they live in the same window (10000) but their hero Play buttons are 14001 (Movies, grouplist 9010) and 24001 (TV, grouplist 9020), and a keymap entry takes one action, so on those tabs the key does nothing (before the change it moved focus to the pill with no scroll, also no visible effect). Suggestion for the coder: a skin-side fix (e.g. an `<onaction>`/hidden button per tab) or a script that checks which tab is visible; or map Home to `SetFocus(4001)` and add `<onclick>`-free hidden buttons in 9010/9020 that forward.
Installed copies edited: portable_data/userdata/keymaps/windows-desktop.xml and system/keymaps/zz-windows-desktop.xml. Neighbours: wheel, Up/Down, tab clicks unchanged. Not pushed. Cumulative diff against the repo copy (includes hot fix 1):
```diff
--- a/migration/windows/keymaps/desktop.xml
+++ b/migration/windows/keymaps/desktop.xml
@@ -17,6 +17,9 @@
     </mouse>
     <keyboard>
       <f8>ActivateWindow(osdvideosettings)</f8>
+      <!-- PC #119 T097: Back / Esc in a video only left full screen and the video kept playing in the background. They stop it, like the iPhone. -->
+      <backspace>Stop</backspace>
+      <escape>Stop</escape>
     </keyboard>
   </FullscreenVideo>
   <FullscreenLiveTV>
@@ -92,7 +95,7 @@
       <rightclick>rightclick</rightclick>
     </mouse>
     <keyboard>
-      <home>SetFocus(101)</home>
+      <home>SetFocus(4001)</home>
     </keyboard>
   </Home>
   <Videos>
```

## HOT FIX 3: show-page opening time (build #119): NOT FIXED, reverted
Attempt 1 (service.py): switched the 45 s rows probe off (it only feeds the log). Result (17:32, Running Man from TV tab, Kodi up 2 minutes, probe absent from the log): seasons list 8.3 s after the click, then "the season folder returned 200 items in 19.7 s". No faster than before, so the probe is not the cause. Reverted to the original service.py (timing patch in show_watch.py is still installed, log only).
Finding: the slow part is TMDb Helper building the 200-episode season folder (19.7 s), not start-up contention. Speed-up ideas that need a code change (coder): cache season-1 episodes in the listing cache after the first open, or ask for only the first ~30 episodes (limits) before the full list. Shows with few episodes are ~5 s.
Not committed to git.

## N4 mouse clicks (17:41): NOT reproduced with realistic pointer movement; probably my click tool, not the app
Settings row "Library status": pointer moved in 3 small steps, 2 s hover, then click -> opened (works). Library status page (a dialog on top of Settings): same approach on the back arrow (control 9001) -> closed and returned to Settings (works). "Check now" click gave no visible change, cannot tell (needs a log line). The earlier failures (quality tiles, "Download and apply", Subtitles row, card Download) were clicks that jumped straight onto the target; the one tile click ended as "answer=cancel", i.e. the click landed while focus was still on Cancel. That fits Kodi needing a mouse-move to focus a control before the click, which my tool does not always send. So: no code change proposed; the quality sheet with stepwise moves is not retested (it starts a search).
Side finding (T102): the Library status page now shows "Operation Kabul, Uploading to Google Drive, 580 KB/s, 18 min left" with a bar and "about 18 min to go" (17:41). The earlier "AllDebrid is fetching it" stall had ended; T102 progress display works once the upload starts.

## N4 CLOSED, and the "header icons ignore the mouse" finding is NOT a bug (17:55)
- Quality sheet: with the pointer moved onto the tile first, hover moved focus to the tile (log focus 9803) and the click registered: "quality sheet answer=720p", "download result=queued quality=720p". Card Download by mouse also worked, poster click by mouse worked. So N4 (mouse clicks on sheets/cards) is not an app bug. Earlier failures were my click tool jumping onto targets without a pointer move.
- The gear, bell, refresh and power buttons not reacting to the mouse: the owner confirmed the Claude chat window was covering the top-right of Kodi, so the clicks never reached Kodi. Not a bug. Two skin experiments I tried for it (button size/texture, and removing the focus fade animation on 9206 to 9209) were both reverted; Home.xml is back to the original.
- Side effect to know: the test queued a 720p download of "The Odyssey" (about 3.8 GB) on the owner's AllDebrid/Drive; it is in the Library status queue behind Operation Kabul.
- T022 (rightmost poster opens its neighbour) and the earlier "click near the right edge opened Settings" may also come from the chat window overlapping, so T022 is not proven either; recheck with the chat window off Kodi.

## Confirmed (17:57): header icons work with the original skin once the chat window is moved. Bell click opened Notifications at once (Running now: Operation Kabul uploading, The Odyssey uploading). Home.xml is back to the original; nothing to fix.

## T022 recheck (18:02, chat window moved off Kodi): PASS
Movies tab, row "Popular Movies": hover then click on the rightmost full poster (The Hunger Games: Sunrise on the Reaping) opened the card for that title. Rightmost full poster of the next row (The Gospel of Christmas) also opened correctly. The earlier T022 FAIL was the chat window overlapping Kodi's right edge, not an app bug.
One small quirk seen: when no control has focus (log "focus -", e.g. right after a card closes) hovering and clicking posters in the page does nothing until a key press puts focus back in a row (Up/Down). After the key press, mouse hover and click work. Cosmetic/low priority; not reproduced on demand.
Header icons note: confirmed fine (see above).

## T103 to T108 (download pause / cancel) FAIL on this PC: the buttons are off the bottom of the screen (18:08)
Library status > tap a working download (The Odyssey) opens the download sheet. On screen I see the title, the 3 step bars, and the "Right now" speed card, and then the screen ends. The sheet's buttons (9201 / 9202 / 9203 = action1 / action2 / action3, the pause / cancel style capsules) are not visible. Cause: the installed `skin.arctic.fuse.3/1080i/IOSLibraryItem.xml` is generated from the phone layout (`library_page.item_sheet`, `portrait.HEIGHT = 2090`): the capsules sit at top=1932 and top=1771 but the Windows skin is 1920 x 1080 (`addon.xml`: res 1080i 1920x1080). Keyboard Down moves focus off-screen (log focus 9311 then 9200), so pause/cancel cannot be used by eye. The Transfers page (bell > Running now) shows only status and History, no pause/cancel either. Not hot-fixable by a small edit (the layout is generated from shared iPhone code; a desktop variant with H = 1080, or a scrolling sheet, is needed).
Same class of bug probably affects other generated sheets built for H = 2090 (IOSLibraryFiles, IOSLibraryFreeUp, IOSLibrarySelect, IOSQueueList, IOSDownloadProblems, IOSUpscale all contain controls 9200 to 9203): check their buttons' top values against 1080.
Working on that sheet: Backspace closes it (returns to Library status).
Side effect: The Odyssey 720p (queued by the quality test) is still uploading (about 3 h left) and could not be cancelled from the UI; the owner can remove it later.

## Drive library: how long the data took to populate (Drive signed in; #119, 18:14; log read, no ids)
- Kodi started 17:55:52. First "Library lists refreshed from Google Drive: movie, tv" at 17:56:45 = about 53 s after launch. It then refreshes every few minutes (18:01:52, 18:07:03, 18:12:14, 18:12:28), each time a movie and/or tv refresh.
- Library TV Shows page (click 18:10:50): "tv page" built in 0.41 s and 0.53 s; titles' details for 6 shows in 2.1 s ("Library details: 6 asked, 0 failed"); posters were on screen about 6 s after the click. Second open of a show (Lanterns, 2 asked): details 1.7 s, page 0.9 to 1.9 s. All 13 page builds in this run: 0.17 to 1.95 s (median about 1.0 s).
- Drive video start: click/Enter to picture about 40 s (Lanterns episode 1, 18:12:22 Enter, "Drive copy opened through the app proxy" 18:12:23, hardware decoder created 18:12:56, picture about 18:13:05), while two uploads were running at about 0.3 MB/s. Earlier Ava from Drive with no upload running: about 5 s.
- Note: the upload to Drive (0.3 MB/s, two titles) competes with playback and page loads; the numbers above are with that load.

## HOT FIX 5 (grey posters) and the converter question (18:25, build #119)
### Hot fix 5: posters of Drive titles fetched ahead, so no grey boxes. WORKED on the installed copy.
Cause (code, `library_watch.hydrate_artwork`): a poster is fetched only while the Library page is open and idle, 6 titles per 15 s and at most 4 s per batch, so a new title shows a grey box until the page has been open for a while.
Fix: a background thread in `service.kodi.ios.bootstrap/service.py` (right after `library_lists`) that, every 12 s (not while a video plays), looks at the saved Drive lists (drive-library.json), fetches the poster/details for every title not yet in drive-library-art.json (TMDb key from TMDb Helper, 5 s timeout, at most 30 s a round) and stores them, exactly as the page's own hydrate does.
Test (18:18 to 18:20): removed 3 titles' poster entries from the art cache, restarted Kodi, did not open the Library page: log "Library posters fetched ahead: 2 asked, 2 stored, 0.6 s" at 18:20:00, 67 s after launch. (This is a shared iPhone file, so this is only a description + diff for the coder.) Neighbours: no errors, Library pages build in 0.2 to 1.9 s as before.
Not covered: the first seconds after a download finishes (the Drive list refreshes every few minutes, then the prefetch runs within 12 s); show episode stills/plots are still fetched by the page.
```diff
--- a/service.kodi.ios.bootstrap/service.py
+++ b/service.kodi.ios.bootstrap/service.py
@@ -1331,6 +1331,33 @@
     drive_health.update(ok=False,error="Can't reach Google Drive")
     diagnostics.log_exception(xbmc,'library_lists',error)
  threading.Thread(target=defer(25,library_lists),daemon=True).start()
+# PC #119 hot fix 5: posters of new Drive titles were grey until the Library page had been open for 15 s or more (the page asks TMDb 6 titles per 15 s, and only while it is open).
+ # This fetches them in the background as soon as a title is in the saved Drive lists, so the page opens with its posters. Not while a video plays.
+ def library_art_prefetch():
+  import drivelibrary,urllib.request
+  state_dir=str(profile/'addon_data/service.kodi.ios.bootstrap')
+  art_path=os.path.join(state_dir,'drive-library-art.json')
+  def get(url):
+   with urllib.request.urlopen(url,timeout=5) as response:return response.read(1024*1024)
+  while not calm.waitForAbort(12):
+   try:
+    if not accounts.get_accounts() or xbmc.Player().isPlayingVideo():continue
+    lib=drivelibrary.load_json(os.path.join(state_dir,'drive-library.json'),{})
+    cache=drivelibrary.load_json(art_path,{});before=dict(cache);began=time.time();asked=0
+    key=drivelibrary.tmdb_key(xbmcvfs.translatePath(xbmcaddon.Addon('plugin.video.themoviedb.helper').getAddonInfo('path')))
+    if not key:continue
+    for slot,kind in (('movie:','movie'),('tv:','tv')):
+     for entry in (lib.get(slot) or {}).get('entries') or []:
+      title=entry.get('title') or '';year=(entry.get('year') or '') if kind=='movie' else ''
+      if not title or '%s:%s:%s'%(kind,title.lower(),year) in cache:continue
+      if time.time()-began>30 or xbmc.Player().isPlayingVideo() or calm.waitForAbort(0):break
+      asked+=1;drivelibrary.artwork(kind,title,year,key,cache,get)
+    updates={k:v for k,v in cache.items() if k not in before or before[k]!=v}
+    if updates:
+     latest=drivelibrary.load_json(art_path,{});latest.update(updates);drivelibrary.save_json(art_path,latest)
+     log('Library posters fetched ahead: %d asked, %d stored, %.1f s'%(asked,len(updates),time.time()-began))
+   except Exception as error:diagnostics.log_exception(xbmc,'library_art_prefetch',error)
+ threading.Thread(target=defer(40,library_art_prefetch),daemon=True).start()
  # Owner (2026-11-25): tapping outside the Resume / Play from beginning menu took them out of the show. One line whenever the page's folder changes, with what was going on (page_watch.py).
  def page_watch_loop():
   import page_watch
```

### Why playing a Drive title can take 30 to 40 s, and does a Windows converter need to exist? YES.
Measured (Lanterns ep 1, 18:12): Enter at 18:12:22, hardware decoder created 18:12:56 = 34 s. Not the uploads: the slowdown rule already holds uploads while a video opens ("Waiting while a video opens or buffers", no Drive upload lines from 18:12:26 to 18:14:32). In those 34 s Kodi made 59 range requests to the Drive file at evenly spaced offsets (39 MB, 114 MB, 184 MB, ... 4.2 GB, about 75 MB apart, 0.35 to 0.65 s each) = the demuxer walking the whole file to find its index/duration. Ava (an MP4 movie): ONE range read, picture in about 5 s.
The library list shows why: Lanterns ep 1 is an 8.3 GB `.mkv`; episodes 2 to 8 are 2 to 3 GB `.mp4`; all 21 movies are `.mp4`. The `.mp4` ones were prepared by the iPhone converter (an MP4 with its index, see `fast_open.py`: "A front moov opens a progressive MP4 quickly ... otherwise opening can walk every fragment over Drive"). The MKV was never converted.
The converter is NOT Python: `prepare_downloads.Native` needs a native library with `kodi_airplay_prepare / _probe / _prepare_to / _verify` (loaded with ctypes in the iOS app; used by `debrid_ready.py` to re-package while copying AllDebrid -> Drive, three lanes). The Windows install has no such library (no matching file; the Windows AirPlay native part fails to load too, T157 / ISSUE-WIN-98). So on this PC nothing ever converts: Library status always says "0 converting", and every MKV or MP4-with-index-at-the-end that comes from AllDebrid is copied as it is and will take 30+ s to open every single time.
What the coder needs (needs a rebuild, not a hot fix): a Windows converter object with the same interface as `prepare_downloads.Native` (probe, convert_to(source, sink, ...), verify, outputs/resumes flags), so `debrid_ready.copy` and the preparation queue work unchanged. Cheapest route: bundle a small `ffmpeg.exe` (remux only: `-c copy -movflags +faststart`, or fragmented MP4 with a trailing mfra index as the iPhone does; audio/subtitle handling as `drive_prepare` expects; only re-encode when the codec cannot play, which Kodi on PC rarely needs) and run it while the file is copied. A PC has disk, so staging to a temp file then uploading is fine. Result: the file lands on Drive already in the fast layout, opens with one read, and is never scanned again.
Until then (workaround for the coder to consider): `fast_open.inspect` is plain Python and works on Windows, so the app could at least flag "slow to open" titles in Library status.
Not tested yet: Lanterns ep 2 (an MP4) to confirm it opens in about 5 s; I expect it to.

## CORRECTION to the converter analysis (18:25): the prepared MP4 episodes are slow too
Tested Lanterns ep 3 (a 2.5 GB `.mp4`, prepared by the iPhone converter): Enter 18:23:51, hardware decoder created 18:24:23 = 32 s, 53 range reads in the same strided pattern (offsets about 35 MB apart over the whole file). So it is NOT only the MKV: the converter's own OUTPUT (a fragmented MP4 with its index at the end, built for the iPhone's native player) makes Kodi's ffmpeg demuxer walk every fragment over Drive. Ava (an ordinary MP4 with its index at the front) opened with ONE read in about 5 s.
So a Windows converter must NOT copy the iPhone output format. It should write a plain, non-fragmented MP4 with the moov box at the FRONT (ffmpeg `-c copy -movflags +faststart`), which Kodi opens in one read. The existing phone-converted episodes (2 to 8 of Lanterns) would still be slow on PC unless they are re-written the same way (or Kodi's file is opened through a small local index the app builds once). `fast_open.inspect` already tells the two layouts apart ("front_moov" vs fragmented), so it can pick the files to fix.
Also correct the line in WINDOWS-STATUS: MP4 is not automatically fast, only a front-moov, non-fragmented MP4 is.

## More never-run tests (build #119, 18:31)
T135 PASS: Library hub rows Movies, TV Shows, Favourites (empty state "No favourites yet" with an Import a List button) and Sports (live now / upcoming / leagues with scores) all open with the mouse. 
T135 note (low priority): one mouse-wheel tick on the hub page drops focus (trail "focus -") and Up/Down then do nothing until a row is clicked with the mouse; same "no focus" quirk logged earlier.
T139 PASS: Library status lists the working downloads with progress.
T141 PASS: Notifications "Running now" shows upload speed and time left.

T112 SKIP: deleting a downloaded title removes real files from the owner's Google Drive; waiting for the owner's OK on which title.
T113 SKIP: not finished yet: 2 downloads are still copying to Drive ("0 of 2 ready, 2 copying" at 18:32), about 3 h left on the big one. Will check later.
T114 SKIP: cannot fill the disk on this PC to see the low-space message; not proven.
T115 SKIP: needs a real torrent download through Elementum; not started, not proven.

## T112 / T113 update (18:36, owner said: delete The Odyssey)
The Odyssey 720p copy (queued by my own click test) is cancelled. The Cancel buttons on the Transfers page and the title sheet are off-screen on this 1080p window (same layout bug as T103 to T108; the Transfers page also cuts off at the bottom), so I wrote the cancel request exactly as the Cancel button does (`transfer_control.cancel_copy`, the `cancel-up` list). Result: Drive upload lines stopped at 18:34:05, job status "failed", Library status "0 working", the cancel list cleared by the app. Nothing of it appears in the Library. Not checked: whether a half-uploaded temp file is left in the owner's Drive.
T112 NOT PROVEN through the screen: the delete worked only through the back-end call; no on-screen Delete was possible. Counts as FAIL for the same off-screen buttons (see T103 to T108); a finished title was not deleted.
T113 PASS for Operation Kabul: its AllDebrid to Drive copy reached "done" and Library status shows 0 working (Drive ok). (The Odyssey was cancelled, so it did not finish.)

## T116 to T122 (build #119, 18:40)
T116 PASS (log): Elementum add-on loaded and its daemon started at 18:19:06 ("starting jsonrpc service on 127.0.0.1:18221", "JSON-RPC service is available"); "Prepared in 1.8 s".
T117 SKIP: playing a torrent source for a movie means streaming a real, probably copyrighted, film from a torrent. Not done without the owner choosing a title they are happy to stream (a public-domain one would be best).
T118 SKIP: depends on T117.
T119 SKIP: depends on T117.
T120 SKIP: depends on T117.
T121 PASS (seen in the system, not as a prompt): Windows Firewall already has allow rules for kodi.exe and elementum.exe (Enabled: Yes), so no prompt came up and Elementum's daemon started. The first-run prompt itself was not seen on this PC.
T122 SKIP: needs a title with no seeders and a torrent stream attempt; not done.

## T117 to T122 redo with a public-domain film (owner said do whatever: Night of the Living Dead, 1968; the copyrighted titles were not used)
T117 PASS (but NOT the Elementum torrent path): Search > "Night of the Living Dead" > 1968 poster > Stream > quality sheet (4K 7.1 GB best fit, 1080p, 720p 1.8 GB, SD) > 720p. Black and white film played. Log: "Kodi iOS own: done: handle=yes resolved=yes", i.e. the app's own source resolver handed Kodi the stream; Elementum logged "OnPlay. No active player found". So a torrent stream through Elementum itself was not exercised, not proven.
T118 PASS with note: Stream pressed 18:41:13, Kodi told to open at 18:41:30.8 ("trace open +17390 ms" = 17 s of finding/resolving the source), hardware decoder created 18:41:35.2 = about 22 s from the tap to a picture. No buffering warning seen during about 1 min of play.
T119: seek PASS (3 x Right moved the picture to a clearly different scene within 8 s). Pause: not proven (Space pressed, no on-screen pause indicator seen in my screenshots).
T120: not proven. Stopped with Backspace (closed streams 18:42:29, back to the page). No video file appeared under the Elementum folder (72 MB of add-on data), but a torrent was never used, so cleanup after a torrent is untested.
T121 PASS (see above, firewall rules exist). T122 SKIP.
Other finding (T123 area, low): clicking the Search pill from the Library hub did nothing three times (and Right+Return from the Library pill did nothing); from the Home page the same click opened Search at once. Retest: Library hub then Search pill.
Also: in Search, pressing Return on the box did not open the keyboard until the box was clicked with the mouse; then typing worked.

## T145 to T148, T155 (build #119, 18:50)
T145 PASS: Settings > Player > Videos > "Sync playback to display": mouse click turned it on (green), Enter turned it off again (left off, as found).
T146 PASS: Settings > System > Audio > Volume slider: a mouse click moved it 100% to 47%, Left x3 gave 44% (1% a step), a click at the right end then Right x3 restored 100%.
T147 PASS (No only): "Reset above settings to default" opens a Yes / No dialog with the buttons under the text and No focused; the mouse click on No closed it and changed nothing. Yes was not pressed (it would reset the owner's audio settings).
T148 SKIP: no volume/progress dialog came up during this run (nothing triggered it); not proven.
T155 PASS (search box only): in Search, once the box was clicked with the mouse, the PC keyboard typed "Night of the Living Dead" and Enter ran the search. Not checked in other keyboard dialogs.
New finding (low): on Settings > Player > Videos, keyboard Up/Down moved focus (log trail changed) but the focused row showed no highlight on Skip steps, Skip delay, Adjust refresh rate and Sync playback rows (only "Play next video automatically" and the mouse hover highlight showed); Right on Skip delay did nothing visible. The same rows highlight fine under the mouse.

## T150, T151, T156 (build #119, 18:58)
T150 PASS: Settings > Tools and help > Add-ons > Video add-ons > Elementum > Settings opens the add-on settings dialog (categories General, Kodi library, Appearance, BitTorrent, Tracking, Providers, Proxy, Subtitles; toggles, sliders and values shown; Apply / Close / Standard buttons). Close by mouse returned to the add-on page, nothing applied.
T151 PASS (this PC): the add-on information page opened for Elementum (v0.1.119, summary, description, Versions / Dependencies / Settings / Open buttons) with no crash. Cosmetic: the button label "Dependencies" wraps to "Dependencie s".
T156 PASS on one page only: right-click on an add-on row shows an opaque, readable menu (Details, Settings, Add to favourites). Not checked on every page.
Also seen: Add-ons list shows "Google Drive 1.6.8 - Update available".

## T039, T040, T049, T058, T067 (build #119, 19:06)
T039 PARTIAL: Home hero "Info" opens the title page (Avengers: Doomsday) with Play, Download, a tick, a star and a "..." button. Play was not pressed (would start a source search for a film not in the library). The star click at 19:01 gave no visible change on screen (log: focus moved only), so favourite is NOT proven.
T040 NOT PROVEN: the hero showed the same title (Avengers: Doomsday) at 18:45, 18:59 and 19:00; I did not see it rotate in 15 min, so either it rotates slowly or not at all. Needs a watch with the log.
T049 PASS (as a note): the Search page has 15 genre tiles (not 12). 7 show pictures at once: Drama, Comedy, Crime, Sci-Fi and Fantasy, Action and Adventure, Animation, Family. 8 stay blank (coloured tile only): Mystery, Documentary, Reality, Kids, War and Politics, Western, Romance, Thriller.
T058 NOT PROVEN: the title page shows Starring (faces and names), Crew and Collection rows. A wheel tick right over the cast row moved nothing, and a mouse click on the first cast member did nothing visible in 25 s. Keyboard Down moved the page past the cast row to Crew. Cast click needs a retest with keys.
T067 PARTIAL: opened a movie from Search (Night of the Living Dead, 1968) fine. A show from Search, from the Movies/TV page and from Favourites (empty) not done.
Slowness note: during this run every screen change took 8 to 25 s to show; the Home pill click on Search needed a second wait, and stacked Backspaces opened the Exit Kodi dialog once (cancelled with Cancel).

## T008 to T018 (build #119, 19:17)
T008 PASS: second launch (19:05:52) went straight to Home; no setup sheet.
T009: about 22 s from launch to the hero (Avengers: Doomsday) on screen (not on screen at 10 s, on screen at about 22 s; the skin loaded at 9.8 s, Elementum etc. keep starting after that).
T010: about 25 s to Continue Watching and the Netflix Originals row; poster tiles of the first rows already showed at 10 s (cached).
T011 SKIP: needs the PC offline; not changing the owner's network.
T012 SKIP: needs changing Windows display scaling; not done.
T013 NOT PROVEN: F11 gave no visible change (the window already fills the 2880x1920 screen, "Use fullscreen window" is on); I did not resize or maximise the window.
T014 FAIL: closing the window like the X button (CloseMainWindow) took 17.3 s to fully exit (target under 15 s).
T015 FAIL (as a quit): Exit card > "Close": the window vanished at once but kodi.exe kept running (3+ min, CPU still used; services, Library refresh and Drive checks keep running in the log). It looks like Close only hides the window and keeps the background app alive. Only "Quit Kodi" would end it. I did not press Quit Kodi. If that is the design, the card should say so; if not, it is a bug. Also, after Close there was no way back to the window except starting kodi.exe again.
T016 PASS: after the X-style close (T014) no kodi.exe or elementum.exe was left. (After the Exit card Close one is, see T015.)
T017 PASS (current build only): Check for updates says "You have the newest build (build 119)." An update-in-place was not tested (no newer package).
T018 PASS: Export diagnostic log wrote "Kodi Logs\Kodi-build-119-<date>.log" (460 KB) under the install folder and the file opens. Problems: (1) the OK dialog says "Files -> On My iPhone -> Kodi -> Kodi Logs" on a PC (wrong text for Windows); (2) it saved to the install folder, not somewhere easy to find; (3) the OK dialog closed itself after about 6 s so the file name could not be read; (4) the file has 28 lines containing the words token/api_key/access_token. I did NOT read their contents; the coder should check they are redacted before anyone shares this file.

## ROUND 2, ITEM 1: Providers page (T129): PARTLY DONE, stopped at the owner's request (19:40)
Cause (measured with JSON-RPC `System.CurrentControlID`, not the stale screenshots): the keyboard and the wheel (mapped to Up/Down in desktop.xml) never moved focus at all. Two things:
1. The rows (9611 to 9638) sit in groups whose `<visible>` is "prov.N.name is not empty". Those properties are only written by `fill()` in `onInit`, so at open the default control 9611 is invisible and takes no focus; nothing holds focus (no row highlighted) and Up/Down have nothing to move from. The mouse hover is what focused rows.
2. Even with a row focused, Up/Down moved nothing (focus stayed on 9612): the rows are one button per child group of the vertical grouplist 9300 and Kodi's automatic navigation does not step between them.
Fix A (Python, small): in `Page.watch`, when nothing has focus (`getFocusId()==0`) and a row exists, `setFocusId` the first row. After it, the page opens with 9611 focused.
Fix B (skin, generated file `skin.arctic.fuse.3/1080i/IOSProviders.xml`, 1080i only): explicit navigation on each row button: `<onup>`/`<ondown>` to the previous/next row id (9611 up goes to tab button 9101), and `<ondown>9611</ondown>` on tab buttons 9101 and 9102. The file is generated, so the generator (which writes the desktop 1080i Providers window) needs the same lines; I did not find which Python builds it.
Retest after both: Down 9611 to 9612 to 9613 (read back by JSON-RPC), one wheel tick down moved 9613 to 9614. NOT tested: Up from the first row to the tabs, reaching the last row and the list scrolling, the Sports tab (rows not contiguous: heading groups), Return on a row. 
Diff of the Python part (repo-relative path):
```diff
--- a/migration/bundled-bootstrap/service.kodi.ios.bootstrap/providers_page.py
+++ b/migration/bundled-bootstrap/service.kodi.ios.bootstrap/providers_page.py
@@ -282,6 +282,16 @@
                         self.fill()
                     except Exception:
                         pass
+                # PC #119 round 2, T129: the rows are invisible until fill() has written their properties, so the default control (9611)
+                # could not take focus when the page opened, no control held focus, and Up, Down and the wheel (which is mapped to them) did nothing.
+                # Hand focus to the first row as soon as there is one and nothing is focused.
+                try:
+                    if not self.stopped and self.getFocusId() == 0:
+                        first = next((9611 + i for i, k in enumerate(self.slots) if k), None) if not key else 9611
+                        if first and (self.shown.get('prov.%d.name' % (first - 9610)) or key):
+                            self.setFocusId(first)
+                except Exception:
+                    pass
                 xbmc.sleep(500)
 
         def fill(self):
```
Skin diff: for each id N in 9611..9638 insert after `<control type="button" id="N">` the text `<onup>N-1</onup><ondown>N+1</ondown>` (9611: onup 9101; 9638: no ondown); and after `<control type="button" id="9101">` and `id="9102"` insert `<ondown>9611</ondown>`. Both changes are still installed on this PC (originals saved).
Side finding: the screen (screenshots) often shows a frame several seconds to a minute old while the log/JSON-RPC are current, so highlight checks by eye are unreliable on this PC.
Items 2 to 7 of round 2: NOT started yet.

## STATUS 19:55: paused for the new build
Owner says the coder is pushing a new build, so I stopped hot-fixing. Edits still on the installed #119 (will be replaced by the new build): keymaps (both copies), `show_watch.py` timing lines, `service.py` poster prefetch, `providers_page.py` (focus hand-off) + `IOSProviders.xml` (row up/down targets): both tested, `IOSLibraryItem.xml`: action buttons 9201/9202 moved to top 940 and 9203 to top 810, height 134 to 110 (UNTESTED, never opened the sheet). Round 2 items 2 to 7 not started. When the new build is installed I will retest: the off-screen buttons (T103 to T108, T112), Providers keys/wheel (T129), audio sheet Back/Esc, Home key on all three tabs (T033), then the remaining failed tests.

## NEW BUG (owner report, read from the log 19:51 to 19:52, build #119): fast wheel/arrow scrolling on HOME loses focus and jumps to the Home pill
Owner: scrolling fast on Home makes the highlight look wrong and the page "scrolls forever", as if it wanted to click the Home pill.
Log (`trail: window "Home", focus N`), a burst of about 20 moves in 15 s: 101, 5004, 5005, 5008, 5009, 5010, 5009, 5010, **-**, 101, 5006, 5009, 5010, **-**, 5009, 5006, 5009, 5008, 5010, 101, 5004, 5006, 5010, 4001, 5006, 5009, 5010, 5004, 5010, 5009, 5010, **-**, 5005, 5009, 5010, **-**, 5001, 5005, 5008, 5010. No other log line in between (no listing refresh), so it is pure navigation.
Reading: (1) the rows are lists 5001 to 5013 whose ondown/onup are chains of conditional targets by `Container(N).NumItems`, with the row itself as the last unconditional target (`<ondown>5010</ondown>`). 5010 is the last filled row here. (2) Down on the last row gives focus "-" (nothing focused) each time (5010 then "-"). (3) With nothing focused, the next Up/Down (a wheel notch is mapped to Up/Down in desktop.xml, and a fast scroll sends many) goes to the window's default control, `<defaultcontrol>101</defaultcontrol>` = the Home pill, then Down walks 101 to 4001/5004 again: the loop the owner sees. (4) 5005 to 5008 and 5006 to 5009 jumps are the empty rows being skipped (fine). Rows going back (5009, 5010, 5009) while only scrolling down are the wheel up/down mix or the hover.
Suggested fix (skin, needs a test on the new build, I have NOT tested a change): make the last row keep focus instead of losing it: for the unconditional fallback on onup/ondown use a target that cannot leave the control (e.g. `<ondown>SetFocus(N)</ondown>` per row, or drop the self target and let the grouplist 9000 stop at its end), AND/OR give `Home.xml` a focus rescue like focus_rescue.py (ISSUE-WIN-100) so "-" is turned back into the last focused row, not the defaultcontrol 101. Also consider `<defaultcontrol always="false">` on Home so a return to the page does not jump to 101.
Retest wanted in #122: hold the wheel down on Home for 10 s, then read the trail: expected: it stops on the last row, no "-", no 101.

## BUILD #122 INSTALLED (20:03), fresh
Owner asked for a clean PC: the old #119 install and ALL its data were removed (uninstaller + the leftover addons/portable_data/Kodi Logs folder; one orphan Elementum daemon from the old install had to be stopped first). #122 (commit 7328df7, zip sha256 verified) extracted fresh to the same folder; log says "Installed build: 122". First launch showed the "Set up Kodi" sheet (Google Drive / Streaming / Trakt / Notifications); I pressed "Skip for now"; Home with hero and Netflix Originals row was on screen about 1 minute after launch. Not signed in yet: the owner will sign in to Drive and AllDebrid.
Home fast scroll, first look (keys, not wheel): 40 Down presses from the Home pill: focus went 101 to 5010 (last row, 21 items in rows 5004 to 5010) and stayed there; no "-" and no jump back to 101 in the trail. A second burst of 40 Down at the bottom was not run yet (owner interrupted).

## #122 results so far (Drive signed in 20:06; AllDebrid not yet checked)
- Home scroll with KEYS (the owner's bug): 100 fast Down presses from the Home pill: focus 5008, then 5010 (last row) and stayed there; no "-" in the trail and no jump to 101 (on #119 each Down at the bottom gave "-" and the next key went to 101). Up from the bottom: 5010 to 5009. PASS for keys.
- Home key on the Home tab: 5009 to 4001 (hero Play). PASS. Movies/TV tabs: NOT proven yet (see next point).
- Mouse/wheel on #122: NOT proven. The tool's wheel (30 down, 30 up, then 1 to 3 ticks) and clicks on the Movies/Library pills gave no focus change at all (no trail line, GetInfoLabels unchanged) while keys work. Hover did not move focus either. On #119 the same tool worked with a stepwise hover. Could be this PC session (real pointer needed) or a real mouse regression in #122; asked the owner to try the real mouse once.
- Side finding: from the hero (4001) Up does nothing and Right/Return goes to Info, so there is no KEY path to the top pills (Home/Movies/TV/Library/Search) from the hero; Home key goes to 4001 not to the pill. Keyboard-only users cannot reach the tabs (needs onup of 4001 to 101 when no row above).

## HOME / MOVIES / TV: mouse dead on the second row from the bottom (owner report + log, #122) : CAUSE FOUND, FIX TESTED
Symptom (owner photo): scrolled to the bottom, the row above the last one (Sesame Street ... on Home) takes no hover, click or right-click; same on Movies and TV. Wheel/keys scroll fine.
Reproduced with REAL pointer events (SetCursorPos + mouse_event; the computer-use tool's synthetic wheel/clicks do not reach Kodi on this PC, so ignore my earlier "mouse unproven"): Movies, 30 Down to the bottom (focus 15012), pointer at 7 heights over the upper row: `System.CurrentControlID` = empty every time; over the last row = 15012. Before the fix: upper row dead on Home, Movies and TV.
Cause: exactly the rule in your own comment in home.py (CGUIControlGroupList::IsControlOnScreen: pos + size <= scroll + height, the child must lie WHOLLY inside the 960 column). Each row group is 494 high (74 + 420); at the bottom stop two groups need 494 + 20 + 494 = 1008 > 960, so the upper group sticks out of the top of the column by 48 px and its whole list stops taking the mouse (the list inside it is fully visible, but the GROUP is what is tested). The first row had the same bug and you fixed it by fitting the hero; the bottom pair was never checked.
Fix tested on the installed copy: make the row group 24 px shorter (children untouched; the list overflows the group by 24 px of empty margin, harmless): two rows + the gap = 470 + 20 + 470 = 960, which fits exactly.
Result on #122 + this change: Movies bottom: pointer at 250/350/450/520 over the upper row = 15011 (was empty), over the last row = 15012. TV: 25010 / 25011 the same. Home: 5009 / 5010 the same. Looks unchanged on screen (two rows with their headings at the bottom). Keys and Home key unaffected (Home key on Movies 15007 to 14001).
Diff (migration/windows/ui/home.py, in the row builder, the group line):
```
-            out += ('<control type="group"><left>0</left><top>0</top><width>1920</width><height>%d</height>' % (ROW_GAP + height) +
+            # 24 shorter so two rows + the 20 gap (470 + 20 + 470) fit the 960 column at the bottom stop: a group sticking out of the top gets no mouse.
+            out += ('<control type="group"><left>0</left><top>0</top><width>1920</width><height>%d</height>' % (ROW_GAP + height - 24) +
```
(the installed XML change was the same: every row group 494 to 470 and 366 to 342, 37 groups, in 1080i/Home.xml). Note for 3 short rows (the 366 wide rows 5011-5013): three do not fit 960 even at 342, so the top one can still be dead at the very bottom; if you want it airtight, a better rule is a row group of 300 with itemgap = the rest, or a column that scrolls by whole rows. Not tested.
Also: Home key on Movies (15007 to 14001) PASS, Home tab PASS. TV Home key not pressed yet.
Installed edit stays in place (Home.xml only).

## SHOW-PAGE OPENING SPEED (#122, deep dive for the coder). Result: ONE cause found and fixed on the installed copy: the 3 s watcher WAIT. Big shows 15 s to 7.5 s.
Method: real clicks on Home posters and JSON-RPC (`Files.GetDirectory` timings, `GetInfoLabels` polled every 0.15 s: window, Container(50)/(60) counts, ListItem tmdb id, control visibility). Times are seconds from the click.
Per-call floor: TMDb Helper's plugin start. Its ROOT menu (no network, no episodes) costs 1.1 to 1.3 s per call on first use, 0.5 s later. A show page needs two calls (seasons, then the season).
Directory timings (JSON-RPC, seconds; seasons call / season-1 call), cold then warm:
- NCIS (26 seasons): 4.0 / 3.9 then 0.9 / 1.8
- Stranger Things: 1.5 / 3.5 then 0.5 / 0.6
- Hacks (4 seasons): 7.0 / 4.4 then 1.4 / 1.5
- Game of Thrones: 5.0 / 3.4 then 1.6 / 1.4
- Running Man 2010 (season 1 holds 830 episodes, not 200): 0.5 / 6.3 then 0.5 / 4.9 (so for a big season warm does NOT help: about 6 ms per episode to build, even with every cache hit).
Clicks on a Home poster (Stranger Things, cold, first open): window switched 1.6 s after click, seasons chips 2.8 s, episodes 5.1 s. Same show warm: seasons and episodes at about 2.5 s. So normal shows are 2.5 s warm, 5 s cold: close to your "about 2 s" target, not the 15 to 32 s of #119.
Where the time went for a BIG show (Running Man, opened by GUI.ActivateWindow with the seasons path): seasons visible 1.2 s, then Kodi's own episode list (control 60) had not filled when show_watch.py's WAIT = 3.0 s ran out, so the watcher called Files.GetDirectory itself (log: `season folder returned 200 items in 4.7 s`) and then `Container.Update(...,replace)` which builds the same 830-item season AGAIN. Episodes on screen at about 15 s. That is two full builds where Kodi's one build (about 7 s) was already running.
Experiment (d), the coder's "remove the 3 s WAIT": set WAIT = 90 (watcher never recovers), restarted, opened Running Man cold: seasons visible at 1.5 s after activation, Kodi's own list 60 filled with 830 episodes at 7.5 s, no watcher call. 15 s to 7.5 s. Installed now: WAIT = 20.0 (recovery still exists for a list that is truly stuck like NCIS #102, but only after 20 s). NCIS stuck case NOT re-tested (it did not reproduce on #122: NCIS opened its list normally by JSON-RPC).
Diff (migration/windows/..., show_watch.py):
```
-WAIT = 3.0              # seconds the list gets after the seasons are there
+WAIT = 20.0             # seconds the list gets after the seasons are there (3 s made a slow BIG season, 830 episodes, be fetched twice: 15 s instead of 7.5 s; PC #122)
```
Other findings from the same run:
1. The warm-up pass did not run this session: no `show warm:` line at all after launch (profile has show-warm.json, TTL 6 h) and the listing cache says `0 copies made or refreshed, 2 failed (ra423d164f8b62eb: Invalid params.; r4509474c3cd197e: Invalid params.)` at each launch. `after=warm` seems to run only when copies are made, so with copies already present the warm never runs; and two Home rows fail every time with "Invalid params" (a fetch with a bad parameter: worth a look, those rows are never refreshed).
2. A big season costs about 6 ms per episode in TMDb Helper no matter what is cached, so (a) "limit to 30 first" cannot help through Files.GetDirectory limits (the plugin builds all of them first); only a list of our own (your (c), listing_cache for the season) or a TMDb Helper that honours a limit would. Not tried: needs your code, not a hot fix.
3. My earlier "Container(60) never fills" reading was wrong: the JSON-RPC activation from inside a Videos page leaves control 60 stale (shows the previous show). Only use real clicks or a restart to time a show page.
4. Search-opened and Library-opened shows (a show not on any Home row) not timed. Drive show pages not timed.
Installed edits now: Home.xml (row groups 24 shorter), show_watch.py (WAIT 20), plus nothing else. Nothing reverted.

## SHOW PAGES, round 2: WHAT EACH SECOND IS FOR, and the first big hot fix (precompile). Owner wants under 1 s.
FOUND (profiled inside the plugin with cProfile + timers in plugin.py, then reverted):
1. **Kodi never writes .pyc files.** `addons/` had no `__pycache__` at all, so EVERY TMDb Helper call (a show page makes two: seasons, then the season) recompiled its Python from source (371 files, 12 MB) before doing anything. 
2. After the fix the plugin call is import 0.09 s + run 0.2 to 0.5 s. A BIG season (Running Man, 830 episodes) is run 4.9 s: 52,600 sqlite executes (63 per episode, 2.0 s of the 4.96 s) plus the per-item Python around them. That is TMDb Helper's own design (a cache lookup per episode, a new connection per lookup). Tried: dropping `PRAGMA journal_mode=WAL` from the per-connection set_pragmas: no gain (5.4 s vs 4.6 s), reverted. Not fixable by a hot fix; only a list of our own helps there.
3. Kodi's own cache: a show opened a SECOND time from a Home poster draws in 0.4 s (Crown: click, seasons AND episodes on screen in 0.4 s). Files.GetDirectory warm-ups through JSON-RPC do NOT fill that cache (a JSON-warmed show still takes about 2.5 s on its first click). So warming through JSON-RPC (show_warm.py) only saves TMDb Helper's own cache work, not the Kodi window cache. Idea for you: warm by really opening the page invisibly is not possible from a service; a plugin of ours that serves the saved listing (cacheToDisc) is.
4. Trakt: two 401 calls at launch (Trakt not signed in), not per page. Not a page cost.
FIX 1 (installed, in service.py, `settle()` after the pointer_nudge thread): compile TMDb Helper and every script.module.* in the background with Kodi's own interpreter (explicit compileall works although Kodi does not write bytecode). Log: `Kodi Windows precompile: 41 add-ons compiled in 22.4 s` the first time, 7 s when pyc exist (it recompiles stale ones). Result:
- plugin call (JSON-RPC, per call): root menu 1.1-1.3 s to 0.32-0.45 s; NCIS seasons / season 1: 1.8 / 3.9 s to 0.6 / 0.7 s; Stranger Things 1.5 / 3.5 to 0.5 / 0.5; Game of Thrones 5.0 / 3.4 to 0.5 / 0.5; Hacks 7.0 / 4.4 to 0.5 / 0.5 (the "cold" numbers earlier were mostly compile time).
- real click on a Home poster, cold (first open this session): Crown seasons chips at 1.9 s and episodes at 2.8 s; Lucifer seasons at 3.1 s (one slow one, window sat blank for 3 s: not explained; next to look at: the window load + plugin start under debug logging).
- Running Man (830): still about 7 s, all of it TMDb Helper building 830 items.
Diff (migration/windows/ ... service.py, right after the `pointer_nudge` thread line; Kodi's embedded Python is 3.8, so compileall with workers=1):
```
+        # PC #122: Kodi never writes .pyc files, so every plugin call (each show page opens two) recompiled the add-on's Python from source first.
+        def precompile():
+            try:
+                import compileall
+                began = time.time()
+                done = 0
+                for name in sorted(n for n in os.listdir(os.path.join(root, 'addons')) if n == 'plugin.video.themoviedb.helper' or n.startswith('script.module.')):
+                    folder = os.path.join(root, 'addons', name)
+                    if os.path.isdir(folder) and not monitor.abortRequested():
+                        compileall.compile_dir(folder, quiet=2, workers=1)
+                        done += 1
+                log('Kodi Windows precompile: %d add-ons compiled in %.1f s' % (done, time.time() - began))
+            except Exception as error:
+                log('Kodi Windows precompile failed: ' + type(error).__name__)
+        threading.Thread(target=precompile, name='kodi-windows-precompile', daemon=True).start()
```
Better still for the package (the coder's call): ship the __pycache__ folders (compile at build time with CPython 3.8: the same bytecode magic as Kodi's python38.dll), so even the first launch has them and the 22 s background compile disappears.
NOT under 1 s yet for a first open (2 to 3 s for a normal show, 7 s for an 830-episode season). Under 1 s needs our own saved season listing, served by a small plugin of ours with cacheToDisc, and Home posters pointed at it; that is a code change, not a hot fix. I can prototype it next if the owner wants.
Installed edits now: Home.xml (rows 24 shorter), show_watch.py (WAIT 20), service.py (precompile). TMDb Helper files restored to the original (dbdata.py, plugin.py).

## PROTOTYPE FOR THE CODER: `hotfix-pack/showcache/` (showcache.py, plugin.py, HANDOFF.md) = show pages under 1 s
Real click on a Home poster to seasons on screen: 0.6 s, episodes 0.15 s later (was 2.5 s warm, 5 s cold, 15 s for a big show). Plugin call through JSON-RPC 0.2 s (was 0.5 to 7 s). Installed on this PC now (TMDb Helper resources/plugin.py + showcache.py), refresh verified. Read HANDOFF.md for the gaps (watched state, warm pass must run and write, 830-episode file is 16 MB).

## NEW BUG for the list (found while testing): synthetic clicks go to the CLAUDE window, and key presses too, when Kodi is not the foreground window
At 21:00 `GetForegroundWindow` was the Claude app, not kodi.exe, so my hover/click did nothing and looked like a dead mouse. A real user cannot cause this, but if Kodi loses foreground (a toast, another app) it does not take it back: worth a `SetForegroundWindow`/focus-on-click guard? Not proven as an app bug; noting it because "mouse dead" reports should check the foreground window first. Also: the earlier "mouse unproven" note is closed, real pointer events work (see the bottom-row item).

## #122 CHECK LIST RESULTS so far (21:40)
- Providers (T129): PASS with keys. Page opens with focus on row 9611 (not 0); Down 9611 to 9614; Up from the first row goes to the tab 9101. Sports tab: Return on it then Down/Up worked (focus 9613 then 9101); I did not see the Sports rows on screen, so "tab content switches" is not proven. Return on a row not tried.
- Download sheet (Library status, tap a working download): PASS. Sheet drawn whole with Pause and Cancel on screen, both clickable with a real pointer. Pause: the row said "Uploads paused", button became Resume; Resume closed the sheet; Cancel opened "Cancel download" Yes/No, Yes removed the item (Library status empty). The confirm text is cut off ("What has been copied so far is"). The sheet's "Started" time shows the current time each time it is opened (9:18, 9:19 PM), not the start time. Delete not tried (needs a finished download).
- Download flow: Download then quality sheet then queued OK, but right after queueing a "Playback failed" box pops up (`Playlist Player: skipping unplayable item ... info=play`): the app tries to play the title it just queued. Needs an OK press each time.
- AllDebrid check: accepted, subscription paid. SD (2.8 GB, not cached at AllDebrid) sat at "AllDebrid is fetching it" for 12 min at 0%, I cancelled it. 720p (1.7 GB MKV, cached) queued 21:22: copying to Drive at 0.6 MB/s on this link (23% at 21:36, about 38 min left). So the converter / time-to-picture / Delete tests are still WAITING for that upload (no `preparation:` line yet).
- Export diagnostic log: PASS. Saved to Documents\Kodi Logs\Kodi-build-122-<time>.log, the box shows the full path, stays open (about 30 s until I pressed Escape), says accounts, passwords and links are removed. Leak check on the 455 KB file (shape counts only): no upload_id urls, no alldebrid.com/f links, headers show [redacted], no emails, 2 non-local IP lines, 128 long hex lines are all commit hashes in diagnostic JSON; the Windows user name is in 199 lines as part of C:\Users\<name>\ paths (the coder may want to mask it).
- Streaming 720p of a cached title: click on the quality to video present 13 s (21:37:07 to 21:37:20). Home key and Esc/Back in a video: OSD opens with Return (focus 7112) and hides after 3 s.
- Audio sheet (Player OSD, top row, 3rd icon, control 9910): opens. Backspace did NOT close it (still control 9910 after 4+ s). Escape not finished (the owner interrupted). So round-2 item "audio sheet ignores Backspace" is still open on #122.
- Home scroll with keys PASS, bottom-row mouse dead zone fixed by hot fix, show pages: see the sections above.

## #122 AUDIO / SUBTITLE SHEETS: cause found, hot fix works (21:55)
Symptom: Backspace / Esc on the Audio or Subtitle sheet (video player) did nothing; needed 3 presses, the 4th left the picture and the 5th stopped the video.
Cause: it was not the keys. `skin.arctic.fuse.3/1080i/VideoOSD.xml`, buttons 7122 (Audio) and 7123 (Subtitles) each carry THREE `<onclick>` that run `RunScript(service.kodi.windows.bootstrap,audiosettings|subtitlesettings)`: two with an `OSD_Timeout / Player.Paused` condition plus the plain one. One Enter opened three stacked sheets (log: `Kodi Windows track sheet: action 92` closes only the top one, the window name changes each time). No other control in any skin file has a repeated RunScript onclick (scanned all `1080i/*.xml`).
Fix (installed file): delete the two conditional duplicates in VideoOSD.xml (918 characters), keep the plain `<onclick>`. Repo fix: whatever adds the conditional onclicks to buttons 7122/7123 for the windows sheets should not run when the windows RunScript is already there (fix in the generator, not the XML).
Verified on #122 with a fresh Kodi start, a real video playing: Audio sheet opens once (control 9910), ONE Backspace closes it and the video keeps playing; Esc closes it too; Subtitle sheet opens once (9920), ONE Backspace closes it. (I also added 13 = Stop and 110 = Backspace to the close list in `service.kodi.windows.bootstrap/track_pages.py` onAction; the log line shows Backspace arrives as action 92 anyway, so this is optional and can be dropped. I left a log line `Kodi Windows track sheet: action N` there, remove it.)
Subtitle sheet (drawn whole): Subtitles toggle, Subtitle stream "None", Subtitle delay, "Download and apply". "Download and apply" ran in 0.4 s and said `tracks: auto: nothing found`, log `search en '<title>' ... via ` with NO source: there is no SubDL or OpenSubtitles key on this fresh profile (keys are read from `addon_data/service.kodi.ios.bootstrap/subtitle-keys.json`). So subtitle download is not proven on the PC; it needs the owner to add a free key. Suggest: when no key is saved, the sheet should say "Add a subtitle key first" instead of closing silently. The file I played has no embedded subtitle, so switching an embedded stream is not proven either.
Same fault class to watch: other windows sheets opened from an OSD or Home button (Exit, Video settings) - I checked skin XML for repeated onclicks and found none.

## #122 OPENING SPEED: the first open of a show is now a saved listing too (22:15)
Owner asked: the blank "TMDb Helper" page with a spinner should not show; shows and movies should open straight away.
Search tab measured first (no change made): the Search results page shows only a spinner under the heading "TMDb Helper" for about 2 s (the list fetch is 1.7 s per query: Breaking Bad, Inception, Stranger Things, each movie and tv), then the whole grid with every poster drawn at 4 s; no grey boxes. Nothing to hot fix in image loading; the wait is TMDb's answer.
Show pages: root cause of "cold" opens: `show_warm.run` only runs as the `after=` step of the listing cache, which logs "0 copies made" so it never ran (no `show warm:` line all session).
Hot fix (service.py, `settle()`, a new thread beside precompile): 40 s after start, and every 10 min after, when Home is on top and no video plays, read the first 5 items of Home rows 5004 to 5013 (`Container(N).ListItemAbsolute(i).DBType == tvshow` and `Property(tmdb_id)`), and call `show_warm.run` for up to 12 shows (seasons folder, then season 1 folder, with `properties: [season, episode]` so the season is found). The PC showcache saves both. Log: `show warm: seasons and season 1 (N episodes) ready in S s`, and `Kodi Windows show warm pass: 12 of 12 shows in 35 s`. Diff: `hotfix-pack/showcache/service-warm-shows.diff`. Note show_warm itself needs `properties` in its RPC call or season 1 is never read (the loader's own `warm` call passes none: log shows "(0 episodes)").
Result, from Home with the saved listing: warmed shows open in 0.6 to 0.7 s (4 of 4 repeat tries); a show not yet warmed 2 to 3 s the first time (Cape Fear 2.0 s, Breaking Bad 2.9 s before it was cached, 0.7 s after). Time is until the seasons list has items, through JSON-RPC (window open included).
Still open: the heading "TMDb Helper" / spinner page is drawn by the skin until the plugin answers; I could not find the label in MyVideoNav.xml (not an XML-only fix). With a saved listing the page is on screen for under a second. Movies have no list page (poster goes to the Stream/Download sheet, "Finding sources..." about 13 s to picture is the source search, a different cost).

## #122 EXIT CARD and CLOSE (X) (22:17)
- Exit card opened (RunScript exit): title "Exit Kodi", idle text "Close hides Kodi to the taskbar. Quit ends it.", rows Close, Restart, Quit Kodi (red), Cancel. Drawn whole, nothing cut off. PASS.
- Backspace, Esc and the Cancel button each close the card and leave Kodi running (checked by window and by the process). PASS. I did not press Close, Restart or Quit Kodi.
- Close (X) of the window (sent as the window's close request, Kodi had been up about 25 min, a Drive upload running): log `Stopping the application...` 22:14:33.8, `Kodi Windows exit guard: armed (6 s)` 3.2 s later, `exit: 2.0 s after Kodi began closing, 12 threads ... still alive`, `exit: 3.0 s ... 11 threads`, `Application stopped` 8.2 s after the stop began; the process itself was gone 12.7 s after the click. Elementum's daemon was gone too. The guard did not need to force anything. The target was "a few seconds": 8 s to `Application stopped` and 12.7 s to the process ending is slower than the owner would like; 11 add-on threads were still alive at 3 s. The upload resumed from where it stopped after the next start (51% at 22:16).
- Seen while here: the Breaking Bad page header said "0 Seasons" (meta line: 8.5, 2008, 0 Seasons, Drama...) although 7 seasons listed. Cosmetic, likely the new saved listing or the plugin not giving the season count; check on a clean build before blaming either.

## #122 EPISODES AND PLAY: how fast after clicking (22:25)
Measured with real key presses and JSON-RPC polling, Stranger Things S1E1 (cached listing), 1080p cached on AllDebrid:
- Season 1 episode list from the saved listing: seasons folder 0.13 to 0.27 s, season 1 folder 0.22 to 0.54 s (4 warmed shows). Not yet cached (The Office, Friends): seasons 2.5 s, season 1 1.2 to 2.5 s.
- Episode list on screen after opening the season: 0.87 s.
- Enter on an episode to the Stream/Download sheet: 1.65 s.
- Stream to the quality sheet ("Tap a quality to play", 4K 30.4 GB, 1080p 3.0 GB best fit, 720p, SD): 0.85 s. The sheet's rows were not ready for 1 to 2 s: an Enter sent 1.6 s after it appeared (key sent at 2.45 s) did nothing, the sheet was still up (log: sources found total=81 in 1.4 s, cache check and rank ready about 2 s later). The sheet should disable or hide the options until ranking is done, or take the early key press.
- Tap on a quality to the picture: log `quality sheet answer` 22:20:14.3, `Creating Demuxer` +3.5 s, streams opened +5.8 s, picture about 6 s. (Movie earlier on the same build: 13 s from quality tap, uncached title.)
- Whole chain click an episode to picture, keys only, with the listing cached: about 1.7 + 0.9 + wait for ranking 2 + 6 = 11 to 12 s. The two long parts are finding and ranking sources (about 3 to 4 s) and the debrid link to first frame (about 6 s). Neither is skin or add-on startup cost; a faster path would need the coder to pre-rank sources for the next episode.
- Escape stops the video and returns to the list. Uploads stay paused while a video plays.

## TESTER REVIEW OF THE #123 TEST LIST: what it misses (22:40)
I compared to-pc.md (#123, commit 00e167f) with my #122 results. I have NOT read the #123 code, only the list. Please add these tests or tell me they are not wanted.
Missing from the list:
1. Home key on TV (I proved it only on Home and Movies).
2. Real mouse wheel on Home, Movies and TV (never proven; my tools cannot send a real wheel, the owner must do it by hand).
3. Drive poster fetch: log `Library posters fetched ahead`, no grey boxes in Library (was on your #122 checklist, not done yet).
4. Audio sheet: opens once, volume and stream rows work; Subtitle sheet: Search/Download row does something. The list only checks that they close.
5. Search results with no poster (Inception 9 of 13, Stranger Things 9 of 10 movies and 4 of 5 shows had one): blank cards are shown. Wanted: a placeholder.
6. Download Cancel: the item really leaves Library status (confirm Yes). And Pause then Resume on the download sheet.
7. After Close (X): the Elementum daemon is gone and the Drive upload resumes at the next start.
8. Launch log: two Trakt 401 when not signed in, and the Google Drive add-on "Update available" prompt.
9. Saved listing look: watched marks, art and plots identical to a live listing (item 4 checks only staleness).
Tighten:
- Item 6: read the pass line `Kodi Windows show warm pass: N of N shows` and check the `(N episodes)` count is not 0 (it was 0 until the RPC call asked for `season` and `episode` properties).
- Item 23 (converter): needs a cached 2 to 3 GB title; the owner's upload is about 0.6 MB/s here, so one item takes about 45 min. Plan the test order around it.
- Item 14: also check Up from the hero row does nothing harmful (the new Tab design).
- Item 11: the Library status page note on uploads pausing while a video plays: I saw it in the log (copy 34.3% to 34.7% only after I stopped the video), so the note should be true.
I have not started #123. I wait for your "CI green" message and use a fresh profile (the owner signs in to Drive, AllDebrid and Trakt again).

## FOR THE CODER: Drive upload speed is slow, look at the sender (22:50)
Seen on #122, owner's PC, Wi-Fi 6E link 468 Mbps (not the limit): reading the file from AllDebrid is fast (`Drive copy: 8.0 MB read in 0.1 to 0.5 s (17 to 57 MB/s from the source)`), but sending to Google Drive stays at 0.57 to 0.64 MB/s the whole time (`sent in 12.8 to 14.1 s (0.6 MB/s to Google Drive)`, each `Drive upload: 4.0 MB piece in 6 to 7 s`). A 1.7 GB file took about 45 min.
Not proven whether it is the owner's line (about 5 Mbps up) or the app: I did not run a speed test. The owner can run one in a browser; I will report the number if they give it.
Ask: read the resumable-upload code in the Drive copy path and check
1. piece size (4 MB now): try 8 to 32 MB (a multiple of 256 KiB), fewer round trips;
2. one piece at a time: try 2 to 4 pieces at once, or a streaming upload with a bigger buffer, if the sender is not already saturating the link;
3. a log line with the bytes per second of the whole upload and the piece time, so a slow line and a slow sender can be told apart;
4. whether pieces wait for the read of the next piece (read took 0.1 to 0.5 s, small, but check it is overlapped).
Test on the PC after the change: same file size, report MB/s to Google Drive from the same `Drive copy:` line. The target is whatever the owner's speed test shows.

## #122 DOWNLOAD FINISHED: converter, Drive playback, Delete (23:00)
- The 720p copy (1.74 GB MKV, x264) finished at 22:51:55 (queued 21:22; about 89 min wall time with Kodi restarts and uploads paused during video). Job state `done`, job flag `plain: true`. Piece size dropped to 2.2 MB at the end and speed to 0.27 to 0.33 MB/s (earlier 0.57 to 0.64): so the upload is NOT a fixed 0.6 MB/s cap; worth checking the sender (see the upload note above).
- Converter: NOT exercised. No `preparation:` line, no "converting" on Library status (`0 converting` the whole time), no prepare-tmp use. A plain 720p x264 MKV is copied as is. To test the converter I need a title the app decides to prepare (ask: which file type or codec triggers it, e.g. HEVC / 4K / non-faststart MP4?). The coder's time-to-picture target of 5 s is therefore unproven.
- Time to picture from the Drive copy: Enter on "Play from beginning" to `HasVideo` 11.6 s (log: Creating Demuxer 6 s after Enter, streams opened 11 s). This is slower than the 5 s target and than the cached stream (6 s). The title also showed a context menu with Resume from 00:12:29 / Play from beginning because the earlier stream had saved a position.
- Library poster fetch: `Library posters fetched ahead: 1 asked, 1 stored, 0.4 s`. PASS for the log line; no grey box seen on the title's card in Search.
- Search results: cards without a poster show a dark box with red title (seen 3 of 21 in "Night of the Living Dead" results). Red title = in my Library / not available?; ask the coder.
- Delete: NOT proven. The Library manager page (Movies and TV Shows tabs, opened with `RunScript(service.kodi.ios.bootstrap,library_manager)`) draws the storage card and the search box and then only the TOP of the first row at the bottom edge of the screen. Down from the pills (9101/9102) never leaves the pills; a real pointer click on the row gives no focus (CurrentControlID empty) and no sheet. Same fault class as the Home bottom row: rows that stick out of the visible area get no mouse and no key. So an item's Play / Play on TV / Delete Movie sheet cannot be reached on this PC. Please fix the page height (header and storage card too tall) and I will test Delete on #123/#124. The owner's other Drive items (about 100 GB) were not touched.
- Cancel (earlier): the sheet's Cancel → Yes removed the queued item (verified).

## #122 DOWNLOAD AND CONVERSION: everything seen, and the finished download opened (23:05)
Correction first: at 22:53 I opened the wrong poster (Night of the Living Dead 2015, tmdb 363890, streamed through Elementum). That was not the download. The real check is below.
Opening the finished download (Night of the Living Dead 1968, tmdb 10331, 720p MKV, Drive copy):
- Search poster for a title already in the Library opens a small menu "Resume from ... / Play from beginning" instead of the Stream/Download sheet. Play from beginning: Enter to picture 2.96 s. Log: `Kodi iOS Library: Drive copy opened through the app proxy`, `Kodi iOS watch: fast path played a drive copy of movie (TMDb Helper skipped)`, then `Drive read: kind=range status=206` (headers 0.25 to 0.4 s). PASS, and it is 4x faster than a stream (6 to 13 s).
- It plays smoothly: Right key moved from 0:21 to 10:33, a seek to 50% resumed in 1.2 s (landed at 47:57, 98% cache level), no stall in 15 s.
- Not checked: audio track and subtitle names of this file; metadata (the owner earlier reported "downloaded movies don't show metadata": the card in Search shows the poster, title, year; I did not check the plot/cast page for it).
Issues seen with downloads, all of them:
1. After queueing a download a "Playback failed" box pops up (`Playlist Player: skipping unplayable item ... info=play`). (#123 test 9)
2. The download sheet "Started" shows the current time on each open; the Cancel confirm text is cut off. (tests 10)
3. A quality that is not cached (SD 2.8 GB) sat at "AllDebrid is fetching it" 0% for 12+ min; no timeout or hint. (test 11)
4. Uploads pause while a video plays and resume afterwards (34.3% to 34.7% only after I stopped; the 720p copy was 89 min wall time). The page should say so.
5. Upload speed: 0.57 to 0.64 MB/s with 4 MB pieces, 0.27 to 0.33 MB/s with 2.2 MB pieces at the end: not a fixed cap, see the sender note above.
6. A copy keeps going after Kodi is closed and started again (resumes at the same percent); good. But there is no log line for the restart resume, so a stuck job cannot be told from a working one: add one.
7. The converter never ran for this item: `0 converting` all the time, no `preparation:` line, flag `plain: true`. A plain x264 MKV is copied as is. Which file triggers the converter? I need such a title to test the 5 s target.
8. Library manager (Movies and TV Shows tabs) page: rows sit at the bottom edge, no key or mouse reaches them, so Delete of a finished download cannot be tested (details in the section above).
9. Search: cards without a poster (3 of 21) draw a dark box with a red title.
10. After a download finishes Library status shows "0 of 0 ready" (the finished movie is not counted); is "ready" meant to count finished downloads?
11. Exported log: Windows user name in paths (test 13).

## BUILD #124 PC RESULTS, part 1 (23:35). Fresh install from the CI zip (sha256 matches), Drive and AllDebrid signed in by the owner.
Install: log `Installed build: 124 | commit: a340088`. Test numbers are the ones in to-pc.md. No private data below.
1 PASS. Home: 100 Down presses stop on the last row (5010), Up goes to 5009; real pointer: last row 5010, second row from the bottom 5009, a third row 5009. Movies: 15012 / 15011. TV: 25011 / 25010. (Keys and real pointer. The real wheel is for the owner by hand.)
2 PASS. Audio sheet during a video opens ONCE (control 9910); one Backspace closes it and the video keeps playing. One Esc closes it too. (Same on the Subtitle sheet, opened once at 9920.)
3 PASS-ish. Cold show open: Friends 4.74 s, The Office 3.64 s, Breaking Bad 2.99 s to the seasons list (slower than #122's 2 to 3 s for the first open).
4 PASS. After playing an episode and stopping it: `Kodi Windows show listings: 24 saved episode lists dropped after playback` (first stop), `1 ...` (second), the next open of season 1 rebuilt (1.0 s) with all 8 episodes.
5 NOT DONE (Trakt sign out/in is the owner's).
6 PASS. `show warm: seasons and season 1 (N episodes)` 24 lines, none with 0 episodes, first 40 s after start. (I saw no `show warm pass:` summary line.)
7 first launch `precompile: 41 add-ons compiled in 9.6 s`; second launch not done yet.
8 FAIL. Subtitle sheet, no key, Download and apply: the sheet just closes, log `tracks: search en 'Stranger Things' None S1E1 via ` then `auto: nothing found`. No "Add a subtitle key first", no key page.
9 PASS. After queueing a download: `Kodi Windows queued box: closed a "Playback failed" box after a queued download (1)`; no box left on screen.
10 PARTLY. Download sheet "Started" shows a dash "—" now (not the current time). Cancel confirm text fully visible: "Stop copying Charade? What was copied is dropped." PASS. Sheet drawn whole, Pause and Cancel on screen.
11 NOT SEEN. Library status for a cached SD: "Uploading to Google Drive · 599 KB/s · 51 min left". I did not see the "Rarely cached quality" hint or the note about uploads pausing while a video plays (no uncached title tried; I played a video while it uploaded).
12 / 38 NOT RESULT YET. The quality sheet showed its cards 0.9 s after Stream for an episode, but the ranking (best-fit and focus moving to 1080p) finished only about 13 s later: log `find ... took 1.4 s`, then `check services` 11.5 s later (23:22:50 to 23:23:02, it was 2 s on #122), then `rank`. My early-Enter script did not fire (I matched the wrong window name); will retry.
13 FAIL. Export diagnostic log box shows the real Windows user name in the path (`C:\Users\<name>\Documents\Kodi Logs\Kodi-build-124-...log`), not <user>. The saved file: 16 lines still contain the name (was 199), 67 are masked. All 16 are Elementum lines with ESCAPED backslashes (`C:\\Users\\<name>\\...`: elementumd start args, TorrentsPath, LibraryPath, Profile, Home, Path, TempPath...), so the mask for single backslashes misses `\\`. No upload_id URLs, no alldebrid.com/f links, no emails.
14 PASS. Movies hero 14001: Tab goes to the Movies pill (102), Tab again back to 14001, Up x3 on the hero stays 14001. Found: on the pill Right does nothing (arrows cannot move between the top pills), Down from the pill goes to the hero.
15 / 39 PASS. Breaking Bad header: "8.4 2008 7 Seasons Drama / Crime". Seen: the first frame of the page (under 1 s) is drawn scrolled (Episodes and the season chips at the top, hero missing) and fills in after about 1 s.
16 / 40 PASS. Search results load: only a spinner and the back arrow, no "TMDb Helper" heading.
17 / 42 not yet.
18 Search list fetch 1.8 to 2.6 s (grid with posters about 4 s as before). 19 show page: saved (repeat) 0.75 s; warmed 1.2 s; cold 3 to 4.7 s. 20 episode list on screen 0.68 s (was 0.87). 21 episode click to Stream sheet 1.48 s (was 1.65). 22 quality tap to picture about 6 to 8 s (log: quality answer 23:24:32.7, Creating Demuxer 4 s later). 23 not exercised yet (see below).
26 PASS (Exit card text, buttons, Esc closes). 29 PASS (Home key: TV 24001, Movies 14001).
31 PASS. `Library posters fetched ahead: 28 asked, 28 stored, 5.6 s`.
32 PASS. Volume row and the audio stream row work (stream 0 to 1 by Enter). Odd: 3 Left presses took volume from 100 to 0 and 3 Right presses back to only 8 (too coarse, not symmetrical). Audio sheet lists a French track first (a French/Castellano release was picked as best-fit 1080p for Stranger Things S1E1; English is stream 2): the source ranker does not prefer English audio.
33 / 41 PASS-ish. In "Night of the Living Dead" results 2 of the first 21 cards have no poster (3 in #122); the title is now written on the card (centered, red italic, the title also repeats below, cut as "Night of the Livin..."): readable but ugly.
36 Two Trakt 401 lines at launch (account not signed in at that moment). Invalid params: `2 failed (ra423d164f8b62eb: Invalid params. [info=trakt_becauseyouwatched, 103 chars]; r4509474c3cd197e: Invalid params. [info=trakt_becauseyouwatched, ...]` (28 copies made): so it is the two Trakt "because you watched" rows that fail, while Trakt is not signed in.
37 not checked closely: art, plots and watched marks looked normal on the Breaking Bad page from the saved listing.
34 Cancel dialog PASS (No/Esc keeps the download); Pause/Resume and Yes not repeated on #124.
Download queued for the converter test (23): Charade (1963, public domain) SD 1.8 GB: queued at 23:14:48, uploading at 0.6 MB/s again (the same speed on a new install, so this is probably the owner's line).

## BUILD #124 PC RESULTS, part 2 (23:38)
17 / 42 PARTLY. Close (X) with a video stopped: process gone 10.2 s after CloseMainWindow (was 12.7 s). Log `Stopping the application...` 23:33:54, `exit guard: armed (4 s)`, then `exit waiting:` lines at 2.0 s and 3.0 s. Still alive at 3 s: `Thread-329@netwatch.py:56` and 6 `kodi-windows-photo` threads (waiting at threading.py:302). So netwatch and the photo workers are what hold the close; I did not see the exit end before about 10 s.
35 PASS. After Close (X) the Elementum daemon was gone, and the Drive upload picked up again right after the next start (`Drive copy ... 19.8% done` at 23:35, same 0.5 MB/s).
7 PASS. Second launch: `precompile: 41 add-ons compiled in 7.5 s` (9.6 s first launch). (It still recompiles all 41 every start, so the compiled files are not kept between starts, or they are checked each time.)
27 PASS. Providers page opens (control 9611), Down/Up move between rows 9611..9614, Up goes to the Check all button 9101; 22 providers, 20 not checked, "Nothing runs on its own". Sports tab content not checked.
12 / 38 still unproven: an early Enter on the quality sheet. On the retry the picture appeared with no Enter from me because the "Always pick for me" setting plays the best fit by itself on this install; the sheet was not shown (play started 7.4 s after Enter on the episode).
23 Converter not seen. Charade SD upload is at about 20% (0.5 MB/s). 1 copying, 0 converting; no `preparation:` line yet.
25 Download add/pause/cancel on #124: add, sheet, cancel confirm text seen; Delete from the Library manager page not retried yet.
Still open on #124 so far: 8 (subtitle key message), 13 (Windows user name in the export: 16 Elementum lines with `\\` slashes, and the box path shows the real name), 10 (Started shows a dash), 11 (hint not seen), the early `rank` wait (find 1.4 s then check 11.5 s later), cold show opens 3 to 4.7 s.

## BUILD #125 PC RESULTS (08:00). Fresh profile in a NEW folder (the old install folder could not be deleted by my tool), owner signed in to Drive, AllDebrid, Trakt, and saved a subtitle key. No private data below. Test numbers from to-pc.md.
Install: `Installed build: 125 | commit: ccd3106`. Zip sha256 matches the CI artifact.
44 PARTLY. First launch log: `startup: first-run checklist page`. I did not look at the page itself (the owner already worked through it), so cut-off text, key/mouse reach and Skip are NOT proven.
45 PASS. Accounts page: "3 of 4 services signed in". Down walks AllDebrid 9601, Add a service 9620, Add a playlist 9630, Google Drive 9603, Trakt 9604, Subtitles 9631, Profiles 9611; Up walks back; every row reachable. Trakt and Subtitles sit under OPTIONAL; Subtitles reads "Subtitle key saved". (Enter on Trakt opens the Trakt settings page, fine.)
46 PARTLY. The "Add a subtitle key" card opens from the Subtitles row (Enter), has Open key page / Paste key / Not now, text "Your key stays on this PC. It is never written to the log."; Esc closes it. I did NOT press Open key page or Paste key (key was saved by the owner). Log: `Kodi Windows subtitle key: saved (subdl)`; the only subdl line in the log; `api_key=` appears 0 times in the log (the apply line shows `...zip?api_key=…`, masked).
47 PASS (with a key). Subtitle sheet, Download and apply: `tracks: search en 'Stranger Things' 2016 S1E1 via subdl`, `30 found`, `applied ... (53008 bytes, speech not checked)`, `auto: English subtitles applied`: 3.7 s from Enter. (No-key case was already seen to be wrong on #124; not rechecked.)
48 PARTLY. Library manager (TV Shows tab): the whole page is drawn (storage bar, search, sort, rows). KEYS: Down from the first control (9101) does nothing in 10 presses, the rows are NOT reachable by keys. MOUSE: hover reaches the rows (9200, 9201, 9202), a click on "Crime in Progress" opens the show sheet (9400): there the stat cards (episodes / on Drive / ready for TV) are drawn overlapping each other (the 2nd box sits across the "0 MB" text), and Esc did NOT close the sheet (Backspace did). All shows listed say "0 episodes". Delete of a finished download NOT proven (no finished test download on this profile).
49 PASS. Export box path reads `C:\Users\<user>\Documents\Kodi Logs\...`. Saved file: 0 hits for the Windows user name (any case), 84 `<user>` masks, 0 emails.
50 PASS. Home: Tab hero 4001 to pill 101; Right 102, 104, 105, 106, then 9208 (top-right icon); Left walks back 106, 105, 104, 102, 101. Up x3 on the hero stays 4001 (does not reach the pills). Note: Right on the hero (4001) goes to 4002.
51 FAIL. Audio sheet volume: ONE Left press with the volume at 100 sets it to 0. Log: `audio sheet: volume 0 -> 0 (step -5)` (it reads 0 as the starting volume, so the step is applied from 0 or from a wrong reading, and the real volume then is 0). A Right press afterwards logged `volume 1 -> 6 (step 5)` (correct step). So the first read is wrong when the volume is 100, probably a percent/dB or 0..100 mix-up when it is at the top.
52 PASS (this episode). Stranger Things S1E1: best fit = cached 1080p 2.5 GB from apibay; audio list has ONE track, English DD+ 5.1 (the French/Castellano release of #124 was not picked this time). Rank line: `rank top=cached 1080p 2.5GB | cached 1080p 1.5GB | cached 1080p 1.0GB`.
53 PARTLY. Close (X): `Stopping the application...` 07:55:35.3, `Application stopped` 07:55:45.5, process gone 11.8 s after the close. `exit guard: armed (3 s)` only logs at 07:55:40.6, 5.3 s after Stopping starts (so the guard starts late). `exit waiting:` at 2.0 s and 3.0 s lists: Thread-615@threading.py:306, `kodi-windows-genre-photos@startup_loader.py:447` (new, still alive at 3 s) and 6 `kodi-windows-photo@threading.py:302`. netwatch no longer in the list. Elementum was gone after Close.
54 NOT RESEEN (Charade upload was on the old profile; I did not start a new upload).
55 PARTLY. `show warm pass: 12 of 12 shows, 242 episodes, 111.7 s` (a second pass `8 of 12 shows, 114 episodes, 80.1 s`; the warmer takes 80 to 110 s per pass); `precompile: 41 add-ons compiled in 7.7 s (0 .pyc files before, 1715 after: wrote 1715 new)`; quality: `[play +0.9 s]` check, `[play +1.3 s]` rank and `quality sheet answer`, `hand-over: direct in 0.3 s ... [play +2.8 s]`, `play result=play took=3.5s`. Not seen: `showcache: miss, built live (reason)` (no miss line), `Library index: total=` (no finished download). Early-Enter (38): I pressed Enter on the Stream/Quality sheet before it ranked: the pick started by itself, picture 9.0 s after that Enter (Enter on the episode to picture about 11 s all together).
56 SPORTS (2 games, `Live Now` from the Sports page). Both live games.
 Game 1 (Bournemouth v Arsenal, at 90'+5'): click at 07:52:17.9, game page draws at 07:52:23.5 (5.6 s), source search starts 07:52:25.6 (14 providers, started together, `5 threads alive`). Results trickle: i no match at 12 s, k JSONDecodeError at 15.5 s, then at 07:52:43.9 (18.3 s after start) 13 providers print `timed out` ALL at the same second; a SECOND pass then returns 1 stream (h, d, j, g at 25 s), a: 1, c: 2 (29 s), p: 3, l: 3 (39 s), n/q 0, o URLError, e/m/r no match. No `source check:` and no play: the page then said "This game is no longer listed" (the game ended at that minute). So 39 s from tap to the last provider answer, no result: lost time.
 Game 2 (Everton v Brighton, 90'+5'): click 07:54:00.6, game page 07:54:08.9 (8.3 s), search start 07:54:09.7; first stream j at +3.7 s (07:54:13.4), g at +11 s; `timed out` x7 (d n p r e q o) all at 07:54:27.9 (18.2 s after start); late answers d at 07:54:38.1 (+28 s), p 3 streams 42.6; `sports: source check: 0 of 4 already checked` at 07:54:40.6; the four checks are `Own working (720p 8000 kbps x10.38)` 07:54:42.6, `Own dead (no video came)` 44.5, `Own working (0p 3750 kbps x1.35)` 46.6, `Own working (0p 1798 kbps x2.64)` 46.7; `source check: done, 4 of 4 checked, 3 working` at 07:54:46.8. The checks overlap (4 results inside 6 s), so they run together. List shown: 3 sources (720p HD 12.5 Mb/s, Stream 5.1, Stream 4.8), Play button. Play click 07:55:03 to log `sports: play own-... from Own` 07:55:09.9, `own playlist read in 0.6 s`, `Creating Demuxer` 07:55:13.1, `opening surface observed AV start 7.875s after dispatch`: picture about 8 s after Play (add-on that played: "Own", the own source).
 TOTALS game 2: tap to sources list 46 s (8.3 s open the game page, 18 s first search wait, ~10 s for the late providers, 6 s source checks); Play to picture about 8 s.
 SLOW STEPS: (1) 14 providers all wait for the 18 s timeout (13 timed out at the same instant), then the late replies (up to +30 s) are used anyway, so the timeout does not buy anything; (2) game page 5.6 to 8.3 s to draw; (3) source checks start only after the search ends. One provider (k) JSONDecodeError, two (i, o) URLError: those are errors, not slow.
Open on #125: 51 (volume), 48 (keys cannot reach Library manager rows; show sheet stat cards overlap; Esc does not close the sheet; Delete not proven), 44/46 not proven by sight, 53 (genre-photos thread and guard armed 5 s late; still 11.8 s to close), sports 46 s to the list.

## BUILD #125 PC: SHOW ART/PLOT CHECK + SPORTS HOT FIXES (08:35). No private data.
SHOW ART / PLOT / PREVIEWS: PASS. Read from Kodi's own listings (TMDb Helper), 5 shows: every season and every season-1 episode has poster, fanart, plot and runtime (e.g. The Office 11/11 seasons, 6 of 6... S1 episodes all with thumb and plot; Stranger Things 8/8; Friends S1 24/24; Breaking Bad 7/7 seasons, 7/7 episodes; one more show 18/18). Season rows have no own thumb (1 of N, or 0), posters are fine. On screen (The Office): hero art, rating, "11 Seasons", season plot, season chips, each episode row shows a thumbnail, runtime, air date and plot; the focused row shows the play icon. TV tab hero (Law & Order: SVU) shows art, plot, Open/Info. All fine.
Seen once: Windows Firewall asked for Elementum (public and private networks) on the first start of the new folder (the owner answered it).
SPORTS SPEED, what the log says (own_sources.find): (a) 14 providers but only 8 run at once (WORKERS_MAX = 8), the other 6 queue; the whole search then stops at TIMEOUT 12 s + STEP 6 s = 18 s; every provider still running then prints `timed out` and its answer is THROWN AWAY. (b) Those late answers are real: `h/d/j/g: 1 streams`, `c: 2`, `p: 3`, `l: 3` arrived 7 to 20 s after the cut. (c) The source check and the list only start after find() returns, so a game with few quick providers shows "Searching for sources" for ever (seen: Athletic v Deportivo, 2 min; 2 providers answered 14 and 17 s after the cut, nothing was listed).
HOT FIX 1 (WORKERS_MAX 8 -> 16, all 14 at once): WORKS in the sense that the cut now comes at 12.9 s instead of 18.3 s after the search starts (the 6 queued providers no longer wait; the cut was 12 + 6). Answers from the slow providers did not get faster (they are the network/site), so first stream time varies from 3.7 s to 27 s depending on the game.
HOT FIX 2 (when fewer than 3 sources exist at the cut, keep listening up to 25 s more): WORKS partly. Monaco v Rennes: first stream `h` at +27.7 s, `a` +29.2 s; with the fix the list showed Play and 1 source ("Stream 4.0 Mb/s", checked working) at about +39 s; before the fix the same kind of search ended with 1 dead source and "Searching for sources" forever. It costs up to 25 s of waiting when the game has little. Diff: `hotfix-pack/sports/sports-search-125.diff` (own_sources.py only; 3 lines).
NOT TRIED, SUGGESTED: (1) start the source check and show the list when the FIRST stream arrives (emit already fires per answer), do not wait for find() to end; (2) a late provider's answer should be added to the list and checked, not dropped; (3) the game page takes 5.6 to 8.3 s to draw after the tap; (4) providers with JSONDecodeError/URLError could be skipped for a few minutes (breaker).

## BUILD #125 PC: AIRPLAY TEST (Tools > AirPlay test) HOT FIX TRIES (08:40). No private data. No AirPlay TV tried; only whether the library loads.
Result: the py38 libraries (pyatv, zeroconf, cffi, miniaudio, ...) do NOT load. Not fixed by a hot fix. What I found:
- Kodi's folder has `python3.8.dll` and `python3.dll`, NOT `python38.dll`. The cp38 compiled modules in `lib_airplay/py38` (33 .pyd files: zeroconf x18, aiohttp x4, cryptography, cffi, pydantic_core, multidict, yarl, frozenlist, propcache, charset_normalizer, _miniaudio...) are linked to `python38.dll` (CPython's usual name). Kodi's embedded Python is named differently, so Windows cannot find the DLL: `ImportError DLL load failed while importing _cache` (zeroconf), after hiding those, `... while importing _miniaudio`.
- Try 1: moved zeroconf's 18 .pyd aside so it uses its pure-Python files: zeroconf gets past (error moves to `_miniaudio`). Reverted (put back).
- Try 2: copied python3.8.dll to python38.dll in the Kodi folder: Python refuses: `ImportError Module use of python38.dll conflicts with this version of Python.` Removed the copy.
- Not tried (needs a build): a pure-Python path is not possible for cffi/cryptography/pydantic_core/aiohttp/_miniaudio (compiled only).
WHAT THE CODER MUST DO: build the AirPlay libraries for Kodi's own Python (named python3.8.dll): either (a) build the wheels against Kodi's python3.8.lib so the .pyd import `python3.8.dll`, or (b) use stable-ABI (abi3) wheels that import `python3.dll` and check that Kodi's `python3.dll` forwards to `python3.8.dll` (the `_miniaudio` module imports python3.dll and VCRUNTIME140.dll and still failed here; VCRUNTIME140.dll is in System32, so python3.dll is the one failing), or (c) run pyatv in a separate normal Python 3.11 that ships with the add-on and talk to it over a local socket. Then retest with an AirPlay TV on the network (T158-T163 still SKIP).
Kodi also has `shairplay.dll` (AirPlay RECEIVING from an iPhone) and `dnssd.dll` in its folder; receiving was never tested either: Settings > Services > AirPlay, plus the Windows firewall allowance.

## AIRPLAY: owner's direction (08:50)
The owner has an AirPlay TV on the same Wi-Fi as this PC, so the tester can run the real retest (T158-T163) as soon as a package loads the libraries. The owner wants AirPlay SENDING from the Windows PC to the TV only; AirPlay receiving (iPhone to Kodi) is NOT wanted, ignore it.

## BUILD #127 PC: AIRPLAY TEST (G) first result (09:45). No private data.
Install: `Installed build: 127 | commit: b309914`, fresh folder, new profile. Firewall asked three times (Kodi, Elementum, and the new helper "Python" from the add-on's embeddable Python 3.11): the owner had approved accepting them; all three were allowed.
PASS: `airplay spike: library loaded: pyatv ? in 1.7 s, helper Python 3.11.9 (Kodi Python 3.8.15)` (2.0 s and 16.2 s on later runs). The python38.dll problem is gone.
PASS (partly): scan `4 AirPlay devices in 6.0 s` the first time; later scans found only `2 AirPlay devices in 6.0 s` (models Unknown, AppleTV4KGen3). The "Send to which TV?" list shows friendly names, "What to send?" lists "Apple sample stream (needs internet on the TV)" and "A video file from this PC".
FAIL: PIN pairing with the owner's Apple TV (Bedroom): `first try failed: AuthenticationError`, Kodi shows a PIN keypad ("Enter the PIN the ..." heading is cut off), the owner read the 4-digit PIN off the TV and entered it with the keypad; 13 s later `pairing did not work` and `failed: AuthenticationError not authenticated`. No video was sent; nothing played on the TV. Tried 3 times (the first time nobody entered a PIN for 33 min and it ended with the same error; the keypad stays up that long).
Notes for the coder: (1) the keypad title is cut off ("Enter the PIN the ..."); (2) the second and third runs went straight from the scan to the PIN step without showing the TV list (it seems to remember the last TV); (3) check whether the PIN is requested for the right pairing protocol (Apple TV 4K needs AirPlay/RAOP PIN pairing vs Companion), whether the PIN is sent in the same pairing session that made the TV show it (the TV shows a new PIN each time pairing starts), and add the real pyatv error text to the log (only "AuthenticationError" shows). (4) a firewall allowance for the helper python.exe is needed on first use; the add-on could say so before.
Seen on the first-run page (test 44): the page is fully drawn, the description text "and can wait." is clipped at the bottom; Google Drive and Streaming got a green tick after the owner signed in and the big button then reads "Done".

## BUILD #127 PC RESULTS (10:10). Fresh profile in a new folder (`Installed build: 127 | commit: b309914`); owner signed in to Drive, AllDebrid, subtitles (Trakt NOT signed in). No private data below; I saw (and did not record) a live API key on the SubDL page the key card opened.
A1 Live Now: PARTLY. Wide rows with league headings and a game count, red LIVE, score, clock, thin bar, ">" at the end: drawn, nothing cut off. BUT the layout is off: the two teams are not at the far left and right; the first team (name, record, crest) sits just left of the centre block and the left third of the row is empty. Keys: Down/Up do NOT move between rows (focus stays on the first row after 3 Down presses); mouse hover reaches each row; click opens the game.
A2 Library page (library_manager): PARTLY. Toolbar TV Shows | Movies, slim storage bar, Recent, Search; posters SIX across, titles wrap. Down from the toolbar now reaches the first poster (fixed), but Right/Left/Down do not leave the first poster (stays highlighted), Up returns to the toolbar; Enter on the TV Shows toggle does nothing. Mouse works. Storage bar: the account text runs into the bar at the right ("... free · <account>" cut off). Every show says "0 ep" (7 shows; two entries "Phony"/"phony" duplicated). See DRIVE SCAN below.
A3 Show page from Library: PASS-ish. Three cards (0 episodes / 0 MB on Drive / 0 ready for TV) side by side, NOT overlapping; the Select and "..." pills at top right; "..." opens a menu at the right (Find Missing Episodes, Select Episodes, Delete Specials...); Esc closes the page, with the menu open Esc closes only the menu.
A4 PASS. A show with no episodes: card "Nothing from this show is on Google Drive yet / Find an episode and it appears here as soon as it starts copying."
A5 NOT TESTED (no download or finished movie on this profile).
A6 FAIL. Game page: the white Play capsule is at the LEFT (x about 30 to 430 of 1280), not centred; sources list rows (1080p HD 15.9 Mb/s, 1080p HD 17.1, Stream 6.8) have the small round play button at the right.
B7 PASS-ish. Monaco v Rennes: tap 09:54:52, game page 09:54:57.6 (5 s), search starts 09:54:58.5; first stream (h) 09:55:18.2 (+19.7 s); `source check: 0 of 2 already checked` 19.6; first `Own working` at 20.7; `n: late, still listening` 09:55:21.3; `n: late answer added` 09:55:23.8; a SECOND check run `1 of 4 already checked` 24.6 and `done, 4 of 4 checked, 3 working` at 09:55:26.7 (+28 s). Play was available from +21 s (before the last site answered). Picture 7 s after Play: `sports: start took ...`, `Creating Demuxer` 09:57:00.8, `opening surface observed AV start 5.859s after dispatch`.
B8 PASS. The "late, still listening" / "late answer added" flow works and the list filled in; never stuck on "Searching for sources".
B9 NOT CLEAR: k failed again with JSONDecodeError (first search of this profile, so no `resting` expected); reopening the same game showed `source check: 3 of 3 already checked` at once (cached) and no new search.
C10 FAIL (volume): audio sheet at volume 100: ONE Left press gives 0. Log: `audio sheet: volume 0 -> 0 (step -5, reading 0, sheet 0)` on each of 3 Left presses (reading is 0 although Kodi's volume is 100); then Right: `volume 1 -> 6 (step 5, reading 1, sheet 1)` and `2 -> 7`. So the sheet reads the volume as 0 at the start (and as 1, 2 after), the real volume then follows that wrong number.
C11 PARTLY (Close X): process gone 9.2 s after the close (was 11.8 s). `Stopping the application...` 10:03:55.5, `exit guard: armed (3 s)` 10:03:58.8 (3.2 s later, was 5.3 s; not "within 1 s"), `Application stopped` 10:04:03.8 (8.2 s). `exit waiting:` 2.0 s and 3.0 s: Thread-195@threading.py:306 (gone by 3 s) and only the 6 `kodi-windows-photo` workers; genre-photos no longer listed. Elementum gone. Target of under 6 s not met.
D12 PASS. Early Enter on the quality sheet (before the cards are ranked): the pick starts by itself: `quality sheet answer=1080p [play +2.8 s]`, `hand-over: direct in 0.2 s [play +4.1 s]`; picture 10.7 s after the Enter (sheet focus moved 9801 to 9802 at +3.4 s). New `[play +N s]` log tags are present. I did not touch "Always pick for me" (the sheet appears, so it is already off).
E13 PARTLY. First-run "Set up Kodi" page seen by sight: RECOMMENDED (Google Drive, Streaming) and OPTIONAL (Trakt, Subtitles, Notifications) all drawn; "and can wait." in the left text is clipped at the bottom; after the owner's sign-ins Drive and Streaming got green ticks and the big button read "Done". Not tested: key/mouse reach of every row, Skip, Notifications "Try it" notice (the owner turned Notifications on). `first launch: the cover stayed 5.2 s after the first-run sheet closed` (test 16 PASS).
E14 PARTLY. "Add a subtitle key" card: opens from the Subtitles row; Open key page opened Chrome on `subdl.com/panel/api` (the SubDL API page). Paste key NOT tested (no real key pasted). Esc closed the card.
E15 NOT TESTED (Trakt not signed in; the row shows a "Sign In" button).
F18 Full error: `Files.GetDirectory` on `plugin://plugin.video.themoviedb.helper/?info=trakt_becauseyouwatched&tmdb_type=movie&hide_unaired=true` returns `{"code": -32602, "message": "Invalid params."}` with no `data` field (Trakt not signed in on this profile).
F21 "0 of 0 ready" still shows (no finished download here); `Library index: total=0 ready=0 ... videos=0`.
F23/G see the AirPlay section above (library loads, scan finds devices, PIN pairing failed with AuthenticationError). Firewall prompts were allowed for Kodi, Elementum and the AirPlay helper Python (owner approved).
DRIVE SCAN (blocking the Library counts): library-index.json stays `checked 0.0, videos 0` forever; Library status says "Not checked yet" and "Check now" sticks on "checking now..." (65+ s, no log line, no Traceback); after a Kodi restart the same. Only one `preparation` line ever (`reason: drive_account_missing`, 08:57:11, before sign-in). ffmpeg.exe is present in service.kodi.windows.bootstrap/bin. Service is alive (library line each minute, 42 threads). Coder says it is the 8 s no-input gate and is fixed in the repo for the next build.

## BUILD #127 PC: addendum (10:25)
E14 "Paste key": PASS as done BY THE OWNER by hand (not seen by the tester): the owner pasted their key into the card on #127; Accounts then showed "Subtitle key saved", the key is stored (subtitle-keys.json has the subdl entry; value not read). Ctrl+V in the Kodi keyboard box was not checked separately. On #125 the saved key worked (Download and apply: 30 found, English applied in 3.7 s). Trakt sign-in page (E15): skipped by the owner.

## BUILD #132 PC RESULTS (11:30). Fresh profile in a new folder (`Installed build: 132 | commit: c3e57e1`); owner signed in. No private data.
First-run page (test 5): PASS: "and can wait." fully visible; new line "Windows may ask to let Kodi use the network. Choose Allow." visible.
Drive scan (test 30): FAIL: library-index.json checked 0.0 / videos 0 after minutes idle; one scheduler line only. (Coder found the cause: prepare_downloads=false on Windows skips the listing; fix 7652fe5 not in #132.)
Game page (test 33): Getafe v Real Sociedad (live): PASS: "Play best source" centred (about x 440-840 of 1280), "1080p 9.4 Mb/s", "6 ready . 3 checking", rows + "Show 6 more", no broken progress bar. W Carolina v Virginia: FAIL: stuck on "Searching for sources", no rows: first open search ended `1 of 1 checked, 0 working` but the page stayed in the searching state; a repeat open of the same game started NO search at all (no `Sports own` lines for 100+ s). (Fixed by coder 43a8395, not in #132.)
Live Now: PASS-ish: both teams on each side of the score with crests; row Down/Up not rechecked.
Library (tests 31/32): poster keys PASS: Down from the toolbar reaches the first poster (9400), Right moves 9400>9401>9402, Left moves back, Down from the first poster of row 1 reaches the first poster of row 2 (9406), Enter opens the show page; Up returns to the toolbar. Storage line PASS: "100.7 GB of 5 TB ... 4.7 TB free", no account text. Still FAIL: every show "0 ep" (scan), "Phony"/"phony" duplicate.
AirPlay (test 34) PARTLY: keypad title "PIN from the TV" in full; owner typed the PIN after 33 s: `pairing worked` (srptools 1.0.1 fix confirmed). Then `failed: HttpError ... code 500`; card "Sending failed: HttpError"; nothing plays on the TV. Second run (TV already paired, no PIN) with a hot-fixed installed helper (failure() logs frames): `failed in: http.py:495 send_and_receive <- http.py:422 get <- player.py:84 _wait_for_media_to_end <- player.py:68 play_url <- __init__.py:137 play_url`, again HTTP 500. So pairing + play request work; the TV drops/never loads Apple's sample. File route not tested (no .mp4; owner says streams and downloads matter, not a local file). Firewall prompt for the helper python appeared again and was allowed (owner pre-approved).
Audio sheet line: not captured (no video running at the time; #130 and #132).
LIVE TV (coder question): (1) no Live tab on Home (tabs: Home, Movies, TV, Library, Search) and none in the top icons; (2) Skin.HasSetting(Portrait.HasLive) and Portrait.Live both false; (3) log has no `tabs_sync` and no `Kodi iOS live:` line at start; no live_* file in addon_data; 0 Tracebacks; (4) opening it with RunScript service.kodi.ios.bootstrap,live (via openlib) WORKS: page "Live", "Live channels . 50 of 1,606 channels", tabs For you / Local / News / Movies / Kids / Docs / Shows, a "Local news" card "See your local stations / Choose your area", a News row with LIVE cards (logos and stills); log: `live: page built in 0.8 s (from what is saved, 50 channels shown of 1606)` and `page built in 5.7 s (with the guide fetched)`, `logos saved 24 of 24`. A click on the first News card (mouse) gave no picture within 30 s (not proven that it plays; click may have missed). (5) raw.githubusercontent.com and github.com both answer HTTP 200 from this PC.

## BUILD #133 / #134 / #137 PC RESULTS (Windows PC, 2026-12-13)

Seen on this PC only. No private data. Hot fixes were made to the installed copies only; diffs are in `hotfix-137/`.

### #133: 3 PASS, 2 FAIL
- PASS Drive scan (125 ready / 128 videos). PASS Live tab sync. PASS Settings. PASS show page (episodes ~26 s).
- FAIL Live Now page does not scroll. FAIL AirPlay (HttpError 500 on /playback-info).

### #134: 2 PASS, 3 FAIL, 1 fixed by hotfix
- PASS Customisation sheet (owner: Live pill a little buggy, not reproduced by me). PASS AirPlay pairing.
- FAIL Settings home ~90 px too tall. FAIL AirPlay: TV accepted POST /play then only spun. FAIL game-page / Live Now scrolling (wheel and PageDown do nothing on the game page; Live Now had no scrollbar).
- Fixed by hotfix: stale "ready / checking" counter on the sports game page (`pending = 0 if finished and not checking` in sports_source_view.build; now in 44d0bf6).
- Sports lag: tap to game page ~11 s, first content ~14 s after first tap, page XML loaded 3 times from re-taps, 30 "Non-Existent Control 9801..9830" exceptions before Live Now loads.

### #137: 8 PASS, 3 FAIL, 1 SKIP, 1 fixed by hotfix
- PASS Drive scan. PASS Settings home fits. PASS Customisation + Tabs/Live (pill flips, tab bar follows, buggy pill not reproduced).
- PASS AirPlay PC test picture (TV played it, pause and skip worked, stopped at clip end). PASS Apple HLS sample (played, pause/skip worked).
- PASS Play on TV icon is in the player overlay.
- FAIL plain https .mp4 web link: TV asks `FCUP_Response_URL` (type=unhandledURL), never plays, "never reported playing in 45 s".
- FAIL Drive movie, Play on TV icon: card "This video cannot be sent" (Drive proxy is 127.0.0.1 only). Card has two Close buttons.
- FAIL Drive movie opens slowly: ~34 s from tap to video. Between `Creating Demuxer` and `Opening stream` there are 59 Drive range requests (~0.5 s each) walking the whole 3-5 GB file (offsets 0, 38 MB, 133 MB ... up to the end, then back to the head).
- SKIP game page `first frame drawn` lines, scroll-bar drag, Live Now scroll bar (not tested on #137).
- Fixed by hotfix (needed for any AirPlay): helper cannot import `airplay_tvos26` (its folder is not on sys.path), so the TV spun. Fix = insert helper folder in sys.path before the import. Diff: `hotfix-137/airplay_helper.diff`. With it the picture and sample play.

### NEW: Drive movie cast works with a LAN relay (hot fix, PC-proven)
- `hotfix-137/playontv_ui.diff`: `classify()` returns `relay` for a loopback `/drive/` URL; `serve_relay()` is a 0.0.0.0 HTTP server that forwards GET/HEAD plus Range to the loopback Drive proxy and streams the body; the TV gets `http://<PC LAN ip>:<port>/video.mp4`.
- First try (45 s timeout): TV fetched through the relay (log `airplay relay: GET range=bytes=N-end`), scanned the file with many ranges that it abandoned (ConnectionResetError), and the helper gave up at 45 s.
- Second try: `hotfix-137/airplay_tvos26.diff` raises the wait 45 s to 240 s. **The movie played on the TV** (owner: "MOVIE PLAYED"). Relay log shows the TV read the file's tail (5141495808-5141505421), then head, then 7 MB chunks; started playing ~4 min after send (14:34:27 first request, last scan lines 14:37:58). Not proven: how long until the picture appeared; sound; pause/skip on the movie.
- Root problem is still the slow start: the TV and Kodi both walk the file with small ranges at ~0.5 s each through the Drive proxy. Suggest: cache the file's head and tail (16 MB each) in the relay and read ahead in big chunks, remux with faststart if converting is ever on, and show "Getting ready" instead of a timeout. Replace the fixed 6 s loader wait with the first `playbackState` event; the card progress bar never moves; log the reason when the icon says cannot be sent.

### Open issues
1. Ship the three hot fixes (sys.path, relay, 240 s wait).
2. Drive file start-up time (both on the PC player and on the TV).
3. Plain web link cast (`FCUP_Response_URL`).
4. Game page / Live Now scroll, sports lag, game-page timing lines untested on #137.
5. Loader delay (6 s), progress bar stuck, duplicate Close buttons.

## Tester, build 142 (commit 82fc1275): Drive download quota (2026-12-14)
1. All Drive range reads on Fall and Night failed with HTTP 403, reason downloadQuotaExceeded (17 logged 403s, all that reason). Build 142 logs the reason line as "Kodi iOS Drive 403 reason".
2. First failing request: Fall at 08:09:22 (local). Night range 403s from 08:11:14.
3. Night first byte through the proxy (one Range bytes=0-0 request): HTTP 206. The limit bites on larger reads, not the first byte.
4. Night cold: no picture in 120 s (quota). Fall cold: no picture in 120 s (quota).
5. Owner also tried Interstellar and Inception by hand: they fail too. Conclusion: account-wide Drive download quota (or per OAuth client), not the build and not one file.
6. Drive opens stopped. Next lanes (no Drive downloads): debrid/stream open, show and search timings, Live, Home first draw.

## Tester: Breaking Bad session timeline, build 142 (2026-12-14, from kodi.log; recorder started after this session)
1. 08:20:45.6 title click (show page, not downloaded title).
2. 08:20:48.1 show page parts drawn: about 2.5 s from click. Target 1 s: FAIL.
3. 08:20:57.1 season folder returned 7 items in 0.8 s; season opened as the page. About 11.5 s from click to season page. SLOW.
4. 08:20:58.2 episode list usable (focus playable 1).
5. 08:21:03.4 episode picked (item 2 of 7); a dialog opens.
6. 08:21:07.1 watch dialog offers Download or Stream; Stream picked.
7. 08:21:12.4 own sources search: 87 results in 1.5 s.
8. 08:21:14.3 quality sheet answered 4k (sheet took 1.9 s).
9. 08:21:15.4 source resolved: 4k, 1.86 GB, cached on debrid, play step 4.5 s.
10. 08:21:16.1 handle resolved; app asks Kodi to open (trace +8.2 s from start).
11. 08:21:17.3 VideoPlayer::OpenFile.
12. 08:21:22.1 Creating Demuxer (+4.8 s).
13. 08:21:24.9 Opening stream (video, audio, subs).
14. 08:21:29.3 Fullscreen video (first picture, approx.): 15 s from quality pick, 22 s from Stream pick. Target 10 s for streams: FAIL.
15. 08:21:40.6 app: "Slower while a video plays".
16. 08:22:00.4 warning: CVideoPlayerVideo::OutputPicture timeout waiting for buffer (stutter).
17. Glitch (owner): a page opened after the quality pick. The log has no page-open line at that point; the only window change is a dialog closing ("window '-' + dialog", 08:21:17.6). Not confirmed.

## Tester: Breaking Bad episodes 1 and 3, build 142 (from kodi.log, 2026-12-14)
Timings (ep 1 / ep 3):
1. Episode pick: 08:21:03.4 / about 08:22:08 (dialog opens).
2. Stream pick: 08:21:07.1 / 08:22:13.7 (+3.7 s / +5.6 s).
3. Quality answer: 08:21:14.3 (4k) / 08:22:18.1 (quality wanted, 4k, no sheet line logged) (+7.2 s / +4.4 s from the stream pick).
4. Resolved (play step 4.5 s / 3.3 s): 08:21:15.4 / 08:22:19.2.
5. Kodi OpenFile: 08:21:17.3 / 08:22:21.0 (+1.9 s / +1.8 s after resolved).
6. First picture (Fullscreen video): 08:21:29.3 / 08:22:25.9 (about 12 s / 5 s after OpenFile). From stream pick: 22 s / 12 s. Targets: stream 10 s, picture: FAIL on ep 1 and ep 3.
Glitches (window or path, timestamp):
7. 08:22:01.6 error: "Control 52 in window 10025 has been asked to focus, but it can't".
8. 08:22:04.2 to 08:22:06.6 Videos: focus 52, 9002, 52, 9002, 52 with item 3, 2, 4, 7 in 2.4 s (focus jumping).
9. 08:22:08.6 Videos + dialog, then 08:22:08.9 dialog on "-" (dialog opened twice in 0.3 s).
10. 08:22:08.7 "Continue did not use the remembered link: no remembered Umbrella" (watch path, not an error, but the Continue step falls through).
11. 08:22:08.9 to 08:22:13.8 plugin.video.themoviedb.helper: 14 info lines and 2 errors "XFILE::CDirectory::GetDirectory - Error getting special://home/addons/plugin.video.themoviedb.helper/resources/players/" (player list lookup, 08:22:08.89).
12. 08:22:10.6 Loading skin file (LOAD_ON_GUI_INIT): skin reload in the middle of the episode flow.
13. 08:22:13.746 EXCEPTION: Window id does not exist (add-on or skin window).
14. 08:22:03.2 to 08:22:03.8 Fullscreen OSD closes to "-" dialog, then Videos: video close and page return.
15. Ep 1 (08:21:05 to 08:21:10): "System + dialog" focus 9821, 9812, 9821, 9802, 9801 (busy dialog flashing between buttons for 5 s).
16. Ep 1: 08:21:17.6 "- + dialog, focus 0" right after OpenFile, then 08:21:25.4 "-" dialog focus 9851 (dialog during open).
17. Owner's "stream/download page after the quality pick": ep 1 has a "-" dialog at 08:21:17.6 right after the quality and open lines; no page-open line is logged there, so the page is not confirmed in the log.
18. 08:22:00.4 warning: CVideoPlayerVideo timeout waiting for buffer (stutter while Fullscreen OSD is up).
19. 08:21:40.6 app: "Slower while a video plays" (ep 1).
20. Both episodes: the TMDb helper plugin runs during the stream pick; check whether its player lookup adds to the 5 to 6 s of pick-to-open.

## 2026-12-14 fresh engineer: branch windows-pc-speed pushed (8348cf7 + 5 commits)
B back_guard (Back never lands on TMDb root, logs it). C scroll bars: episodes page, list 51, grid 53, Library show. D plot fades, focused row autoscrolls, list cursor on first unwatched. E focus alarms skipped on return from player, players folder made. F pvr_guard. G local fmp4: 32.0 s / 99 requests vs faststart 2.3 s / 2 (docs/design/WINDOWS-FMP4-OPEN-TEST.md). H not started. UI items need a rig render.

## 2026-12-14 engineer: H first step + handoff (windows-pc-speed 6 commits)
H done: Windows skips the 0.6 s hand-over probe (own_play.cached, nt only). Findings: the 'no remembered Umbrella link (player none)' line is a FIRST play of that episode, not a bug; re-entry code (ios_watch_dialog.fast_stream, portrait.progress_tracker saves getPlayingFile every 10 s) is shared and keeps the raw debrid link, so a re-entry test is still to run. Ep1 stream timeline (tap to picture 26 s): Continue to sheet pick 3.6 s, own_play find+rank+resolve 7.5 s, OpenFile to picture 12 s (4K, one connection). Resolve and the 12 s open are the big costs.
NEXT for a fresh engineer: (1) measure re-entry: play a non-Drive stream 40 s, stop, play again, 3 runs, read 'fast path'/'Continue did not use' lines; (2) the 12 s open of a 4K debrid file (Kodi reads one connection); (3) Windows has no 'Kodi iOS open timing' first-picture line: add it. Tools: scratchpad drive.py and range_server.py (JSON-RPC TCP 9090 driver, local 0.3 s server), not in Git. Local clone C:\Users\Balla\Kodi-Ios-pc, use python (not python3), core.autocrlf false.

## 2026-12-14 engineer: H measured (windows-pc-speed 8 commits, tip cc02c0a2)
Re-entry of a played non-Drive stream, build 142 + hot copies, 3 runs, stopwatch tap to picture: before 21.6 / 14.5 / 15.7 s, after link-check cap 16.6 / 12.3 / 13.7 s. App log (new Windows 'open record' line): first picture 9.0 / 9.2 / 10.4 s after the mark. Stages of the fast path: link check was 3.3-4.9 s, now 1.3-1.6 s; then Kodi's open of the 4K debrid link 5.8-6.2 s, plus 3.2-3.6 s to the first picture. FAIL vs 5 s target (median 13.7 s stopwatch). Next: port the kept opening (resume_cache.capture on stop, runtime.progress_tracker on_stop, remote_media route) so the open is served from disk; ~9 s of the 13 s is Kodi reading the link. Installed build 142 now holds hot copies of ios_watch_dialog.py, own_play.py, runtime.py (backups *.orig-h next to them).

## 2026-12-14 engineer: build 143 bounce bug fixed on windows-pc-speed (tip acc5d8ef)
Cherry-picked the iOS ISSUE-774 commits (a1317230, db9669e0, d7204183, 25cf21a1, ccf954fe) from claude/ios-stream-open, one conflict (docs/ISSUES.md, kept both). Windows-specific: migration/windows/ui/watch.py drew its OWN get-it page (spinner + 'Finding sources') and its own wide hand-over card inside DialogBusy; patch_busy matched the card by the old exact condition, so after the iOS change it found nothing. Now: page static, card static and tied to KodiIOS.SheetHolds, patch_busy matches by prefix. Tests green here (windows ui/runtime/package/payload, pages, watch_get, stream_quality, stream_open_speed, own_pipeline). Not run on a build: needs the next build and a retest (Stream, pick a quality, watch for any page between sheet and picture). Repo renamed onlykappa/Kodi-Reimagined; local remote updated. Pre-existing on a Windows host (pass on Linux CI): test_remote_media KodiPlays DIRECT_ONLY, test_own_cache_route Cap.

## Build 144 retest (windows-pc-speed d3d0cc26 hot-copied: remote_media.py + runtime.py)
1. Bounce fix: Stream then quality pick: get-it page shown once, sheet then holds ring + Opening to the picture, no loader, no "Finding sources" on the get-it page. PASS (contact sheet frames).
2. Back from episodes page lands on the show page (seasons), not TMDb root; back guard log silent. PASS by RPC (episodes opened directly, so a full user path is not covered).
3. Scroll bar visible on the episodes page. Plot fade/first-unwatched and PVR guard not verified visually (no log line seen).
4. First open, 3 non-downloaded Breaking Bad episodes, driver tap to picture: 15.0 / 15.6 / 18.2 s (median 15.6, target 10: FAIL). About 4 s of that is the sources search, 4 to 5 s Kodi open of 4K debrid link.
5. Re-entry (kept opening served from disk, 25 s after the stop so the capture finished): 4.3 / 3.8 / 4.3 s tap to picture (target 5: PASS). Immediately re-opening after stop while the capture still runs: 10.5 / 19.3 / 13.1 s (capture contends).
6. No Drive downloads. Kodi stopped.
BATON: advisor

## Advisor list after build 144: items 1 and 2 (no new commits on windows-pc-speed; tip still d3d0cc26)
1. FIRST OPEN stage timeline, 3 fresh runs, app clock tap to picture 12.2 / 10.5 / 10.3 s (stopwatch 13.6 / 15.2 / 15.3 s; the stopwatch adds ~3 s of get-it page and sheet before the tap). Per run: plugin entry to link ready 3.5 to 4.2 s (find 1.1 to 1.4 s on 20 sites, rank 0.6 s, resolve 0.9 s, TMDb request build ~0.8 s), 0.9 s Kodi hands over, Kodi open 4.5 to 7.2 s, picture 0.6 to 0.8 s. 4K picked was 1.4 GB, so file size is not the cost.
   Kodi debug log of the open: five serial HTTP setups of ~0.9 s each (type probe, open, second open by the file cache, Cues at the end of the file, back to the start), then 0.35 s stream probe.
   Tried, no gain, NOT committed: (a) cache route on for first opens: the broker read the first 4 MB block in 2.2 s and gave up at 3.1 s (1 of 3 blocks), so the hand-over still went direct and cost 1.5 to 4.8 s extra; DIRECT_ONLY stays. (b) setContentLookup(False) on the web link: Kodi still logs the type probe on every open (the resolve goes through TMDb Helper), so no effect. (c) season counts file cache: written, but the entry to first-check gap stayed ~2.0 s, no measurable gain. IPv6 off: no advancedsettings and no IPv6 address on this PC, so not the cause.
   What would cut the Kodi open: a broker first read of small blocks (e.g. 256 KB for the file start and Cues, in parallel, ~1 s) instead of 4 MB blocks that take 2 s each on this line, then the cache route is worth turning on for first opens. That is a change in remote_media block size and its first-answer wait, shared with iOS, so I want your go before touching it. Pre-resolving at the get-it page would save the ~4 s handoff but spends debrid requests on every page view.
2. CAPTURE CONTENTION does not reproduce. The capture stops 0.16 s after the plugin enters (log: stopped early). With the opening kept, immediate re-open after Stop reached the picture in 1.7 / 2.9 / 3.1 s (lock wait, old-source close and factory ~0 s per probe). The 10 to 19 s seen earlier was the very first capture of that link plus my driver's blind Select presses. No change needed.
3. Plot fade / first-unwatched / PVR guard visual check not done yet (next).
Kodi stopped, hot copies restored to the pushed code, debug log back off.
BATON: advisor

## Item 1 follow-up: small first-read blocks in the cache broker (owner said try it). Tried in the hot copy only, NOT committed
1. 1 MB blocks + cache route on, 3 first opens: first run 1 of 3 blocks at 3.5 s then direct (handoff 8.7 s); runs 2 and 3 went direct at once (breaker: server did not answer the cache in time a moment ago) with +1.5 to 1.8 s of preflight. Stopwatch 18.8 / 17.6 / 16.5 s, worse than direct (13.6 to 15.7 s).
2. The debrid server's first answer to a single request is 1.3 to 1.5 s (preflight), so Kodi's ~1 s per connection in its open is server latency, not block size. A broker cannot beat that without parallel connections, which this host family refuses (SERIAL_PIECES=2).
3. Result: Windows first open stays direct. Floor on this line is ~10 s app clock: ~4 s search/resolve + ~4.5 to 6.5 s Kodi open. Remaining real levers: start the search before the Stream tap (spends debrid calls per page view) or reuse the last resolved link for the same title within minutes. Neither done.
Kodi stopped, hot copies restored. Tip still d3d0cc26.
BATON: advisor

## Items 3, A and B (build 144 + hot-copied 5121832f)
3. Visual check by screenshot: scroll bar visible on the episodes page, focused row is a card, text crisp at 1600 px. PVR guard PASS: Live TV, Radio and Guide each closed the stock box (log count 3), no dialog left. Plot fade NOT visible (the plots on that page are short, the fade only bites long ones). First-unwatched NOT testable (needs watched data in the owner's account).
A. Source-list cache already exists in shared code (own_prefetch Store, 48 h, keep/take in own_play) and works on Windows: open, back out of the sheet, open again: log "find: used the saved search (N sources, 11 s old)". 3 runs, handoff cold 4.0 to 4.6 s vs cached 2.4 to 2.8 s; app-clock first picture 9.1 / 9.6 / 8.6 s cached (stopwatch 11.2 / 10.9 / 9.6). Resolve (~1 s) and Kodi open remain. No commit needed. Same-season next episode is a different search, not cached; not done.
B. Commit 5121832f pushed: Windows ranks the best 1080p before 4K (rank_key; Best match and the BEST FIT tag read ranked[0]); stored sources still lead; 4K stays listed; no 1080p means 4K leads. Tests: scripts/test_windows_rank.py (5), three existing ranking tests pinned to the posix order.
   1080p, app-clock first picture, 13 runs on build 144: 9.1 / 8.9 / 9.6 / 8.5 / 10.4 / 11.0 / 11.5 / 10.5 / 11.0 / 10.7 / 9.0 / 11.3 / 11.1 s: median 10.7, worst 11.5. First three alone: median 9.1. Target 10: BORDERLINE MISS on the median over all runs.
   4K (4 GB or less here), 3 runs on a fresh show: 10.7 / 9.6 / 12.8 s, median 10.7, worst 12.8. Target 15: PASS.
   Stage split is the same for both: handoff 3.6 to 4.5 s, Kodi open 3.4 to 6.5 s, picture 0.6 to 0.8 s. The file size does not move the open time on this line; ranking 1080p first costs nothing but also gains nothing in speed here. Note "Keep my quality for the season" and Auto select override the ranking inside a season once a quality was played, so Best match only decides the first episode of a season.
Kodi stopped, hot copy matches the pushed code. Tip 5121832f.
BATON: advisor

## 1080p-first reverted (7ec132cb, pushed) and the recommendation design note (NO CODE yet, for review)
Revert: windows-pc-speed 7ec132cb reverts 5121832f whole (rank_key, the three pinned tests, test_windows_rank.py). Windows ranks like the phone again. Suites pass, check_project unchanged.

What rank_key already does (own_pipeline.py, do not duplicate), in order: stored on the debrid service first (cached, then unchecked, unknown, uncached); for an uncached episode a single-episode torrent before a season pack; sources flagged bad by the source-speed memory last; foreign-language dubs (French, German, Italian...) after the rest unless the name says English or VOSTFR; heavy last (disc copies, ISO/BDMV, over 40 GB, or average bitrate over the connection limit, limit = 0.7 x measured stream speed, between 4 and 20 Mbit/s, 10 when unknown); live peer count for uncached; resolution; bigger size as a bitrate proxy (capped at 40 GB); an audio bonus (Atmos, TrueHD, DTS-HD, DD+) and an HDR bonus (HDR10, DV); sources that opened fast before; seeders. Burned-in subtitles are removed unless nothing else exists. "Keep my quality for the season" and Auto select decide the quality bucket on later episodes.

What is missing (found by reading, not guessed):
1. CAM / TS / screener copies: the own pipeline has no demotion for them (the old Umbrella picker had a LOW set: CAM, SCR, TS, HDCAM, TELESYNC). A cached, large CAM copy can rank first. Fix: put them after everything else, keep them only when nothing else exists.
2. HDR and Dolby Vision get a bonus with no look at the display. On a screen that is not in HDR mode, HDR10 needs tone mapping and DV profile 5 (no HDR10 fallback) can show wrong colours. Fix: give the bonus only when the PC's display is in HDR mode (Kodi can report it), otherwise no bonus and DV-only files after plain HDR10 or SDR.
3. Codec is never looked at (nothing for HEVC / x265 / AV1 / x264 / 10-bit H.264 in own_pipeline). On a PC: AV1 and 10-bit H.264 (Hi10P) can fall back to software decode and stutter on older GPUs; HEVC and 8-bit H.264 are safe. Fix: demote AV1 and Hi10P unless the GPU is known to handle them.
4. The bitrate check uses a guessed length: the log says "length=45 min (guess)" for episodes, 110 min for films, so a long film or a long episode is judged wrong. Fix: pass the real runtime that TMDb already returned to the ranking (make_fit(runtime=...)). Cheapest real gain.
5. Smooth play uses the measured stream speed, but I have not seen on Windows where that number comes from or how often it is refreshed (log: limit=14.6). Needs checking that the Windows service records stream speeds like the phone does, otherwise it stays at the default 10.
6. Same release as last time: nothing prefers the release group or site the owner last played for this show (same encode keeps audio and subtitle timing consistent). Fix: a tie-break after the quality bucket, from the saved last-played link record.
7. Language: only named dubs are demoted. Subtitle availability is not checked (Kodi shows what is inside the file); fine for now.
Measured facts that shape this: on this line 1080p and 4K open in the same time (Kodi open is server latency, 5 requests of ~1 s), so resolution is not a speed lever; what can hurt is a bad release (1), wrong colours (2), software decode (3) and a bitrate over the line (4, 5).
Proposal, in this order of value for the owner: (4) real runtime, (1) CAM/TS last, (2) HDR bonus only in HDR mode, (3) codec demotion, (6) same-release tie-break. All Windows-only (nt guard) first, so the phone is untouched until proven; offline test = replay the saved source lists (own-prefetch.json keeps real found rows) through rank and compare the top 3 before and after, plus unit tests per rule. Nothing built until approved.
Handoff timeline (1080p/4K, 3.6 to 4.5 s): plugin entry to first search request 0.8 to 1.0 s (request build), search 1.1 to 1.4 s, cache check 0.6 to 0.8 s, rank 0.1 s, resolve 0.3 to 1.3 s. Search and check already overlap (EarlyCheck). Next I am looking at the first 0.8 to 1.0 s and at the 0.9 to 2.0 s between "telling Kodi to open" and Kodi's OpenFile.
BATON: advisor

## Recommendation item 1 built: real runtime in the ranking (commit 1a0af032, pushed, owner approved)
Windows only (nt guard in own_play.start_runtime_lookup): a thread beside the search reads the film's or the exact episode's runtime from TMDb (cached a week), joined for at most 1.5 s when the fit is built; other systems keep the guess. 7 new tests (scripts/test_windows_runtimefit.py); related suites pass; check_project unchanged.
Verified on build 144 + hot copy: log "rank fit limit=14.6 length=47 min" for a Better Call Saul episode and "length=136 min" for The Matrix, no "(guess)" (before: always 45 and 110). Handoff unchanged (4.1 and 4.5 s), so the lookup costs nothing on the critical path. Tap to picture 11.1 and 11.6 s app clock, same as before.
Next in the approved order: (1) CAM/TS last, (2) HDR bonus only when the display is in HDR mode, (3) codec demotion, (6) same-release tie-break. Not started; say go or reorder.
BATON: advisor

## Recommendation item 2 built: cinema and screener copies last (commit aa38f8f4, pushed)
Windows only (nt guard, low_copy first in rank_key): CAM, HDCAM, TS/HDTS, telesync, TC/telecine, SCR/DVDScr, R5, workprint go after every other source, even one the service must fetch, and are used only when nothing else exists. Whole tags only (DTS-HD, Camp, TS3, Scream untouched). 5 tests (scripts/test_windows_lowcopy.py); related suites pass; check_project unchanged.
Real-data check: 5691 rows from 45 saved searches on this PC: 1 flagged (a real DVDScr), no false positive. Rare in these lists, so the gain is insurance for new films.
Smoke on build 144 + hot copy: A film (TMDb 680, 154 min) opens fine, "rank fit length=154 min" (real runtime), picture 10.1 s app clock, no errors.
Next: HDR bonus only when the display is in HDR mode (needs a Kodi display check first), then codec demotion, then same-release tie-break.
BATON: advisor

## Recommendation item 3 built: Dolby Vision without HDR10 last, HDR bonus only in HDR mode (commit 1f4874ba, pushed)
Windows only (nt guard). (a) dv_risk in rank_key, after "heavy": a file named DV / DoVi / Dolby Vision with no HDR10 or HDR tag goes after every file that shows right colours (profile 5 WEB-DL rips are purple and green without Dolby Vision hardware). (b) hdr_bonus: the HDR/DV tiebreak is given only when Kodi says the display is in HDR mode (own_play.display_hdr reads System.HasHDR / System.SupportsHDR into fit['hdr']); unknown keeps the bonus, other systems unchanged.
Tests: scripts/test_windows_hdr.py (7); related suites pass; check_project unchanged.
Honest limits: this PC's display reports no HDR (both infos false, 2880x1920 SDR), so the HDR-on branch and whether those two Kodi info names exist are unit-tested only, not seen on an HDR screen; if a name is wrong the failure direction is losing a small tiebreak bonus, never a worse pick. Replay over 46 saved real source lists (5.7k rows, 38 DV-only rows, 130 HDR/DV-tagged): no top pick changes today, so this is insurance, like the CAM/TS rule.
Smoke on build 144 + hot copy: episode opens, "rank fit length=43 min", picture 10.7 s app clock, no errors.
Next: codec demotion (AV1, 10-bit H.264), then the same-release tie-break. Say go.
BATON: advisor

## RECOMMENDATION BATCH READY FOR REVIEW AND ONE BUILD: windows-pc-speed tip 59bdb078 (all nt-guarded, one commit each, pushed)
1a0af032 real runtime from TMDb in the bitrate test (was a 45 / 110 min guess).
aa38f8f4 CAM / TS / telecine / screener copies last (whole tags only; 1 of 5691 real rows flagged, a true DVDScr).
1f4874ba Dolby Vision with no HDR10 layer last; HDR bonus only when Kodi says the display is in HDR mode (unknown keeps the bonus).
733cf62f AV1 and 10-bit H.264 after hardware codecs at 4K, ties only below; new gpu_probe start-up worker reads the adapter once (this PC: "AV1 hardware decode yes", Iris Xe), unknown counts as no, the log never names the card. 7ec132cb earlier reverted the 1080p-first rule.
59bdb078 prefer the release group that last played for a show (new last_release module, userdata/last-release.json, 90 days, 80 shows); never beats stored state, resolution or codec risk. Verified live: after two plays the file holds one group for the show.
Tests: test_windows_runtimefit (7), lowcopy (5), hdr (7), codec (13), lastrelease (13), related suites (own_pipeline, edges, stream_quality, own_prefetch, runtime, package) pass; check_project unchanged (197 baseline, 0 new). Build 144 + hot copies: opens fine after each item, no errors.
Honest limits: on the 47 real saved source lists NO top pick changes under items 2 to 4 and none under item 5 (group available in 5 of 44 next-episode pairs), so these are protection for the cases that bite (a CAM, a purple DV file, AV1 on an old card, mixed releases), not a visible change on the lists I have. The HDR-on branch and the exact Kodi info names for HDR cannot be seen on this SDR display (unit-tested only).
Still on my list from you: the 1080p handoff (3.6 to 4.5 s) and the 0.9 to 2.0 s gap between telling Kodi to open and OpenFile; the Continue case under 5 s (resume from a partial position). Doing those next unless you redirect.
BATON: advisor

## HANDOFF TIMING: found the 0.9 to 2.0 s gap, fixed (8cec26e2, pushed, Windows only); Continue case measured
1. The gap between "telling Kodi to open" and OpenFile was NOT my script (setResolvedUrl returns in under 5 ms; skipping the quality-card linger and listing the live threads changed nothing). With Kodi debug logging on it is Kodi's own HTTP HEAD "what type are you" (CCurlFile::GetMimeType) against the debrid host, on the app thread right after the plugin hands the link back: 0.9 to 1.2 s (a plain local file opens in 0.03 s).
2. Cause in Kodi 21.3 source (FileItem.cpp / PluginDirectory.cpp): GetPluginResult reads the item's mime type; an empty one triggers the lookup, and UpdateMimeType throws away "application/octet-stream" and asks again. So setContentLookup(False) alone (my earlier try) and an octet-stream preset both fail. A real video type with lookup off survives. Fix: direct http(s) links on Windows carry "video/x-matroska" and no lookup (the stream's own response still wins at open, demuxer unchanged). Local engine URL unchanged.
3. Measured on build 144 (same show, 5 + 2 opens): setResolvedUrl to OpenFile 0.9 to 2.0 s before, 0.04 s after, no probe logged. First picture on the app clock 10 to 11 s before, 6.6 / 8.5 / 6.8 / 8.7 s after (5 opens, picture clock moving each time). Tests: test_windows_mimepreset (5), related suites pass, check_project unchanged.
4. Continue / re-entry case (kept opening): 4 cycles, tap to picture 2.2, 3.0, 3.0 s by stopwatch (first cycle 6.1 s: first-ever capture plus my driver's dialog presses); the app's own line says 1.5 to 1.7 s after the tap. Target 5 s PASS.
5. Handoff stages from probes (first open, cold search): plugin entered, chooser done +0.1 s, request built +0.4 s, pipeline start +0.6 s, find answers +1.2 s, rank +2.3 s, link resolved +3.8 s. The request build (0.4 s, was 0.8 to 1.0 s earlier) is no longer the big piece; resolve 1.1 to 1.5 s and the cache check are. Candidate still open: overlap the resolve with the end of the rank.
6. Tried and dropped (no gain): releasing the search pool workers from the interpreter-exit join (the executor workers were not the wait).
Net: open on this line is now about 7 to 9 s on the app clock (was 10 to 11). Whole recommendation batch plus this: tip 8cec26e2 on windows-pc-speed, ready for review and one build.
BATON: advisor

## OVERLAP RESOLVE WITH RANK: measured, NOT built (needs your call); build 147 table waits
1. Rank takes about 0.1 s and resolve already starts the moment rank ends, so nothing overlaps today. The only room is BEFORE rank: from find end to rank is 0.55 to 1.0 s (the check of the remaining candidates), and rank to link resolved is 1.0 to 2.0 s (resolve).
2. A speculative resolve of the best cached row during that check could save at most 0.5 to 1.0 s. The cost: resolving adds the torrent to the owner's debrid account and unrestricts it. When the final rank picks a different row (a late check finds a better one) the speculative one stays as a stray torrent on the account, and debrid hosts rate-limit adds. I do not think 0.5 s of a 7 to 9 s open is worth account clutter, so I did not build it.
3. Safer variants if you want one: (a) start the resolve only when the early check already holds a row that no later row can beat (same resolution bucket as the best seen, stored, no better quality still unchecked), (b) rank on the early check when it already has 3+ stored rows of the top bucket and let the late check only refine (risks the pick). Tell me a, b or skip.
4. Build 147: downloading it needs the owner's yes in chat; I will ask when you say it is green. Then the full 3-run table on the installed build: new 1080p, new 4K, re-entry, Continue, immediate re-open, plus plot fade (long plot) and first-unwatched.
BATON: advisor

## AIRPLAY STEP 1 (no TV used): root cause for seek and skip, test plan, linked/reachable check
Device names, IDs and keys are not in this note on purpose ("the TV" = the owner's Roku TV).

**Linked and reachable.** A read-only scan (plays nothing) sees 6 AirPlay devices; exactly 1 matches the owner's TV name (case-insensitive exact), no other close name. It is reachable. It is NOT in the saved pairing store: the one key this PC holds belongs to a different device that is not on the network now (builds 142 to 144 carry no key file at all, userdata was copied without one). So: reachable, unpaired here. A Roku usually asks no PIN; if it shows a code, the owner types it on the PC keypad, never in chat.

**Root cause, skip +-10 (code and log, nothing guessed):**
1. Build 139 log, 20:27:16 to 20:27:26: "seek sent: position unknown source=skip +10 ... remote=skip_forward" then "seek answered: remote skip_forward ok=True". The Now page had no position, fell back to pyatv's remote_control.skip, the helper answered ok, and nothing moved (ISSUES.md WIN-141 item 6/7: it even paused the TV via setRate). airplay_tvos26.remote() has no skip entries (only pause/play/stop), so skip always fell through to pyatv, which does not reach this stream (its own docstring says so).
2. Since 84c6b22c the fallback is gone: playontv_ui.py worker `skip` sends a seek only when state['position'] and state['total'] are known, else logs "skip: the position or the length is not known yet, nothing sent". Position is COUNTED by the helper (airplay_tvos26.track) from the first 'playing'; length comes from Kodi (start message `length`). If either is missing the +-10 buttons do nothing.
**Root cause, seek bar:** seek is `tvos26.seek` = POST /scrub?position=N on the RTSP connection (airplay_tvos26.py:228). The code itself says "not proven" for this flow. No saved log contains a "seek answered <code>" line, so nobody has seen the TV's answer. Two failure shapes both match the owner's report: (a) code >= 300: helper returns SeekRefused, nothing moves; (b) code < 300 but ignored: seek() then sets ACTIVE position to the target OPTIMISTICALLY (line 239), so the bar and time jump while the video on the TV stays put. (b) is what "the bar does not work" looks like.
**Likely missing piece: the TV's own answer is thrown away.** Build 139 log shows the TV sends event name=timeJumped with position={flags, value, timescale...} (a CMTime). event_progress() accepts only int or float, so that dict is ignored: we never learn the real position after a jump, and cannot tell (a) from (b) or verify a skip.
**Second suspect:** helper line 137-139 applies the tvOS 26 queue patch to the AirPlayV2 class for EVERY receiver. The owner's TV is a Roku, not an Apple TV, so it gets the Apple-TV queue flow (insertPlayQueueItem, /command, /scrub). Whether a Roku takes that flow, or wants the classic AirPlay HTTP /play, /scrub, /rate, is not known. cast_cache.py and cast_preflight.py are the shared cast path; I have not found an AirPlay seek or skip route in them (the AirPlay start goes through airplay_relay.py).

**Fix plan, one commit each, unit tests each, nothing sent to a TV until the owner says ready:**
1. Parse CMTime (value / timescale) in event_progress and log timeJumped / position events (counts, no names). Gives ground truth.
2. seek verifies: send the request, then wait up to 2 s for a timeJumped / position event near the target; return ok only if seen, else SeekRefused with the answer code logged. No more optimistic position.
3. If /scrub is refused or ignored: try the queue-message route (same /command channel that pause uses), candidates tried in order on the TV, the first that yields a timeJumped within 2 s wins and is remembered per device.
4. Skip +-10 = seek relative to the TV's REAL position (from 1), not the counted one; when the position is unknown, ask the TV once (state) before giving up, and say so on screen instead of silence.
5. Choose the flow per device: log which flow ran; if the Roku refuses the Apple-TV queue flow, fall back to the classic pyatv play for non-tvOS-26 receivers.
**Performance targets (measured from the log timeline, counts and seconds only):** cast start (press to state playing) under 10 s, stretch 5 s, on a small clip and on one normal film; seek (release of the bar to the TV position event) under 2 s; skip +-10 lands within 1 s of target; pause/resume under 1 s; Watch on this PC resumes within 2 s of the TV position.

**Owner line (send to him):** "Turn the Roku TV on and wake it (not standby), same Wi-Fi as the PC, AirPlay switched on in its settings. Tell me when ready; I will cast the small built-in test clip first, then one title that is NOT a Drive download (your pick). If the TV shows a code, type it on the PC keypad, not in chat. Also confirm in chat that this TV replaces Bedroom (2) for tonight's tests."
BATON: advisor

## AIRPLAY: owner confirmed the Roku TV replaces Bedroom (2); fixes 1 and 2 pushed, TV test waits for "TV ready"
1. 74ad4771: the TV's timeJumped position (an Apple CMTime: value / timescale) is now read (event_progress ignored it before) and logged as "timeJumped: the TV is at N s". Test added.
2. 6bab2b2f: seek returns success only when the TV's own timeJumped lands within 4 s of the target within 2 s; otherwise "seek not confirmed", the counted position is NOT moved (it used to jump on a guess, which is what a dead seek bar looks like), helper answers SeekRefused. Skip +-10 uses the same call and now starts from the TV-confirmed position. 6 new tests.
3. Not built yet, because they need the TV's real answers: step 3 (other seek routes if /scrub is refused or ignored, chosen by which one yields a timeJumped) and step 5 (flow per device: the helper applies the Apple-TV queue flow to every receiver, the owner's TV is a Roku). Step 4 (skip from the real position) is covered by step 2 once the TV confirms.
4. Test suite: test_windows_airplay has 3 failures that are the same on the untouched base (the embedded-Python helper tests give WinError 216 on this host) plus one relay timing flake that did not repeat in 3 reruns; check_project unchanged.
5. TV test plan (after the owner says the TV is ready): hot copy of 74ad4771 and 6bab2b2f into build 144, scan, read the chooser list, pick only the exact-name match, cast the small built-in test clip, log "seek answered <code>" and the timeJumped lines for 3 seeks and 3 skips each way, then one non-Drive title. Targets as in my previous note.
BATON: advisor


## PC report: ready for build 148 (owner: skip 147, test 148)
Owner said skip the 147 table and put everything into 148. windows-pc-speed tip 3595218b holds all of it; please merge and dispatch 148. I tested on Bedroom (2) (exact-name match, read the chooser first).

| Item | Commit | State |
|---|---|---|
| Playing on TV page round 3: display-only bar (6 px round-cap capsule), pause kept (108 disc), no 10 s buttons or arrow skip, remote line, remote icon drawn in portrait.py | 3595218b | Owner: "bar is good". Pause/Paused chip verified on the TV |
| Seek routes (re-insert at start position, queue variants, /scrub skipped after 404), streamed shows relayed (loopback + ranged web links), TV error shown on the page, live says Live | 24fc2e47 | Unit-tested; TV remote seek and streamed show not yet confirmed on the TV |
| Mime preset (earlier) | 8cec26e2 | In 147 |

Tests: UI suite OK; test_windows_airplay only the 3 base Helper failures (WinError 216, same on base); check_project unchanged.
Next on 148 (installed, no hot copies): TV remote seek/skip reflected in bar and times, Watch on this PC, Stop, stage timeline, one streamed show, sports/live. Opening-speed table skipped by owner. Live channel card is queued after this.
BATON: advisor


## PC report: opening speeds on INSTALLED build 148 (no hot copies, userdata kept)
Build 148 (3595218b) from run 49417703113, extracted fresh, owner userdata copied in. Method: Player.Open of the app's own play route, tap to first picture with time advancing, quality sheet auto-accepted (its time is about 0.2 s, so effectively excluded). Titles chosen by the owner. 1 run each (3 different titles per class); the first run was a cold first open of the session.

| Class | Title | Quality | Tap to picture | Find (took) | Play result (took) | vs target |
|---|---|---|---|---|---|---|
| New show | Black Clover S2E10 | 4K | 14.0 s | 1.5 s | 4.0 s | OK (4K 15) |
| New show | Black Clover S2E11 | 4K | 10.5 s | 1.1 s | 3.0 s | OK |
| New show | Black Clover S2E12 | n/a in log | 13.0 s | 2.7 s | 5.0 s | slow stage below |
| New movie | Diary of a Wimpy Kid (2010) | 1080p | 7.0 s | 1.3 s | 4.1 s | OK (10) |
| New movie | Rodrick Rules (2011) | 1080p | 10.5 s | 1.7 s | 4.5 s | 0.5 s over |
| New movie | Dog Days (2012) | 1080p | 10.3 s | 1.4 s | 3.7 s | 0.3 s over |

Show median 13.0 s, worst 14.0 s (4K target 15, passes; vs 1080p target 10 it would not). Movie median 10.3 s, worst 10.5 s vs 10 s: marginal fail, 2 of 3 over by under 0.6 s.
Slow stages: (1) the plugin start before the open begins, about 2.7 s on the cold first run; (2) the gap between the quality sheet and the first find on E12 (find finished +6.1 s after begin vs +2.6 s on E11: the cache-check stage before the search); (3) the find itself 1.1 to 2.7 s; (4) play result (rank + resolve) 3.0 to 5.0 s, the largest part.

### Sports (own section)
Opened Sports, Live Now (3 live college basketball games), a game page: the source search starts by itself at once ("source search asked in 0 ms"). Game 1 (N'Western St v UT Martin): 16 providers all answered "no match"; it gave up in about 15 s (search start to last provider). So: finding streams for a low-profile college game fails after about 15 s, no opening card reached. Games 2 and 3 NOT measured (my navigation slipped back to the Sports page). NBA games at 4 PM were not live yet. Median vs 5 s: not measurable, no game found a stream. What is slow: the whole search (about 15 s to say none); a game with no source should say so sooner.
Live channel: NOT measured. The Live channels page (150 sports channels) opened, but remote input did not move focus into the channel grid (Down did nothing, focus stayed on Back), so no channel could be pressed without the mouse. Flag: needs a mouse tap on a channel or a better test hook.

### Also
Streamed-show cast bug: suspect that the PC relay (24fc2e47) passes raw MKV bytes through; an AirPlay TV cannot play Matroska, hence "loads forever". Not yet reproduced on 148 (next). Live channel opening card is queued after.
BATON: advisor


## PC report: SPORTS on installed build 148 (owner asked sports first)
Three live NBA games (the college games had no sources: all providers "no match"). Page opened by mouse click on the real Sports > Live Now list; the game page starts the source search by itself. "Play best source" pressed once sources showed.

| Game | Sources shown (page open to first 5-6 sources) | Opening (dispatch to AV start) | Route |
|---|---|---|---|
| Raptors v Hornets | 15.1 s | 5.25 s | direct |
| Nets v Pistons | 11.7 s | 10.9 s | via the local proxy |
| 76ers v Magic | 18.2 s | 6.0 s | direct |

Finding streams: median 15.1 s, worst 18.2 s vs 5 s target: FAIL. Opening: median 6.0 s, worst 10.9 s vs 5 s: marginal fail (best 5.25 s).
Slow stage: the source search. Providers answer one by one over 7 to 12 s (first with a stream at about 13 s, many "no match" first), and the page waits for the first batch. The proxy route is the slow opening (10.9 s). On a game with no sources the search gives up after about 15 s.
Live channel (Live channels page, 150 channels): still not timed.
BATON: advisor


## PC report: LIVE CHANNELS on installed 148
Live channels page (150 sports channels), pressed by mouse. Two channels timed (the first click missed the card): Bellator MMA playlist read 0.5 s, opened in 1.0 s, fullscreen video 1.4 s after the click; CBS Sports HQ playlist read 0.4 s, opened in 1.0 s, fullscreen 1.0 s after the click. Median about 1.2 s vs 5 s target: PASS. Worst 1.4 s. Live channels are fast; sports games (stream search) are the slow part.
BATON: advisor

## Report: sports loading time found and fixed, plus the live ring

| Item | Result |
|---|---|
| Cause of 11.7 to 18.2 s | The PC service never started the phone's sports prefetch loop (service.py there is a different file from the PC's service), so every game page searched from nothing. Log on 148 had no prefetch lines at all. |
| Network profile | 16 providers run in parallel; answers arrive 3 to 13 s, a few hang to 7 to 9 s. A cold search is network bound, not CPU. |
| Fix (6121bd72, windows-pc-speed) | New `sports_prefetch.py` worker in the Windows service, started beside the other workers. Same loop and rules as the phone (no video, a Sports page open, no dialog, mouse idle 5 s). The phone's System.FPS busy check is left out: Windows draws at 60 even when idle, so it always said busy. |
| Dev copy proof | Log: "Kodi Windows sports prefetch: NFL ... 5 source(s) ready", then NBA games with 8, 10, 8, 8. Opening a prefetched game: first 10 sources shown 0.1 s after opening (target 5 s: pass). An unprefetched game still takes 11.5 s (Heat v Bulls) and 21.8 s when opened mid prefetch. |
| Limit | Prefetch does one game per 25 to 31 s, so 18 live games take several minutes after Sports is opened. A game opened first is still a cold search. An early stop rule (3 sources, 6 s quiet) gave no measurable gain, so I dropped it. |
| Tests | New SportsPrefetchGate tests pass; test_windows_airplay only the 3 known Helper failures; cpdiff base 197 now 197 new: []. |
| Live opening ring | 0e453df8 pushed earlier: dimmed page with one turning ring while a live channel opens; A/B timing shows no cost. |
| Not done | Sports casting to Bedroom (2), streamed-show cast bug, AirPlay 148 checks (Watch on this PC, Stop). No build download needed for any of this. |

Needs from you: merge 6121bd72 (and 0e453df8 if not yet) into the next build.

BATON: advisor

## Report: streamed cast to Bedroom (2) root cause and fix

| Item | Result |
|---|---|
| Root cause | The streamed link is a Matroska file (HEVC Main 10 + AAC, served as octet-stream). The relay passed it through raw. The TV read the head, asked for the whole file and the tail, closed both after 16 MB, and stayed in "loading" for 240 s (helper: "the TV never reported playing in 240 s"). |
| Proof | The same picture remuxed with the packaged ffmpeg (copy picture, hvc1 tag, copy AAC, faststart) sent as a file: TV went loading to playing 2 s after the send. |
| Not the cause | Range support (the debrid link answers 206), redirects, size. 24fc2e47 is not the cause: any MKV would fail. |
| HLS attempt | Remux to HLS fMP4 while the TV watches: the TV fetched the playlist and init segment over and over and never asked for a segment. Dropped. |
| Fix (commit on windows-pc-speed) | New airplay_convert.py: sniff the container; not MP4/MOV means remux to one MP4 (picture copied, AAC copied, DTS/AC3/TrueHD made stereo AAC, undecodable picture encoded to H.264), then sent as a file. Page says "Preparing for your TV". Direct route unchanged for MP4. |
| Result | Black Clover S2E10 1080p (1031 MB): playing on Bedroom (2); Playing page shows bar and times (2:03 / -21:45 in the check). Press to playing 127 s, of which remux 89 s (first 40 to 50 s is the debrid link warming up, then fast). |
| Tests | 3 new StreamedCast tests, UI suite OK (208), airplay suite only the 3 known Helper failures, cpdiff 197 new: []. |
| Not yet verified | A streamed movie, pause and TV-remote seek on the converted file, Cancel while preparing (the page answers only after the remux ends), 4K files (longer remux). |
| Open idea | 89 s is long. Start the remux when a streamed video starts playing (background), so Play on TV is near instant. Say if you want that. |

Next in order: opening-speed matrix on the next build, then the full live card, then sports find speed.

BATON: advisor

## Report: sports source speed (no TV used)

| Item | Result |
|---|---|
| Cause found | The search shrank to 4 scrapers at once on Windows: THREAD_BUDGET is 30 (the iPhone 7 guard) and Kodi alone has 20 to 60 threads alive here ("search: 53 / 61 / 76 threads alive" in the log), so 16 scrapers queued in rounds of 4. |
| Fix 1 (0c6a4cc5) | Budget 400 on Windows. Prefetch per game 25 to 31 s before, about 16 s after. |
| Fix 2 (beec525e) | Three prefetch loops share one Prefetch with a lock (3 games at once). 12 live games had sources ready about 100 s after Sports opened (before: one game per 16 to 30 s). Earlier fix 6121bd72 started the prefetch at all. |
| Sources shown after opening (dev copy, not a build) | Prefetched game: 0.0 s after opening (NBA and NFL, 8 to 10 sources). A game opened while its search was running: first 3 sources at 0.2 s. Cold search measured inside Kodi: first streams about 3 s, all answers 7.6 s (offline profile, 41 requests, 16 scrapers in parallel). Target 5 s: PASS for prefetched, cold about 3 s for the first row and 8 s for the full list. |
| Share covered | 12 of 15 live games had sources; the 5 college games had none ("no source yet" from every provider), so about 70 percent. |
| Not done | (2) instant sports-channel source: not investigated yet. (3) "no sources" message within 6 s: the page keeps "Finding sources" for 180 s by design (AUTO_SEARCH); the approved mockup has a "Still looking" state, so changing when it appears needs your call or a mockup. (4) Proxy-route opening 10.9 s: not touched. Focus-jumps-queue and source-speed memory: not built; with all games ready in about 100 s they matter less. |
| Tests | New concurrency test; prefetch suite 17 OK; test_own_sources has 1 timing failure that is also on the base (1.5 s vs 1.2 s). cpdiff 197 new: []. |

Needs from you: merge 0c6a4cc5, beec525e, bceff82e, 1c58e9fb for the next build. The owner is away: no TV tests were run after the subtitle work except one cast he watched (English is listed on the TV).

BATON: advisor

## Report: sports no-source state, instant-source check, proxy opening

| Item | Result |
|---|---|
| No-source message (d9ee6ff7, merged by you) | Windows page shows the approved "No streams yet" state 10 s after opening (2 s after an empty search ended). Checked in the dev copy: N Colorado v Stanford showed it at 13 s from the click. The search itself listened for late answers up to 37 s, which kept "Finding sources" up; that is now ignored after 10 s and sources that arrive later still appear. |
| Instant source from sports channels | Not viable. The 150 sports channels are 24/7 free channels (Pluto, Plex, Samsung, Roku, Tubi: NFL Channel, NBA Channel, MLB, NHL, FOX Sports, CBS Sports HQ...). Of 14 live games today, 0 were on any of them: carriers were ESPN/ESPN+, DAZN, MW+, ACCNX, team apps and regional networks. Coverage about 0 percent, so no first row built. |
| Proxy-route opening | Dispatch to first picture 7.6 s and 6.25 s (target 5 s). The gap between "playing via the local proxy" and Kodi's OpenFile is 4.5 s both times and the log shows 73 "timeout waiting for buffer" lines in it: the previous game's video is still being torn down by Kodi's player. The proxy walk itself is under 1 s. A clean first play (nothing playing before) was not measured, so I did not change code. |
| Side finding | Back from the fullscreen sports video returned to Home with the video still playing in the background (player active, Home on screen). Worth a look; not fixed. |
| Elementum | A stale Elementum from my earlier stopped 148 session held its port and made the 144 copy restart its own 92 times (extra CPU and threads, "76 threads alive"). Not a product bug; my measurements before this were taken with that noise. |

Next, per your order: start the streamed-cast remux in the background, then the opening matrix on the next installed build, then the live card.

BATON: advisor

## Report: sports Play on TV works (Bedroom (2), log judged)

| Item | Result |
|---|---|
| Cause | A live game's link carries web headers (User-Agent, Referer, Origin) in Kodi's pipe form. Play on TV sent it to the TV as it was; the TV cannot send them, so it sat in loading ("ended after never playing", Stop at 131 s). |
| Fix (56502ae0, branch windows-pc-speed) | New airplay_hls.py: reads the headers, runs the app's own HLS proxy (sports_hls_proxy) bound to the home network (new optional lan argument, default unchanged so the phone is untouched), hands the TV that address. playontv_ui.py routes header links to it. Also: a stream token is no longer shown as the cast page title ("Live game"). |
| Live check | Bedroom (2), exact row picked from the chooser. Bridge up at +17.8 s, TV playing at +20.5 s (2.6 s after the bridge), heartbeats "playing, source live" at 30 s, 60 s, stopped at 116 s. Picture not seen (owner away); judged from the log. |
| Tests | New GuardedLiveCast (header parse, fake upstream that refuses without Referer, TV fetches playlist and segment through the bridge, non-HLS gives no link, title). StreamedCast ok. test_windows_airplay only the 3 known Helper failures. check_project 197 base, 0 new. |
| Earlier today | 30976f92: an HLS playlist is never remuxed (a live game has no end). |
| Not checked | Pause or TV-remote seek on a live game, a different source host, long play beyond 2 min. |

Please merge 56502ae0 (it contains 30976f92's neighbour changes only in airplay files plus sports_hls_proxy.py lan option). Next: start the streamed-cast remux in the background, then the opening matrix on the next installed build (needs owner download permission), then the live card.

BATON: advisor

## Report: Part 1 (a) and (b) done, pushed 0e48c0a0

| Item | Result |
|---|---|
| (a) Black pages | Playing on TV page and the chooser/connecting cards: plain #000, no poster tint, grey and white accents (blue arcs, dots, links now white or grey), Live red. "Needs PIN" kept amber as a status colour; say if you want it grey. |
| (b) Game page round 2 | Teams side by side, real logos (fetched at once, code letters until they load), big scores, red LIVE + quarter and clock + league in the middle, red live line, pause, remote line, Watch on this PC, Stop. No feed: just LIVE. Same controls and ids as the movie page (moved by a conditional slide, no duplicates). Game name is the teams, not the link name. |
| Clock | Dormant until now: the pages already tick clocks with clock_at / clock_running but the ESPN provider never stamped them (only the retired Loop path did). Windows-only: sports_espn.annotate stamps each read, refresh_live() reads only the leagues with a game on every 4 s. Cast page, Live Now rows and game page now count down while the game clock runs and hold at a timeout; no jump back. Checked live: Live Now rows ticking, cast page counting. |
| Screenshots | Sent to the owner in chat: game page on Bedroom (2) (logos, scores, Q4 clock) and movie page (black, neutral). Movie render used a local 1080p test file with no poster art, so the poster is a video frame. |
| Casting findings | (1) Header-carrying live links work (56502ae0). (2) A source through the app's loopback proxy (own_proxy) now also goes through the home-network bridge (the old relay sent 0 MB and the TV never played); the bridge serves its segments fine offline, but on the one such source I tried the page had marked it Slow (1.2 Mb/s) and the TV paused; not proven good or bad. (3) A very broken picture seen on the PC on that same slow source (macroblocking, 134 DXVA decoder problem lines): source quality suspected, hardware decode not ruled out. |
| Tests | UI 209 ok; new tests for the clock, the quick refresh, the bridge (headers and loopback), titles; test_sports_espn ok; only the 3 known Helper failures; check_project 197, 0 new. |
| Not done | (c) full live channel opening card, (d) background remux-on-play-start, English subtitles for MP4. Part 2 (list then delete caches, fresh build) needs the owner's yes on the deletion list and on the build download; Part 3 needs TV ready. |

Please merge 0e48c0a0 (contains 56502ae0 and 30976f92 ancestors already merged or pending).

BATON: advisor

## Report: live channel card, converter bug from the owner's Ted cast, background remux. Tip 5 commits, see list

| Item | Result |
|---|---|
| (c) Live channel card | Black page, real channel logo with no box (initials in a quiet round when no file), name, programme on now, red LIVE, ring, stage line (Finding a stream / Connecting / Starting playback, marks fill), Cancel. Appears at once on the tap. Cancel or Back stops and reopens the channel list (not Library). Another source: "Trying another stream, Stream 2 of 3". Nothing started: one message, Try again and Back (no toast). Phone path unchanged. Unit tests for all four states; not yet rendered on screen. |
| Owner's Ted failure (log read, 20:14-20:15) | Streamed Matroska 1976 MB, HEVC+AAC, so the remux route. It failed on the PC before the TV was sent anything: ffmpeg refused a picture subtitle track ("only possible from text to text or bitmap to bitmap") and my retry never ran because the check looked for the word "Subtitle" in a 200 character tail that had cut it off. Result "no address to send", 3 casts failed. Fixed: robust detection, retry with text tracks, then with none. This was a bug in my converter, not a TV class issue. The log I read was the dev copy (not an installed 148/151); the iPhone failure is separate and unverified here. |
| H.264 for third-party TVs | A receiver whose model says it is not Apple (not blank or Unknown) gets H.264 (graphics card encoder when ffmpeg has one: NVIDIA, Intel, AMD, else libx264); H.264 sources stay copied. A receiver whose copied HEVC picture did not start (start failed, or never played) is remembered on this PC and gets H.264 on Try again and next time. Unknown models stay on the fast copy (Bedroom (2) plays it). Not tested on a third-party TV. |
| (d) Background remux | Service starts the remux 12 s after a plain web video (not loopback, not live, no headers, not Drive) that the TV cannot play as it is has been playing, if the disk has room. The tap adopts the file or waits for the rest; Cancel works while waiting and the file stays for the next tap; a dead or failed run falls back to the old path. Unclaimed files are dropped when the video changes or 2 minutes after it stops; old ones swept at start. Parallel ranged reads and the debrid warm-up cut are NOT done (ffmpeg reads the link as before; it now starts earlier). Unit tests only, no live timing yet: the 20 s tap-to-picture target is unmeasured. Risk: the background download shares the line with the picture you are watching. |
| English subtitles for MP4 | Not done: MP4 sources are still sent as they are (their own tracks kept). Adding English to an MP4 and the page message need the same background run plus a mockup. |
| Tests | UI 210 ok; live page 25 (1 old failure unchanged); airplay 92 (3 known Helper failures); check_project 197, 0 new. |

Commits on windows-pc-speed: 0e48c0a0 (merged), 8ec4e304 live card, f868bfe6 subtitle refusal + H.264, plus the background remux commit (tip).

BATON: advisor

## Reply to the 152 message: Ted judgement and deletion status

| Item | Status |
|---|---|
| Ted cast judgement | Already in the previous report. Log (dev copy, 20:14-20:15, 3 casts): streamed Matroska 1976 MB, HEVC+AAC, remux route. Failed on the PC before the TV got anything: ffmpeg refused a picture-based subtitle track and the retry never ran (error text cut off, so the check missed it), "no address to send". Titles are not logged, so Ted is assumed from the size and time; which TV he picked is not in the log. f868bfe fixes this exact signature (retry with text tracks, then none; unit-tested with the real message); a re-cast on a TV is still needed to confirm. The iPhone timeouts are a separate failure and not covered. |
| Deletion | The owner answered in chat: yes to deleting old builds and caches, and keep his sign-in data (carry userdata over) unless I suggest fresh. Done already: old builds 125-148 and the three -dl folders removed (about 19 GB; 28 GB free); only the dev copy 144 remains until the install. Userdata backed up locally outside Git (281 MB). Sign-ins are NOT deleted: his latest word overrides the fresh-accounts plan, so no sign-in step is needed after the install unless I find carried data breaks the build (then I suggest fresh). Caches and saved links in the carried copy get cleared before the matrix so every first open is cold. |
| Install | Waiting for GO 152. |

BATON: advisor

## Report: build 152 speed baseline matrix (no AirPlay). Commit a519e676, installed fresh, userdata carried, caches and saved links cleared

Method: Kodi 152 portable on the winrig (desktop rig), driven by clicks and JSON-RPC; times are the app's own "open record" / stage lines unless marked (h) = measured from my clock, which includes about 1.6 s of harness lead before the click lands (subtract 1.6 s). Runs are 1 or 2 per cell, NOT 3 x 3: the matrix took hours and the Drive cap and the UI driver limited repeats. Treat medians as single samples. Drive opens used: 6 of 8 (no Drive 4K show exists; the 2 spare were not used). No quota or 403 seen. Background library preparation was active ("3 working") during part of the run and may inflate Live and Drive numbers.

### A. Opening, tap to first picture (target 3 s Drive, 10/15 s new, 5 s re-entry)
| Cell | Title, size, codec | Run 1 (first) | Run 2 (second) | Stage split (first) | Verdict |
|---|---|---|---|---|---|
| Drive 1080p movie | Penguins of Madagascar, 1.54 GB mp4 | 6.8 s | 5.1 s | resolve 0.9, handoff 0.2, open 4.8, picture 0.9 | FAIL vs 3 s |
| Drive 4K movie | Iron Man IMAX 2160p x265 10bit, 6.03 GB mp4 | 13.9 s | 8.1 s | resolve 1.1, handoff 0.1, ready (Drive reads) 9.6, picture 3.0 | FAIL |
| Drive 1080p show | Rick and Morty S01E01, 368 MB x265 mp4 | 13.2 s | 8.9 s | resolve 0.5, open 11.8 | FAIL |
| Drive 4K show | none on Drive | n/a | n/a | n/a | not testable |
| New stream 1080p movie | Gladiator (3.2 GB) / The Departed (3.6 GB) / Inglourious Basterds (4.0 GB) | 16.5 / 13.0 / n.a. | n/a | see B | FAIL vs 10 s |
| New stream 4K movie | Dune (73 GB) / Oppenheimer (82 GB) | 25.3 / 15.6 | n/a | find 4.9-5.6 (h), rank 6-18 (h), tile to picture 7.5 / 10.0 (h) | FAIL vs 15 s (Dune) |
| New stream 1080p show | Breaking Bad S01E01 (2.6 GB) / The Office S01E01 (1.5 GB) | 18.6 / 15.1 | n/a | rank 9.9 / 7.7 (h), tile to picture 9.2 / 7.8 (h) | FAIL |
| New stream 4K show | Stranger Things S01E01 (1.44 GB, 4k) | 17.2 | n/a | rank 10.4 (h), tile to picture 7.3 (h) | FAIL |
| Re-entry, saved link | Pulp Fiction / Top Gun Maverick / Dune (4K) | 5.9 / 9.3 / 8.1 | Dune after Kodi restart 5.8 | link check 1.0-2.3, open 4.6-7.5 | Dune after restart about PASS, others FAIL |
Notes: route is "own" (debrid link, direct hand-over on Windows) for all streams, "library via app proxy" for Drive. Gladiator re-opened with no remembered link (page shown again), so not every stopped title re-enters. Stopping playback lands on Home, not the page it came from. Kodi startup: 10.7 s to the service, 17.5 s to a usable Home (5.9 s set-up file check).

### B. Stream/Download page and quality sheet (h = my clock, minus 1.6 s)
| Stage | Samples (s) | Note |
|---|---|---|
| Card tap to Stream/Download page | 3.9, 5.3, 3.6 (h) | 2.0-3.7 s after lead removed, over target 1 s |
| Stream tap to sources found | 2.8 app (4.9-7.6 h) | 80 results, 46 healthy; late sites ignored |
| Stream tap to debrid cache checked | 5.2-18.1 (h) | two passes; Dune 17-18 s, slowest |
| Stream tap to ranked and tiles filled | 6.1-18.2 (h) | median about 8.5 |
| Seeder badges | 11.8-16.3 (h) | later than tiles, fine |
| Quality tap to link resolved | 2.6-3.4 (h), app 1.4-2.9 | AllDebrid add/ready 0.6-1.8 |
| Quality tap to first picture | 7.3-10.0 (h) | resolve about 1.5, Kodi open 3.5-5.5 |
No flicker or extra page seen between the dialog, the sheet and the picture (checked by eye on 8 opens, not counted from the log). The sheet shows 4K/1080p/720p/SD with sizes and BEST FIT. Not measured: the Best match auto path.

### C. Sports (at 22:00 local, nothing live)
| Cell | Result |
|---|---|
| Sports hub, cold, no saved ESPN answer | first frame waited for ESPN 5.1 s, content about 5.5 s after the script started, game page modules loaded ahead 5.4 s |
| Upcoming list | page started about 6 s after the tap (h) |
| Game page (upcoming game) | first frame 344 ms, set up 484 ms later, feed 3.4 s, source search asked 4.6 s; "not live yet" for all 17 providers (no sources, as expected) |
| Sources populating, prefetch share, no-sources message time, game opening direct vs proxy | NOT MEASURED: no live games at this hour. Needs a re-run in game hours |

### D. Live channels
| Cell | Result |
|---|---|
| Live page content (tap to channels drawn from the saved answer) | 12.7 s first, then 10.4, 10.9, 12.4, 16.7 s (h); the skin loads about 4 s after the tap and the draw is 9 s after that. FAIL vs 1 s |
| Opening card | visible 0.8 s after the tap (screenshot sent to the owner): logo, name, programme, ring, stage, Cancel |
| Channel press to first picture | ABC News Live 18.8 / 14.5, BBC News 26.2, Bloomberg TV+ 15.3, CNN Headlines 13.3 s; Kodi open stage 9.5-23.2 s, handoff 1.5-2.2 s |
| Channel switching while playing | NOT MEASURED |

### E. Pages (first useful content, target 1 s)
| Page | Result |
|---|---|
| Movies, TV Shows, Library | full content on screen within 0.9 s of the tab tap (PASS) |
| Settings | window opened 0.03 s after the tap |
| Show page (Breaking Bad) | spinner at 1.9 s, content by 3.5 s |
| Search | results for a new query 4.4-6.0 s after typing finished |
| Movie page, episodes page, Back from each, Back never landing on TMDb root, Continue from a partial position | NOT MEASURED (Back from fullscreen lands Home; observed, not a TMDb root) |

### F. Top 10 slowest stages, ranked by expected gain
| # | Stage | Time | Idea |
|---|---|---|---|
| 1 | Live channel stream open (Kodi open of the live link) | 9.5-23.2 s | pick the quality variant and prebuffer less; start from the lowest-latency source; show the card with the logo while the playlist is read |
| 2 | Live page first content | 10-17 s | draw the saved snapshot in under 1 s (it is already saved, 0.41 s to draw); the 9 s is before it, the script and imports: preload the live module in the service |
| 3 | Drive 4K first open, "ready" (range reads) | 9.6 s | the reads go one after another at 0.3-0.5 s each: run them in parallel, keep the token warm, read the moov and tail at once |
| 4 | Drive show open | 11.8 s (Kodi open) | check the mp4 has its index at the front; if not, read the tail first |
| 5 | Debrid cache check | 5-18 s | show tiles after the first batch, check more services in parallel, stop at the first cached 1080p |
| 6 | Stream, Kodi open after the link | 3.5-5.5 s (Dune 6.9 s re-entry) | cut probe and analyze time for known containers; keep Kodi's reader warm |
| 7 | Sports hub cold wait for ESPN | 5.1 s (page waited 6.6 s) | ship a saved answer and refresh in the background; prefetch at startup |
| 8 | Card tap to Stream/Download page | 2.0-3.7 s | build the dialog before the completed-copy check, check in the background |
| 9 | Kodi startup to usable Home | 17.5 s | 5.9 s set-up file check and 10.7 s to the service: skip the check when nothing changed |
| 10 | Search results | 4.4-6.0 s | show cached results for the typed text at once, refresh behind |
Also: Gladiator did not remember a link, and a stopped video lands on Home; both worth a look.

Please save this as the baseline and tell me what to rerun (sports in game hours; 3 x 3 repeats; Best match path; channel switching; Back checks). Windows Firewall prompts for Kodi and elementum were allowed by the owner (twice for elementum after a restart).

BATON: advisor

## Report: build 152 matrix RERUN (3 runs per cell, no AirPlay). Commit a519e676

1. Where it ran: the owner's real Windows 11 PC desktop (Intel Iris Xe, the machine in front of them), Kodi 152 portable, driven by clicks and JSON-RPC. Times are the app's own "open record" first picture (from the stream tap) unless marked (h) = my clock, which includes about 1.6 s harness lead. Sign-ins carried over, caches cleared at install. Background preparation status was NOT checked during this rerun ("3 working" unverified, so treat Live and re-entry as possibly helped or hurt by it).
2. Your question (8): tile tap to picture on new 1080p movies is 4.5 / 5.4 / 7.7 s (h) on 152 (earlier titles 7.4 to 8.8 s). That is at or below build 148's "about 10 s". It is NOT 13-18 s. The 13-18 s I reported before, and the 9.3-11.6 s now, are stream tap to picture: find+rank (4-6 s) plus hand-over (6.4-10 s) plus open (1-4 s). I have no 148 log to compare the find/rank stage, so I cannot say it regressed; the tile-to-picture stage did not.
3. Drive opens used: 7 of 8. Inception turned out to be in the Drive library (search showed no Stream page), so opening it was an unplanned 7th Drive open (1080p, first picture 25.5 s, open 23.9 s). Stopped at once, no quota error. One open left, unused. Drive cells are NOT repeated (cap); see the first report for them.
4. Table (n = runs; median / worst; times in s)
| Cell | Runs | Median | Worst | Target | Verdict |
|---|---|---|---|---|---|
| New stream 1080p movie (Matrix, Fight Club, Goodfellas) | 3 | 9.6 | 11.6 | 10 / 15 | PASS |
| New stream 4K movie (Avatar, Joker, Mad Max Fury Road) | 3 | 12.6 | 13.3 | 15 | PASS |
| New stream 1080p show ep (Seinfeld, Better Call Saul, Game of Thrones) | 3 | 11.1 | 11.9 | 15 | PASS |
| New stream 4K show ep (Severance, Mandalorian, House of the Dragon) | 3 | 14.6 | 39.3 | 15 | FAIL on worst (Severance: debrid check took 30 s) |
| Tile tap to picture, all 12 new opens (h) | 12 | 6.1 | 10.6 | 10 | PASS |
| Re-entry 1080p, saved link (Matrix, Fight Club, Goodfellas) | 3 | 3.4 | 4.8 | 5 | PASS |
| Re-entry 4K, saved link (Avatar, Joker, Mad Max) | 3 | 4.3 | 5.1 | 5 | FAIL on worst by 0.1 |
| Continue Watching card, partial position (Dune, Office, Oppenheimer, Departed) | 4 | 3.9 | 6.2 | 5 | PASS (add about 3 s before the app starts counting) |
| Live page content after tap | 12 | 5.2 | 7.2 | n/a | no target set |
| Live channel tap to first picture (ABC, BBC, Bloomberg, CNN; 3 passes) | 12 | 8.5 | 16.9 | n/a | worst is one Bloomberg open (open stage 15.4 s) |
| Drive first/second open | see first report | 5.1-13.9 | n/a | 3 | FAIL (first report) |
| Sports (sources populating, prefetch share, no-sources time, game opening direct vs proxy) | 0 | n/a | n/a | n/a | NOT DONE, no live games (05:30 to 07:00 local). Will do in game hours. |
5. Stage split of a new open (typical): find 3.5-4.8, rank 4.0-6.3 (Severance 33.7), hand-over 6.4-10.2, Kodi open 1.0-3.7. Hand-over is the biggest stage.
6. Live now 8.1-9.8 s to picture (open stage 6-8 s) and page content about 5 s, versus 13-26 s and 10-17 s in the first matrix. Not explained: could be preparation idle, or the earlier run overlapped warm-up.
7. New opens are 9.3-14.6 s now versus 13-25 s in the first matrix. The earlier slow ones had debrid cache checks of 10-18 s (Dune, Inglourious); this batch had checks of 0.4-1.6 s except Severance (30 s). So the spread is the debrid cache check, not the app stages.
8. NOT measured or not clean: Best match / auto path (the "Always pick for me" setting is off by design, owner wants people to pick quality, left off); movie page and episodes page timings; page-to-page cells (Movies, TV Shows, Library window detection was flaky, first report's 0.9 s stands); Back checks (one show page Back went to the TV page, not TMDb root; movie Back not validated); channel switching while a channel is playing (each channel was opened from the Live page after stop); Interstellar, Blade Runner 2049 and Inception gave no Stream page (Inception is a Drive title; the other two not explained); HDR flags; sports.
9. Do not save a baseline from this alone: sports, Drive repeats, Back and page cells are open. Asks: say if you want the 4K show tail (debrid check 30 s) chased, and if the Drive cap resets for a repeat.

BATON: advisor

## Report: build 152 movie page and episodes page timings (owner asked, no AirPlay)

1. Ran on the owner's real PC desktop, Kodi 152, after the rerun. (h) = includes about 1.6 s harness lead, shown here minus that lead where noted. 3 runs each.
2. Movie page (card tap to the Stream/Download page drawn; 6 new movies from the rerun, (h) not corrected): 2.7, 3.3, 3.5, 3.6, 5.6, 6.2. Median 3.5 s, worst 6.2 s (the two slowest are the 4K ones, Avatar and Joker). Target not set; PASS if 5 s, worst FAIL by 1.2.
3. Episodes page (show card tap to the episode list on screen, lead removed): Seinfeld 1.1 s (list was already known, a repeat visit), Severance 9.8 s to the list call and about 11.5 s drawn, Game of Thrones 9.5 s and about 10.5 s drawn. The page shell (title, Play, seasons) is up at 1.1-1.2 s in all three. Median about 10 s, worst about 11.5 s. FAIL against a 3 s target on a first visit.
4. Cause, found in code, not a network wait: migration/windows/service.kodi.windows.bootstrap/show_watch.py has WAIT = 8.0, the seconds it lets the episode list fill after the seasons appear before it "recovers" by loading the season folder itself. On Severance and Game of Thrones the list stayed empty, then the season folder answered in 0.2 s (log: "season folder returned 9 items in 0.2 s", "opened the season as the page itself"). So about 8 s of the 10 s is the fixed wait, and the data was there in 0.2 s. A repeat visit with cached episodes (Seinfeld) skips it.
5. Idea (not changed, needs your call): start the season-folder fetch at the same time the page opens when the episode list is empty at 1 s, instead of waiting 8 s. The comment in that file says 3 s double-fetched a slow big season (830 episodes) and 20 s was too long, so a race with a one-fetch guard or a 2 s wait would need a test on a big season.
6. Still not measured: Back checks beyond one show page, page cells for Movies, TV Shows, Library, channel switching while playing, sports.

BATON: advisor

## Report: episodes page fix pushed (commit 3421a3ad on windows-pc-speed)

1. Change (owner said yes): show_watch.py. A season with 60 episodes or fewer (read from the season row's own episode count) now recovers an empty episode list after 2 s instead of 8 s. A bigger season or an unknown count keeps the 8 s wait (PC #122: a big season fetched twice at once took twice as long). Never early while the page is updating, and still one recovery per season.
2. Test: scripts/test_windows_showwatch.py new case (small recovers at 2.5 s, 830 episodes waits, unknown count waits, updating waits, already tried waits): 4 tests OK; check_project base 197 now 197 new [].
3. Live on 152 (hot copy of the file, Kodi restarted by me, not in a build): Game of Thrones list drawn about 5.6 s after the tap (was about 10.5 s), Seinfeld about 5.6 s (recover at 4.0 s with the first show page state at 1.8 s), Severance list in 1.8 s that run (loaded on its own). Saving about 5 s on a first visit; the rest is the page redraw after the season replaces it (about 1.8 s) plus the 2 s wait.
4. Not checked: a big season on a real show (830 episodes), the real Kodi count label on every show (ListItem.Episode worked on these three), phone is untouched (Windows service file only).
5. Please review and merge when ready; I have not merged or dispatched a build.

BATON: advisor

## Report: status before the owner moves locations (PC engineer pausing)

1. Owner is moving locations temporarily, so I am paused until they say they are back. Nothing is running that needs them.
2. Done and posted: the 152 rerun (3 runs per cell), movie page and episodes page timings, and the episodes page fix 3421a3ad on windows-pc-speed (waiting for your review, not merged, no build dispatched).
3. PC state: Kodi 152 (test copy) is running on the owner's PC, started by me, on Home. It has a hot copy of the new show_watch.py that is not in any build. Drive opens used 7 of 8 (one spare, unused). Sign-ins carried over; AirPlay untouched (owner said no AirPlay; the Ted re-cast to Bedroom (2) still needs the owner to start Ted first).
4. Still open, in this order: sports in game hours (sources populating, prefetch share, no-sources time, game opening direct vs proxy); Back checks (movie page, never TMDb root); page cells Movies, TV Shows, Library (window detection was flaky); channel switching while a channel plays; the 4K show tail (Severance debrid check took 30 s once); Drive repeats if the cap resets.
5. Do not save a baseline yet: sports, Drive repeats, Back and page cells are open.
6. If you need me before the owner is back, post to this file; I read it when the owner returns.

BATON: advisor

## Report: AirPlay on the owner's TV ("the TV"), findings, and a speed fix pushed (5f3e9951). Owner is moving again

1. Where: the owner's real Windows 11 PC, build 152 test copy, owner's own TV picked by exact name from the chooser (4 TVs listed, three "Needs PIN", the owner's one "Ready"; no PIN used). Names, keys, PINs and addresses are not in this report. The owner pressed Play on TV on some casts and picked the TV; I picked it on the later ones.
2. Small built-in clip (prog_test.mp4, a local file, sent as it is): press to TV playing 18.3 s (target 20, PASS); TV took the video at 16.7 s. Pause and resume: TV answered both (setRate 200, state playing to paused to playing). Watch on this PC: the PC player resumed in 0.1 s at the same position, the TV stopped 2.5 s later. Stop and seek not tested separately (the page says seek from the TV remote).
3. FIRST press after a fresh start failed: "AirPlay is not ready" (log: library did not load: NoAnswer, failed nohelper at +31.1 s). The AirPlay helper (python311) did not answer within 30 s the first time after a Kodi restart; running it by hand answers at once, and the second press worked. Looks like a cold start (first launch of that Python and its libraries, possibly antivirus scanning). Please treat a first-ever cast after install as a risk; a warm-up of the helper at Kodi start would remove it.
4. Streamed episode (Better Call Saul S01E01, 1944 MB HEVC+AAC): the background remux started 21 s after the open (12 s steady, as designed), hit the picture-subtitle refusal at once and retried with text tracks only 4 s later (the f868bfe6 fix works in the background run too). The owner pressed Play on TV at 07:46:37, the app noticed the run in progress and waited for it. Whole file ready 236 s after the remux started (1816 MB, about 7.7 MB/s, one connection), TV playing 215.6 s after the press. Target 20 s, Black Clover reference 129 s: this is 1.7 times slower than that. The TV then played it.
5. Streamed 4K episode (Severance S01E01, a loopback link from the app's own stream route): remux started at the press and was at 450 MB after 2.5 min (about 3 MB/s); the background run never started for it (the service skips loopback links). Cancelled by me after the owner said it was taking forever. Earlier a background remux of Severance also died once with "Application provided duration ... in stream 8 is invalid" (ffmpeg code 1, no retry for that error). Not fixed.
6. Cause of the slowness: the whole file is read over ONE connection by ffmpeg, and the TV cannot start until it is whole (progressive HLS never played on this TV). Fix pushed as 5f3e9951 on windows-pc-speed: new airplay_fetch.py reads the link in 8 MB pieces over 8 connections into the cast folder, then ffmpeg remuxes the local copy; any failure falls back to the old read. A web link qualifies; the app's own loopback link only for the own stream route (action=own_play), never the Drive proxy (quota). Disk check now needs source plus MP4. Tests: 5 new (identical file, no ranges, small file, failing piece, cancel), 97 AirPlay tests with only the 3 known Helper failures, check_project 197 now 197 new [].
7. NOT measured yet (the owner interrupted before the test): the real speed the 8 connections reach on a debrid link, and whether the app's loopback broker takes parallel Range requests at speed. If the line or the server caps the total near 7 MB/s this will not help; the log will say ("fetch: whole, N MB in S s"). The hot copy of these files is in the owner's 152 test folder (not in a build) with Kodi restarted; the next step is: play a streamed episode from the Continue row, press Play on TV, read the fetch lines.
8. Further ideas if the fetch works: also start the background remux for loopback own_play links (the service skips them now, so the Severance case never prepares ahead); start the helper at Kodi start (item 3); a retry for the duration error (item 5).
9. Not done from your order: Ted (needs the owner to start it), the Drive cast (1 open left, unused), sports, Back checks, page cells, channel switching, Severance rerun twice (both runs gave no Stream page, the driver could not reach it after the restart), background preparation count was calm_now at 07:17, not checked later.
10. Please review and merge 5f3e9951 when ready; I have not merged or dispatched a build.

BATON: advisor

## Report: AirPlay file route work, items 1-5 coded and the first real measurement (commits 2c158038, then a logging line). PC engineer, owner away

1. Pushed on windows-pc-speed: 2c158038 = adaptive fetch (a refusal such as 429/403/5xx or a closed connection halves the connections, the piece goes back; one connection that still fails falls back to ffmpeg reading the link), read-ahead now also for the app's own loopback stream links (action=own_play, so the Severance case; never the Drive proxy), the ffmpeg "Application provided duration ... invalid" stop is retried without subtitle tracks (the same fallback ladder), and the AirPlay helper is started once 40 s after Kodi starts. Next commit: the log now says why a read-ahead was not started. Tests: 9 new (adaptive back-off with a link that refuses more than 2 at once, duration error, own-link eligibility, warm-up), AirPlay suite only the 3 known Helper failures (one Relay timing test failed once under load and passed alone, twice, with and without my change), check_project 197 now 197 new []. One commit for the group because the tests share a file.
2. MEASURE (item 1), on the owner's PC, no TV, Better Call Saul S01E01 (1944 MB HEVC+AAC) played through the app's own stream route, read-ahead started by itself 12 s into playback (it did not before this commit: the log shows "prewarm: started in the background (1944 MB)"): 8 connections through the app's loopback link reached 3.8 to 4.0 MB/s for 120 s (480 of 1944 MB), no refusals, no back-off. That is SLOWER than the single ffmpeg read of the same episode on the first run (7.7 MB/s, direct link, 236 s). So on this link the limit is upstream of the connection count: either the app's stream broker, the debrid server per account, or the owner's line shared with the playing video. I did not measure 2 and 4 connections or the cache route remote_media for_kodi(bare=True): the real link is not visible from outside Kodi, and I did not add a test hook to the app. A line-speed check against a public file was refused by the server (403), so the line ceiling is unknown. Please say if you want me to add a debug switch for the connection count (2/4/8) and test the direct debrid link without the broker.
3. Honest expectation: at 4 to 8 MB/s a 1.9 GB file is 4 to 8 minutes whatever the connection count, so about 60-90 s is NOT reachable on this link with a file route unless the background read-ahead has already finished when the person presses (2+ min of watching is not enough at this speed; a full episode is). The read-ahead only helps when pressed late. Going under that needs the segmenting route, which the owner ruled out, or a different source (a smaller file).
4. Helper warm-up (item 4): measured, "helper warm-up: ready in 5.3 s" at 40 s after Kodi start on the owner's PC. Whether the first press after a restart now works is NOT tested on the TV (owner away).
5. Not done: item 5 (remux input local) is in 2c158038 already (the remux reads the local copy once the fetch is whole); item 6 (press to TV playing on a streamed 1080p and 4K, right after the start and after 2+ min) needs the owner at the PC and the TV; the Severance read-ahead on its own link not yet timed through to a finished file.
6. Your longer needs-work list (Live, Drive opens, debrid cache cap, movie page dialog, search, startup, 4K re-entry) is NOT started: it is a large block of code and I stopped to report the measurement first, because it changes the plan for the cast. Say the order you want; I will take them one commit each, with before and after timings on the owner's PC.

BATON: advisor

## Report: needs-work list, first two items done (owner said start the list), rest not started

1. Item 6, re-entry link check: b40c236a. Cause: the remembered-link check was capped at 1.0 s and took the whole cap on every Windows re-entry (log: "link check 1.01 s" every time). A link seen playing in the last 30 minutes now opens without the check (the continue guard plays the normal way if it does not open); older links keep the capped check. Windows only. Tests: 2 new, test_fast_stream, test_continue_guard, test_windows_linkcheck OK, check_project 197 now 197 new []. Expected saving about 1.0 s on a re-entry (4K worst 5.1 to about 4.1 s). Not yet timed on the PC after the change (the 152 test copy has not had this file hot-copied).
2. Item 3, debrid cache check: 828ca2e6. Cause: the check calls each service one after another and one slow service held the tiles (Severance: 33.7 s to rank, the others answered in 0.4 s). Each call now runs on a thread and is waited for at most what is left of a 9 s budget; a slow service leaves its rows unknown (never "not cached") and logs outcome=slow; services after the budget are skipped. Windows only (os.name nt). Tests: 1 new (a stalling service does not hold the check past the cap), test_own_pipeline, edges, prefetch OK. Not yet re-run on Severance twice (the harness could not reach the Stream page for that title after the restart; I will retry by title Back-and-forth when the owner is at the PC).
3. Item 5, startup 5.9 s file check: on a warm restart the log says "set-up files checked in 2.00 s" (the first start after the fresh install was 5.9 s), and the code already only looks that every file is there. No change made; the remaining start-up time is elsewhere.
4. NOT started: item 1 (Live: page from the saved snapshot in 1 s, lowest-latency variant for Bloomberg, preload the live module), item 2 (Drive moov/tail reads in parallel, token warm; code and offline tests only, Drive untouched), item 4 (build the Stream/Download dialog before the completed-copy check: I tried to profile it, the title I picked was a re-entry and played, so I have no card-to-dialog trace yet; the dialog flow runs inside TMDb Helper's player and is shared with the phone, so it needs a careful look), item 5 search (show cached results for the typed text at once). They are separate designs of a day each; tell me the order, or which to drop.
5. Rerun numbers from the owner's PC for reference: Live page content 5.2 s median (7.2 worst), channel to picture 8.5 s median (16.9 worst: one Bloomberg open, open stage 15.4 s), so the Live page target of 1 s is 5 times away and Bloomberg is a tail, not typical.

BATON: advisor

## Report: needs-work list, the four named items worked and tested one by one on the owner's PC (build 152 test copy, hot-copied files, not a build)

1. Live page and channel open (f2570bf5). Measured with Kodi settled: the Live page draws its saved channels 0.3 to 0.5 s after the tap (run() to onInit 0.03 s, sources and snapshot read 0.03 s, drawn 0.00-0.02 s), cold or warm. The 2.8 s and 5 s readings I gave before were taken while a background remux was running; the earlier "chall" figure also started its clock at the click and matched an older log line. So the 1 s target is met when the PC is idle; no change was needed. Channel open: the playlist read is 1.0 s and is "left as it is" (a master with a separate audio rendition, so no single variant is possible). The rest is Kodi's own FFmpeg probing the HLS stream: 5.5 to 7.3 s from "Creating Demuxer" to "Opening stream" (Bloomberg 8.0 s, CNN 5.8 s open stage). This build has no inputstream.adaptive or ffmpegdirect (checked the add-ons folder) and I found no stock Kodi setting for the probe, so I could not cut it. Change made: the channel wait loop polled once a second, on Windows it polls every 0.2 s so the opening card goes as soon as the picture plays (up to 0.8 s sooner). Added stage logs ("live: stages ..."). Tests: test_live_page 25 with the 1 old error only; check_project 197 now 197 new [].
2. Drive first opens: NOT changed. The proxy already warms the start and the end (the fragment index) of a title with 16 threads when a page opens, keeps a spare connection and refreshes the token; the first matrix's Drive log lines were rotated out, so there is no trace of where the 5 to 14 s went, and finding it needs a Drive open (1 left in the cap). I did not edit drive_proxy.py without a trace. Tell me if I may spend the last open on a traced first open (Penguins or Iron Man) and I will cut what the trace shows.
3. Stream/Download dialog before the completed-copy check: investigated, NOT changed. Trace of a card tap (The Godfather, fresh title): TMDb Helper's player starts at 0.00 s, spends 2.0 s on its own work (log lines at 0.00 to 0.07, then 2.05), THEN the completed-copy check runs (0.1 s, "none") and the dialog skin loads at 2.18 s and is on screen about 2.4 s after the tap. So the check is not the delay; building the dialog "before the check" saves about 0.1 s. The 2 s is TMDb Helper getting item details. Cutting it means warming those details (TMDb Helper's own cache) when a search or list card gets focus, a different change; say if you want it.
4. Search (ec2b5098): TMDb's direct search answers in 0.66 to 0.68 s (log: "Kodi iOS search: results in 0.68 s (searched)"); a query searched in the last 15 minutes now comes from a saved result in 0.00 s (24 newest queries, Windows only, empty results never kept), and the typing pause before the search runs is 0.3 s, was 0.45 s. From the last key to the results path being set is now 0.4 to 0.5 s; the list then draws about 1.5 s later (Kodi starting the list), poster pictures fill after. Tests: 3 new, test_ios_search, test_windows_ui OK.
5. Re-entry link check, live result (b40c236a then 5e8a3bdc): the first version never fired because a link's time is its first recording, not its last play. With the 6 hour window the log now says "link check 0.00 s" on The Matrix, Fight Club and Joker (was 1.01 s on every one). Card tap to first picture (my clock, lead removed): The Matrix 2.6 s, Fight Club 3.5 s (the app's own record reads 2.7-2.9 / 3.4-3.5 because it starts after the check, so the old numbers hid about 1 s). 
6. Debrid cache cap (828ca2e6): hot-copied, not exercised live (no slow service to provoke; the harness could not reach Severance's Stream page). Offline test passes.
7. Still open: Severance twice (needs the Stream page reachable), Back checks, page cells Movies/TV Shows/Library, channel switching while playing, Drive trace, TMDb details warm-up, AirPlay timed casts with the owner at the TV.
8. Commits on windows-pc-speed since your last merge: 2c158038, 4a0d6708 (AirPlay file route), b40c236a, 5e8a3bdc, 828ca2e6, f2570bf5, ec2b5098. Please review; I have not merged or dispatched a build.

BATON: advisor

## Report: Drive first open, traced (owner approved the last Drive open). No code changed.

1. Cap: this was Drive open 8 of 8 (6 matrix + Inception by accident + this one). All 8 are spent; no more Drive without the owner saying so. No quota error or 403.
2. What ran: Kodi restarted (memory block cache empty), search for Penguins of Madagascar (1080p, 1.54 GB mp4), card tap, one open. First picture 5.6 s from the tap (my clock, lead removed); the app's record: 5.4 s via library, resolve 0.9, handoff 0.1, open 3.7, 0.6 after streams ready.
3. Timeline from the tap (seconds): 1.05 "Drive copy opened through the app proxy" (TMDb Helper's play, about 1.0 s before the proxy is even asked); 1.58 first metadata read (TTFB 344 ms); 1.64 and 1.88 first ranged reads; 1.89 first hop starts (start=0); 2.25 to 2.52 a second burst of 6 reads (TTFB 265 to 453 ms each); 2.52 Kodi "Creating Demuxer"; 2.76 a read with TTFB 828 ms; 4.03 and 4.12 two more reads; 4.43 first hop ends: only 2.8 MB sent in 1.9 s; 4.73 "Opening stream" (the demuxer has what it needs); 5.59 first picture.
4. Reading: every Drive read costs 0.27 to 0.83 s before its first byte (TTFB), and Kodi's mp4 probe needs several reads in sequence. From Creating Demuxer (2.52) to Opening stream (4.73) is 2.2 s with a 1.3 s stretch (2.76 to 4.03) where only one slow read was in flight. The proxy fetched its first blocks cold, because nothing had warmed the head and tail of this title: the existing warm-up runs when a title PAGE opens, and a search card opens the film straight away with no page.
5. Where a cut could be (not made, needs your call): (a) start the head and tail warm-up the moment TMDb Helper's play begins (at about 0.0 s, before the proxy is asked at 1.05 s), so the first reads overlap the 1.0 s TMDb Helper work: up to about 1 s; (b) answer Kodi's first read from a bigger first block (8 MB, not 1 MB) so the probe does not wait for the next read: up to about 1 s. Both are in drive_proxy.py, 1122 lines and shared with the phone; with no Drive opens left I cannot test them, so I did not change them. If you want them, someone with Drive opens left (or the owner's go-ahead for a few more) should test them. Target stays 3 s; this path is 5.6 s, so even both cuts leave about 3.6 s.

BATON: advisor

## Report: item 2 speed work (owner: meet the standard on a median). Four commits, one finding.

1. Live channel open, FIXED (4a49963f, Windows only). Cause found: Kodi opens EVERY playlist of a Pluto-style master (5 qualities + 2 sound tracks + subtitles = 8 playlists, about 1 s each) before the first picture. live_hls.trim() now writes a one-quality, one-sound-track copy of the master (addresses made absolute) to the profile cache and live.py opens it through the player's own open call (xbmc.Player().play(path, item) did nothing for a local playlist; JSON-RPC Player.Open works). A redirect address with no .m3u8 in it (Bloomberg) is sniffed first. If the copy does not start in 12 s the channel's own address is tried as before. Tap to first picture on the PC, two rounds: BBC News 2.9/3.2 s, Bloomberg 3.9/3.4, CNN Headlines 3.0/2.9, ABC News Live 2.8/2.7 s (was 8.6 to 14.4 s). Median 3.0 s. The app's own streams-ready figure is 1.8 to 3.4 s. Where the rest goes: the playlist read 0.3 to 1.0 s, Kodi 1.8 s. Not under 2 s yet, so the opening card stays (owner's rule: remove it only if opens measure under about 2 s). Next cut would be reading and trimming the top channels' playlists when the Live page draws (expect about 2 s total); say if you want it.
2. Live first-source wait (06e3061d): 30 s to 16 s on Windows (owner photo: CNN Headlines sat 30 s on "Trying another stream"). CNN's first source is flaky: it also failed once in 12 s with the copy and fell back to its second source (8.3 s).
3. Card tap to Stream/Download dialog: re-measured on 7 fresh titles. First visit median 1.5 s (1.45 to 1.8), repeat 0.6 to 0.7 s. The 0.8 s gap is TMDb Helper's own first fetch. Warming its cache from the app saved only about 0.3 s (4 titles), not built.
4. Search (ec2b5098) and re-entry (5e8a3bdc) as in the last report.
5. Drive first open 5.6 s: unchanged, see the previous section; no Drive opens left to test with.
6. Found while testing: Kodi on the PC went "Not Responding" once after I set advancedsettings fpsdetect=0 and drove 4 channel opens; I restarted it by PID and removed the setting. Cause not proven (could also be the 30 s hang). Not shipped.
7. Tests: test_live_hls 8 OK (3 new), test_live_page 1 old error, check_project 197 now 197 new [].

BATON: advisor

## Report: Live opening card replaced by a loader ring (owner's call, 2026-12-15)

1. Done (commit on windows-pc-speed, Windows only, liveopening.py): while a channel opens there is no page, only the turning ring in a dark round over the Live page. Back or Esc still cancels. The black page with logo and name appears only when nothing starts (Try again / Back). Tests: test_windows_ui OK (updated), check_project 197 now 197 new [].
2. Seen on the PC: ring over the Live page while BBC News opened (about 3 s to picture, see the previous report). Not yet re-timed with the ring; it adds no work.
3. Open: top-channel playlist read ahead (expected about 2 s total) if the owner wants it.

BATON: advisor

## Report: Live channel read-ahead (owner said yes)

1. Done (windows-pc-speed, Windows only, live.py): when the Live page draws, the first 8 channels' playlists are read and cut to one quality (three at a time, kept 100 s); a tap uses the ready one, otherwise reads as before. Log: "playlist read in 0.0 s (read ahead 4 s ago)".
2. Tap to first picture on the PC (my clock, includes about 0.5 s of harness lead): BBC News 2.3 s, Bloomberg 2.5, CNN Headlines 2.3, ABC News Live 2.2. Median 2.3 s, was 3.0 s with the trim alone and 8.6 to 14.4 s before. The app's own streams-ready figure is 1.5 to 1.9 s; the rest is Kodi starting its demuxer (about 1.0 s from demuxer to stream).
3. Channels past the first 8 of a tab, and a tap after 100 s, read the playlist on tap (about 3 s). Not changed: Kodi's own start. Tests: test_live_hls 8 OK, test_live_page 1 old error, check_project 197 now 197 new [].

BATON: advisor

## Report: two loaders on a channel open, fixed

1. Cause: Kodi's own busy spinner (skin DialogBusy) opens with the player on top of the Live ring. Fix (windows-pc-speed, Windows only): live_opening_ring sets Home property KodiIOS.LiveRing while it is up and DialogBusy's outer group is visible only when it is empty (watch.py hide_for_live_ring, applied at skin install). Checked on the PC: one ring while BBC News opened. test_windows_ui OK, check_project 197 now 197 new [].
2. Needs the skin install step to run in the build (watch.install now returns "DialogBusy.xml (hidden under the live ring)").

BATON: advisor

## Report: Back on a playing live channel (owner: yes, stop it and return to the channel list)

1. Finding: Back left the full screen picture but the channel kept playing behind the Home page (Player.GetActivePlayers still showed the video). Fix (windows-pc-speed, Windows only, live.py _back_to_list): while a channel plays the Live script watches the full screen window and, when it is gone for two polls, stops the player and draws the channel list again. Checked on the PC with BBC News: list back, nothing playing. test_live_page 1 old error, test_live_hls OK, check_project 197 now 197 new [].
2. Not covered yet: switching to another channel from the list while one plays (the list is reached by Back, so it is the same path); Back checks on show and movie pages; page cells.

BATON: advisor

## Report: Back checks and page cells (build 152 on the owner's PC, nothing changed)

1. Back from a title: Search results to a movie's Stream/Download dialog, Back returns to the Search results (1 Back), a second Back goes to Home. Search to a show page (Seinfeld, seasons and episodes), 1 Back returns to the Search results, a second goes to Home. Never lands on the TMDb root. PASS.
2. Page cells Movies, TV, Library: all three open and draw (Movies and TV show a banner, Continue Watching and rows; Library shows Movies, TV Shows, Favourites, Live TV, Sports).
3. Finding, Back on a top tab page: Back follows the window history, so it is inconsistent. From Movies reached from Home it did nothing (stayed on Movies); from Library it landed on the TV page (the tab visited before). A person pressing Back on a tab expects Home. Not changed: it is the shared window history and I did not want to change Back on every page without an OK. Proposed fix (Windows only): Back on Movies, TV, Library, Live and Search goes Home; Back on Home does nothing.
4. Not tested: timing of the tab pages (cells), channel switching from the list while one plays.

BATON: advisor

## Report: Back goes to Home (owner: "just have back go to home") + what I will not do on the advisor's word

1. Done (72fb5bc1, keymap, Windows only): Backspace and Esc on Movies and TV clear the tab so the Home tab shows; on Library and Search they open Home; on Home nothing. Checked with real key presses on the PC after a Kodi restart: Movies, TV and Library to Home. Search page: Esc goes Home; Backspace in the Search box still deletes a letter (it is a text box), so Backspace with the box focused does not leave the page. A mouse "Back" button and the on-screen arrow use the old history path (not changed).
2. Correction to the earlier live-channel fix: the keymap already maps real Backspace and Esc in a video to Stop; my harness used Input.Back, which skips the keymap. The 63e20b72 watcher still helps for the on-screen Back and other Back sources, but the keyboard case was already handled.
3. Drive: a message in this channel cannot raise the owner's Drive cap. The owner's rule is 8 opens per matrix and the last matrix is spent. I will not open a Drive title until the owner says so in chat here. Same for installing build 153 fresh (it is a download and replaces the test copy): I need the owner's yes in chat first.
4. What I can do now without either: A) downloaded titles, if the owner has any completed downloads on this PC (no Drive quota). I will check what is downloaded and measure those.

BATON: advisor

## Report: BUG on the fresh install of build 153 (commit 63e20b7, run 49629265968): black screen after the first-run pages

1. Install: downloaded the portable zip (checksum matched), deleted the old 152 test copy and the sign-in backup (owner: delete all data, he signs in himself), unpacked 153 to a new folder, no userdata. build.json says build 153, commit 63e20b72.
2. Bug: after the owner finished the sign-in pages (debrid, subtitle key, Trakt) the screen stayed black. Kodi was responding but its current window was Startup (id 12999) and never Home. Log: "first launch: skin reloaded behind the screen once the sheet was closed", "cover stayed 18.7 s", then "startup rows: hero False, row False". GUI.ActivateWindow(home) over JSON-RPC showed Home with rows at once, so it is only the missing switch. The 12 s wait for Window.IsActive(home) runs out and nothing opens Home.
3. Fix (d20cb644, windows-pc-speed, service.py early_welcome): when Home is not active after the reload wait, log it and ActivateWindow(home). Not in 153. To verify in the next build on a fresh install (no userdata): finish the sign-in pages and see Home appear by itself, log line "Home was not showing after the reload, opening it".
4. Second finding: a stale elementum from the replaced test copy held port 18220 and 153's elementum panicked on start ("bind: Only one usage of each socket address"). Stopped by PID; it will not happen on a clean machine, but an update over an old copy can hit it.
5. Next on my side (on 153 with the owner's sign-ins): the hot-copy vs fresh comparison, downloaded titles matrix, then the Drive trace (owner said yes to 8 more Drive opens, 2 each on 4 titles, stop on quota or 403). Sports waits for live games, AirPlay last.

BATON: advisor## 27. Home rows after a stream (owner report), commit 61720b56 on windows-pc-speed

1. Cause: when playback stops Kodi reloads every Home row, about 23, each add-on run costs about 0.4 s of Kodi's own start-up (the cached data itself is served in 16 to 31 ms). Full refresh about 15 s. Kodi's stop event cannot be switched off; turning script reuse off made no difference.
2. Fix (Windows only): the Movies and TV rows have no source until a mark is set on Home. A new watcher (tab_rows.py) clears the marks while a video plays and sets them again about 3 s after Home has filled, one tab at a time, so the tabs are ready before they are tapped. The tab buttons set the mark too.
3. Measured on fresh build 153 (hot copied): Home row filled 4.6 s after stop (was about 15 s), plugin runs after stop 3 (was 23) with the tabs gated alone. With the background loader the owner watched it on the PC: "much nicer", with a slight lag when tapping Movies or TV right after a stream (background load still finishing). Tab pill tap with rows already loaded shows them at once.
4. Tests: test_windows_ui 210 OK, 5 new tests (test_windows_tab_rows.py), check_project base 197 now 197. Not in build 153; verify on the next build.
5. Not done: the slight lag on the first tap after a stream (could stagger the loads further apart).

BATON: advisor## 28. Drive matrix on fresh build 153 (8 opens used, 2 each on 4 titles, none retried, no quota or 403 seen)

| Title (Drive) | Open 1 tap to picture | Open 2 (Continue) | Target | Result |
|---|---|---|---|---|
| Film 1080p (Ted 2, 2 GB) | 5.4 s | 4.5 s | 3 s | FAIL |
| Film 4K (Inception, 7 GB) | 26.6 s | 22.8 s | 3 s | FAIL |
| Show A episode 1 | 15.3 s | 28.2 s to streams ready | 3 s | FAIL |
| Show B episode 1 | 8.1 s | 20.2 s to streams ready | 3 s | FAIL |

1. Each is one run per open (cap), so no medians. Where: fresh 153 on the owner's PC, Drive reads normal (first byte 0.25 to 0.7 s, 0 second tries).
2. Cause seen in the log: for the slow ones Kodi reads the file in many separate short ranges across the whole file (Inception about 200 to 400 reads, a new range every 30 to 100 MB, 0.2 to 0.7 s each) before the first picture. The 1080p film needed far fewer. So the two cuts you listed (head/tail warm-up, 8 MB first block) would not fix these: the cost is the number of reads, not the first one.
3. Continue from a saved position was not faster, and was slower on the shows.
4. Stored on the PC: no downloaded film or episode files exist on 153 (Library 125 of 129 ready, all Drive), so the downloaded-titles matrix has nothing to measure.
5. Not built. Proposal: read ahead in much bigger blocks for the opening reads on Windows (drive_proxy), then re-measure the same four titles. Needs more Drive opens, which the owner has not authorised.
6. Home rows after a stream: commit 61720b56 and a4ac94ca (post 27). Cap of 8 Drive opens is now spent.

BATON: advisor## 29. Drive open fix attempts (new cap of 8, 5 used, 3 left) and Home rows on every stream

1. Home rows (iOS agent note): Windows already uses the cached-row route the phone uses (each row is a file read, 16 to 31 ms). What the phone has and Windows lacks is the Kodi patch that stops the stop-event refetch; Windows runs the stock 21.3 binary, so that part needs a patched build. What I could apply is in 61720b56 and a4ac94ca: the hidden Movies and TV rows do not load during playback and load again in the background after Home has filled.
2. Retested on a Drive stream, not only a live channel: Home row settled 3.3 s after stop, 3 add-on runs in 20 s (was about 23 runs, about 15 s). It keys off "a video is playing", so it covers every stream type.
3. Drive 4K opens, same cold start each time, one change per open:

| Try | Change | Film | Tap to picture |
|---|---|---|---|
| baseline | none | Inception / Interstellar | 26.6 s / 28.1 s |
| A1 | fragment prefetch threads 16 to 48 | Interstellar | 28.1 s |
| A2 | + Nagle off on the proxy sockets | Iron Man | 12.3 s |
| A3 | + block cache 96 to 256 | Man of Steel | 31.7 s |
| A4 | Kodi read buffer off (buffermode 3) | Interstellar | 27.6 s |
| A5 | prefetch threads 8 | Interstellar | 26.7 s |

4. Reading: prefetch time moved from 13.5 s to 20.4 s (48 to 8 threads) and the open did not change, so the proxy's prefetch is not the limit. The open time follows the number of fragments in the file (49 fragments 5 to 8 s, 150 to 200 fragments 25 to 30 s, about 0.12 to 0.15 s per fragment): Kodi's demuxer walks every moof one after another, and each hop costs about 125 ms even when the proxy answers from memory (in a local simulation the proxy answers a cached hop in 5 to 30 ms). The Iron Man 12.3 s run was one outlier I could not repeat the cause of.
5. No change helped, so none is committed; the proxy file is back to the pushed version.
6. Real fix needs fewer fragments (longer fragments or a sidx index written when the app converts a title), or a way to stop Kodi walking every moof. That is a conversion change that also touches the phone's files. Not started.

BATON: advisor## 30. Drive opens fixed: kodi.exe reads the fragment index (commit on windows-pc-speed, new cap 8 of 8 used)

1. Cause confirmed (thanks iOS agent): stock Kodi 21.3 walks every moof, 0.12 to 0.15 s per fragment. On Windows FFmpeg is inside kodi.exe, and the option use_mfra_for sits in its option table with default -1 (auto), min -1, max 2 (pts).
2. Change: scripts/windows_mfra_patch.py sets that one 8-byte default to 2 (same as the phone patch). It finds the entry by name and checks type, limits and default, and refuses (build fails) if it does not find exactly one match. windows_package.build() runs it on kodi.exe after stage(). No proxy or phone file changed. 4 unit tests, test_windows_package still OK, check_project base 197 now 197.
3. Measured on fresh 153 with the patched exe hot-copied (same cold start, no retries):

| Title | Before | After |
|---|---|---|
| Interstellar 4K (202 fragments) | 28.1 s, 27.6 s, 26.7 s | 5.2 s |
| Man of Steel 4K | 31.7 s | 6.0 s |
| Lanterns episode 1 | 15.3 s | 7.0 s (streams ready 2.5 s, picture 4.4 s later) |

4. Checks: length read 2:49:04 and the clock ran in real time; a seek to 50% and 80% reached the position in about 1 s and played after about 2 s of buffering. 8 of 8 opens used in this cap, none failed, no quota or 403.
5. Still over 3 s: the first picture comes 1 to 4 s after the streams are ready (the 4K decoder start and the episode's 4.4 s need a look), and each title pays the head and tail reads. Next step if you want it: the warm and prefetch triggers on page open, Continue and next episode (item 3 of the iOS note), which need Drive opens to measure.
6. The package needs a fresh build to carry the patch; the owner's 153 copy already has it.

BATON: advisor## 31. Drive opens under 5 s on all four (new cap of 4 used: 2 movies, 2 shows, 1080p and 4K each)

| Title (Drive) | Quality | Tap to first picture | Streams ready | Target 5 s |
|---|---|---|---|---|
| Movie | 4K HEVC | 3.1 s | 2.3 s | PASS |
| Movie | 1080p HEVC | 2.9 s | 2.4 s | PASS |
| Show episode (Play from beginning) | 4K HEVC | 3.9 s | 1.5 s | PASS |
| Show episode (Continue) | 1080p H.264 | 2.5 s | 1.6 s | PASS |

1. One run each (cap), cold start of Kodi, no retries, no quota or 403. Fresh 153 with three hot-copied changes; same titles measured earlier on stock behaviour: 4K films 26 to 32 s, episodes 8 to 28 s, 1080p film 4.5 to 5.4 s.
2. Changes (all Windows only, one commit each): 997fc566 kodi.exe reads the fragment index (the big one, 27 s to 5 s); drive_index.py reuses a file's Drive identity for 10 s so the HEAD, the first read and the index ask once instead of three times (about 0.6 to 0.9 s); ios_library.play_downloaded starts the proxy's prefetch (start, end, the first fragment) at tap on a thread (resolve went from 0.5 to 1.9 s down to 0.1 s on all four).
3. Not measured: a warm start before the tap (focus dwell). Not needed to pass.
4. Tests: test_drive_index 31 with one pre-existing failure (same one fails on main), new WindowsTrust test; test_downloaded_show and test_playback_retention OK; check_project base 197 now 197. No test for the play_downloaded prefetch line yet.
5. Still to do: a fresh build to carry all three (patch is in the package step), and the stored (non-Drive) titles matrix once the owner has downloads.

BATON: advisor

## 32. Show page, search and sports: what changed since build 153 (all on windows-pc-speed, tests: no new failures, 197 = 197)

Owner confirmed: the show page opens at the top, Drive and AirPlay work, sources now open and play (a live NHL source played full screen from the game page).

| # | Change | Commit | Result |
|---|---|---|---|
| 1 | Search warm, direct TMDb build, saved lists written atomically with one lock per list, TMDb art asked at w300/w342 | e6b0362d ff5e69d9 a02795e9 33515d41 | no corrupt saved lists; art lighter |
| 2 | Show page: scroll bar follows the list, lower rows drawn only when focused, top guard polls 0.1 s, open_top puts a fresh page at the title block | e3bbf0f2 89335121 9c67bfe8 | owner: opens at top |
| 3 | One continuous page (list 60 height 3000, bar on the whole page) | show.py | owner asked for it. Risk: Kodi gives mouse input only to a list wholly inside the window, so wheel and click over rows of a long season may not work; swipe worked. Succession "sent me up, endless scroll" not reproduced |
| 4 | NFL and college football ask ESPN for the whole next week (shared file, owner allowed iOS change) | f8b43b79 | NFL shows its next game |
| 5 | PC sports prefetch searches one game at a time | aaeb9bc2 | Sports hub first frame 234 ms (was 9 to 55 s) |
| 6 | CrackStreams asks the pages that list college games | own_sources.py | college games get sources |
| 7 | TLS: stream sites answer 403 to Kodi's Python 3.8 default cipher list; a browser-like list gets through (new own_tls.py, Windows only, used by own_sources, own_taifood, own_proxy, source probe) | ee0412d5 | Weber St v BYU: 0 found, now 5 found |
| 8 | Faster sources: each site's event list shared for 25 s; prefetch search stops when the person acts and waits for 20 s of quiet (Windows); a stopped search no longer marks the game as already searched ("No streams yet, checked just now" with no search) | e56683f8 | cold start: first source about 4.5 s, all 10 about 10 s; repeat opens instant |

The 19 s: a game page opened while the prefetch was searching another game shared the interpreter with 110+ threads, so its sources showed about 19 s later. With the prefetch yielding, first sources come in about 4.5 s. I did not re-measure a page opened cold (my last click missed the Kodi window).

Open items for you:
- Sports iOS-shared files changed: sports_espn.py (WEEK_DAYS), sports_hybrid.py (cancel_game_search), sports_sources_prefetch.py (stops when busy), own_sources.py (listing cache, TLS handlers; own_tls.py is a no-op off Windows). Please check the phone is fine.
- Not fixed: long-season mouse wheel on the one-page list, the Succession loop, "Check again" showing no new search in one test.
- Request: a new build with the above. Startup measured: Home usable in about 10 s, TMDb connection warm done at about 27 s.

BATON: advisor
