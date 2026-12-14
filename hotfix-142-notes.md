# HOTFIX 142: Fall (Drive playback) tries 1-3 — tester notes

Build: #141 installed copy as hot fixes (no rebuild). Diff: hotfix-142-fall.diff (drive_proxy.py and drive_cache.py vs the .orig-142 backups).
Machine: PC test rig, Kodi portable. Times are seconds from Player.Open to first picture, measured by RPC polling, not on screen.

## Baseline (no hot fix)
- Cold (first open after restart): 23.5 s
- Warm (second open): 24.2 s; diagnosis run 36.2 s
- Warm run: 18 Drive hops, 3.6 MB sent, 11.6 s total hop time
- Demuxer at ~2 s; stream open at ~32 s (diagnosis run)

## Try 1: keep each played file's blocks when playback stops (drive_proxy.py clear_cache)
- Reason: clear_cache() wiped every cached block on stop, so a warm reopen re-fetched every fragment hop from Drive.
- Warm 36.2 -> 22.1 s. Drive hops on warm open 18 -> 0. Cold 24.5 s.
- Still FAIL (target 3 s warm, 5 s cold).

## Try 2: aligned fetch for partial reads (drive_proxy.py _from_blocks, the "then Drive" branch)
- Reason: Tee only stores whole aligned blocks, so a 0.2-1 MB read that starts mid-block stored nothing.
- Warm 22.1 -> 18.2 s. Cold 22.4 s.
- Still FAIL.

## Try 3: disk-write queue 128 -> 4096, pinned blocks still written after a stop, clear() does not drain the queue of a kept file (drive_cache.py)
- Reason: the queue overflowed on a fast fill (put_nowait drops the block silently), and a stop bumped the generation so in-flight writes of kept files were dropped.
- Cold 22.4 -> 18.3 s. Warm 18.2 -> 18.1 s (no change).
- Still FAIL. Stopped here (3 tries).

## What the warm open still does (after try 3)
- About 100 range reads ("Drive range: ... cached=~1 MB then Drive") at offsets 3.1-3.9 GB of the 4.9 GB file.
- 207 Drive reads in the warm open segment; each header wait 0.25-0.7 s, so the reads run one after another.
- Demuxer at ~1.9 s, stream open at ~16.5 s after Player.Open. The ~15 s in between is those serial Drive waits.
- Disk cache held about 1.8 GB of blocks for the file after the cold run.

## Ten slowest hops (earlier runs; start offset MB, sent MB, seconds)
- Baseline warm: 1887.4 (0.2 MB, 1.0 s), 2086.5 (0.2, 0.9), 1812.9 (0.2, 0.8), 1968.2 (0.2, 0.8), 1179.2 (0.2, 0.7), 1340.5 (0.2, 0.7), 1460.0 (0.2, 0.7), 1238.1 (0.2, 0.6), 1281.3 (0.2, 0.6), 1395.5 (0.2, 0.6)
- Try 3 cold: 205.1 (0.2, 1.0), 36.4 (0.2, 0.8), 127.4 (0.2, 0.8), 0 (0.2, 0.7), 257.5 (0.1, 0.2), 356.3 (0.1, 0.1)
- The fragment map (about 129 blocks) prefetched in 9-12 s on cold open, from the moof offsets. The earlier box walk found moof boxes at 0.05, 36.4, 127.5, 205.1, 257.6, 288.4, 316.7, 356.3, 393.4, 421.7, 456.5, 488.2, 549.5, 591.5, 628.6, 660.7, 755.3, 829.5, 924.9 MB (first 40 boxes only).

## Could not explain
- Why blocks at 3.1-3.9 GB are missing from the cache after a full cold open, even with aligned fetches and the wider queue.
- Why the warm open reads that region at all: the fragment map covers moof offsets, not these reads.
- Which Kodi reader issues the 3.1-3.9 GB reads during open (probably an audio/subtitle track or the index); not confirmed.
- Suggested for the coder: log which block indexes each read needs and whether the filler has them, on the first open.

## HOTFIX 2: Night first open (13.3 s cold)
- Try 1: head prefetch 24 -> 256 MB (drive_cache.py HEAD_BLOCKS). Not measured: the Night prefetch did not run after the restart and the play click missed the start dialog. Reverted to 24 MB, so the installed copy has no change for this idea.
- Night's own numbers: cold 13.3 s; demuxer 1.8 s; stream open 11.6 s; 10 hops at 27-204 MB (0.3-1.0 s each); fragment map 5.1 s.
- Not tried: 3 tries not used; no fix found.

## HOTFIX 3: Search and show page
- Not finished. The log line "Kodi Windows show page: ... the season folder returned 11 items in 5.0 s" is the slow call: the season folder listing from the TMDb helper, not the Drive path.
- Search: results after roughly 25-30 s (screen timing only); the log did not yet show the URL or call behind the search.
- Show page: page-parts line at +0.07 s after the click; season list at about +13 s.

## Handoff (for the fresh session)
- Installed copy: `C:\Users\Balla\Kodi-Reimagined-141\Kodi-Reimagined-Windows-x64-TEST` (build #141 + hot fixes 1 tries 1-3). Backups: `*.orig-142` next to drive_proxy.py, drive_cache.py, drive_stream.py.
- Test scripts (PC scratchpad, not in git): t141_diag.ps1 (Player.Open or click, timing, hop breakdown), t141_fall.ps1, click.ps1, shot.ps1, front.ps1.
- Owner sign-ins: copied from build 140 into 141 `portable_data\userdata`.
- Still to test: HOTFIX 2 (Night, 3 tries), HOTFIX 3 (search and season call, 3 tries), HOTFIX 4 (debrid 4K), sports, Home/wheel/Back (Back stops playback: FAIL).
