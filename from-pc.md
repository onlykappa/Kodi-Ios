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
