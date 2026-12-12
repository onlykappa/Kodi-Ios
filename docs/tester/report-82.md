# Tester report - Windows package #82 (run 48995308876, commit 825232e)

Install: zip from the green run, SHA-256 matched the .sha256 file, fresh folder, `-p` portable launch. The log/diagnostics still print `"build":"unknown","commit":"unknown"`, so the commit cannot be confirmed from inside the app (folder name only). Old test folders were deleted first.

| # | Result | Notes |
|---|---|---|
| 1 AllDebrid/TorBox sign-in | PASS (AllDebrid, TorBox) | After sign-in the Accounts page stayed open and input kept working (user did the sign-ins; log: sheet closed "Cancel or closed by the sign-in" then signed-in). TorBox sheet opened with code; both services show "Signed in" and the two switches work (turning one on turns the other off). |
| 2 Search box | PASS | Search > Settings > back > Search: box empty, genre tiles. |
| 3 Search speed ("zorro") | PASS (faster) | Placeholders ~3 s, All rows ~5-6 s from last key; Movies filter ~1-3 s; TV filter <1 s. Was 6-12 s. |
| 4 Search tab at startup | NOT FULLY TESTED | My first click right after launch was lost (tool hiccup), second click ~4 min later opened on the first click. |
| 5 Get-it card | PASS | Centred, wide; Stream and Cancel work; Download starts "Finding versions..." (see below). |
| 6 Stream start | PARTIAL | TorBox movie 1080p: pick to file open 2.7 s; TorBox episode 1080p: 2.4 s. AllDebrid unstored 720p (The Mark of Zorro 1940): pick to file open 37.9 s (was 62 s, goal ~15 s). Quality sheet appears ~3-5 s after Stream. |
| 7 Picture panel | PASS | Closes by itself when playback stops. |
| 8 Wheel in video | FAIL | Wheel gave no visible volume change and no volume bar. |
| 9 F8 video settings | PASS (opens) | View mode Normal, Zoom 1.00, Pixel ratio 1.00, scaling Bicubic (Mitchell). Picture ~75% of width in Normal. View mode "Zoom" made it ~89% of width (bigger, not full). Zoom amount and Pixel ratio not tried. |
| 10 Show pages | PARTIAL | The Simpsons opened at the top (cold ~14 s window). Orange Is the New Black and La Promesa not re-checked this round. |
| 11 Set-up checklist | NOT TESTED | |
| 12 Home first launch | PASS (faster) | Launch 08:16:18; hero and first row served ~9 s later; last row ~28 s (was 15 s / 34 s). |

## TorBox streams (first ever test)
- Movie (The Simpsons Movie, 1080p cached, torrentio): works, ~2.7 s pick to file open, hand-over direct in 0.7 s.
- Episode (The Simpsons S01E01, 1080p cached): works, ~2.4 s.
- No issues seen; no unstored-title test on TorBox yet.

## Unstored 720p on AllDebrid (item 6)
- Probe: "3 rows asked, 0 stored, 3 not stored". Three comet 720p sources tried one after another, each "In queue 0%" then TimeoutError after ~8 s (24.5 s total), then prepare race (10 s: "nothing ready after 10s"), then "quality dropped=720p" and fallback to stored 1080p (resolved 1.2 s). Pick 08:30:11.4, file open 08:30:49.3.
- The abandoned 720p fetches kept polling in the background for ~120 s.

## Issues
1. Wheel in video: no volume change, no volume bar (still failing).
2. Picture still only ~75% of width in Normal view; Zoom view mode helps (~89%) but does not fill; no Display mode / DPI log lines to read.
3. Unstored-720p fallback still ~38 s: three sequential 8 s source timeouts before the race. Run candidates in parallel or cut timeouts.
4. Search results page reloads on its own (about 20-30 s after results show; also after closing the get-it card): results vanish, genre tiles flash, box keeps the text, clicks during that window land on the genre tiles (once opened "Drama" / "Documentary").
5. Search filter chip (Movies / TV Shows) stays selected across searches.
6. Typing into Search right after opening the page can be lost (box not focused).
7. Library > Downloaded Movies shows grey placeholder posters; opening "Home Alone" from the Drive library took ~40-45 s to the picture.
8. Download from the card: "Finding versions... 6 sites still answering", then returned to Search with no confirmation; I could not confirm a download was queued.
9. After stopping a stream the app returns to the show page with no tab bar, needs the back arrow.
10. Diagnostics still report build/commit "unknown".
11. Log: `Control 50` and `Control 9002` in window 10025 "asked to focus, but it can't" (08:28:39, 08:19:39); `CRendererHQ: chosen scaling method 1 is not supported by renderer` (08:26:07); no `Control 4001`.
12. Kodi Windows listing cache: "2 failed (...: Invalid params.)".

