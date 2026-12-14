# iOS speed path: one-page summary for the Windows agents

Full analysis: `docs/design/IOS-SPEED-PATH.md`. Measured = quoted from owner phone logs in the docs. Code = read, not run.

## A. Big fragmented MP4 (Fall) on the phone
1. The speed is in Kodi, not the proxy. `migration/ios-portrait/kodi-21.3-portrait.patch` (`CDVDDemuxFFmpeg::Open`) sets FFmpeg `use_mfra_for=pts` for mov/mp4. FFmpeg reads `mfro`/`mfra` at the file end once and has the full fragment list, so it never hops moof to moof. (Measured: build-194 prepared movie 30 s to open before the patch; ISSUE-422 states the mechanism.) Windows runs the official unpatched Kodi 21.3: no such line in its log, so it hops.
2. Nothing remuxes or rewrites an index on the phone. Fall's format (empty moov, fragments, mfra at end) is written by the iOS prepare step (`kr_prepare.c`, `debrid_ready.py`).
3. The proxy only helps the demuxer's few reads: `drive_proxy.Warm._fill` (4 MB head, 1 MB tail on page open), `drive_cache.Filler.prefetch` (24 MB head, 4 MB tail, pinned 1 h, resume fragment first via `drive_index.resume_plan`), `drive_index.Cache` (persisted validated mfra), then `Filler._run` (4 workers x 8 MB, 4 cursors) behind the playhead.

## B. Why Windows warm reopen still reads Drive at 3.1-3.9 GB (code only)
1. Cache key is stable: `(file_id, size, index)` in `DiskBlocks`; URL is `/drive/<id>/<name>`; the token is a header, not in the key. Not the cause.
2. iOS and Windows pass nearly the same args to `drive_proxy.start`. Windows `runtime.proxy()` gives `state_dir`, `cache_dir`, `wifi_ok=True`, no `pace`, no `hold` (neither matters for local play). Windows has WARM_TAIL 4 MB and the WIN-150 fragment map.
3. On the phone a reopen needs no hops, so it never depends on 100+ cached blocks. Windows depends on the map covering every moof.
4. Suspect 1: the map was capped (`FRAGMENT_BLOCKS` 256, now 1024, WIN-154). Fall has ~129 moofs, up to 2 blocks each, so 256 truncates and the far region stays uncached. Check the tester build has 1024.
5. Suspect 2: hop reads are 0.2 MB mid-block; only whole aligned 1 MB blocks are stored (`Tee.feed`); the block at the hop offset must exist, not just the moof's block.
6. Suspect 3: `DiskBlocks.queue` is 128 and `put_nowait` silently drops blocks when full (a fast 16-thread fragment fill overflows it); a stop calls `clear(keep_pins=True)` and wipes unpinned files (iOS design: wipe on stop).
7. Suspect 4: LRU eviction when `store.cap` (free space - 2 GB, max 3 GB) is smaller than the blocks put (map + filler window).

## C. Streams, pages, search
- Streams: `own_prefetch.py` runs the source search and debrid cache check while the movie/episode page is open (`service.py` ~390); `own_play.py` then only ranks and resolves. `own_sources.py` asks all sites in a thread pool. `link_warm.py` warms the resolved link (512 KB head, 256 KB tail, 1 MB at the resume cue). `resume_cache.py` keeps the opening of the last 3 streams. Measured: own plays 3.9 s and 5.1 s; Breaking Bad 3.2 s find+rank plus 1.7 s TMDb Helper step before prefetch existed.
- Pages: `portrait.listing_cache` + `ios_cache.py` show each Home row/hero from a file the service wrote earlier (no network on open); `details_warm.py` pre-fetches TMDb Helper details (Play waited 1.4-2.1 s before). Show pages still load 2-3 times from that cache (0.03-0.5 s each). Search: no phone timing in the docs.
- Windows' slow show page is TMDb Helper's season folder listing (5.0 s). iOS does not make that call faster; it caches the result.
