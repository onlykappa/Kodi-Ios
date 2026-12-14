# What Windows has that could help the phone (read-only comparison)

Owner: "iOS feels a bit slower to play films than Windows; compare the code, see what can be shared from Windows to iOS."
Method: `git diff 7cbede8 origin/feature/windows-desktop` (merge base 7cbede8; Windows is 395 commits ahead, main 50) on the files that touch
time-to-picture and seek speed. Nothing was run. **Every verdict is from code, not measured on a phone.** No shared file or main was edited:
shared changes need the owner's approval and phone evidence first (listed per item).

## What actually differs (files changed since the base)
- `drive_proxy.py` +197, `drive_cache.py` +3/-2, `drive_index.py` +3, `own_pipeline.py` +73, `own_sources.py` +65, `stream_quality.py` +7,
  `own_play.py`/`own_prefetch.py`/`remote_media.py` +3 each, `service.py` +81 (Windows loops), `ios_watch_dialog.py` +31 (Windows Download).
- Most of `drive_proxy.py` is behind `os.name == 'nt'` (fragment map, `_small_miss`, `later` branch, hop log, keep-after-stop). The proxy start
  (`runtime.proxy()`) passes the same `state_dir` and `cache_dir` as iOS and a constant `wifi_ok`; no `pace`, no `hold`.
- Not changed by Windows: the filler (`Filler._run/_follow`), `link_warm.py`, `resume_cache.py`, `details_warm.py`, `portrait.listing_cache`,
  `ios_cache.py`, `drive_stream.py`. So the phone already has the same cache, filler, warm and prefetch code; Windows only adds to it.
- Why Windows can feel faster even with the same code (from code): a PC has far more bandwidth, disk and RAM; there is no cellular guard;
  the filler on the phone can decline to run at all when free space is small (`Filler.want`: needs `free - 2 GB` of room, minimum
  768 MB; owner log 74b16a87 had a movie with no filler for this reason). Evidence: `Kodi iOS Drive cache: not filling <id> (free space: N MB free...)`.

## Items

| Item | Windows | iOS (main) | Help the phone? | Risk on the phone | Files / functions | Evidence needed first |
|---|---|---|---|---|---|---|
| A. Ask the unchecked rows of the chosen quality together, and give the chosen quality 10 s (`RACE_STORED_SECONDS`) when a stored source of another quality exists | `own_pipeline._start_probe(only=)`, `_attempt(race_seconds=)`, `resolve(race_seconds=)` (ungated). PC log 2026-12-12: 3 x 8.4 s waits became about 1 s | main has the smaller fix (8f4a058: `UNCHECKED_SECONDS` 8, stored row of another quality before peers) but still waits row by row | **Yes (likely)**: same code path on both | Low-medium: a few extra debrid-service calls at once (`MAX_TRIES`), no memory or disk cost; rate-limit risk is the service's | `own_pipeline.py` `_start_probe`, `_finish_probe`, `_attempt`, `resolve`, `_race` | A play where the log shows one 8 s+ wait between `quality sheet answer=` and the hand-over (`prepare state=preparing race=N limit= first=`; `quality wanted=... still fetching`) |
| B. Per-play stage timeline `[play +N.N s]` on the lines that a person waits on (`quality sheet`, `hand-over`, `rank`, `check`) | `own_pipeline.stamp()` / `line()` (ungated) | not on main | **Yes, as a measuring tool** (it tells which stage is slow) | None (log text only) | `own_pipeline.py` `stamp`, `line`, `TIMED`, `PLAY_GAP` | none; it is the evidence tool for A and for the hand-over |
| C. Finish short reads into whole blocks (`_small_miss`, the `later` branch of `_from_blocks`) | WIN-150/153, Windows only; Kodi hangs up after 0.2 MB, so `Tee` never completes a block | `Tee` stores only whole aligned blocks; a partial read stores nothing, but the 4-worker `Filler` fetches whole blocks behind the playhead, so most reads become cached anyway | **Unknown.** Helps only a short read far from where the filler is (a resume jump, an audio or index read) on a file the filler has not reached | Medium: reads up to 1-2 MB extra per short read; must respect `wifi_ok` (the Windows code does not); memory is one block per request | `drive_proxy.py` `_from_blocks`, `_small_miss`, `Tee.feed` | Repeated lines `Kodi iOS Drive range: start=N cached=0` (or `cached=1048576 then Drive`) for the same offsets after a second open of one title, with `Drive read: kind=range ... headers_ms` 300+ |
| D. Hop log `Kodi iOS Drive hop: start= sent= MB in s container=` and `asked=` on range lines | Windows only (`os.name == 'nt'`) | iOS already has `Drive read: ... headers_ms=` per request and `Drive range: start= cached=` | **Marginal** (adds `sent` and duration per request, and the container kind) | None (log text) | `drive_proxy.py` `do_GET` tail, `container_kind` | none; add only if A/B logs are not enough |
| E. Library posters fetched ahead (`library_art_prefetch`) | Windows only: fetches posters of new Drive titles in the background (30 s per pass, not while playing), so the Library page opens with art | the page asks TMDb 6 titles per 15 s while it is open, as the Windows page did before PC #119 | **Unknown** (page speed, not film speed) | Low-medium: network on cellular unless guarded by `wifi_ok`; battery; runs only when not playing | `service.py` `library_art_prefetch`, `drivelibrary.artwork` | Grey posters on a new Drive title for 15 s+ on the Library page (screen evidence) |

