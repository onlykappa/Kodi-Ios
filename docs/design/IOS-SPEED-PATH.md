# iOS speed path: why the phone opens Drive films and streams fast

Written for the Windows team. Read-only analysis of `main` (iPhone edition). Nothing here was measured on a phone by this
author: every number is quoted from `docs/ISSUES.md`, `docs/PROGRESS.md` or `docs/PERFORMANCE*.md` (owner logs, host rig), or is
marked "from code". Where the Windows branch differs, it is stated.

## 0. The short answer

The phone is not faster because of one cache. It is faster because of three layers, and the biggest layer is not in Python:

1. **A patched Kodi that opens fragmented MP4 by its `mfra` index.** `migration/ios-portrait/kodi-21.3-portrait.patch`
   (`CDVDDemuxFFmpeg::Open`) sets FFmpeg's `use_mfra_for=pts` for every `mov`/`mp4` input and logs
   `opening MP4 by its fragment index (use_mfra_for pts)`. The comment in the patch: "build-194 log: a prepared movie took 30 s to
   open ... instead of reading every fragment header over Google Drive". ISSUE-422 confirms the effect: FFmpeg reads `mfra` at the
   first `moof`, marks the fragment list complete, and every later seek jumps straight to a fragment.
   **Windows runs the official, unpatched Kodi 21.3** (`docs/WINDOWS-PAYLOAD.md`: "Native/core add-ons come from the official Windows
   installation"; no `use_mfra_for` anywhere under `migration/windows` or the Windows docs). That is the most likely owner of the
   "129 hops of 0.2 MB" and the ~100 serial reads on Fall. See section 6.
2. **Files made to be opened fast.** Downloads are "prepared" on Drive (`kr_prepare.c`, `debrid_ready.py`, `drive_prepare`):
   a fragmented MP4 with a completed `mfra` (`+empty_moov+default_base_moof+frag_keyframe`) or a `+faststart` MP4. Fall is this
   format. The iOS Kodi was patched to read exactly this format; stock Kodi was not.
3. **A proxy that hides Drive's 0.3-0.7 s first-byte cost** (`drive_proxy.py`, `drive_cache.py`): warm head/tail on page open,
   disk blocks, a parallel filler, next-episode prefetch, a cached index, kept-alive connections.

## 1. What happens on "press a downloaded Drive film or episode"

Files are under `migration/bundled-bootstrap/resources/lib/` unless a path is given.

1. **Page open (before any press).** The watch plugin's `ios_library.py` calls `warm_copy()` (line ~654, one title per page,
   never per row focus) and `prefetch_copy()` for the play target, and `prefetch_copy()` for the episode after it (line ~657).
   Movies list: `movie_warm_target()` picks the movie most likely to be resumed (first row with a resume point) and warms and
   prefetches it. Continue Watching (`ios_continue.py:348`) prefetches its first rows. Both calls go to the proxy on
   127.0.0.1 (port read from Home property `KodiIOS.DriveProxy`); `prefetch_copy` runs on its own thread so a page never waits.
2. **`GET /warm/<id>/<name>`** (`Handler._warm_request`, `Warm`). Reads the first `WARM_HEAD` = 4 MB and the last `WARM_TAIL` = 1 MB
   from Drive into memory, stores the size and type. Two titles at most (`WARM_FILES`), valid 600 s. Kodi's first requests (file
   start, index at the end) are answered by `_from_warm` with zero Drive round trips.
3. **`GET /prefetch/<id>/<name>[?at=fraction]`** (`_prefetch_request` -> `Filler.prefetch`). Fetches the first `HEAD_BLOCKS` = 24 MB
   and last `TAIL_BLOCKS` = 4 MB into the **disk** cache and pins them for `PIN_SECONDS` = 3600 s, so they survive the stop of the
   video that is playing (`clear_cache()` calls `blocks.clear(keep_pins=True)`). With `at=`, a resumed copy first gets the bytes
   Kodi will read for the resume seek: `drive_index.resume_plan()` uses the cached `mfra` to find the fragment holding that point,
   and fetches that fragment's header, the one before, and 6 MB around the point, ahead of head and tail
   (ISSUE-422, ISSUE-461). Wi-Fi only, and only with room (`free >= min(size, 3 GB) + 2 GB`).
   `/prefetch` is asked in 1 MB blocks `CHUNK_BLOCKS` = 32 per request, serially.
