# PC test list for build #125 (commit ccd3106; includes everything from #123 and #124)

Test #125. Tests 1-43 below still apply; read the #125 section at the end first.

Test #124, not #123. Items 12, 15, 16, 17 and 33 below now have fixes (see the #124 section at the end).

Start from the new zip on a FRESH profile. Judge only by what you see on screen. One line per test; log line to read in [brackets].

## Permanent hot fixes
1. Home, Movies, TV: scroll with keys, then mouse wheel, then click at the top, middle and bottom rows. Every row takes the mouse, including the second row from the bottom.
2. Open Audio sheet during a video, press Backspace once: sheet closes. Same for Subtitle sheet, and with Esc. (One press, not three.)
3. Open a big show (Breaking Bad or similar) right after launch: page appears in about 3 s, no second reload. [show_watch lines]
4. Second open of the same show: about 0.6 s (saved listing). Play an episode, stop it, reopen the show: list is fresh. [Kodi Windows show listings: N saved episode lists dropped after playback]
5. Sign out/in of Trakt or change language, open a show: list rebuilt, not stale.
6. Wait about 45 s on Home, then open a Home row show: it opens fast. [show warm: lines] Also read the log for "failed (Invalid params)" lines at launch and copy those lines.
7. Launch twice: second launch has no long delay on the first TMDb Helper call. [Kodi Windows precompile: N add-ons compiled]

