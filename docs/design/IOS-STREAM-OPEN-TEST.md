# Phone test for branch claude/ios-stream-open (ISSUE-774)

Owner script (5 lines, for a test IPA built from commit a131723 or later; nothing here is device-proven yet):
1. Turn Kodi's debug log on (System > Logging) before starting. Use Wi-Fi.
2. Black Clover S2E9: press Continue, let it play 20 s, exit. Press Continue again. The second open should be under 5 s (target); note the time.
3. Open a stream you have not played: after you pick the quality the screen must say "Opening <title>" (with the quality line), never "Finding sources...".
4. Open one more new stream and note the time from tap to picture (target 10 s or less).
5. Send the log (kodi.log) and the build number.

What to look for in the log (advisor):
- `Kodi iOS stream opening: route=direct ... reason=the first opening block took N s` after a slow first block; `route=cache` when blocks are kept.
- On the second Continue: fewer `cache block` lines than before (the earlier log had blocks 4, 5, 10, 14, 15, 16, 426, 427 cold every time), and `resume cache: ... kept`.
- `link warm: N blocks in X s (stopped: <reason>)` when the warm-up fails.
- Which dialog is on top after the quality answer (`ui_probe` lines).

## Which of these behaviours also run on Windows
All five files are shared (`migration/bundled-bootstrap/resources/lib`); nothing is guarded by `os.name`, so each runs on the PC when its caller does. Not measured on Windows.
- `remote_media.for_kodi` first-block memory (`slow_first_block`): runs only for the app's own links (own_play hand-over) when the PC's cache service answers. If the PC plays direct without the cache (the advisor's note: no hand-over cache on Windows), it never runs there.
- `remote_media.answered(marks=)` first-block give-up: same condition (own opens, `grace` > 0).
- `Foreground._observe` and `resume_cache.observe` / `plan(observed=)`: run when Kodi reads through the cache source, then on a stop with a remembered stream (`capture_later`). Writes a small file in `special://profile/addon_data/service.kodi.ios.bootstrap/umbrella-opening-observed` (hashes and block numbers).
- `link_warm.warm` failure text: runs where the watch loop runs (`service.py`); only a log line.
- `own_play.make_chooser` `opening()` and `busy_hold.opening`: set `IOSOpen.Title/Source` and clear `KodiIOS.WatchHold` on the Home window at the quality answer. On Windows they act only if its loading dialog is the shared `pages.busy_dialog`; if the PC draws its own opening UI the properties are ignored.

## Follow-ups (not in this branch)
- `IOSOpen.Stage` is never set, so the opening card has no stage rows and a gap under the sub line (advisor's rig render).
- Continue still plays the remembered link without the link-speed fit; a link played through the cache route is not remembered (`portrait.playing_link`).