4. **Press.** Kodi opens `http://127.0.0.1:<port>/drive/<file id>/<name>`. HEAD is answered from cache or a 1-byte ranged GET
   (`_size`, cached per file in `sizes`). `Handler.do_GET` order: `_from_warm` -> `_from_blocks` (disk blocks) -> the index
   (`drive_index`) -> Drive. A request that starts in cached blocks is answered at once and only the missing tail goes to Drive
   (`cached=N then Drive` in the log line `Kodi iOS Drive range: start=... cached=...`).
5. **Kodi's demuxer** (patched): reads `mfro` (last 16 bytes) then `mfra`, both from `Warm`'s tail or from `drive_index`
   (persisted, below), builds the complete fragment list, and starts decoding from fragment 0 or jumps to the resume fragment. No
   walk over `moof` boxes. This is where a 4.9 GB fragmented MP4 opens in milliseconds of Drive time rather than 100+ reads.
6. **First request streams and fills.** Every request that reaches Drive is a `Tee` (`drive_proxy.Tee`): the 256 KB pieces are
   re-assembled into whole 1 MB aligned blocks and `put` into `DiskBlocks`. The first request also calls
   `Filler.want(file, size, first)`, which starts the background filler (section 3).
7. **Seeks.** In the cache window a seek is served from disk blocks with no Drive request. Measured on the phone in logs (build 617):
   "Kodi's own seeks ... mostly quick now (53-383 ms after ISSUE-410)". Before the cache (build 615): seeks 0.6-3.5 s, first picture
   3-4 s with 7 serial Drive reads of 0.26-0.72 s (ISSUE-402). The first seek after opening (the resume point) was 3.46 s before
   ISSUE-422 (cold reads of ~0.3 s each); the post-fix phone number is "not proven on the phone" in the docs.

**What the docs say about first-picture time.** `open_timing.py` logs `Kodi iOS open timing: X s via <route>` and
`first picture (playback clock moving) N s after the tap`. ISSUE-404 quotes 4.4 s tap-to-picture on a Drive show (build 615,
before the cache and prefetch). I found no phone number in the docs for a prefetched, warm Drive open after ISSUE-404/422; the
user-reported "near instant" is the owner's. Treat any figure for a warm Drive open as unmeasured here.

## 2. `drive_proxy.py` details that matter for speed

| Piece | What it does | Where |
|---|---|---|
| Kept-alive TLS per thread | one `HTTPSConnection` per thread; no TLS handshake per Kodi request | `Upstream._conn` |
| Spare connection | one connected (TLS done) connection pre-opened, trusted `SPARE_MAX_AGE` 45 s; the next request or a seek skips the handshake | `Upstream.prepare/_take_spare` |
| Token per request | `token(force)` bearer, one retry with fresh token on 401 (up to 3 attempts), no account setup per request (the Drive add-on did this each time: 4.8-6.2 s opens, 4.2 s seeks, ISSUE roadmap 1A.1) | `Upstream.request` |
| Size by 1-byte GET | `_size` caches (size, type) per file id in `sizes` | `Handler._size` |
| Whole-block aligned storage | `Tee` skips to the next 1 MB boundary, stores only whole blocks | `Tee.feed` |
| Read ahead | `READ_AHEAD` = 96 pieces (24 MB) after a seek (was 4 MB); the stream is passed on in `PIECE` = 256 KB | `drive_proxy.py` constants |
| Abort on stop | `/abort` cuts every upstream connection and refuses for 4 s, `/abort?release=1` re-opens (ISSUE-428: Next Episode waited 40 s for the old video to close) | `Upstream.abort_all/release` |
| Hold during cast | `hold` callback delays Drive reads while Play on TV starts | `Handler._hold`, `service.py` |

