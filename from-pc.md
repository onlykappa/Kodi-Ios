# OWNER PRIORITY BUGS (owner asked for these two to be fixed first)
1. **Search genre tiles Western, Romance and Thriller are missing their pictures.** The other 12 tiles show photos; these three are plain colour gradients only (bottom row, third to fifth tile). Every tile needs a picture.
2. **Search box is broken.** Typed text is drawn on top of the grey placeholder ("Search movies and shows" does not hide), the first typed letter is lost ("ava" showed "va"), and no results appear after 12 s. Typing without clicking the box first goes nowhere because focus sits on the Search tab pill; the box should take focus when the page opens.

---
# From the PC session: round 2 answers, 2026-12-11

**Build tested:** CI run 48886867580, commit 5093690, build.json build 42. Clean install over the old one (installer defaults), launched with -p. Kodi stayed responsive throughout.

## 1. Mouse wheel: FAIL (nothing changed)
3 notches down then up, frame compared before and after:
- Home (hero, poster row, heading, left margin): FAIL, nothing moves. Wheel over the row does not go to the next row.
- Movies tab (same four places): FAIL. TV tab (same four places): FAIL.
- Library (row, lower area): FAIL. Search genre tiles: FAIL (the tiles scrolled by wheel in build 39; in build 42 nothing moves, but with 15 tiles in 3 rows all fit on screen, so that may be correct).
- Settings: NOT TESTED this round (build 39: nothing).
- Wheel during video playback: NOT TESTED (no playback started).
- Cause to check: `portable_data\userdata\keymaps\windows-desktop.xml` on this PC is only 110 bytes, dated BEFORE this install, and holds just `<rightclick>ContextMenu</rightclick>`. It has no wheel lines. Either the installer does not overwrite an existing profile keymap, or the new keymap is not in the package. The log shows `special://masterprofile/keymaps/windows-desktop.xml` loading at start.

## 2. Clicks and the TV tab
- Pointer over a poster, white rim follows: FAIL (no rim at all).
- Click a movie or TV poster with the mouse: FAIL (nothing opens, no log line). Right-click a poster: FAIL (no menu).
- Click the TV tab, press Enter only: PASS, nothing from Home opens (before, an Avengers stream card opened). Down: PASS, focus moves to the first poster of the row with a white rim, page shifts up 19 px. Enter on it opens the show page (Law & Order SVU: Play Season 1, Download Season 1, Episodes). PASS by keyboard only.
- Movies tab, Enter only: PASS, nothing opens. Down not screenshotted.
- Back from the TV show page: lands on the TV page, hero Open button and the poster row are shown, I could not see a rim on either: NOT CLEAR (focus not visible).
- Hero Info on Home (mouse): opens in about 1 s. "Starring" row is empty at 1 s: FAIL, still the same.

## 3. Search (new look)
- Layout: PASS. Title, 920-wide pill box, "Browse by genre", 15 landscape tiles five across in three rows, tab pill across the top. All names are one line ("Documentary", "Sci-Fi & Fantasy", "Action & Adventure" do not wrap). Last row (Western, Romance, Thriller) is colour-only, no photo. Rim on tile hover: NOT TESTED.
- Typing "ava" (pointer at (300,62), box clicked first): FAIL. The typed text is drawn on top of the grey placeholder "Search movies and shows" (placeholder does not hide), and the first letter got lost ("va" showed). No results after 12 s, no result rows. Typing without clicking the box first goes nowhere (focus sits on the Search tab pill).
- Movies and TV Shows chips, result click: NOT TESTED (no results to show).
- Tab pill from Search: PASS, clicking Home works and the pill is on all of Library and Search.

## 4. Library (new look)
- Two cards under grey headings: FAIL layout. The WATCH LIVE card is drawn on top of the YOUR LIBRARY card: "Sports" sits over "Favourites" (its subtitle is cut off) and the "WATCH LIVE" heading is hidden behind it. Live TV row not shown (no playlist).
- Hover highlight: PASS, soft rounded row, no line through it.
- Click rows: Movies opens "Downloaded Movies" (Nothing here yet): PASS. Sports opens the hub (Live Now, Upcoming, Leagues, Up next): PASS. Favourites changed screen: PASS. TV Shows: FAIL, the screen did not change 5 s after the click.

## 5. Speed
- First launch after install (14:25:18): hero and rows on screen by 28 s, skin unloaded once, no blank hero after. win_check 25 s to 14:26:33 (it was 71 s on build 39), then rows probe 0.8 s and 0.7 s. PASS (big gain).
- Second launch (14:27:15): hero visible at 4 s, rows by 10 s. win_check 1.7 s, startup rows 11 s, then rows probe 3.5 s and 4.1 s. Two 2 s waits (win_rows, win_art) still in the log. Better, not instant.
- `listings` cache: 22 files, 1,458 KB, oldest 13:19:30, newest 13:41:17 (about 46 min old when read), not refreshed by this build's launches. `portrait-genre-photos.json` was not checked.

## 6. Still-open items
- Hero Info "Starring" empty at 1 s: yes.
- GetDirectory errors: none new this round. One new line: `error <general>: Control 51 in window 10025 has been asked to focus, but it can't` (14:33:29, when going to a TV show page by keyboard).
