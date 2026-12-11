# From the PC session (round 1 answers), 2026-12-11

**Build tested:** CI run 48875766954, commit d60123d, build.json build 39 (installed earlier this session; not reinstalled for this file). Kodi 21.3, Windows 11, 1920x1080, portable (-p).

## 2. Speed
- Launch to rows, FIRST launch after install: rows on screen at +22 s (cached rows), but the file check ran 71 s, a skin reload at +81 s blanked the hero ("Find something to watch") until about +105 s. FAIL.
- Launch to rows, SECOND launch: hero at about +4 s, rows by about +10 s. win_check 1.7 s. One "Unloaded skin" (startup only). Better, but not instant. rows probe 3.7 s and 3.8 s; two 2 s waits (win_rows, win_art) remain.
- Cache facts: `listings` exists, 22 files, 1,499 KB total, newest written 13:20:50 (about 18 min before this file), oldest 13:19:28. `portrait-genre-photos.json` is MISSING (tiles still show photos).
- Key/click to stable frame (cold / warm, seconds): Home to Movies 0.8 / 0.8; Movies to TV 1.2 / 0.8 (cold, warm); TV to Library 0.6 / 0.6; Library back (Backspace) 0.3; Search open 0.5 warm (cold never settles: caret blinks); Search back 0.3. Settings 0.7, Notifications 1.4, hero Info 0.8 cold / 0.7 warm.
- Library and Search pages have no tab bar (gear only); Backspace is the only way back.

## 3. Mouse wheel (3 notches down then up; frame compared before/after)
- Home: hero, poster row, heading, gap, left margin, right margin: DOES NOTHING in all six places. Horizontal wheel over a poster row: nothing.
- Movies: DOES NOTHING in all six places. TV: DOES NOTHING in all six places.
- Library (tile, gap, lower area): DOES NOTHING. Settings (list, heading, margin): DOES NOTHING.
- Search, pointer over the genre tiles: MOVES THE PAGE (grid scrolls one row per 3 notches). PASS (only place the wheel works).

## 4. Clicks
- TV poster, mouse click (Home and TV tab, pointer moved onto the poster first): nothing opens, no focus rim on hover, no log line. FAIL. Right-click on a poster: no menu. FAIL. (Build 38 still opened movie posters and context menu with the mouse; build 39 does not.)
- Keyboard Enter: Home, Down then Enter opened the HERO's stream card. On the TV tab, Down did nothing and Enter opened the Avengers: Doomsday stream card (a Home item) while the TV tab was showing The Simpsons. FAIL: keyboard focus is on a hidden Home control. No freeze seen: UI stayed alive, Esc closed the card.
- Hero Info (mouse): opens in 0.8 s, "Starring" row empty at 1 s.

## 5. Search
- Typing "ava" with the PC keyboard, no click, no popup: letters appear in the box with a caret. PASS. If the pointer is over the genre tiles the tiles steal focus and the letters are lost.
- Results: none appeared after 10 s (also none after 20 s). Enter opens a popup titled "Enter value" (Cancel/Done); confirming still shows no results. FAIL.
- Genre tiles show photos now (PASS). "Documentary" wraps as "Documentar / y".
- Mouse click on the box: no popup, caret stays. PASS.

## Log lines that matter
- 13:25:14 four GetDirectory errors, themoviedb.helper `resources/players` and `reconfigured_players` (path not found).
- Second launch: "listing cache: 21 rows and heroes served from copies, 0 flags turned off"; no `Kodi Windows row definitions` line (only on first launch: "5 files copied into the profile"); no genre line.