## 3. `drive_cache.py`: disk blocks and the filler

- `DiskBlocks(folder, 1 MB, cap_bytes = 3 GB)`: one file per block (`<sha1 of id>-<size>/<index>.blk`), LRU order in memory, a
  `pending` dict so a block is readable the moment it is accepted, a **writer thread** with a queue of **128** (`put_nowait`; a
  full queue drops the block, "the disk is behind: this block simply stays uncached"). Key is `(file_id, size, index)`: a size
  change drops the old blocks (cache identity = Drive file id + size). `pins` keep a prefetched file across `clear()`.
  Wiped at proxy start and on `Player.OnStop` (`CacheCleaner` in `service.py`, via `cast_cache.Keep` so a cast that still feeds
  from it is not wiped). Cap shrinks to what the phone can spare (`free - 2 GB`), down to a window of >= 768 MB.
- `Filler`: one job per file, **`PARALLEL` = 4 workers**, each claiming its own stretch of **`PARALLEL_CHUNK` = 8 blocks (8 MB)**
  so the nearest stretch is fetched first and requests are short. (One worker alone would use `CHUNK_BLOCKS` = 32 blocks.
  So on `main` the filler is four 8 MB requests in flight, not 32-block parallel requests.) `_next_run` gives the first missing
  block from a cursor, wrapping to the start of the file once; a file bigger than the cap uses a window ahead of the cursor
  (`window_blocks`: usable cap / 3, at least 32 blocks).
- **`CURSORS` = 4 read positions** followed at once (`_follow`): an MP4 keeps video and each audio/subtitle track in different
  stretches, Kodi reads two or three places at once, and each request names only one. Each stretch keeps its own cursor and the
  workers take turns. Without it the filler jumped between stretches and abandoned its own fetches (build 617 log).
- `want()` is called by every request that reaches Drive and by `_from_blocks`; `want` unpins the file (it is playing).
- Cellular rule: `wifi_ok()` (`service.py`) = `cache_tune.link_kind()` (en* Wi-Fi, pdp_ip* cellular) with a 30 s grace so a short
  route flip to cellular does not stop the filler (owner log 6bc33738).
- `Pacing` (`cast_cache.py`): while a TV is fed and 4 cushions are ahead, the filler rests until fewer than 2 are ahead, so
  the radio is free for the TV. Not relevant for local playback on Windows.

## 4. Index, cast and tuning modules

- **`drive_index.py`**: persists only a validated `mfra` (<= 2 MiB each, 8 MiB total, 64 entries) in
  `addon_data/service.kodi.ios.bootstrap/drive-fragment-indices.json`. Bound to live Drive identity (id, md5, size, version,
  modified time; `begin()` asks `Upstream.metadata()` on a separate short connection; failures cached 30 s). The player's own
  tail read populates it ("capture the player's existing index read"); later index ranges are answered from local bytes, also after
  a restart. Used by `resume_plan` (step 3 above). Note: **it does not read or map every fragment**; the Windows
  `fragment_offsets` prefetch (WIN-150) is something iOS does not have, because the patched demuxer never walks fragments.
- **`cast_cache.py`**: `Keep` (keep cache/filler while a cast feeds from it, clear once when over), `wait_for_cushion` (poll
  `/cushion/<id>?at=&need=` until ~25 s of video is on the phone, max 20 s, hard 45 s), `Pacing`, `Reseek` (after the TV jumps
  segment, `reseek_fetch` asks the proxy to move the filler there). **Cast only**; not on the local-playback path.
- **`cast_preflight.py`**: Play on TV only. Reads 3 MB in a 4 s budget, compares with the film's bitrate x 1.5, tells the person
  at once if the link is too slow. Not a local-playback speed factor.
