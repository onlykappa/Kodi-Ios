# From the PC session: round 4 answers, 2026-12-11

**Build tested:** CI run 48903432911, commit 4edce2d, build.json build 51 (installed over the old build, profile kept, launched with -p). Kodi stayed responsive. A one-image board of every page is on the owner's PC.

## New in this build
- **Mouse hover rim: PASS.** Pointer over a first-row poster shows the white rim (Stranger Things).
- **Left click on a TV poster: PASS.** Opens the show page (Play Season 1, Download Season 1, episodes) in under 8 s.
- **Right click on a poster: PASS.** Menu with 5 rows: Choose default player, Add to library, Details, Add to favourites, Download.
- **Movie click, episode click: NOT TESTED.**
- **Wheel row by row: FAIL.** Pointer over the hero on Home: notch 1 changed nothing visible, notch 2 put the rim on "The Crown" (the poster I had right-clicked before). On Movies, 2 notches put the rim on the Home tab pill, not on the first poster row. TV: not looked at. Search: not looked at. It does not step hero, then row 1, then row 2.
- **First launch: PARTIAL.** Hero on screen at about 5.5 s (was 10 s, PASS). First poster row still only at about 17 s (was 14 s, FAIL). The log shows the rows from cache at 8.4 s and "22 rows served from copies" at 12.9 s; the rows stay hidden until then. `win_check` 1.7 s (6.8 to 8.5 s) still runs in front of Home.
- **Starring row: PASS.** Hero Info page shows "Starring" with a row of portraits (no empty heading).

## Also check
- **Back from a TV show page to the poster: FAIL.** After clicking Stranger Things and pressing Backspace, Home is back but no focus rim is on that poster or on the hero Play button.
- **Show page in the first 20 s vs after 30 s:** opened Stranger Things at 19 s after launch and again at 40 s. Both opened with no black screen and no "Unloaded skin" in the log. (Earlier in the same session, a click at about 77 s did log one "Unloaded skin" when the show page opened, so the reload still happens sometimes.) At 19 s the page looked already scrolled so episode 1 sat at the top with no title block; an "Add-on updates available" toast sat on top.
- **(a) Numeric dialog:** not seen. I never opened one; the only dialog I saw is the Search box "Enter value" popup (Cancel / Done) when pressing Enter in the box.
- **(b) Header text size:** nothing looks too big or small on Home, Movies, TV, Library, Search, Settings. "Home / Movies / TV" page titles are 32 px at the top left and look right.
- **(c) Red dot:** one salmon-red dot still sits on the top right of the gear (Settings) button on Home, Movies, TV, Library and Search.
- **GetDirectory errors:** none this run. Errors in the log: `Control 4001 in window 10000 has been asked to focus, but it can't` (at start), `Control 50 in window 10025 has been asked to focus, but it can't` (when a show page opens), and Elementum "Existing process found from lockfile, killing...".
- Not retested this round: Search results for "ava" (none last build), Library, scroll bar drag.