## Bug fixes
8. Subtitles with no SubDL/OpenSubtitles key: tap Download and apply: you see "Add a subtitle key first" and the key page opens.
9. Download a movie from the Stream/Download sheet: no "Playback failed" box stays on screen (it may flash for under a second). [Kodi Windows queued box: closed]
10. Download sheet: "Started" shows when the download began, not the current time, and stays the same when reopened. Cancel: the confirm text is fully visible.
11. Library status on a rarely cached quality at 0%: the hint "Rarely cached quality..." shows. The page note says uploads pause or slow down while a video plays.
12. Quality sheet: press Enter early, before ranking is done. Report what happens (known open item).
13. Export log: the file path in the box shows no real Windows user name (it shows <user>), and the saved file has none either.
14. Hero: press Tab: focus moves to the tab pill. Tab again: back to the hero. Wheel and Up on the hero must NOT reach the pills.
15. Breaking Bad page header: does it still say "0 Seasons"? Report (known open item).
16. Search and show list loading: does the "TMDb Helper" heading with a spinner still show? Report (known open item).
17. Close (X): time to the window gone and to the process gone. Report both. (Known open item, #122 was 8 s and 12.7 s.)

## Speed (read the log line, report seconds)
18. Search grid with posters: target 4 s.
19. Show page cold 2-3 s, saved 0.6 s. Target: under 1 s on every repeat.
20. Episode list: 0.87 s or better.
21. Episode click to Stream sheet: 1.65 s or better.
22. Quality tap to picture: 6 s; uncached movie 13 s.
23. Converter: Library status shows "converting"; read the `preparation:` lines; time to picture target 5 s.

## Neighbours
24. Home, Movies, TV top, middle and bottom rows with keys and mouse; Search; show page; episode page.
25. Download queue: add, pause, cancel, delete.
26. Exit card: Close hides to the taskbar, Quit ends it.
27. Providers page: keys Up/Down, Up from the first row reaches the tabs, mouse wheel.
28. Export log.

## Added after the tester's review (all wanted)
29. Home key on TV (proven only on Home and Movies before).
30. Real mouse wheel on Home, Movies, TV (owner by hand): rows scroll; on the hero the wheel must not reach the tab pills.
31. Library posters: no grey boxes. [Library posters fetched ahead]
32. Audio sheet opens once; volume and stream rows work. Subtitle sheet: Search/Download row does something (with a key: finds and applies; without: item 8).
33. Search results with no poster: blank cards are known (no placeholder yet). Report how many.
34. Download Cancel (Yes): the item leaves Library status. Pause then Resume on the sheet both work.
35. After Close (X): the Elementum daemon is gone; the Drive upload resumes at the next start.
36. Launch log: report the Trakt 401 count when not signed in and whether the Google Drive "Update available" prompt shows (by design).
37. Saved listing look: watched marks, art and plots identical to a live (first) listing.
Tightened: item 6 also read `Kodi Windows show warm pass: N of N shows` and check every `(N episodes)` is not 0. Item 14 also: Up from the hero does nothing harmful. Item 23 needs a cached 2-3 GB title; plan around the slow upload (about 45 min per item): queue it first. Item 11: the note about uploads pausing while a video plays must match what you see (copy % only moves after stopping the video).

Send results to from-pc.md. No private data in the file.

## #124 additions (commit a340088)
38. Quality sheet: press Enter early, before the cards are ready: the best-fit quality starts by itself once ranked. Report the delay.
39. Show page header (Breaking Bad): no "0 Seasons"; it shows the real count (7) or no count.
40. Search and show lists loading: no "TMDb Helper" heading with a spinner; the heading shows only once the list has its own title.
41. Search results with no poster: the title is written on the card instead of a blank.
42. Close (X): time to Application stopped and to process gone (guard is now 4 s). Copy the log line `Kodi Windows exit waiting:` (thread name@file:line); it says what holds the exit.
43. Home launch log: copy any "failed (Invalid params)" line, now with `[kind, N chars]`.

## #125 additions (commit ccd3106)
44. First launch (fresh profile): "Set up Kodi" shows RECOMMENDED (Google Drive, Streaming) and OPTIONAL (Trakt, Subtitles, Notifications). Rows reachable with keys and mouse; the white button names the next recommended step and reads Done when both are signed in; Skip for now works. Report anything cut off.
45. Accounts page: Trakt is under OPTIONAL with a Subtitles row ("No key yet. Videos play without subtitles"); Up/Down reach every row; Enter on Subtitles opens the card.
46. Add a subtitle key card: Open key page opens the browser (confirm it is the SubDL API page: write down what it shows, not the key); Paste key opens the keyboard, Ctrl+V works; after saving the Subtitles row reads "Subtitle key saved". Not now and Esc close it. Log line: `Kodi Windows subtitle key: saved (subdl)`; the key must appear nowhere in the log.
47. Subtitle sheet in a video, no key: Download and apply opens the key card. With a key: it finds and applies subtitles; report the time.
48. Library manager (Movies / TV Shows tabs, `RunScript(service.kodi.ios.bootstrap,library_manager)`): the whole page is visible, rows are reachable with keys and mouse, a row opens its sheet, Delete of a finished download works (use a test item).
49. Export log: the box path shows `<user>` and the saved file has no Windows user name (also none with doubled backslashes).
50. Home top pills: Right and Left step between the shown pills; Tab still goes hero <-> pill; wheel and Up on the hero still must not reach the pills.
51. Audio sheet: volume Left/Right; read `Kodi Windows audio sheet: volume A -> B` for each press and report whether one press makes several changes.
52. Source ranking: an episode or movie that has French/Castellano releases: the best fit must not be a French audio release unless it also says English. Report the title and the picked release name.
53. Close (X): report `exit waiting:` lines and the time to process gone (guard is 3 s now).
54. Upload after restart: `Drive copy: resuming an earlier upload session` appears when a copy continues after a restart.
55. New log lines, copy them: `[play +N.N s]` on `quality sheet answer` and `hand-over`; `show warm pass:`; `showcache: miss, built live (reason)`; `precompile: ... .pyc files before, ... after`; `Kodi iOS Library index: total=...` after opening Library status with a finished download (does it say ready=0 although a movie is on Drive?).
56. SPORTS (tester, deep dive): finding a source takes a long time. Open the Sports tab, pick a live or upcoming game, and time: tap to sources list, sources list to first picture. Copy every `source check:` line and its timing, the number of sources tried and which add-on finally played. Report which step is slow (listing sources, checking each source one by one, opening the stream) and whether checks run one after another or together. Try two games. No private data.