- **`cache_tune.py`**: sets Kodi's `filecache.readfactor` in `guisettings`: 1000 (10x bitrate) on Wi-Fi, 400 on cellular,
  2000 or 1500 when Wi-Fi measures >= 250 or >= 100 Mbit/s (`FAST_LINE`). Code reading in the module docstring: Kodi starts to
  play when audio and video players have their first data, it does not wait for the file cache to fill. `link_kind()` also feeds
  `wifi_ok()`. Windows can set the same key but must pick its own interface test (iOS tests `en*` names).
- **`drive_stream.py`**: not the playback path. It is the 127.0.0.1 server that feeds the **AirPlay converter** (`DriveStream`,
  8 MB `BLOCK`, `KEEP` = 24 blocks = 192 MB, read-ahead of the next block). Local playback never touches it.
- **`link_warm.py`** (debrid streams, 1B.4): when Umbrella resolves a link, a thread reads the first 512 KB and last 256 KB, plus
  1 MB at the resume point (Matroska cue lookup, `resume_offset`, ISSUE-461) to wake the CDN. Rig result with a modelled slow
  server: open to resume 8.3 s untouched, 2.2 s warmed (model, not AllDebrid).
- **`resume_cache.py`**: when an Umbrella stream stops, a few blocks (file start, last block, blocks around the stop position;
  last 3 titles, <= 144 MiB) are saved under a hash of the link; Continue starts from them. Build 623 log before it: a second
  Continue of the same episode 10.7 s (1.9 s connect, 5.4 s reading the file start at 0.5 MB/s, 3.4 s first picture). Phone
  result after the change: not in the docs I read.

## 5. How the proxy is started on iOS

`service.py` ~line 746-795 (`drive_proxy_loop`):

```
drive_proxy.supervise(lambda port: drive_proxy.start(
    drive.token, port=port,
    hold=lambda: airplay.starting(home_window),          # roadmap 1G.3
    state_dir=profile/'addon_data/service.kodi.ios.bootstrap',   # drive_index (the mfra cache)
    cache_dir=special://temp/drive-playback-cache,       # DiskBlocks + Filler
    wifi_ok=wifi_ok,                                      # cellular guard with 30 s grace
    pace=cast_cache.Pacing(...)),                         # rests the filler while a TV is fed
  monitor.waitForAbort, publish, log, nudge=...)
```

`supervise` restarts it if `healthy()` fails; `publish(port)` sets `KodiIOS.DriveProxy` on the Home window. Callers use
`live_port()`/`live_proxy_port()` (waits up to 5 s in the first 40 s after the service started, ISSUE-355).

## 6. Fragmented MP4 (Fall): does iOS have a trick Windows lacks? Yes.

The trick is **in Kodi, not the proxy**: `use_mfra_for=pts` in `CDVDDemuxFFmpeg::Open`. From code (FFmpeg mov demuxer behaviour;
iOS ISSUE-422 states the iOS side of it): with it, FFmpeg reads the `mfro`/`mfra` at the end once, builds a complete fragment
index, and seeks without touching `moof` headers. Without it, a seek (resume position, duration estimate near the end of the
file, or an end-of-file probe) makes FFmpeg walk fragment by fragment from the start of what it knows: one header read per
fragment. The Windows facts line up with that: ~129 hops of ~0.2 MB, each a Drive round trip, 0.15-0.7 s each, serial. At a
Drive link of ~13 MB/s the bytes are not the cost; the 100+ serial first-byte waits are.

I did not measure this and I do not have Windows Kodi's log. **Hypothesis to prove on the PC (cheap, one run):** in the Windows
Kodi log there will be no `opening MP4 by its fragment index` line (that line is only in the patched iOS Kodi), and Kodi's
requests will be `moof`-header-sized reads whose offsets step through the file. The 3.1-3.9 GB region: the tester could not name
the reader; the likeliest candidate is the seek to the saved resume position, or the FFmpeg end-of-file duration probe, both
of which walk without `mfra`. A fully walked map (129 blocks) does not help if the demuxer's reads are at different offsets
or sizes than the stored block grid.

