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

---

# Addendum: streams only (debrid, e.g. Breaking Bad), phone versus PC

Owner clarification: the comparison is about **streams**, not Drive films. Phone numbers below are quoted from owner iPhone logs in
`docs/ISSUES.md` (ISSUE-704, 707, 709; builds 1087-1090; the fixes named there are "not device-proven"). Windows numbers are the advisor's
(owner's build 142 log). Anything else is from code. The owner's current phone build and a recent phone log are not in the docs.

## The two timelines side by side
| Stage | PC (build 142 log) | Phone (quoted logs) |
|---|---|---|
| tap -> find sources + quality sheet | pick -> stream pick +3.7 / +5.6 s | 2.5-3.8 s (0.7 s of it the person) |
| person choosing | 4.4-7.2 s | about 0.7 s |
| quality answer -> link resolved | 3.3-4.5 s | resolve 1.0 s (when it reuses the page's unlock; before ISSUE-704 it unlocked twice) |
| link -> Kodi `OpenFile` | +1.8-1.9 s | hand-over 3.4-4.0 s plus a 0.8 s preflight when the cache gave up; about 0 s when the cache route is not used |
| `OpenFile` -> first picture | demuxer about 4.8 s, first picture 5 s (ep 3), 12 s (4K) | 5.1-5.2 s on the raw link (2 TLS opens 0.6 + 0.7 s, Matroska tail seek 1.65 s, restart 0.8 s, picture 0.9 s); about 1.3 s expected from the cache route |
| total, tap to picture | roughly 14-20 s with the choosing time (about 14 s without it) | play 1: 12.1 s and 13.15 s; play 2: 4.1 s and 4.5 s; mobile data 8.9-11.5 s |

So from these quotes the phone is **not clearly slower than the PC**. The first open on the phone (12-13 s) is about the same as the PC without
choosing time. What the phone adds that the PC does not is in the hand-over step, and on mobile data. I cannot say why the owner feels the
phone is slower without a current log: the numbers above are from builds 1087-1090.

## Where the phone path adds time (from the quoted logs; the code is the shared `own_play.py`, `remote_media.py`)
1. **Hand-over cache waiting then giving up** (`own_play.cached` -> `remote_media.for_kodi` -> `answered`). The cache must hold 3 opening blocks
   (`BLOCK` 4 MiB, 12 MiB) read with `SERIAL_PIECES` = 2 connections for debrid hosts. Budget `OWN_FIRST_ANSWER` 4.0 s, early give-up
   `OWN_EARLY_LOOK` 3.0 s, grace `OWN_GRACE` 2.0 s. Build 1090: blocks took 2.0-2.3 s each, so it gave up at 4.028 s with all 3 blocks arriving
   70 ms later, then a 0.8 s preflight, then Kodi opened the raw link (5.1 s). That is 4.8 s lost on the first open. After a give-up
   `note_slow` skips the cache for `OWN_SLOW_SKIP` = 120 s, so the next open goes direct at once (play 2: 4.1-4.5 s). **PC:** the link is fast, so
   the same step probably succeeds in 1-2 s (the +1.8-1.9 s); unknown whether the PC takes the cache route or the raw link. Evidence: the PC log
   line `own: hand-over: cache|direct in N s`.
2. **The page's own reads competing with the play** (ISSUE-704/707): a 12 MiB opening read by the page, block 0 read twice, and a second unlock
   of the same file. The fixes (`own_prefetch.wait_link`, the read yielding to a play, `OWN_EARLY_LOOK`) are in main but not device-proven.
3. **Kodi's own open of a Matroska stream** (about 5 s): two TLS handshakes, the tail seek for the Cues, a restart. The PC's demuxer time of
   4.8 s is the same shape. The phone's Kodi has the MKV attachment skip (`migration/airplay-ios/ffmpeg-mkv-skip-attachments.patch`, applied via
   `kodi-21.3-portrait.patch`, docs say "MKV opens drop the 24-30 s attachment read"); stock Windows Kodi does not.
4. **Mobile data** (ISSUE-704, 8.9-11.5 s): no PC equivalent; cellular guards skip the resume cache and prefetch (`resume_cache`, `link_warm`).
5. **TMDb Helper player step** (1.7 s in build 1074, before `details_warm`): the same code on both; not a phone-only cost.
6. **Not time:** the "Opening" card and `linger` (`own_play.linger`, up to 20 s) hold the card until the picture; they do not delay it.
   Thread limits (`own_sources.WORKERS_MAX` 8 vs 16) affect the find step only, and the phone's find step (2.5-3.8 s) is on par with the PC's.

## What could be shared from Windows to the phone (streams)
- **Nothing in the Windows tree speeds Kodi's open or the hand-over.** The Windows-only code is in the Drive proxy and the Library, not the stream path.
- **The probe/race change** (`own_pipeline._start_probe(only=)`, `RACE_STORED_SECONDS`, from the earlier table, item A) only helps when the chosen
  quality is not stored; it is in the find/resolve step, which on the phone is 2.5-3.8 s plus 1.0 s resolve. Useful, not the main gap.
- **Correction to my earlier ranking:** item B (`own_pipeline.stamp`, `[play +N s]`) is redundant for streams. The phone already has a
  millisecond timeline: `flow_trace.py` (`Kodi iOS trace open +<ms> (+<ms>) <step>`) and `open_trace.py` (`Kodi iOS open summary: N s to first
  frame | finding the link | handing over | Kodi starting | route | link ...`). Ask for those lines, not a new one.

## The other direction (phone to Windows): the actual finding
- Windows stock Kodi has no `use_mfra_for` and no MKV attachment skip. A patched `avformat-60.dll` (option C2 from the earlier question) would take
  both `kodi-21.3-portrait.patch`'s `use_mfra_for` default and `ffmpeg-mkv-skip-attachments.patch`. The attachment skip likely explains part of
  the PC's 4.8 s demuxer on MKV; from code only, not measured.
- The cache hand-over (`remote_media`) and `own_prefetch.wait_link` are shared and already run on Windows if its service starts them; the log
  line `own: hand-over:` tells.

## Evidence to ask the owner for (one Breaking Bad episode, first open, then a second)
`Kodi iOS open summary:` (all fields), `Kodi iOS trace open` lines, `own: hand-over: cache|direct in N s`, `route direct|cache N/3 wait N s`,
`resolve: used the link the page already unlocked`, `prefetch: link unlocked in N s`, `resume cache: kept ...`, and whether Wi-Fi or mobile
data. The build number, because the fixes in ISSUE-704/707/709 may not be in the owner's current build.
