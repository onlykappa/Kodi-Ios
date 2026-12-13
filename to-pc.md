# PC test list for build #127 (commit f30a4ba; includes everything from #123 to #125)

Start from the new zip on a FRESH profile (or the installer over your copy). Judge only by what you see on screen. One line per test (PASS / FAIL / PARTLY / SKIP and what you saw). Log lines to read are in [brackets]. No private data in the results.

New in #127 (UI rebuilt from the approved mockups, none of it rendered on a PC before): Live Now, Library, show page, download / movie sheet. Please LOOK at each and say what is cut off, overlapping, off-centre or unreachable by keys.

## A. Pages rebuilt in this build (look at them, then use keys, then the mouse)
1. Sports > Live Now: one wide column. League heading with a game count, then one full-width row per game (away team and record at the left, red LIVE, score, clock and a thin bar in the middle, home team at the right, a ">" at the end). Down / Up move a lit row; Enter opens the game; the wheel scrolls; Back (arrow, Esc) leaves. Nothing cut off. With no live games: "Starting soon" rows or the empty message.
2. Library (the Library tab / Library page): toolbar with TV Shows | Movies, one slim storage bar, Sort, Search; under it a grid of posters SIX across. Down from the first control (TV Shows) must reach the first poster [this failed on #125]. Left/Right move across, Down/Up between rows, the wheel scrolls. Whole titles wrap (not cut). Posters show a state chip. Say if any show reads "0 episodes" [fixed: a show with nothing real on Drive is no longer listed].
3. Click or press Enter on a show in Library: the show page. Three number cards (episodes, on Drive, ready for TV) side by side, NOT overlapping [failed on #125]. Season chips, one slim row per episode. Esc closes it [failed on #125, now fixed; Backspace too]. The "..." button (top right) opens the menu at the right edge; Esc closes only the menu.
4. A show with no episodes on Drive (if you can open one): "Nothing from this show is on Google Drive yet" card.
5. Click a movie in Library, and a download in progress (Library status > a working row): the sheet is a centred panel. Title wholly visible (two lines max), the three-step line, then Right now / Average / Done / Started tiles (while it works) or the file facts (when ready); Pause / Cancel / Delete / Play in ONE row at the bottom, all on screen [failed on #119 to #125]. "Started" shows a clock time, not a dash. Cancel a copy and Delete a finished download if you have one [Delete never proven].
6. Sports game page (tap a live game): the white Play capsule is CENTRED on the page, not at the left. With a source found, the list shows rows with a small round play button at the right.

## B. Sports speed (#125 list item 1). Same two live games as last time if possible; times from the tap
7. Tap a live game. Note: seconds to the game page; seconds to the FIRST source in the list; seconds until the check says "N working"; whether Play is available before the last site has answered. [own: `late, still listening`, `late answer added`, `timed out`, `sports: source check: ... 0 of N already checked`, and a SECOND `source check:` run after a late answer]
8. A game with only slow providers (Monaco v Rennes style): the list should fill in as late answers arrive (up to about 25 s after the cut) and never stay on "Searching for sources" with nothing. If nothing comes: "No sources yet".
9. Providers that failed with JSONDecodeError or URLError on #125 (k, i, o): the second search of the same game should say `resting` for them.

## C. Volume and Close (X)
10. Audio sheet at volume 100: ONE Left press must give 95 (not 0). Three presses 85. Then Right x2. [log: `audio sheet: volume N -> M (step -5, reading R, sheet S)`; and `volume read as 0 but the sheet shows` if it happens]
11. Close (X): time from `Stopping the application...` to the process gone, and the line `exit guard: armed` (should now log within about 1 s of "Stopping", not 5 s). Target under 6 s.

## D. Early Enter (test 38)
12. Settings > Streaming: turn "Always pick for me" OFF. Play an episode, and the moment the Stream / quality sheet appears press Enter at once (before the list is sorted). Does the pick start by itself with the best fit, and how many seconds to the picture? [log `quality sheet`, `rank`, `hand-over`, `[play +N s]`] Then turn the setting back on.

## E. Not proven on #125 (please test by sight this round)
13. First-run "Set up Kodi" page (fresh profile): RECOMMENDED (Google Drive, Streaming) and OPTIONAL (Trakt, Subtitles, Notifications). Any cut-off text? Do keys and the mouse reach every row? Does Skip work? Does the Notifications row's "Try it" show a Windows notice "Notifications are on"?
14. "Add a subtitle key" card: press "Open key page" (opens a browser, which address?) and "Paste key" (Kodi keyboard). Do not paste a real key unless you want to; Not now closes it.
15. Trakt sign-in page: the code is already in the address (trakt.tv/activate/CODE) when you press Open. Say what the browser showed.
16. Sign in to anything, then watch the "Getting Kodi ready" screen after the first-run sheet: it should now move to "Finishing up" and leave, not sit at 81 %. Seconds? [log: `first launch: the cover stayed N s after the first-run sheet closed`]
17. Windows notices: finish a small download to Drive if you can: "Download finished" notice. Otherwise just test 13's "Try it".

## F. Carry-over, only if quick
18. Trakt "because you watched" rows: still `Invalid params` at launch (2 failed). Please run Files.GetDirectory on one of those routes yourself and copy the FULL JSON-RPC error (message and data), no ids or tokens.
19. Cold show open (first show of the session) and Back from a show page (does it land on the raw "TMDb Helper" menu?). Seconds.
20. Library status hint: with a video playing and an upload running, the page should say uploads pause or slow while a video plays.
21. "0 of 0 ready" on Library status with a finished movie: still wrong? [log `Kodi iOS Library index: total= ready= ...`]
22. Subtitles Download and apply with NO key saved: it should open the key card [was wrong on #124].
23. AirPlay: does the AirPlay button show a device list now? (last seen failing on #114)


## G. AirPlay sending (new in #127; needs an AirPlay TV on the same Wi-Fi)
AirPlay now runs in its own Python 3.11 inside the package (lib_airplay/python311), not in Kodi's Python 3.8.
24. Run Tools > AirPlay test. In the log find `Kodi Windows airplay spike: library loaded: pyatv ... helper Python ...`. If it says library failed, copy the exact error line (no private data) and stop.
25. Same test: does the scan list your TV? Report how many devices it found and their kinds (names ok).
26. Pick the TV. If it asks for a PIN, type the PIN shown on the TV; report whether pairing worked.
27. Does the short sample stream play on the TV? Report yes/no and how long until picture.
28. Report whether Kodi stays responsive during scan and play (no freeze, no stray black console window).

## H. Sources list (mockup only, not built yet): nothing to test.


## #129 (new build, replaces #127; install when green)
Contains: Library scan fix, poster keys, no account name in the storage line, "Play best source", AirPlay pairing logging.
30. Library scan: after start, within ~1 min does the log show `library scan result` and does library-index.json get videos > 0 / checked > 0? Do Library > TV Shows posters read real episode counts (not "0 ep"), and does a show page list its episodes?
31. Library grid keys: Left/Right/Up/Down move between all posters; Up from row 1 goes to the toolbar.
32. Storage line shows "4.7 TB free" only (no name, no overlap with the bar).
33. Game page: the Play capsule reads "Play best source" and is centred.
34. AirPlay (TV on same Wi-Fi): Tools > AirPlay test; type the PIN within ~20 s. Send the 'airplay spike' lines (pair:, PIN entered after, pairing did not work: <error>). TV setting: Settings > AirPlay and HomeKit > Allow Access = Everyone / Anyone on the Same Network.