What the phone would do on Fall, in order: (1) page open: `/warm` (4 MB head, 1 MB tail) and `/prefetch` (24 MB + 4 MB; with
`at=` the resume fragment first); (2) press: demuxer reads `mfro`+`mfra` from the warm tail or `drive_index`; (3) first fragment
reads come from the 24 MB head blocks; (4) the 4-worker filler starts at the position and the other cursors; (5) a seek lands in
cached blocks. Total Drive round trips before first picture: about zero when prefetched, a handful (head 4 MB, tail 1 MB, first
fragment) when not.

Options for Windows, with no source Kodi build available there:

- **A. Serve the demuxer a faster-opening file** (no Kodi change). The Windows proxy could answer Kodi's tail and index ranges and,
  more importantly, answer `moof` reads from a locally held fragment map. That is WIN-150; the open question is the reader at 3.1-3.9
  GB, which this analysis does not explain.
- **B. Remux once into a progressive MP4 with `+faststart`** (`windows_convert.py`, `ffmpeg.exe` already shipped) for downloads that
  are fragmented with big `moof` counts. Costs a full read of 4.9 GB once; the iOS prepare path already has the `+faststart` branch
  (`kr_prepare.c` line 1073).
- **C. Rebuild or patch Windows Kodi.** Smaller than it sounds if possible: it is one `av_dict_set(&options,"use_mfra_for","pts",0)`
  in `DVDDemuxFFmpeg.cpp` (the patch hunk is at `kodi-21.3-portrait.patch` line ~1768) but it needs a Windows source build of Kodi
  21.3, which the project does not have today (the Windows package copies an official install). Highest payoff, highest cost.
- **D. Do the work the patched demuxer would do, inside the proxy.** If Kodi (unpatched) asks for `moof` boxes in order, the proxy can
  serve those reads from the `mfra` map by offset and size (read each `moof` header plus the first bytes of its `mdat`) and keep a
  small LRU of header-sized slices independent of the 1 MB block grid. This is what WIN-150's idea should be extended to if the log shows
  header-sized reads.

## 7. Streams (debrid), pages and search: how data arrives fast

**Streams** (from code and docs; not measured on a phone here):
- `own_prefetch.py` (docstring, 2026-12-06): "start the search once I enter the page, end it when I leave". While a movie or episode
  page is open and an item is focused for a moment, the service runs the find and the debrid cache check ahead of the tap and saves
  the checked list in one small profile file; `own_play.py` reads it (or waits for the running one) and goes straight to ranking
  and resolving. Breaking Bad, build 1074: after Play 3.2 s finding sites, checking the cache and ranking, plus ~1.7 s TMDb Helper
  player step; own pipeline plays took 3.9 s and 5.1 s on two shows (PROGRESS line ~1477).
- `own_sources.py`: scrapers run in a `ThreadPoolExecutor` with `max_workers = max(WORKERS_MIN, min(len(extractors), WORKERS_MAX,
  THREAD_BUDGET - alive))`: all sites asked in parallel, bounded by the phone's thread limit (iPhone 7 refused threads at 38).
- `link_warm.py`, `resume_cache.py`: sections 4 above.
- `stream_recovery.py`: one reopen at the last position, then a fresh link, then one message.
- AllDebrid cache check (`AllDebrid.cached`, magnet/instant) filters to cached sources before ranking (`own_play.version_rows`).
- `details_warm.py`: asks TMDb Helper to fetch details of titles on screen (hero, Continue Watching, <= `WARM_LIMIT`, 12 h) so Play
  finds them cached; before it Play waited 1.4-2.1 s (owner log e8ab5995).
- `own_prefetch.warm_copy`: if a downloaded copy of the page's title exists, it is checked ahead too.

**Pages and search:**
- **Listing cache** (`portrait.listing_cache`, plugin `ios_cache.py`, build 137): each Home row/hero shows its last result from a
  file written by the bootstrap service (`Files.GetDirectory` from the service, one row at a time, 0.2 s apart during first-open
  set-up, never during video). A row's skin flag switches to the cached route only after the copy was written and read back; the
  copy refreshes in the background after `REFRESH_AFTER`. This is why Home rows paint at once.
