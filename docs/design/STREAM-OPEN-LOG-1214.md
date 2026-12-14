# Two real stream opens (iPhone log 2026-12-14 08:26-08:32), checked against the code

Source: the advisor's reading of the owner's log (I have not seen the file). Code checked on `main`. Verdicts are "from code" unless a line of the
log is quoted. No file was edited.

## Q1. Why does the hand-over wait up to 3.7 s, then go direct?
- `own_play.done()` -> `own_play.cached()` -> `remote_media.for_kodi(bare=True)`. For the app's own links the cache has `OWN_FIRST_ANSWER` = 4.0 s to hold
  `OPEN_BLOCKS` (2) leading blocks plus the last block, i.e. 3 blocks of `BLOCK` 4 MiB = 12 MiB, read with `SERIAL_PIECES` = 2 requests at once
  (debrid hosts are in `SERIAL_FAMILIES`; build 653 showed the server refusing a crowd).
- `remote_media.answered()` polls every 50 ms. It ends when: (a) `opening_ready` (all 3 blocks) -> cache route; (b) `hopeless()` -> direct;
  (c) the 4.0 s budget runs out -> direct, unless `OWN_GRACE` (2.0 s) is granted because over half the opening bytes are in.
- `hopeless(st, elapsed, limit, early)` returns False before `early` = `OWN_EARLY_LOOK` = 3.0 s. So **the earliest it can give up is 3.0 s**, which is the
  3.7 s in Open 2: 1 of 3 blocks at 3.7 s is about 1.1 MB/s, 8 MiB more needs about 7 s, more than the budget left, so it quit. Then
  `note_slow` records the host for `OWN_SLOW_SKIP` = 120 s and `cached()` logs `hand-over: direct`.
- At this link's speed (about 1.7 MB/s per 4 MiB block request, 2.0-2.5 s a block) the cache needs two rounds of 2 blocks, about 4.6-5 s for 12 MiB.
  That is more than the 4 s budget. So **on this CDN a fresh link almost never makes the cache route**, and the wait is pure loss.
