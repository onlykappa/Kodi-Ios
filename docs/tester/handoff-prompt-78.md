# Coder handoff - issues found testing package #78 (commit 3f6441b), Windows Kodi Reimagined

You are the CODER. Fix every issue below, rebuild, and ask the tester to re-run. Keep tokens, ids, logs and screenshots out of Git. Test facts: Kodi 21.3 portable (-p), skin.arctic.fuse.3, laptop 2880x1920 @60 Hz, Windows scale 200%. Full test log stays with the tester.

## 1. Input hangs after AllDebrid sign-in (BLOCKER)
- After the device code is accepted, Kodi drops to the Settings page instead of staying on Accounts / Add a service.
- Log shows `IOSSignInAllDebrid.xml opened`, but never `closed`, then `ignoring action ..., because topmost modal dialog closing animation is running`.
- After that Kodi ignores mouse and keyboard (CPU ~50%, process "responding"); search results will not open. One run quit by itself at, no crash). Restarts stayed unresponsive for minutes until the user touched it.
- Fix: close the sign-in sheet cleanly on success/cancel/timeout, stay on Accounts, and refresh the signed-in state there. Make sure no modal is left open.

## 2. Search tab needs a second click / Enter at times
- Right after launch (~45-60 s, Home still loading) the first click on the Search tab is ignored; also after stopping playback. Tab clicks on Home/Movies/Library otherwise open Search on the first click (0 misses in 15).
- Find what blocks the first click (focus change, busy GUI thread during startup sync) and fix.

## 3. Search box keeps old text in one sequence
- Test 1 passes 3/3 (box empty after Home > Library > Movies > Search). But once, after the AllDebrid dialog, Settings and Home, Search still held "simpsons movie" and new typing was appended ("simpsons moviesimpsons"). Clear the box on every re-entry, not only on the tested path.

## 4. Search is slow to populate
- First search after start: "Searching..." at 6 s, results at 12 s. "la promesa": still "Searching..." at 8 s, full rows at ~14 s.
- TV search logs `Error getting ...themoviedb.helper/?info=search&tmdb_type=tv&query=...` several times,,,,,.
- Target 1-2 s. Show rows as each arrives (movies first), prefetch/keep the plugin warm, debounce, cache recent queries, fix the TV search error.

## 5. "How would you like to get it?" sheet repeats (user report)
- The Stream/Download/Cancel sheet appears again before the video opens, after the user already pressed Stream. Flow today: card -> Stream -> quality sheet ("Tap a quality to play"). Ask once per play request.

## 6. Stream start still slow
- Movie 720p/1080p stored: pick to file open ~5.4 s; of that, 3.5 s is `route: direct (the cache was not ready) | wait_ms=3530 blocks=1/3`. Episode: 3.0 s with `wait_ms=0` ("this server did not answer the cache in time a moment ago"). Target: nearly instant. Skip or shorten the cache wait when a stored direct link exists.
- Quality sheet takes 5-6 s after pressing Stream (log `trace open +0` to answer includes user time, but sheet appears ~5-6 s).
- Unstored-720p fallback (was 62 s; fix claims ~15 s) is NOT verified: every 720p tried was already cached. Test needs a title with no stored 720p.

## 7. Small picture during playback (BLOCKER for viewing)
- Full-screen Kodi, but the video fills only ~75% of the width (about 1005x560 of 1344x896 in screenshot terms), black bars on all sides. 16:9 on a 3:2 screen should be bars only top and bottom.
- Not fixed by: Windows "Override high DPI scaling: Application" (same picture), `\` key (toggles windowed), `z` key.
- Settings: screenmode DESKTOP, fakefullscreen true, resolution id 16, adjustrefreshrate off. Log: `CRendererHQ::CheckVideoParameters: chosen scaling method 1 is not supported by renderer`.
- Investigate: skin video window/overlay layout, Kodi GUI resolution scaling vs. 2880x1920, video calibration, pixel ratio, `videoplayer.stretch43`/view mode, and the scaling method (choose a method the renderer supports).

## 8. Player controls
- Mouse wheel during playback gives no visible volume or seek change. Pause/play, +10 s and the Picture panel close button work.
- The skin's Picture panel (Saturation only) stayed on screen over other pages after stopping playback (earlier build; closing it with X fixes). Close it automatically when playback stops. Provide View mode / Zoom controls if possible.

## 9. Show pages
- Cold open of a show page takes 4-16 s: black screen with spinner first (La Promesa page at ~6 s; The Simpsons 8-16 s cold, <2 s the third time).
- Orange Is the New Black briefly shows The Simpsons' episode list for 3-5 s under the new title (stale list). Clear the list on open.
- The last season chip on La Promesa is blank.
- The Simpsons page opened once scrolled down to Episodes; others open at the top. Verify it always opens at the top.
- Esc from a show opened on Home goes Home (correct); from Search results Esc now returns to results (fixed). Season slider can fail to drag when the page is scrolled so the slider sits at the very top edge.

## 10. Home first-launch timing
- Launch to hero ~15 s, first row ~15 s, last row ~34 s (log: `Kodi iOS listing cache: asked for hero.home`, last row; `Kodi Windows listing cache: 0 copies made or refreshed, 2 failed (...: Invalid params.)`). Aim for under 5 s to hero from the cached copies.

## 11. Errors in the log to clean up
- `Control 50 in window 10025 has been asked to focus, but it can't` (repeats every page); `Control 9002` earlier.
- `XFILE::CDirectory::GetDirectory - Error getting ...themoviedb.helper/resources/players/` (several) and `...trakt_becauseyouwatched` (Trakt 401 when signed out).
- `EXCEPTION: Window id does not exist`; `Error deleting file ...simplecache.db`.
- Diagnostics report build/commit "unknown".
- Brief dark-grey screen once with `pickerhost.exe` in the background (cause unknown).

## 12. Minor
- Ctrl+A in the Search box opens a "No PVR add-on enabled" dialog.
- 3 wheel ticks move the episode rim 1 row (one tick = a fraction of a row).
- Settings > System row sits at the very bottom edge and is hard to click.
