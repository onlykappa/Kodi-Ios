# Plan: Continue and the remembered link (analysis only, nothing changed)

Two follow-ups from ISSUE-774. Both are from code; neither is measured on a phone. Owner targets: re-entering a played stream (Continue) under 5 s; a new stream 10 s or under.

## A. A link played through the cache route is not remembered
**Now.** `portrait.progress_tracker` calls `ios_continue.update(..., stream=playing_link(player))` every 10 s. `playing_link()` returns `player.getPlayingFile()`. After a successful hand-over that is `http://127.0.0.1:<port>/...`, and `ios_continue.update` refuses any `127.0.0.1` address ("never the phone's own proxy"). So the entry keeps no `stream`, and the next Continue logs `no remembered Umbrella link (player own)` (`ios_watch_dialog.fast_stream`). `resume_cache.capture_later` also needs a real link, so no opening is kept for that title. A direct play (raw link) is remembered; that is why Black Clover Continue worked.
**Change.** In `portrait.playing_link`, pass the playing file through `remote_media.original(playing, home)` (it already asks the cache for the real source and falls back to `playing`). Ask once per play, not every 10 s: keep the answer in the tracker's `state` until the playing file changes. Keep today's value on any error.
**Files.** `portrait.py` (`playing_link`, `progress_tracker` state), `remote_media.py` (`original`: check it strips the `|headers` part the same way `ios_continue` and `resume_cache` expect). `ios_continue.update` stays as is.
**Tests.** `test_resume.py`/`test_continue_*`: a cache-route address is stored as the original link; a direct link unchanged; `original` raising keeps the old value; one lookup per play. Host-only.
**Risk.** Low: one local call, no network. The stored link then also feeds `capture_later` and `link_warm` for cache-route plays, which is the point. Phone-safe (no extra disk or cellular use beyond what direct plays already do).
**Evidence after a build.** `continued episode from its last Umbrella link` on a title whose previous play logged `hand-over: cache`; `resume cache: ... kept` after that stop.

## B. Continue plays the remembered link without the link-speed fit
**Now.** `ios_watch_dialog.fast_stream` checks age (72 h), position, `_link_alive`, then plays the remembered link directly (or through the cache when `resume_cache` holds its opening). It never calls `own_pipeline`, so `connection_fit`/`heavy` never see it. A 4K file of 14.7 Mbit/s on a link giving about 1.7 MB/s (13.6 Mbit/s) is replayed as is. `own_pipeline.heavy(item, fit)` is `size_gb * 8590 / runtime > limit`, and `own_play.connection_fit` gets the limit from `connection_speed.allowed(...)`.
**What is missing.** The Continue entry has `total` (seconds) but not the file's size, the quality, or whether the person picked it or Best match did. `_link_alive` (`link_warm.link_answers`) already makes a `Range: bytes=0-0` request; its `Content-Range` carries the size.
**Change (decision first).** Two choices for the owner:
1. *Decline and let the normal way pick* when the remembered file's average bitrate (`size * 8 / total`) is over `connection_speed` limit AND the quality was picked automatically. Cost: that Continue takes the new-stream path (10 s class) instead of the fast one; benefit: a fitting version, no stalls. A person's own pick is respected (play it).
2. *Keep playing it* but say why in the log only.
**Needs.** (a) `own_play.remember`/`announce` store `quality` and `how` ('auto', 'kept', 'picked') and the file size in the entry (`ios_continue.record`/`update` keep them with `stream`). (b) `link_warm.link_answers` (or a sibling) returns the size from `Content-Range`. (c) `fast_stream` reads `connection_speed.allowed` and declines with a reason (`_declined('the remembered file is N Mbit/s, this connection M')`).
**Files.** `ios_watch_dialog.py` (`fast_stream`), `ios_continue.py` (entry fields), `own_play.py` (`remember`, `announce`), `link_warm.py`, `connection_speed.py` (read only).
**Tests.** `test_continue_guard`, `test_resume`, `test_own_pipeline`: heavy and auto -> declined; heavy and picked -> plays; unknown speed (limit 0) -> plays; light -> plays.
**Risk.** Medium: it changes which link Continue plays. A wrong speed estimate (it learns from real reads and goes stale after 6 h) could send a Continue the slow way for nothing; it must default to playing when the estimate is missing. Do A first, because B needs the stored link and size to exist for cache-route plays.

## C. Measure before changing more
- The 7.9 s before "streams ready" on a Continue (resolve 0.0 s) is unexplained by code: ask for `Kodi iOS trace open` lines for one Continue.
- `link warm: ... (stopped: ...)` now names the failure; read it in the next log.
- Replay the same episode twice and compare `cache block` lines (ISSUE-774 item 2 should shrink them).

## Order
1. A (small, safe). 2. Read the next log for C. 3. Owner decision on B (decline vs log only), then B.
No release from this plan without the owner.