- First-open set-up fills the Home hero and first row before the person sees them (`first()` callback).
- 1C.4 `details_warm`, 1E.5 Trakt token trusted at once and confirmed on a daemon thread (-1.7 s on the first Trakt row), 1E.4 lazy
  imports in `service.py` (-1.74 s of start-up on the main path, estimate), 1D.1/1D.2 Kodi patch: plugin rows are not refetched on
  play/stop (log 396d5d67: every Home row was refetched when a video opened and closed).
- Show pages on iOS still load 2-3 times per open from the same cached listing (0.03-0.5 s each, ISSUE-404); an empty-id TMDb
  season call fails fast once. I found no per-page or search timing in the docs for the phone. **Windows' slow call is the TMDb
  Helper season folder listing (11 items in 5.0 s, hotfix-142 HOTFIX 3).** The iOS pattern for that is the listing cache plus
  `details_warm`, not a faster call.

## 8. Table: iOS step -> Windows equivalent -> present? -> gap

"Present" is judged from the Windows files named in the brief (`runtime.py` `proxy()`, shared libs) and `hotfix-142-notes.md`; I did not
run the Windows build. `P` = present, `Pt` = partial, `A` = absent, `?` = I cannot tell from the code.

| # | iOS step | iOS file / function | Windows equivalent | Present? | Gap |
|---|---|---|---|---|---|
| 1 | Kodi opens fragmented MP4 by `mfra` (`use_mfra_for=pts`) | `kodi-21.3-portrait.patch`, `CDVDDemuxFFmpeg::Open` | official Kodi 21.3 binary, no patch | **A** | **The main gap.** Demuxer walks `moof` boxes: ~129 serial 0.2 MB hops |
| 2 | Files prepared as indexed fragmented MP4 or faststart | `kr_prepare.c`, `debrid_ready.py` | same files (shared prepared library) plus `windows_convert.py` | P (format), A (patched reader) | Format is made for a reader Windows lacks |
| 3 | `/warm`: head 4 MB, tail 1 MB on page open | `drive_proxy.Warm`, `ios_library.warm_copy` | shared `drive_proxy.py`; trigger on Windows pages | **?** | Check Windows page open calls `ask_warm` |
| 4 | `/prefetch`: 24 MB head, 4 MB tail, pinned 1 h | `Filler.prefetch`, `prefetch_copy` | shared code | **?** | Check triggers (page, next episode, Continue) are wired in Windows shells |
| 5 | Prefetch resume fragment first (`?at=`) | `drive_index.resume_plan` | shared code; needs `state_dir` (set) | Pt | Needs the index cached after a first play |
| 6 | Proxy started with `state_dir`, `cache_dir`, `wifi_ok`, `pace`, `hold` | `service.py` ~790 | `runtime.proxy()`: `state_dir`, `cache_dir`, `wifi_ok=lambda: True`; no `hold`, no `pace` | P (`pace`, `hold` not needed) | none for local playback |
| 7 | Disk blocks, 3 GB cap, writer thread, pins | `drive_cache.DiskBlocks` | shared; hotfix queue 128 -> 4096 on the test machine | Pt | Queue size 128 drops blocks on a fast fill (hotfix try 3); cap is `free - 2 GB` |
| 8 | Filler 4 workers x 8 MB, 4 cursors, window | `Filler._run/_next_run/_follow` | shared | P | Verify cursors follow Kodi's real read pattern on Fall |
| 9 | Keep blocks of a file after stop (until pin ends) | `blocks.clear(keep_pins=True)` | hotfix try 1 keeps blocks; main wipes on stop | Pt | `clear_cache()` wipes everything but pins; Windows has no `Keep`-style retention for the last played file unless pinned |
| 10 | Whole-block aligned storage via `Tee` | `Tee.feed` | shared; hotfix aligned fetch (try 2) | Pt | Header-sized `moof` reads are mid-block: stored only as part of a whole block |
| 11 | Fragment map prefetch | none (iOS does not need it) | WIN-150 `fragment_offsets` | Windows-only | Only helps if Kodi's reads hit those offsets (log shows 3.1-3.9 GB reads it does not) |
| 12 | Cached `mfra` (persistent, validated) | `drive_index.Cache` | shared, `state_dir` set | P | Needs `md5Checksum` from metadata (set for Drive files) |
| 13 | Kept-alive TLS + spare connection | `Upstream.prepare/_conn` | shared | P | `spare=connect is None` only |
| 14 | Next-episode prefetch | `ios_library.py:657`, `ios_continue.py:348` | shells vary | **?** | Windows shell must call `prefetch_copy` for next episode and Continue |
| 15 | `cache_tune`: `filecache.readfactor` by link | `cache_tune.py` | not seen | **?** | Windows: pick factor 1000-2000; interface names differ |
| 16 | `open_timing` first-picture line | `open_timing.py` | `t141_diag.ps1` (PC scratchpad) | Pt | Use `open_timing` for every open and attach in the log |
| 17 | Stream search on page open | `own_prefetch.py` + `service.py:390` | shared | **?** | Check Windows service starts it |
| 18 | Link warm / resume cache for debrid | `link_warm.py`, `resume_cache.py` | shared | **?** | Both skip cellular; Windows is not on cellular so OK |
| 19 | Listing cache for rows/heroes | `portrait.listing_cache`, `ios_cache.py` | shared `portrait.py` | **?** | Verify service thread runs in Windows and `quick()` set-up |
| 20 | Details warm (TMDb Helper) | `details_warm.py` | shared | **?** | Check service loop |
| 21 | TMDb season folder listing 5.0 s | patched Helper (iOS patch for Trakt token etc.) | Windows slow case | A | Not an iOS-solved case; needs a cache or prefetch of the season listing |
| 22 | Kodi patch: plugin rows not refetched on play/stop | `kodi-21.3-portrait.patch` (1D.1/1D.2) | unpatched Kodi | A | Home rows refetch on every play/stop |