## Addendum: service comparison and remaining gaps
- TorBox stored 720p (Zorro, The Gay Blade): pick to file open 2.4 s; hand-over direct 0.6 s. TorBox stored timings overall: 2.4-2.7 s.
- AllDebrid stored on #82: not cleanly measured. A replay of an already-played title (Simpsons Movie, S01E01, Mark of Zorro) skips the quality sheet and the own_play route entirely, resumes at the saved position and opens in about 1-5 s, so it is not comparable.
- No fair same-title comparison exists. Service step: AllDebrid ~1.1-1.2 s resolve, TorBox ~1.7-1.9 s. Overall TorBox looked as fast or faster because hand-over was 0.6 s.
- TorBox with no sources (The Nephews of Zorro): sheet shows "Finding sources..." then "No sources found" after ~12 s; fine.
- Unstored 720p on TorBox: not tested (no unstored title found).
- Still untested: item 4 (60 s Search click), item 10 (Orange Is the New Black, La Promesa), item 11 (Drive checklist green check), Drive download queue confirmation.
- New issue: repeat plays resume with no sheet and no own_play trace (confirm this is intended).

## Addendum 2: fresh-launch pass (launch 08:47:54, `-p`)
- Item 12: skin loaded ~6 s, hero/first row served ~11 s, rows kept arriving until ~32 s (Elementum starts ~42 s). Home looked complete about 25-30 s.
- Item 4: FAIL. Clicking the Search tab from Home was ignored every time: at ~10 s, ~20 s, ~33 s, ~45 s, ~75 s. Other tabs (Movies) responded. Search only opened after I clicked Movies first, then Search. No "ignoring action" line in the log. Pointer move before the click did not help.
- Item 11: Search genre pictures were showing when Search first opened (~80 s after launch; the 25 s mark was not reachable because of item 4). Drive checklist return: not tested (Drive was already signed in).
- Item 10: Orange Is the New Black (opened after The Simpsons earlier in session): page at top, chips Season 1-7 + Specials, no Simpsons episodes; episodes list appeared between 6 and 14 s after click (empty at 6 s). La Promesa: opens at top, last chip is named "Anticipated" (chips Season 1-5, Specials, Anticipated). PASS.
- New issue: after Search sits with old text in the box (e.g. after a result), clicking the box can leave it unfocused; typed letters then act as Kodi hotkeys and a "No PVR add-on enabled" dialog pops up. Leaving Search (Movies tab) and coming back fixes it.

## Addendum 3: Drive/Download test (TorBox active)
- Download on an obscure title (La Promesa 1965): card hands off to Elementum, "No links were found", no confirmation, returns to Search.
- Download on The Simpsons in Plusaversary (2021): card -> "Finding sources" -> Elementum "Available streams" picker (1 link, 1080p, 3/2 peers) -> picked it -> Kodi UI stopped reacting to clicks for about 60 s -> Elementum "Expired timeout for resolving magnet link", torrent removed. Library counter stayed "0 of 0 ready, 0 working". NO download happened and nothing told the user. The Download button went to the peer (Elementum) route while TorBox was active; not tested with AllDebrid (header icons stopped responding before I could switch).
- Download on an already-watched title (The Simpsons Movie) does not show the card; it resumes playback.
- Header clicks (Search tab, gear) are ignored often, from Home, Movies and Library, and work again after clicking a different tab first; clicking the gear failed 5+ times in a row near the end.
- Library > Downloaded Movies: posters are grey placeholders.

## Bug: Download shows Elementum's "Available streams" picker, not our quality picker
- Pressing Download on the "How would you like to get it?" card opens Elementum's own "Available streams for <title>" list (one row: 1080p, size, peers, release name). It is the stock Kodi/Elementum dialog, a different look from our quality sheet (4K / 1080p / 720p / SD tiles with Best fit).
- Expected: Download uses the same quality sheet as Stream (and the debrid route), then queues the download and shows progress.
- Seen with TorBox active (log: "playing with elementum (ios.elementum.json)"). Picking the row led to a 60 s UI freeze and a failed magnet resolve (see Addendum 3).
- Fix: route Download through our own picker and service, never the peer picker; if no debrid copy exists, say so in our own message.
