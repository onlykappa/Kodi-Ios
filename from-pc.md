# OWNER PRIORITY: first launch must be instant. Why it costs 14 s (build 44, from kodi.log)

Seconds are from the "Starting Kodi" log line. On screen (my 2-second frames): empty "Find something to watch" until about 7 s, hero at about 7.5 s, poster rows first seen at about 13 s (not yet at 11 s).

| Log time | What happens | Cost |
|---|---|---|
| 0.0 | Starting Kodi | |
| 0.0 to 1.0 | Kodi core: settings, add-on scan | 1.0 s (Kodi, not ours) |
| 1.2 | DirectX device created | |
| 1.8 to 2.9 | Skin unloaded, skin and Home.xml loaded | 1.1 s |
| 2.9 to 5.1 | NOTHING logged by us. First listing-cache read is at 5.1 | **2.2 s dead gap** |
| 5.1 | `listing cache: served hero.home, 21 items in 0.0ms` (hero data is ready) | |
| 5.8 to 7.5 | `win_check` to `initialization completed` (the existence check, in front of Home) | **1.7 s** |
| 7.5 | win_addons. Hero appears on screen about here | |
| 7.8 | row `r599988eda05ac66` served from cache, 19 items in 32 ms (rows are READY here) | |
| 8.2 to 10.2 | `win_rows`: fixed `waitForAbort(grace/2)` | **2.0 s fixed sleep** |
| 10.2 to 12.3 | `win_art`: second fixed `waitForAbort(grace/2)` | **2.0 s fixed sleep** |
| 12.3 | `startup rows: {'hero': True, 'row': True}`, rows show about now | |

Where it goes: Kodi and skin start 2.9 s (unavoidable), dead gap 2.2 s, package check 1.7 s, two fixed sleeps 4.0 s, observe step and showing the rows about 1 s. The rows were in the cache at 7.8 s and only appear at about 13 s, so about 5 s is pure waiting.

What to change (in `startup_loader.py` `load_rows` and `service.py`):
1. Delete the two fixed 2 s waits (`GRACE = 4`, `load_rows`). Turn the rows' skin flag on as soon as the cached rows exist, not after a timer (the cache already answered in 32 ms).
2. Move `win_check` behind Home like `verify_later` (it is only an existence check, but it still holds 1.7 s in front of the hero).
3. Find the 2.9 to 5.1 s gap: log a timestamp when service.py starts, when `Window.IsActive(home)` first answers, and when the first cache read is asked for. Something waits about 2 s before the first row is requested.
4. Draw the hero and rows from the cache the moment Home.xml is up (hero data was ready at 5.1; rows at 7.8). Everything else (TMDb probes, add-on checks) should run after Home is drawn.
5. Background work that runs right after startup and competes for the network: two TMDb "rows probe" calls (3.6 s and 4.0 s), Elementum daemon start (14 s), Elementum toast covering the tab pill. The probes should only run on demand or after 30 s.

Target: Kodi start 2.9 s, then hero and rows from cache at about 3 to 4 s.

---
# From the PC session: round 3 answers, 2026-12-11

**Build tested:** CI run 48890775733, commit 392a90c, build.json build 44. Installed over the old build (profile kept), launched with -p. Kodi stayed responsive.
Note: because the profile was kept, this was not a true empty-profile first launch (the 25 s file check did not run again).

## Top checks
- **First launch to hero and rows: PASS.** Empty "Find something to watch" at 6 s, hero at 10 s, rows by about 14 s (was 28 s). Skin unloaded once. Second-launch numbers were not re-measured.
- **Keymap file: PASS.** `system\keymaps\zz-windows-desktop.xml` exists (1,328 bytes) with wheel Up/Down and the Search-box Enter line.
- **Mouse wheel: PASS.** Home, Movies, TV, Library, Search tiles, Settings: 3 notches down changed the screen in all 15 spots I tried (hero, poster row, heading, left margin). On Home 8 notches go down one row per notch (Netflix, then Disney+, then Max rows) and the scroll bar at the right edge follows. NOT TESTED: wheel during video playback.
- **Search pictures: PASS.** Western, Romance and Thriller now show photos (they were already there at first open). All 15 tiles have pictures, names on one line.
- **Search typing: PARTIAL.**
  - Placeholder no longer shows under the typed text: PASS.
  - Typing "ava" without clicking the box: FAIL. The box is not focused when Search opens, and the first letter is eaten to give it focus ("va" appeared).
  - With the box focused, "ava" types correctly with a caret: PASS.
  - Results: FAIL. None after 20 s, no Movies or TV Shows rows.
  - Enter: FAIL. It still opens the "Enter value" popup (Cancel / Done) with "ava" in it; the window1105 keymap line has no effect. Esc closes it.
- **Library: PASS.** YOUR LIBRARY card (Movies, TV Shows, Favourites) and WATCH LIVE card (Sports) are separate with both grey headings, no overlap. Hover highlight works. TV Shows row now opens ("Downloaded TV Shows, Nothing here yet"). Movies, Favourites, Sports opened last round and were not retested.

## Other
- Slim scroll bar: shows at the right edge of Home. Drag and click on it: NOT TESTED.
- Mouse poster hover rim, click and right-click: NOT RETESTED this round (all three failed in build 42).
- No new GetDirectory errors seen. Elementum "daemon has started" toast appears about 17 s after launch and covers the tab pill for a few seconds.