### Considered and rejected for the phone
- **Write queue 128 -> 4096** (`DiskBlocks.queue`, WIN-153): **No.** Each queue entry is a 1 MB block held in memory; 4096 is up to 4 GB of RAM on a phone, which iOS would kill. The phone fills at link speed and flash writes faster, so drops are unlikely. If a log shows drops, raise to about 256 only. Today a drop is silent, so first add a counter log line (`DiskBlocks.put`, `queue.Full` branch). Evidence: none exists; a counter is the evidence.
- **`WARM_TAIL` 4 MB vs 1 MB:** **No.** The Windows change reads the whole `mfra` for its fragment map. The phone's patched demuxer needs only the last 16 bytes plus the `mfra`, a few KB (`drive_index` cap is 2 MiB).
- **Fragment map prefetch (`fragment_offsets`, `FRAGMENT_BLOCKS` 1024, 16 threads):** **No.** The phone's demuxer uses `use_mfra_for=pts` and never hops moof to moof. It would also cost up to 1 GB of fetches on a 4.9 GB file.
- **Keep played files after stop** (WIN-153, `clear_cache` pins every played file for 1 h): **Not without the owner.** On 2026-11-20 the owner decided "clean up when i exit the show or movie so its always clean" (`drive_cache.py` docstring). It also uses up to 3 GB of the phone's disk. A small version already exists: `/prefetch` with `?at=` keeps head, tail and the resume neighbourhood (about 40 MB) for Continue.
- **8 MB blocks:** the Drive proxy `BLOCK` is 1 MB on both; 8 MB is `drive_stream.BLOCK` (the AirPlay converter), and Windows did not change it.
- **`WORKERS_MAX` 16 and `LATE` 25 s (own_sources):** **No.** Windows-only; the phone refused new threads at about 38 alive (iPhone 7, owner log 65351c47).
- **Windows converter (`windows_convert.py`, plain MP4 with index first):** n/a; iOS prepares fragmented, indexed files already.
- **Windows Download through `own_download`:** not a speed item.

## Stream opens (own_play steps; why Windows streams feel "super solid")
Same steps on both: pick quality (`stream_quality.Sheet`) -> `own_pipeline` check/rank/resolve -> `own_play.cached` hand-over to the stream
cache (`remote_media.for_kodi`, ISSUE-649/650) -> Kodi opens `http://127.0.0.1...` -> first picture. The Windows differences are in rows A and B
above (probing unchecked rows together, 10 s race, timeline lines) and a thread pool of 16 for scrapers. On a PC the debrid link is also fast
and Kodi opens the MKV over a few connections without the phone's single-connection limit (ISSUE-300: 20-29 s on the phone without the cache).
Evidence for the phone: `own: hand-over: cache in N s`, `open timing`, and `first picture ... N s after the tap`.

## Top 5 (for the phone)
1. **A** Ask unchecked rows together and race 10 s (own_pipeline). Likely a real gain when the chosen quality is not stored; low risk.
2. **B** `[play +N s]` stage timeline. No risk; makes every later change provable.
3. **Free-space check** (`drive_cache.Filler.want`, no Windows change): if phone logs show `not filling ... free space`, the phone has no filler and every seek pays Drive. Evidence first; then the owner decides whether to lower `FREE_MARGIN` (2 GB) or the 768 MB minimum.
4. **C** Short-read block completion, only if the logs show repeated cold reads; must be Wi-Fi guarded.
5. **E** Library art prefetch, only if grey posters are reported; Wi-Fi guarded.

Not ranked: D (diagnostic only), queue, warm tail, fragment map, keep-after-stop (reasons above).

## What to ask the owner for (log lines, one open each)
`Kodi iOS Drive cache: filling|not filling`, `Kodi iOS Drive range:` (first 20 after an open), `Drive read: kind=range ... headers_ms`,
`own: hand-over:`, `quality sheet answer=`, `prepare state=preparing`, `Kodi iOS open timing:` and `first picture (playback clock moving)`.
