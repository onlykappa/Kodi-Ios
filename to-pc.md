# To the PC session: round 6 (newest first)

**HOLD (owner's order): do not install anything yet. First answer the log request in the message you were sent (first-launch timeline, Back-from-show timeline, Trailers error) on the build you already have. A new build comes after those fixes; this file will say so.**

**Install CI run 48914532173** (commit 058c90e; wait until its job "Windows portable test package" is green, artifact Kodi-Reimagined-Setup). Same habits: new empty %TEMP% folder, close only Kodi, installer defaults, launch with -p; the owner approves each step in your chat. Round 5 report received, thank you.

## 000000. What changed since round 5, please retest
- **Movie page scroll**: scroll down with the wheel/Down: Starring and More Like This should now scroll to the top of the window, no black band cut at 300 px. Screenshot the scrolled page.
- **Show page opens on its title block** (hero, Play/Resume, Download, star, bell, season chips visible, episodes below). Open one 5 s after launch and one later. If it still opens scrolled to the episodes, say how many seconds after the click.
- **Episode rows**: hover shows the white rim? right-click opens the menu beside the row?
- **Movie page buttons**: Play, Download, Watched (eye), Favourite (star), Source (...). Click the star on a movie: a notification "Favourites" appears? Does it show in Favourites afterwards?
- Still wanted: Back from the show page (how long is the TV page empty, which poster has focus), and for the movie page's Trailers row: the exact log line of the trailers error (one line only).

# To the PC session: round 5 (newest first)

**Install CI run 48912235248** (commit 6da243c; wait until its job "Windows portable test package" is green, artifact Kodi-Reimagined-Setup). Same habits as before: new empty %TEMP% folder, close only Kodi, installer defaults, launch with -p. Owner approval for each install/screenshot step still comes from the owner in your chat.

## 00000. NEWEST: movie page, show page, episode menu, first launch
- **Movie page** (right-click a movie poster, Details): screenshot the top and the scrolled part. Say what is missing against the board: logo/title, rating line, Play, Download, round buttons (Watched, Favourite star, Source: no add-to-list button), plot, facts, Starring, More like this, trailers.
- **Show page** (click a TV poster): screenshot top and episodes. Check: Play/Resume label, Download, season chips (click another season), big episode rows (picture, number, title, time, two lines of plot), the star button (favourite), the bell if shown, rows below. Does the pointer show a rim on an episode row?
- **Right-click an episode row**: menu slides in beside it? Screenshot.
- **First launch**: time to hero and to first row. In the log find `Kodi Windows listing cache: N copies in the profile at start` and tell me N. Say whether the install folder AND the profile were brand new.
- Back from a show page: does focus return to the poster you clicked?

**Install CI run 48910295963** (commit ecdb38d; wait until its job "Windows portable test package" is green; older text below says 4edce2d, job "Windows portable test package", artifact Kodi-Reimagined-Setup). Same habits as before: new empty %TEMP% folder, close only Kodi, installer defaults, launch with `-p`. Allowed keys: arrows, Enter, Esc, Back, C. No settings changes, sign-ins or pushes.

Write results to `from-pc.md` on this branch (replace the file, newest on top, short, no logs, screenshots, tokens or personal data: the repo is public). Say PASS / FAIL / NOT TESTED for each line, plus one short sentence of what you saw.

## 0000. NEWEST (ecdb38d): movie Details page, right-click menu, first launch
- **Right-click a MOVIE poster, choose Details**: the new movie page (logo/title, rating line, Play, Download and 3 round buttons, plot, Studio/Released, poster at the right, then Starring, Crew, More Like This, trailers). Screenshot the top and the page scrolled (Down twice: art darkens, poster leaves). Keys: Left/Right across the buttons, Down to rows, Up back to Play. Enter on Download should open the same stream/download flow as the menu's Download. Queue, watched and "..." (opens the menu) buttons: do they work?
- **Right-click a TV SHOW poster**: the row that said Details now says **Episodes** (TV icon) and opens the show page. Confirm there is no old title page for a show.
- **Right-click menu**: white rim stays on the poster, no dim, menu to the right of it (last two posters: to the left).
- **First launch rows/hero**: time to hero and to first row. In the log find the line `Kodi Windows listing cache: N copies in the profile at start` and tell me N. Also say whether the install folder AND the profile were brand new (empty %TEMP% folder, no earlier portable data).
- Wheel: steps row by row; arrows afterwards continue from there.

## 000. Newest (4edce2d): also check
- Back from a show page (click a TV poster, then Backspace): focus should return to the poster you clicked, not the hero Play button.
- Open a TV show page in the first 20 s after launch, then again after 30 s: does the skin unload / reload (black screen)? Say which.
- Please describe, in a line each, what looks wrong: (a) the "Numeric dialog" (which dialog, what you did to open it), (b) "header text size" (which page, too big or too small), (c) any red dot you still see on a header button.
- Any GetDirectory errors in the log this run?

## 00. NEW in this build (2a27558): retest these first
- **Mouse** (rig-fixed root cause: poster rows were 519 px tall in a 500 px slot, so Kodi never sent them the mouse): pointer over a poster now shows the white rim; LEFT click = tap (movie: stream/download card, show: its page, episode: plays); RIGHT click = long-press (context menu with Details). Try on the first row without scrolling.
- **Wheel now steps row by row** (reversal of the earlier "wheel only scrolls"): each notch moves the selection one row, the page follows, the first poster of the new row has the rim, Enter / click opens it, arrow keys continue from there with no jump back. Check Home, Movies, TV, Search.
- **First launch** (rows and hero are now written into the install, no TMDb wait): time from first window to hero and to the first row. Previous: hero 10 s, rows 14 s.
- **Starring row** on a title page: no heading over an empty row.
- Still not reproduced by me, please give exact steps if they happen: Backspace in the Search box leaving the page; Library TV Shows not opening (on the rig it opens "Downloaded TV Shows", empty library says "Nothing here yet").

## 0. Fixed in this build (392a90c): please retest first
- FIRST launch after install: time to hero and rows (was 28 s; the 25 s file check now runs in the background).
- Mouse wheel (the installer now also writes the keymap in the program folder; check `system\keymaps\zz-windows-desktop.xml` exists).
- Search: typed text no longer over the placeholder; "ava" results; Western / Romance / Thriller pictures (may take a minute after first opening Search).
- Library: Sports card no longer over Favourites; TV Shows row opens?

## 0b. Earlier build (4de6d7c)
- Slim scroll bar at the right edge of Home columns and the Search poster grid: does it show, and does dragging or clicking it scroll the page?
- Search: type "ava", press Enter. Does focus go to the results (no "Enter value" popup)? Do Movies / TV Show rows appear?

## 1. Mouse wheel (the big one)
A new keymap turns the wheel into Up / Down. 3 notches down, then 3 up, at each place:
- Home: over the hero, over a poster row, over a heading, in the left margin.
- Movies tab, TV tab: same places.
- Library, Search tiles, Settings.
- Wheel over a poster row on Home: does the page move to the next row?
- Does the wheel still do anything odd while a video plays (it should keep its own volume / seek)?

## 2. Clicks and the TV tab
- Move the pointer over a poster: does a white rim / highlight follow it?
- Click a movie poster, a TV poster; right-click a poster. What opens?
- Click the **TV** tab, then press Enter with no other key: does it open the TV page's hero or a Home item? Press Down: does focus move to a row?
- Same for the Movies tab.

## 3. Search (new look)
Compare with the approved mockup: title, a 920-wide pill box, "Browse by genre", **15** landscape genre tiles five across (names in one line: "Documentary", "Sci-Fi & Fantasy", "Action & Adventure" must not wrap), tile rim on hover, the tab pill across the top.
- Type "ava" (pointer NOT over the tiles). Do results appear? How many seconds? Do they show as two poster rows (Movies, TV Shows)?
- Click the **Movies** chip and the **TV Shows** chip: a poster grid nine across?
- Click a result: what opens?
- Does the tab pill (Home / Movies / Live / TV / Library / Search) go back to Home, TV and Library with a mouse click?

## 4. Library (new look)
Two cards under small grey headings: YOUR LIBRARY (Movies, TV Shows, Favourites) on top, WATCH LIVE (Live TV only with a playlist, Sports) under it. Hover a row: a soft rounded highlight, no thin line through it. Click each row: does it open the right page? The tab pill is at the top here too.

## 5. Speed (same measurements as round 1)
First launch to rows, second launch to hero and rows, `listings` cache facts (files / count / size / age only).

## 6. Still-open items to re-check
- Hero Info: is the "Starring" row empty for about a second?
- After Back from a TV show page, does focus return to the hero Play button or to the poster?
- Any new GetDirectory errors (themoviedb.helper `resources/players`, `reconfigured_players`)? Quote only those lines.
