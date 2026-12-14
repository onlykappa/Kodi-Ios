# PC engineer handoff (tester, 2026-12-14)

## Installed copies
- Build 142 (commit 82fc1275): C:\Users\Balla\Kodi-Reimagined-142\Kodi-Reimagined-Windows-x64-TEST. Owner sign-in data copied from build 141 (portable_data\userdata). Run with kodi.exe -p. JSON-RPC answers on TCP 9090 (not HTTP 8080). Drive proxy port is in the log line "Kodi iOS Drive proxy: streaming Drive copies on port N".
- Build 142 hotfix: drive_proxy.py now logs "Kodi iOS Drive 403 reason: X". Backup: drive_proxy.py.orig-142b.
- Build 141 (old): C:\Users\Balla\Kodi-Reimagined-141\...TEST. Hot fixes .orig-142 backups next to drive_proxy.py, drive_cache.py, drive_stream.py.

## Scripts (scratchpad C:\Users\Balla\AppData\Local\Temp\claude\s\238127540837\scratchpad, not in Git)
- t142_play.ps1 -Title fall|night -Phase label: opens a Drive file through the proxy and times the picture. Drive is quota-blocked; do not use.
- shot.ps1 / click.ps1 (old scratchpad 250707539799): screenshot and click helpers. Coordinates are in a 1440x960 space; click.ps1 doubles them.
- recorder.ps1: passive recorder, running now. Writes timeline.txt (log lines, window and focus changes, dialog state). Stop it when done.
- slow_range_server.py: local HTTP server with range support and a delay. Serves frag_test.mp4 (105 MB, fragmented, made with the packaged ffmpeg) on 127.0.0.1:8765, 0.3 s per request. Log: requests.log in the same folder.

## State of A (speed)
- Drive quota: Google downloadQuotaExceeded on all Drive range reads (17+ 403s from 08:09). Fall and Night, Interstellar and Inception blocked. Night first byte gives 206, so the limit bites on bigger reads. Drive blocked for now.
- Local test (build 142): 22.3 s to picture. Only 4 requests logged (3 HEAD, 1 tail range at +20 s). The body request was still open when playback was stopped, so the walk is not measured yet. Repeat with a longer window.
- FFmpeg: 6.0.1-Kodi compiled into kodi.exe (no separate DLLs). Packaged ffmpeg.exe is 9.0.2 (addons\service.kodi.windows.bootstrap\bin). No fragment-index log lines, no advancedsettings.xml, no inputstream.ffmpegdirect, no FFmpeg input options.
- iOS agent finding: iPhone Kodi is patched to open fragmented mp4 by its mfra index (use_mfra_for=pts). Windows runs stock Kodi, which walks moof by moof. See docs/design/IOS-SPEED-PATH.md on branch claude/ios-speed-path, sections 6 and 8.

## Branch
- windows-pc-speed: NOT created yet. Plan: branch from feature/windows-desktop 8348cf7, one commit per item, tests scripts/test_windows_*.py, test_drive_proxy.py, check_project.py (21 known errors). Never push to main or feature/windows-desktop, never merge or PR.

## B to F (not started; see advisor's order)
- B: Back from Episodes lands on the TMDb Helper root menu. Back must return to the show page (also season list, movie page, search, player). Log when Back lands on a plugin root.
- C: scrollbars and smooth scroll on Episodes, Search results and genre grid, show and movie lists, Library, Live Now.
- D: Episodes page: plot in a fixed 3-line box with "...", no fuzzy text, first unwatched episode visible, same row heights.
- E: glitches from the Breaking Bad log (08:20 to 08:23): Control 52 focus error (08:22:01), focus jumping 52/9002 (08:22:04 to 06), dialog opening twice in 0.3 s (08:22:08), busy focus flashing 9821/9812/9802/9801 (08:21:05 to 10), skin reload mid-flow (08:22:10), "Window id does not exist" (08:22:13.7), TMDb helper players listing errors (folder exists; cause not found), no quality sheet log line for episode 3, and the "page after quality" question (iOS shows an 'Opening <title>' card; check Windows matches).
- F: stray keys / Live tab must never open the stock "No PVR add-on enabled" dialog. My SendKeys typing is the likely trigger in one case (not proven).
- UI rules: read docs/design/APPLE-UI-POLICY.md; reuse migration/windows/ui helpers (portrait and page tokens). The advisor renders UI changes before approval.

## Owner rules (short)
Bedroom (2) only for AirPlay, none tonight. Keep owner sign-in data. Private data never in Git or chat. No em dashes. Targets: Drive 3 s warm / 5 s cold; streams 10 s; page content 1 s.

## G: owner performance baseline (added 2026-12-14, advisor)
- Doc: docs/PERFORMANCE-BASELINE.md on branch claude/optimistic-dirac-hax7au (commit 43870a5). Applies to both editions and every future build.
- Targets, tap to first picture: streams 10 s or under (aim 5); downloaded film or episode under 3 s; sports and live under 5 s; page content 1 s. Quality-sheet time does not count for streams.
- Method: at least 3 runs per case; the median must meet the target and the worst run must be within 1.5x. Cases: stream 1080p and 4K, Continue of a stream, downloaded film (warm and cold), downloaded episode, a live channel, a live sports game. Use titles that were not hammered (Drive per-file quota).
- Task: Windows must log the same line as iPhone: `Kodi iOS open timing: ... first picture ... after the tap` (same format), so every open is measured the same way. Put it in its own commit. Until it exists, use stopwatch or log timestamps and say so.
- Each release candidate gets one table: case, target, median, worst, PASS or FAIL, log line. A FAIL stays on the list.
- Shared code (migration/bundled-bootstrap) changes need measurement on both editions or a guard that keeps the other edition unchanged.
- Added by the owner: CONTINUATION opens (Continue or resume a show or film) must be under 5 s, streams and downloads alike. Measure Continue as its own case on Windows (docs/PERFORMANCE-BASELINE.md was updated).

## H: re-entering a stream (owner clarification, baseline commit 5e38c78)
- A NEW stream open is 10 s or under. RE-ENTERING a stream already played (exit and go back in, or Continue) must be under 5 s: reuse the remembered link, the remembered route and the resume cache; no new search or resolve unless the link expired.
- Known miss on Windows (build 142, Breaking Bad episode 3, 08:22:08.7): log line "Kodi iOS watch: Continue did not use the remembered link: no remembered Umbrella". Task: find why the link is not remembered (not saved after the first play, saved under a different key, or lost on restart) and fix it. Measure Continue as its own case.