## 9. Open questions I could not answer from code

1. Which reader asks for 3.1-3.9 GB of Fall at open. I cannot identify it without a Kodi debug log with component `ffmpeg` and `filecache`
   and the proxy's `Kodi iOS Drive range:` lines; those lines include `start=`, and the Windows tester has them.
2. Whether `use_mfra_for=pts` alone explains the whole 18-24 s. It explains the 129 hop walk; it does not explain a 13 MB/s link, and
   it does not shrink Drive's first-byte time per request (0.15-0.7 s).
3. Whether Windows pages call the same warm/prefetch triggers (rows 3, 4, 14, 17, 19, 20). The shared `ios_library.py` calls them from
   the watch plugin; if the Windows pages use another plugin route, they are not called.

## 10. How to prove each claim (for the PC tester)

- Row 1: grep Kodi log for `opening MP4 by its fragment index`. Absent -> the patch is not in the Windows build.
- Row 3/4: grep proxy log for `/warm/` and `/prefetch/` requests at page open (the handler does not log them; add a counter or watch
  `Drive read: kind=range` lines that precede the press).
- Row 9: after Stop, check the cache folder size for the played file.
- Open with `Kodi iOS Drive range:` lines on and list `start=` offsets in order for Fall: stepping by a fragment size means the walk.

## 11. Addendum: why a Windows warm reopen can still read Drive at 3.1-3.9 GB

From code on `feature/windows-desktop` (diff against main of `drive_proxy.py`: +190 lines, WIN-150/154). See `IOS-SPEED-PATH-SUMMARY.md` section B.
The cache key `(file_id, size, index)` and the URL do not change per open; the token is a header. Four candidates, none measured:
`FRAGMENT_BLOCKS` was 256 before WIN-154 (129 moofs x up to 2 blocks truncates the far region), partial mid-block reads store nothing, the
128-entry write queue drops blocks, and LRU eviction against `store.cap`.