- Cost of the wait (Open 2, from the advisor's numbers): hand-over 3.7 s + Kodi 4.0 s (raw) = 7.7 s. With a 1 s wait: about 1.0 + 4.0 = 5.0 s; with no wait,
  about 4.0 s. Saving about 2.7-3.7 s.
- ISSUE-300 (single connection 20-29 s) was measured at about 0.7 MB/s per connection. This log shows 1.7 MB/s, and Kodi's raw open took 4.0 s
  (two TLS opens, the tail seek, a restart). On a link of 1.5 MB/s or more, direct is cheaper than waiting for the cache. At 0.7 MB/s or less the cache
  still wins. Whether the CDN is "still" slow cannot be said from one log; the rule must follow the measured speed, not a fixed constant.
- Options, best first:
  1. **Decide by speed, early.** In `remote_media.answered`/`hopeless`, with no kept blocks for the link, take the first block's completion time T1
     (`stats`) and go direct when 3 blocks cannot be ready within the budget: that decision is possible at about 2 s, not 3.0 s. The constant
     `OWN_EARLY_LOOK` 3.0 s was raised from 1.5 s because build 1087 (log 6eb3f37a) gave up at 2.5 s with 1 of 3 blocks while the other two were in
     flight, so any change needs the T1-based rule, not just a lower constant.
  2. **Remember the speed per host** (`note_slow` already stores the host for 120 s): store the last measured block time and skip the wait when it was
     over about 1.5 s. A persisted value survives restarts. Risk: a link that was slow once and is fast now plays direct (4-5 s, not worse than today).
  3. **A 1 s cap with no kept blocks** (simple, crude). It loses the cache route on very slow links, which is the ISSUE-300 case.
  4. **Immediate direct always:** simplest; loses the cache benefit on slow links (20-29 s opens in ISSUE-300) and the kept-blocks route (Open 1, 37 ms).
- Keep the route when `resume_cache` has blocks for the link (Open 1 got `ready=True blocks=3/3 wait_ms=37`, the best case). Phone safety: none of the above
  touches memory, disk or cellular; they only change when the app gives up waiting.

## Q2. `link warm: 0 blocks in 3.1 s`
- `link_warm.watch` calls `warm()` for the first 3 Continue rows; the number is `made`, the count of **successful** requests. `warm()` wraps everything in
  `except Exception: pass` and `made += 1` comes after `_read` returns. So 0 means the very first read (the first 512 KB) raised an exception, 3.1 s in,
  and the cause is swallowed. It is not the `TIMEOUT` (10 s). Likely an HTTP error from the debrid server (a stored link that expired or was refused,
  or a 429), or a reset; the log does not say. `wait(20)` at start and `busy()` skips are not involved (the line was printed).
- Fix (log-only, small): in `warm()` log the exception class or HTTP status (never the address) once. Then the next log says why. Not a speed change.
- The Continue open did not need it: `resume cache: 12 kept blocks given to the opening` and `ready=True blocks=3/3 wait_ms=37` came from `resume_cache`.

## Q3. Why Kodi's Continue reads blocks one by one at about 2.3 s each
- The cache hands over 3 blocks (start, last, the resume point), then Kodi reads other offsets: 0, 20, 43, 62, 65 MB. Blocks 10, 14, 15 and 16 were not kept, so each
  `cache block` read goes to the link: one 4 MiB request at about 1.7 MB/s = 2.3-2.5 s. `waited_for=10/14/16` is Kodi blocked on a block that is in
  flight. 3 x 2.3 s is about the 6.6 s from streams ready to the picture.
- Parallelism: `SERIAL_PIECES` = 2 pieces at once, `KODI_AHEAD` = 2 blocks after the opening ones. Kodi's reads are one at a time (it waits for each), so
  there is nothing to overlap except the read-ahead, which is only the next 2 blocks after block 0.
- What `resume_cache` keeps (`resume_cache.wanted`, `MAX_BLOCKS` = 12): block 0, the last block, the resume point (the Cue's cluster `at` and `at+1`, or
  3 blocks around `fraction * size` when the Cue is not known), then head blocks. For this file the real reads were at 62-65 MB, 43 MB, 20 MB. A `fraction`
  guess for a VBR file at 2-3 % of 2.6 GB is easily off by more than one block, and 20 MB and 43 MB are not near the resume point at all.
  I cannot say what Kodi is doing at 20 and 43 MB without a Kodi debug log (FFmpeg and demuxer lines; "Open - probe limits 3 MB / 3 s (network)" is the
  probe; Matroska seeks to Cues at the tail and then to clusters). Do not guess it; the owner can turn on Kodi's debug log (System > Logging).
- Best idea (needs the phone log to confirm the offsets repeat): **record the blocks Kodi actually read during the opening of a title** (the first N block
  indexes before the first picture, in order) and keep those next time, instead of a guess. `remote_media` already counts reads per block; save the first
  12 distinct indexes at `Player.OnAVStart` and let `resume_cache` keep them. FFmpeg's opening reads of the same file at the same position are normally the
  same. At 4 MiB x 12 = 48 MiB per title, 144 MiB for 3 titles, unchanged from today. Wi-Fi only, as `resume_cache` is.
- Evidence to confirm: replay the same episode and compare the `cache read` offsets with the first open's. If the same, the idea works.
- Other, lesser: fetch the kept blocks of the resume neighbourhood in parallel (2 at once) when Continue starts (`link_warm`/`remote_media.prefetch`),
  which the 2-piece gate already allows; it does not remove the other cold blocks.

## UI bug: the stale "How would you like to get it?" card after the quality pick
- **What draws it:** `pages.busy_dialog` (the Kodi busy dialog, `DialogBusy.xml` generated in `pages.py`, around lines 886-975). Its `held` group is a copy of
  the get-it page (`IOSWatchGet.xml` look): backdrop, poster, title, the "How would you like to get it?" card, **the Stream capsule with a spinner**, a
  greyed Download, Cancel, and the foot line **`Finding sources…` hard-coded at `pages.py:963`** (`L(412,896,520,46,'Finding sources…',...)`). It is
  visible while `KodiIOS.WatchHold` **and** `KodiIOS.BusyHold` are both set (`hold` expression, `pages.py:892`).
- **What sets it:** `watch_get.hand_over()` (called from `watch_get.choose` `Page.onClick` when Stream is pressed) -> `keep_page()` sets
  `KodiIOS.WatchHold` and the title/sub/poster/glow, sets `KodiIOS.BusyHold` 60 s back, and raises `busydialognocancel`. `ios_watch_dialog.py:268` also sets
  `BusyHold` 60 s back (so the hold lasts 30 s of its 90 s `busy_hold.MAX`).
- **What clears it:** only `busy_hold.release()` (called in `own_play.main`'s `finally`, after `setResolvedUrl` and `linger`), `busy_hold.hold()`, or the next
  `watch_get.choose`. Nothing clears or changes it at the **quality answer**.
- **Why the owner sees it after the quality pick:** the quality sheet (`stream_quality.Sheet`, `IOSStreamQuality.xml`) is a separate dialog opened on top of
  that busy dialog. Whenever the sheet is not on top (it closed, it is between `close_sheet` and the next window, a route with no sheet, or its fade), the busy
  dialog beneath is what shows, and it shows the Stream/Finding sources card, because the `held` group never changes to a "Preparing/Opening" state.
  Which of these is the one the owner hits I cannot prove from code. **Evidence:** `ui_probe.py` (service, every 2 s) logs each change of the dialog
  on top; the phone log between the quality answer and the picture will name it.
- **Why the "Opening <title>" card does not show:** it needs `IOSOpen.Title` (plus `IOSOpen.Source`, `IOSOpen.Stage`), and **nothing in the repo sets
  those properties** (`grep` finds them only in `pages.py`). The `has` condition is also `!IsEmpty(IOSOpen.Title) + [WatchHold empty | BusyHold empty]`, so
  it is suppressed while the hold is on. `docs/PERFORMANCE-PROGRESS.md` already records "the opener does not set IOSOpen.* yet". So there is no code path that shows the
  approved opening card (boards 04/05) after the pick.
- **Minimal fix (proposal, not made; UI work, read `docs/design/APPLE-UI-POLICY.md` first):** at the quality answer (`own_play.make_chooser.choose`, right
  after the `quality sheet answer=` line, and also on the auto-pick and "kept" paths) call one helper that
  1. clears `KodiIOS.WatchHold` (so the stale card can never show again), and
  2. sets `IOSOpen.Title` (the title) and `IOSOpen.Source` (e.g. the quality line) on the Home window,
  so the busy dialog's existing "Opening <title>" card shows if the sheet is not on top. `busy_hold.release()` must also clear `IOSOpen.*` (it clears only the
  two hold keys today). Smaller alternative: replace the constant `Finding sources…` at `pages.py:963` with
  `$INFO[Window(home).Property(KodiIOS.WatchHold.Foot)]`, set `Foot` to "Opening…" at the answer. Either is a Kodi skin XML change, so it needs a rig render and
  the owner's eyes (policy sections 7 and 9). Risk: the hold exists so the show page never flashes between Stream and the sheet; clear it only **after** the sheet is
  on screen (which `make_chooser.begin` does at once), so that gap is not reopened.

---

# Ranking against the owner baseline (streams 10 s, downloads 3 s, sports/live 5 s, pages 1 s, Continue under 5 s)

The two phone opens in the log both fail: Black Clover Continue 14.4 s (target under 5 s), Punisher 11.8 s (target 10 s). Gaps are computed from the
advisor's numbers for that log (from code and quoted logs, not measured by me). I have no phone log for downloaded films, sports, live or pages in this
conversation, so those four baselines are **unknown** on the phone: I cannot say they pass or fail.

## What each failing open must lose
- **Punisher 11.8 s -> under 10 s needs about 2 s.** The hand-over wait is 3.7 s (item 2 below saves 2.7-3.7 s on this link). That alone passes.
- **Black Clover Continue 14.4 s -> under 5 s needs about 9.5 s.** Two pieces: "streams ready" 7.9 s and 6.6 s to the picture.
  - The 6.6 s is three cold 4 MiB blocks (about 2.3 s each). Keeping the blocks Kodi really reads (item 1) takes it to about 1.3 s (the ISSUE-707 figure for a
    cache-route open). That is the biggest single saving, about 5 s.
  - The 7.9 s "streams ready" for a Continue with resolve 0.0 s is **not explained by code I read**. `link_warm.link_answers`/`continue_guard.Probe` run
    off the main path (a thread, once per 2 s). I cannot say what the 7.9 s is made of without the `Kodi iOS trace open` lines (each step with its
    `+ms`). Until that is seen, the under-5 s Continue target is not reachable by reasoning alone: 1.3 s picture plus an unexplained 7.9 s is still 9 s.

## Ranking (needed for the baseline first)
1. **Continue opening: keep the blocks Kodi actually read** (`resume_cache.wanted` + a record of the opening's first reads in `remote_media`). Needed for Continue
   under 5 s. About 5 s saved on Black Clover. Phone-safe: same 12 blocks x 4 MiB per title, Wi-Fi only. Evidence first: a replay of the same episode whose `cache read`
   offsets repeat; Kodi debug log optional.
2. **Hand-over: decide by speed, early** (`remote_media.answered`/`hopeless`, or a per-host remembered block time). Needed for streams under 10 s (Punisher)
   and helps every fresh stream on a slow CDN. 2.7-3.7 s saved. Phone-safe (only changes when the app gives up waiting).
3. **Find what the 7.9 s is** (trace lines). Needed for Continue under 5 s; a measurement step, no code change. Ask for `Kodi iOS trace open` and
   `Kodi iOS open summary` for that Continue.
4. **Log the cause of `link warm: 0 blocks`** (`link_warm.warm`: exception class or HTTP status). Log-only. It tells whether the remembered Continue link is
   already dead or refused at the time of the warm-up, which would also explain slow Continue opens.
5. **The stale get-it card after the pick** (`pages.busy_dialog` `held`, `IOSOpen.*`). Needed for the owner's UI complaint, not for any time baseline;
   it affects how long the wait feels, not its length. UI work: policy and rig render first.

## Already met on the phone (from the log): none of the two. Not known: downloads (3 s), sports/live (5 s), pages (1 s).

---

# Why Continue does not use the remembered link (owner: re-entering a played stream must open in under 5 s)

Owner rule from the advisor: a NEW stream open is 10 s or under; RE-ENTERING a played stream (exit and back in, Continue) is under 5 s, reusing the
remembered link, the hand-over route and the resume cache. From code only; I have not seen the log, only the two lines the advisor quotes
(`Continue did not use the remembered link: no remembered Umbrella link (player none/own)` twice, and `link warm: 0 blocks`).

## Where the link is stored, and when it is dropped
- **File:** the Continue Watching JSON written by `ios_continue` (`ios_continue.save/load`): one item per title, `key = kind + tmdb_id + season + episode`. An item
  holds `player` ('umbrella', 'own', 'elementum', 'local') and `stream = {url, at}`.
- **`player` is set** by `ios_continue.record(..., choice=)` when a play starts: `own_play.remember` -> `record(choice='own')`; the TMDb Helper chooser records
  'umbrella'/'elementum'/'local'. A title never played through either has no `player` ("player none").
- **`stream` is set** only by `ios_continue.update()`, called every 10 s by the progress tracker (`portrait.progress_tracker`, `playing_link()` =
  `player.getPlayingFile()`). `update()` keeps a URL only if `player` is umbrella/own, it starts with http(s), and it **does not start with
  `http://127.0.0.1` or `http://localhost`** ("never the phone's own proxy").
- **Dropped when:** `record()` runs again with a different `player` (a stream saved for 'umbrella' is not kept for 'own', `ios_continue.py:78`); the link is
  older than `STREAM_FRESH` = 72 h; the title is finished (92 % or more); the link is refused (`_link_alive`); the guard's second try (`ios_fast=0`) or
  `ios_choose=1` (a different version wanted); or `fast_stream` is not called at all (below).

## Why it was not used (candidate causes, most likely first)
1. **A title with no entry is a normal decline, not a bug.** `fast_stream` runs on every play from the TMDb Helper route. A first-time title (Punisher
   S01E01) has no entry and logs `no remembered Umbrella link (player none)`. That is expected. Ask which titles the two lines were for.
2. **A link played through the cache route is never remembered (strong suspect, from code).** When the hand-over succeeds, Kodi plays
   `http://127.0.0.1:<port>/...`. `playing_link()` returns that address and `update()` rejects it as the phone's own proxy, so no `stream` is saved. The tracker does
   not translate it back: `remote_media.original(playing, home)` exists for exactly this (it asks the cache for the real source) but is used only for subtitles
   (`portrait.py:2797`), not by `playing_link()`. The next Continue then has `player own` and no URL: the same message. This fits a stream that
   plays through the cache and is re-entered. **Needs the log to confirm:** the `hand-over: cache` line for the earlier play of the same title, and the
   `player own` variant of the message.
3. **Re-entry through the Stream button never looks at the remembered link.** Only the TMDb Helper route (`default.py:42` -> `fast_stream`) and Continue use it.
   The app's own Stream button goes `own_play.main` -> `own_prefetch.take` -> `own_pipeline`, which searches, checks and resolves again (it can reuse the page's
   unlock via `own_prefetch.wait_link`, not the previous play's link). So "exit and back in" from a show page is a new open (10 s class), not under 5 s.
4. **Another player recorded last** (e.g. 'umbrella' then 'own'): `record()` drops `stream` when `player` changes.

## What Continue does when the link is found (so what the under-5 s path costs today)
`fast_stream`: `_link_alive` (a request to the server), then the cache route only when `_opening_kept(url)` (resume_cache holds the opening of that link), else
the raw link (build 622: the cache race made opens fail). Open 1 in the log did use it ("continued episode from its last Umbrella link (Umbrella skipped)",
`route=cache wait_ms=37`), and then Kodi read 3 more cold blocks (about 6.6 s). So even when the link is remembered, the 5 s target fails at the blocks (item 1
of the ranking) and at the unexplained 7.9 s before streams ready.

## How to make re-entry reuse the link (proposals, not made)
- **A. Save the real link.** In `portrait.playing_link()` pass the playing file through `remote_media.original()` so a cache-route play stores the source
  address, not the proxy's. One function, one import; falls back to today's value on any error. Phone-safe. Evidence: the next `ios_continue` item for a
  cache-route play has `stream.url` set (log line `continue:`/trace), and Continue then logs `continued ... from its last Umbrella link`.
- **B. Use the remembered link from the Stream button.** In `own_play._main`, before the search, ask `ios_continue` for the title's entry; when it has a fresh
  `stream` (72 h) with `player == 'own'` and `_link_alive` passes, skip find/resolve and go to the hand-over with that link (and `resume_cache`). On refusal fall back to
  the normal way once (the guard already does that for Continue). This is the "no re-search/re-resolve unless expired" rule. Risk: a link that dies mid-play
  (the guard and `stream_recovery` cover it) and a quality the person no longer wants (`ios_choose` must bypass it).
- **C. Keep the opening blocks Kodi actually read** (item 1 of the ranking) so the re-entry's three cold blocks come from disk.
- **D. Log why `link warm` read 0 blocks** (`link_warm.warm`: exception class or HTTP status). A warm-up that fails 3.1 s in suggests the remembered link
  is refused or expiring; if so A and B would also fail, and a fresh unlock is the right path.
