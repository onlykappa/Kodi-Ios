# Own sports scrapers (DEC-088)

Goal (owner, 2026-12-05): Sports depends on a debrid service and the physical stream only, not on The Crew, The Loop or the JetExtractors add-on. The game page shows only "Source 1, 2, 3".

## What exists

- `migration/bundled-bootstrap/resources/lib/own_sources.py`: Kodi-free layer, `fetch` injected. For one ESPN game it asks each extractor for its events, picks the single event that is this game, resolves its streams to playlists that really answered `#EXTM3U`, and returns source dicts (`id`, `addon` = neutral `Own`, `quality`, `language`, `viewers`, `play`). `play` is `{"e":"OwnSources","l":{"address":"<hls>|Referer=..&Origin=..&User-Agent=.."}}`, so `sports_source_probe.checkable()` is true and `Resolver` (one new branch) reads it like any plain address.
- Switch: env `KODIIOS_OWN_SOURCES=1` or a setting named `own_sources` passed as a callable. Default OFF. Nothing in the live Sports provider calls `own_sources` yet; `sources_for()` returns `[]` and makes no request unless enabled.
- Matching: league code (`sports_jet.league_of`), two teams (`sports_merge.same_team`, either order, because sites differ on who is listed first), start within 45 minutes, game not stale (`sports_match.status`). An event with no start is never matched. Two different matching events (doubleheader, lookalike) return nothing. Short names do not match ("Lakers" is not "Los Angeles Lakers": the existing rule, never guessed).
- Tests: `scripts/test_own_sources.py` (hand-written fixtures, no network, in CI). Live probe: `scripts/own_sources_live.py` (opt-in, read-only, not in CI).

## Extractors

| Key | Site | Readable code | Needs | Viewers | Status |
|---|---|---|---|---|---|
| a | StreamsCenter (`streamcenter.st`) | `extractors/streamscenter.py` | listing page, `/watch/<id>`, `/api/stream-link/...`, embed chain, edge grant | no | Listing and chain work live (see below); final playlist answers HTTP 403 from this sandbox |
| b | Streamed (`streamed.pk`) | `extractors/streamed.py` | JSON API, embeds | yes (`viewers`, `hd`, `language`) | **Site closed.** Live 2026-12-05 every URL returns a "Streamed Closure" page ("We are no longer operating Streamed"). Kept in code, returns nothing; remove when decided |

Streamed's embeds on `embed.st`, `embedsports.top`, `pooembed`, `embedindia` need `util/embedsportstop.py` (an encrypted-response decode helper); they are skipped, not guessed. Most other readable extractors (methstreams, mutstreams, reedstreams, volokit, xyz_alt, gsports, ondemand, embedsport2) depend on that same helper, so none was added. None of the other readable extractors reports viewer counts (only Streamed does). Small ones without a helper that could be next, unread beyond their imports: `streameast.py`, `streamseast.py`, `topembed.py`, `embedstream.py`, `fawanews.py` (already has `sports_fawa`).

## Live results (this sandbox, 2026-12-05, read-only GETs)

- ESPN: reachable; real games listed.
- StreamsCenter: listing reachable (45 events); matched 3 of 8 ESPN games (NHL, EPL, Serie A); the watch page names an embed source; the chain `api/stream-link -> streamec.st -> embedcenter.st -> hls_co.php` loads and exposes an edge grant URL on `edgestream3.pro`. The playlist at that address (and the bare `/sh/cdn/` one) answered **HTTP 403** from here, so no playlist was verified and no picture size or bitrate was measured. Cause unknown: could be the data-centre address, a token tied to the player page, or a missing header. Not worked around (owner rule: record blocks). A phone on a home connection may behave differently.
- Streamed: closed (above).

## Unproven

- That any own source plays on the phone. Streams from edge CDNs in these scrapers were PNG-wrapped MPEG-TS needing a local proxy (`strip_png`); the original add-on ran one. A plain direct address may fail on the phone even when the playlist loads. The source check (`sports_source_check`) will show that as Failed; it is not proven either way.
- Viewer counts and `hd` claims: only the Streamed API gave them, and that site is closed. The StreamsCenter watch page also carries `streamNo`, `language`, `hd`, `status` per source; this layer does not read them yet.
- Grant lifetime/renewal for edge links (`?grant=1` on the embed page) is not handled; a source found earlier than a few minutes ago should be re-resolved.
- The 14 encrypted files in `NOT-IMPORTED.md` are untouched.

## Needs a live-network rig run (or phone)

1. `python3 -B scripts/own_sources_live.py` from a residential network during a busy game window, to see whether the 403 is the sandbox address.
2. If playlists load: check picture size and bitrate with the same script, then a desktop-rig or phone play with `KODIIOS_OWN_SOURCES=1`.
3. Wiring into `sports_hybrid` as an extra source provider (not done; default stays untouched).

## Live findings (desktop rig sandbox, 2026-12-05; read-only GETs)

Evidence class: sandbox network, not the phone.

- The earlier HTTP 403 was **not the sandbox address and not a header problem**. An edge grant (`edgestream3.pro/sh/access/<token>/...m3u8`) answers
  `#EXTM3U` for the first 1 to 3 requests and then returns 403 for good (a burst of 8 gave `200,200,200,403,...`; 8 s later still 403). Header variants
  (Referer, Origin, iPhone UA, no Referer) made no difference once the grant was spent. `own_sources.walk` spends one hit verifying the playlist, so a
  second fetch (the probe, or a player) was refused.
- The playlist is a live sliding window (4 s segments). Its segment addresses are signed `*.image` files on a TikTok CDN (`tiktokcdn-eu.com`), and they
  need no grant, no Referer and no cookie. Each is a PNG that wraps MPEG-TS.
- `segment_processor._strip_png` (already vendored in `migration/own-extractors`) turns those into real MPEG-TS: sync bytes at 188-byte spacing,
  about 1.9 MB per 4 s segment, **3.6 to 4.0 Mbps**, fetched at about 0.19 s each.
- So a direct address cannot play: the segments are PNG-wrapped, and the playlist cannot be refreshed because the grant is spent. A working source needs a
  small local proxy that (1) re-walks the embed chain for a fresh grant on each playlist refresh, (2) rewrites segment addresses to itself and (3) strips the
  PNG wrapper. The original add-on did this (`proxy_server.py`, `segment_processor.py`). That proxy is the next piece of work.
- `own_sources.walk` should return the playlist body it already fetched instead of fetching again, so verification does not spend the grant.

## Local proxy (own_proxy.py, built 2026-12-05, owner approved)

- `own_segment.py`: the readable PNG/WebP unwrapping copied from `segment_processor.py` (MIT), nothing encrypted.
- `own_proxy.py`: stdlib, 127.0.0.1, random port, at most 8 handler threads, started lazily by `Resolver` (`own_proxy.shared().open(embed, referer)`), stopped with `stop_shared()` (also at exit). `GET /live/<id>.m3u8` walks the embed chain for a fresh grant (a playlist is reused for 2 s; after the first walk the next refreshes start at the page that minted the grant, about 0.8 s instead of about 1.9 s; two full-chain retries; the last good playlist is served up to 12 s more, then 502), rewrites segments to `/seg/<id>/<n>.ts`. A segment is fetched from an address the proxy read itself (by number, never a client URL), unwrapped, size-capped (8 MB), checked for TS sync bytes, kept in a 12-entry LRU. Only public https addresses; one private address refuses the whole playlist; `EXT-X-KEY` and `EXT-X-MAP` playlists are refused.
- `own_sources.walk` now returns the playlist body it fetched, and a verified source's first body is handed to the proxy (`proxy.seed`), so verification does not spend the grant. A source's `play` now carries `embed` and `embed_referer`; `Resolver` turns that into the proxy address, so no port number is ever stored.
- Host tests: `scripts/test_own_proxy.py` (12 tests, fake embed chain and CDN on local sockets, a grant that dies after 2 hits, PNG-wrapped segments in the three shapes, a failing refresh, an oversized and a non-video segment, private hosts, path-traversal ids, bounded threads). 20 playlist pulls and 10 segments use at most 11 grant hits and never reuse a spent grant.
- Not wired into the live Sports provider or the player hand-off: `OwnSources` sources exist only when `KODIIOS_OWN_SOURCES` is on and something asks for them.

### Desktop Kodi rig, sandbox network (2026-12-05)

Evidence class: desktop Kodi rig on this sandbox's network. Not the phone.

- Setup: pulseaudio running, TMDb Helper disabled over JSON-RPC, rig started, one StreamsCenter event whose broadcast was in progress (a US college football game, live per the listing and the picture), `Player.Open` of the proxy URL.
- Result: **it played.** The rig screenshot showed the live broadcast picture with the score bug (screenshot kept out of Git: it shows broadcast content). The clock advanced 0 to 99.1 s in 100 s of wall time, measured by a 1 Hz JSON-RPC sampler. The segments unwrapped to H.264 1280x720 at 59.94 fps plus AAC (ffprobe on one proxy-served segment), 1.7 to 1.9 MB each, about 0.4 s per segment through the proxy.
- Not smooth: one freeze of 6 s in that 100 s run, and Kodi logged `CVideoPlayerAudio::Process - stream stalled` several times across two runs (4 lines in all). The first run (about 67 s, polled more coarsely) showed the clock sticking for about 6 s twice. The proxy logged "refresh failed, serving the last playlist" 4 times in the first run and once in the second: a walk to a fresh grant sometimes fails (the edge hands out grants of 1 to 3 hits, one test grant allowed only 1, and mints right after other mints sometimes failed), and ffmpeg then sees an unchanged playlist until the next refresh. Causes of the freezes are not isolated. The shortcut page and a longer stale window were added after the first run and the second run was better, but one run is not statistics.
- Not proven: the phone (CPU cost of unwrapping about 2 MB of PNG in pure Python every 4 s on an iPhone, memory, background throttling, whether the app's Kodi build allows plain HTTP to 127.0.0.1), a second concurrent viewer, a game that is not live, grants renewing for a whole game (several hours), other StreamsCenter sources, the page's source check going through the proxy end to end (only the Resolver branch is host-tested), and wiring into the player (nothing starts an `OwnSources` play yet).

## Why walks fail, and what the proxy does about it (2026-12-05, sandbox network)

Evidence class: sandbox network, read-only GETs, one third-party edge (`edgestream3.pro`). Not the phone.

- **The failures are not rate limiting.** Sequential mints against a channel that does serve, 12 per spacing: gap 4 s `44..44..4.44` (5 of 12 ok), 2 s `.44.4.4..44.` (5), 1 s `..44444..4..` (4), 0 s `4444..44.444` (4). Spacing makes no difference. Per walk the embed chain always answers (200 at every hop, 0.7 + 0.35 + 0.45 s); the refusal comes only at the first playlist request on the new grant (403 mostly, some 503), at random, about 4 in 10 succeed. On one grant, 24 mints with three hits each: first hit ok 8 of 24, and a later hit ok in only 3 more hits (two second hits, and one third hit on a grant whose first two failed), 11 of 72 hits in all, so "1 to 3 hits per grant" is really "any hit may be refused".
- **Parallel mints help as independent tries do:** rounds with at least one success, 10 rounds each: 1 walk 4, 2 walks 5, 3 walks 7.
- **Alternating sources does not apply here:** every game that gave a playlist had exactly one embed source in its StreamsCenter watch page (4 of 4 checked), so there was no second source to mint from. Not tested whether different games' grants are independent of each other; they were not rate limited either.
- **Many failures are just offline channels.** Of the 43 listed events, every source tried except 4 refused at once (403, 404 or 503 on the first hit), including every game that had not started and the Seattle-Anaheim game after it ended; a 6 s spaced series on that dead channel failed 12 of 12. A walk failing is therefore ambiguous (refused at random, or the channel is not live); the proxy cannot tell them apart.
- **What the proxy now does:** a background worker per stream the player is pulling (stops 40 s after the last request) refreshes every 3 s with up to 3 walks started together (the first playlist wins), 2 rounds (the second round restarts from the full embed chain). The player's playlist request never waits on a walk except the very first one (up to 15 s). A failed refresh leaves the last playlist in place; it stops being served only after 25 s without a new one (502). The served playlist is a window of up to 6 segments that we assemble ourselves (the edge gives about 3): consecutive numbers, `MEDIA-SEQUENCE` is the number of the first, `EXT-X-DISCONTINUITY` kept, older segments stay only while their bytes are still in the LRU. The 3 newest segments are fetched and unwrapped into the LRU as soon as a playlist arrives (prefetch), so a segment request normally does not wait on the CDN.
- Host tests added (scripts/test_own_proxy.py, now 16): the player never waits on a walk and gets prefetched segments with no miss, every refresh failing still serves the last playlist within 0.5 s, the window grows past the edge's with consecutive numbers, the worker stops when nobody pulls, parallel walks beat random refusals.
- **Cost, stated plainly:** with parallel walks the proxy asks the third party for about 1.3 walks per second per stream (about 6 HTTP requests per second) in the runs below. That is a lot for a polite client; whether it is acceptable, or whether it could get an address blocked, is not known. Lowering `PARALLEL` and `ROUNDS` in `own_proxy.py` trades stalls for load.

### Three 120 s rig runs (desktop Kodi rig, sandbox network, 2026-12-05)

Not live games: at that hour (about 06:20 UTC) no listed game was in progress, so the three runs used the three channels that did serve a playlist (labelled UCLA, Celtics, Grizzlies in the listing, all before their start times). They carry a real picture and the same grant/segment mechanics, but whether they are a live broadcast or a placeholder loop is not known. Sampler: 1 Hz JSON-RPC `Player.GetProperties time`; "freeze" = the clock not advancing for more than 2.5 s; "stalled" = Kodi log lines `stream stalled`.

| Run | Clock at 120 s wall | First picture | Freezes (longest) | Kodi "stalled" | Refresh ok / failed | Walks ok / started | Stale playlist served | Segment misses / fetched | Prefetched |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 117.0 s | 4.2 s | 1 (8 s) | 1 | 32 / 6 | 41 / 156 | 4 | 7 / 35 | 32 |
| 2 | 116.9 s | 3.9 s | 2 (7 s) | 0 | 36 / 1 | 55 / 168 | 0 | 4 / 32 | 32 |
| 3 | 116.6 s | 4.0 s | 14 (5 s) | 0 | 29 / 9 | 42 / 183 | 2 | 5 / 32 | 31 |

Read honestly: the picture played and the clock kept up in all three (about 3 s behind wall time, which is the start-up), but it was not clean. Run 3 shows 14 short clock freezes with no Kodi stall line, so either the clock reports in coarse steps for these streams or there were short real stutters; I did not separate the two (no video capture). Kodi's own stall counter was 1, 0, 0. Segment misses (4 to 7 per run) are mostly the first three segments at start-up, before the prefetch has run. Against the first rig run (one 6 s freeze, 4 stall lines over two runs) this is not clearly better or worse; three runs on non-live channels do not prove it.

### PNG strip cost (sandbox, 2.3 GHz Xeon, pure Python, 4 real segments of 1.55 to 1.96 MB)

- CPU time per segment: 0.18 s (first call, warm-up) then 0.06 to 0.075 s; wall time the same. Output 1.6 to 2.0 MB of MPEG-TS per segment of 4 s, so about 2 to 4 % of one core of this machine.
- Peak extra memory during one strip: about 17.6 MB (`tracemalloc`) for a 1.96 MB segment, so roughly 9 times the segment, transient. Resident: up to 12 stored segments of about 2 MB (24 MB) plus that transient.
- What this implies for an iPhone 7, qualitatively and **unproven**: pure-Python CPython on an A10 core is likely slower than this Xeon core by a small factor, so a strip of a few tenths of a second per 4 s segment is probably affordable CPU-wise, but it runs next to Kodi's own decode and the wrapper segments could be larger or use the slower filter paths (this sample unwrapped through the fast path; filter 3 and 4 PNG rows are per-byte Python loops and were not exercised). The transient memory of about 18 MB plus the LRU is the more likely concern on a small-memory phone. No phone measurement exists.

### Plain HTTP to 127.0.0.1 on iOS

- The shipped `Info.plist` (rig IPA `build-275.ipa`, and `build_customized_ipa.allow_local_network`, which adds only `NSLocalNetworkUsageDescription`, `NSSpeechRecognitionUsageDescription` and an `audio` background mode) has **no `NSAppTransportSecurity` key at all**: no `NSAllowsArbitraryLoads`, no `NSAllowsLocalNetworking`. Nothing in the repository sets one.
- App Transport Security applies to URLSession/NSURLConnection. Kodi's HTTP goes through libcurl (`CCurlFile`) and FFmpeg's own sockets, which ATS does not govern, so the missing key is not by itself a block. The repository already relies on 127.0.0.1 HTTP in the same app: `drive_stream.DriveStream` (a 127.0.0.1 server Kodi's player and the AirPlay converter read, ISSUE entries around lines 859 and 875) and `sports_hls_proxy`. I did not re-check the phone logs that show those working, and none of this was tested for the own proxy on a phone: **unproven**.

## Per-site status (2026-12-05, sandbox network, no game live during the session)

| Site | Ported | Evidence | Needs |
|---|---|---|---|
| StreamsCenter | yes (key a) | Chain verified live; edge refuses about 6 in 10 grants at random; segments are PNG-wrapped, so served through `own_proxy`. Rig runs above. | Live game on the rig, then the phone. |
| FawaNews | yes (key c) | Chain verified live: direct HLS, playlist verified, 633 kbps; plain direct play, no proxy. **Owner reports it played on the phone** (owner-reported, not measured by us; `docs/SPORTS-SOURCE-EVIDENCE.md` still says unproven and predates this report). | Live match test (team pairing) and a 120 s stall count. |
| TopSurge (s3.vertex.st) | yes (key d) | Chain implemented from a live-observed structure (`api/player.php` JSON, embed page, signed playlist). The sample channel was off air (404), so it never produced a verified playlist here. **Unproven.** | A live window. |
| Streamed | not enabled | Closed (helper hosts and dead embeds); kept in code, not in the default tuple. | Nothing. |
| 720pStream | dropped | Owner reports it played on the phone, but the page needs JavaScript (anti-embed) to produce the stream; no static resolution is readable. Not ported. | A readable resolver. |
| LiveFeeds (nexa) | dropped | Behind Cloudflare in the sandbox; not statically resolvable. | None. |
| Others on the candidate list (streameast, streamseast.ws, total-sportek, isportsurge, onhockey, kingdome, cdnlivetv, rockylive, dlhd, ondemand, embedsportstop decoder) | not ported this round | Not probed or ported: no game was live, so a source could not be judged by playlist and segment timing, and I did not port code I could not verify. | A live window for each. |

## Politeness design

One stream asks its site at most about 2 requests a second (`own_proxy.Gate`). A 429 pauses that stream 30 s; repeated failed refreshes slow the refresh interval (3 s up to 15 s). Listings walk only channels that are really live (`live_only`, plus a 15 min `LIVE_SOON` gate for timed ones). A per-site circuit breaker stops asking a site that keeps failing. A 403 is recorded and not worked around. Parallel walks for StreamsCenter are a measured trade (about 1.3 walks a second per stream); lower `PARALLEL` to reduce load.

## Wiring on the Sports page

`sports_provider` sets `hybrid.own_sources = own_sources.sources_for_game` only when `KODIIOS_OWN_SOURCES=1` (or the `own_sources` setting) is on; the default is off. `HybridProvider` asks it in the same step as Crew and the Loop, in its own thread, so a slow or failing site never hides Crew's sources. `find` runs the extractors in parallel with a per-extractor timeout and calls `emit` after each one finishes, so the first source shows at once and the rest join. Ranking is the existing `sports_source_rank` (viewers, claimed height, language, measured results) and the page shows only "Source N"; no provider name leaves the code. Own sources are not forced above Crew or the Loop; they rank where measurement puts them. Host tests: `scripts/test_own_wiring.py`.

## What still needs a live window or the phone

- A live ESPN game on the desktop rig with `KODIIOS_OWN_SOURCES=1` for a 120 s run per working site with stall counts (not done: nothing was live).
- Live team-pair matching for FawaNews and TopSurge.
- Everything on the phone: playback, proxy memory and CPU, local HTTP. Host tests and the rig prove none of it.

<!-- own-sources-check:begin -->

### Source checker run (`scripts/own_sources_check.py`), 2026-12-05 15:16 UTC, sandbox network

Each site's own listing, not ESPN matches. "Live-looking" = listed as on now (or starting within 15 min). "Playable" = playlist verified and at least one segment fetched.

| Site | Listed | Live-looking | Resolved | Playable | Median kbps | Median time to first segment (s) | Needed proxy | Note |
|---|---|---|---|---|---|---|---|---|
| StreamsCenter | 39 | 9 | 1 | 1 | 3792 | 6.5 | yes | blocked: HTTP 403, left alone |
| FawaNews | 146 | 146 | 3 | 3 | 391 | 1.3 | no | - |
| TopSurge | 194 | 29 | 3 | 3 | 1253 | 3.0 | no | - |
| StreamsEast | 166 | 94 | 2 | 2 | 5603 | 4.6 | no | - |
| StreamEastCool | 15 | 15 | 3 | 3 | 5645 | 1.9 | no | - |
| OnDemand | 423 | 62 | 3 | 0 | - | - | no | - |
| StreamEastGa | 7 | 4 | 1 | 1 | 5521 | 2.6 | no | - |
| Kingdome | 35 | 8 | 3 | 3 | 3770 | 1.3 | yes | - |

| Channel | Site | Resolved | Playlist ok | Segment bytes | kbps | Picture | First segment (s) | Proxy | Host | If not |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | StreamsCenter | yes | yes | 3820160 | 3792 | - | 6.49 | yes | edgestream3.pro | - |
| 2 | StreamsCenter | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 1 | FawaNews | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 2 | FawaNews | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 3 | FawaNews | yes | yes | 349116 | 348 | - | 1.23 | no | 193.47.62.41 | - |
| 4 | FawaNews | yes | yes | 391980 | 391 | - | 1.34 | no | 193.47.62.41 | - |
| 5 | FawaNews | yes | yes | 546328 | 607 | - | 1.34 | no | 193.47.62.41 | - |
| 1 | TopSurge | yes | yes | 559488 | 1118 | - | 3.44 | no | hls.lshls.st | - |
| 2 | TopSurge | yes | yes | 645028 | 1290 | - | 3.0 | no | hls.lshls.st | - |
| 3 | TopSurge | yes | yes | 626792 | 1253 | - | 2.57 | no | hls.lshls.st | - |
| 1 | StreamsEast | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 2 | StreamsEast | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 3 | StreamsEast | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 4 | StreamsEast | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 5 | StreamsEast | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 6 | StreamsEast | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 7 | StreamsEast | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 8 | StreamsEast | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 9 | StreamsEast | yes | yes | 2888244 | 5776 | 1080p | 6.89 | no | mossmatrix.s3.eu-north-1.amazonaws.com | - |
| 10 | StreamsEast | yes | yes | 2715472 | 5430 | 1080p | 2.38 | no | mossmatrix.s3.eu-north-1.amazonaws.com | - |
| 11 | StreamsEast | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 12 | StreamsEast | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 1 | StreamEastCool | yes | yes | 8468648 | 5645 | 720p | 1.69 | no | chatgpt.hereisman.net | - |
| 2 | StreamEastCool | yes | yes | 9018172 | 7214 | 720p | 1.95 | no | chatgpt.hereisman.net | - |
| 3 | StreamEastCool | yes | yes | 8276700 | 5517 | 720p | 2.13 | no | chatgpt.hereisman.net | - |
| 1 | OnDemand | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 2 | OnDemand | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 3 | OnDemand | yes | yes | 0 | - | - | - | no | messi.damitv.st | segment answered 403 |
| 4 | OnDemand | yes | yes | 0 | - | - | - | no | messi.damitv.st | segment answered 403 |
| 5 | OnDemand | yes | yes | 0 | - | - | - | no | messi.damitv.st | segment answered 403 |
| 1 | StreamEastGa | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 2 | StreamEastGa | yes | yes | 8428604 | 5521 | - | 2.56 | no | edge.candyshop.st | - |
| 3 | StreamEastGa | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 4 | StreamEastGa | no | no | 0 | - | - | - | no | - | no stream (off air or not live) |
| 1 | Kingdome | yes | yes | 3525376 | 3500 | - | 1.12 | yes | dovomin.cyou | - |
| 2 | Kingdome | yes | yes | 3797976 | 3770 | - | 1.31 | yes | dovomin.cyou | - |
| 3 | Kingdome | yes | yes | 3757932 | 3900 | - | 1.42 | yes | dovomin.cyou | - |

| Candidate (not ported) | Listing probe |
|---|---|
| streameast.ga | answers (235623 bytes) at v2.streameast.ga, embed hosts: auth.streamea.st |
| v2.streameast.ga | answers (235623 bytes) at v2.streameast.ga, embed hosts: auth.streamea.st |
| stream-east.org | answers (268654 bytes) at stream-east.org |
| streameast.vg | answers (101420 bytes) at streameast.vg, 154 listed events |
| streameast.cool | answers (127464 bytes) at streameast.cool |
| gooz.aapmains.net | HTTP 404 |
| reedstreams.pk | answers (179907 bytes) at reedstreams.pk |
| reedstreams.to | URLError: <urlopen error Tunnel connection failed: 502 Bad Gateway> |
| rockylive.st | answers (105905 bytes) at rockylive.st |
| onhockey.tv | answers (16521 bytes) at onhockey.tv |
| cdnsport.ru | answers (44362 bytes) at cdnsport.ru |
| streamsports99.su | answers (6990 bytes) at streamsports99.su |
| streamcenter.st | answers (187381 bytes) at streamcenter.st |
| streamscenter.st | answers (122 bytes) at streamscenter.st |
| totalsportekl.is | answers (228550 bytes) at totalsportekl.is |
| totalsporteke.st | URLError: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate  |
| isportsurge.ws | answers (119989 bytes) at isportsurge.ws, feed hosts: isportsurge.ws |
| methstreams.gs | URLError: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate  |
| embedsports.top | URLError: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate  |
| embedsport.live | URLError: <urlopen error [Errno 104] Connection reset by peer> |
| ihdstreams.top | URLError: <urlopen error Tunnel connection failed: 502 Bad Gateway> |
| mut.st | HTTP 403 (blocked) |
| topembed.pw | URLError: <urlopen error Tunnel connection failed: 502 Bad Gateway> |
| cdnlivetv.tv | answers (166745 bytes) at cdnlivetv.tv, embed hosts: cdnlivetv.tv |
| kingdome.li | answers (7230 bytes) at kingdome.li |
| damitv.st | answers (853078 bytes) at ondemand.st |
| 720pstream.cx | answers (723008 bytes) at 720pstream.cx |
| givemenbastreams.com | answers (122 bytes) at ww17.givemenbastreams.com |
| givemenflstreams.com | answers (122 bytes) at ww17.givemenflstreams.com |
| flyembed.cfd | URLError: <urlopen error Tunnel connection failed: 502 Bad Gateway> |
| tim-streams.com | answers (1475 bytes) at tim-streams.com |
| volokit2.fun | URLError: <urlopen error Tunnel connection failed: 502 Bad Gateway> |
| nbawebcast.app | URLError: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate  |
| playoffsstream.com | URLError: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate  |
| blogs.st | answers (0 bytes) at blogs.st |
| soccerbox.st | answers (692566 bytes) at soccerbox.st |
| mybuffstreams.plus/home7 (Buffstreams) | answers (126413 bytes) at mybuffstreams.plus |
| livetv.sx/enx/ | answers (286380 bytes) at livetv.sx |
| sportsbite.org | answers (191976 bytes) at sportsbite.org |
| thedaddy.li | answers (1143384 bytes) at thedaddy.li |
| ntv.cx/matches/raptor | answers (10387 bytes) at ntv.cx |
| www.fctv33go.quest | answers (68543 bytes) at www.fctv33go.quest |
| strmcrnr.st | answers (2776 bytes) at strmcrnr.st |
| streamfree.top | answers (84843 bytes) at streamfree.top |
| roxiestreams.cc (status page) | answers (3340 bytes) at roxiestreams.cc |
| roxiestreams.info | answers (12434 bytes) at roxiestreams.info |
| roxiestreams.su | answers (12034 bytes) at roxiestreams.su |
| crackstreams.io/index-v73 | answers (29030 bytes) at crackstreams.io |
| www.fawanews.sc | URLError: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate  |
| soccer100.st | answers (94167 bytes) at soccer100.st |

| Site (own_domains) | First known address | Serving now | Candidates contacted | Moved |
|---|---|---|---|---|
| streamseast | streamseast.ws | streamseast.dad | 8 | yes |
| streameast_org | stream-east.org | stream-east.org | 8 | no |
| streameast_cool | streameast.cool | streameast.cool | 8 | no |
| streameast_vg | streameast.vg | streameast.vg | 8 | no |
| reedstreams | reedstreams.pk | reedstreams.pk | 8 | no |
| ondemand | ondemand.st | ondemand.st | 8 | no |
| onhockey | onhockey.tv | onhockey.tv | 8 | no |
| rockylive | rockylive.st | rockylive.st | 8 | no |
| cdnsport | cdnsport.ru | cdnsport.ru | 8 | no |
| topsurge | topsurge.st | topsurge.st | 8 | no |
| fawanews | fawanews.sc | - | 8 | no |
| totalsportek | totalsportekl.is | totalsportekl.is | 8 | no |
| roxiestreams | roxiestreams.info | roxiestreams.cc | 8 | yes |
| buffstreams | mybuffstreams.plus | mybuffstreams.plus | 8 | no |
| kingdome | kingdome.li | kingdome.li | 8 | no |
| livetv | livetv.sx | livetv.sx | 8 | no |
| sportsbite | sportsbite.org | sportsbite.org | 8 | no |
| daddylive | thedaddy.li | thedaddy.li | 8 | no |
| ntvstream | ntv.cx | ntv.cx | 8 | no |
| fctv | www.fctv33go.quest | - | 8 | no |
| streamfree | streamfree.top | streamfree.top | 8 | no |
| crackstreams | crackstreams.io | crackstreams.io | 8 | no |
| streameast_ga | v2.streameast.ga | v2.streameast.ga | 8 | no |
| streamcenter | streamcenter.st | streamcenter.st | 8 | no |

Address changes seen (old -> new, date): streamseast: streamseast.ws -> streamseast.dad, 2026-12-05; roxiestreams: roxiestreams.info -> roxiestreams.cc, 2026-12-05

<!-- own-sources-check:end -->

## Sites added after the first round (2026-12-05, sandbox network, live window: Saturday football and F1)

Evidence labels: **sandbox** = this tool run from the build sandbox; **owner** = the owner says it plays on the phone; nothing here is proven on the phone by us.

| Site | Status | What the checker/probing showed | Why not (if not ported) |
|---|---|---|---|
| StreamsEast (streamseast.ws -> .dad) | ported (key e) | Listing has start times and the ESPN event id (exact match). End to end with a live Premier League game: match page `isLive = "in"` -> embed -> packed player script (plain arithmetic, `own_sources.unpack`) -> direct HLS, 4 rungs up to 1080p, advancing live playlist. At the time of the full table no match was flagged `in` (games had just kicked off, page still `pre`), so the table shows 0 playable. One caveat: the stream behind the "liverpool" slot was named `hull` in its file name; the picture could not be checked, so it is **not shown that it is that game's feed**. | |
| StreamEastCool (streameast.cool) | ported (key g) | Sandbox: 3 of 3 resolved channels playable, about 5 Mbps, 720p, first segment about 1.8 s, direct, no proxy. Chain: front page `LIVE` pill -> event page -> embed -> `window.atob('<base64 playlist address>')` -> multi-quality HLS. | |
| OnDemand (ondemand.st) | ported (key h) | JSON API with start times, teams, league, status and viewers; `extract-url/<id>` gives a signed playlist; sandbox: playlist verified, **segments answered 403** from `messi.damitv.st` (0 playable here). Recorded, not worked around; the owner says OnDemand works on the phone, so the phone may be accepted where this sandbox is not. | |
| LiveFeeds / TopSurge (topsurge.st, cdnsport.ru) | TopSurge ported earlier and now verified: 3 of 3 playable (about 1.35 Mbps, first segment 2.0 s). cdnsport.ru lists clean JSON (`/data.json`, 202 matches, 17 live) but every link is `nizar.nexa.st/ch.php?id=N` (the nexa player, JavaScript/Cloudflare), not statically resolvable. | | nexa links |
| stream-east.org | **not ported** | Listing is clean (`a.event-card.live-card`, ISO times, 113 events). The event page hands the player to `soccerbox.st/<league>/<slug>-stream`, whose player is `sts.ninguno.cc/.../embedv4.min.js` with an opaque `data-play` token: a JavaScript player. | JS player with token |
| streameast.vg (and soccer100.st, soccerbox.st, foxiy.st/foxje.st/ftrend.st feeds) | **not ported** | Listing is a readable JSON array (159 events, 9 flagged LIVE). Feeds go `trendy48.site/tai/...` -> `taifood-blog.asia/embed-noads/...`, where the player bundle mints the playlist with a protobuf POST that needs a network API key and a ChaCha20-Poly1305 answer. The vendored decoder hard-codes that key; copying it is excluded by the rules, so this is **not resolved statically**. | token + encrypted answer |
| RockyLive (rockylive.st) | **not ported** | Event pages embed `rockylive.st/embed/waiting.php?id=<event id>`; the vendored `embedhd_api` resolves it through the same taifood mint. | same token + encryption |
| ReedStreams (reedstreams.pk; api.reedstreams.link) | **not ported** | JSON API is readable (`/api/matches/all`, `/match/<id>` with sources). Sources are: `alpha.reedstreams.pk` (a DASH player with Clear Key kid/key pairs in the page, not HLS), taifood (token, as above) and `watchthematch.online/embed/<base64>` wrapping `click.blossomz.store:8443/play/<n>`, which reset the connection from the sandbox. reedstreams.to is unreachable from the sandbox (proxy 502). | DASH+key, token, host unreachable |
| OnHockey (onhockey.tv) | **not ported** | A 16 KB legacy page whose schedule is a script-filled div; hockey only. | JavaScript listing |
| streameast.ga / v2.streameast.ga | **not usable** | Redirect loop (302 to itself) from the sandbox; the vendored extractor targets it. | redirect loop |
| 720pStream, cdnlivetv.tv, kingdome.li, totalsportekl.is, isportsurge.ws, streamcenter.st, streamsports99.su, tim-streams.com, soccerbox/soccer100 | answer (listing probe in the table) | Not ported this round: no per-site chain was traced; those with a JSON API (cdnlivetv.tv, kingdome.li) are the next candidates. | not examined |
| livetv.sx, sportsbite.org, thedaddy.li, ntv.cx, www.fctv33go.quest, strmcrnr.st, streamfree.top, roxiestreams.cc/.info/.su, crackstreams | answer (200, real page) | Owner-reported addresses, probed only. roxiestreams.py, fctv.py and streameastV2.py are in migration/own-extractors/NOT-IMPORTED.md (encrypted) so they stay out; the other sites were not traced. | not examined |
| mybuffstreams.plus/home7 (Buffstreams) | answers (126 KB real page, 91 links, league pages such as /nflstreams2, /soccer-live-streams) | **not ported**: the event page was not traced (the first matching link was the home page itself) and the vendored buffstreams.py is in NOT-IMPORTED.md (encrypted), so there is no readable chain to follow; owner-reported as opening. Next step: trace one event page for iframe/player. | not examined |
| mut.st, ihdstreams.top, reedstreams.to, topembed.pw, flyembed.cfd, volokit2.fun | unreachable from the sandbox (403 or proxy 502) | Cause unknown (could be the sandbox proxy); not counted as dead. | |
| totalsporteke.st, methstreams.gs, embedsports.top, nbawebcast.app, playoffsstream.com, www.fawanews.sc | TLS verification fails through the sandbox proxy | Not counted as dead (FawaNews is verified live through the address its extractor uses). | |
| givemenbastreams.com, givemenflstreams.com, streamscenter.st, embedsports.me, gooz.aapmains.net | dead or parked | 122-byte `ww17.*` parked pages, `sportsframe.me/404`, 404. | parked |

## Domain resolver (`own_domains.py`)

The original add-on pushed current addresses into `domains.json` with an encrypted updater that is not imported. `own_domains.Domains` does it ourselves, Kodi-free with an injected fetch: owner's address, code address, the address a redirect gave, a status page for a brand that publishes one (roxiestreams.cc), an injected `discover(brand)` hook (a web search; the app has no search engine, so a person or agent run adds found addresses to `SITES[..]['known']` after checking the page), then the same brand on other endings (21 TLDs). At most 8 candidates per site per run, 4 at a time, 5 s each, a parked page (tiny body, `ww17.*` host, for-sale wording) never counts, the page content must show the site's markers, a success is cached for a day, a failure for six hours, and each move is logged (old, new, date). `export_domains_json()` gives the `{ExtractorClass: [domains]}` map `ownextractors/extractor.py` reads. `own_sources` uses it for StreamsEast, StreamEastCool, OnDemand and FawaNews (`base_of`). Address changes seen so far: streamseast.ws -> streamseast.dad (2026-12-05); totalsporteks.st -> totalsportekl.is (reported by the coordinator); crackstreams.io -> crackstreams.st was found by the resolver but its content check is weak (matches the word "crack"), so treat it as **unverified**. fctv33go.quest and v2.streameast.ga fail their content checks today, which is a marker problem or a real failure, not established.

## Third batch (2026-12-05, sandbox network; evidence labels as above)

| Site | Status | Evidence / reason |
|---|---|---|
| v2.streameast.ga (StreamEastGa, key i) | **ported** | The "redirect loop" is a cookie need: the address bounces through `auth.streamea.st/SsoHandoff.php`, which sets a cookie and sends you back; without a cookie jar it loops forever. `real_fetch` now keeps an in-memory cookie jar (this Kodi session only), as a browser does. Chain: front page `a.m-card--live` (+ `data-time` epoch) -> event page -> `wikisport.info/strm/N.php` -> `xstream.st` player page -> `const streamUrls=[...m3u8?st=..&e=..]` (signed). Checker: 1 of 1 resolved channel playable, 5.6 Mbps, 2.5 s to first segment (the other 3 live-looking cards had no stream). |
| kingdome.li | **ported later, see "Kingdome" below** | superseded: the decoder only wraps segments in PNG; own_segment strips them. |
| cdnlivetv.tv | not ported | `api.cdnlivetv.tv/api/v1/events/sports/?user=cdnlivetv&plan=free` lists 212 events with channel player URLs, but the player page assembles the playlist address from base64 fragments in script and adds a `ref_token` plus a P2P engine. Script-assembled address with a token. |
| streamfree.top | not ported | A documented public API (`/api/v1/streams?category=soccer`, 44 streams, with `match_timestamp`) giving `strmfree.st/embed/...` iframes; the embed's script builds `/live/<variant>/index.m3u8?_t=&_e=&_s=` from an obfuscated token table (`_0x[VARIANT]`). Token computed in JavaScript. |
| thedaddy.li (DaddyLiveHD) | not ported | 1.1 MB front page with 1757 `watch.php?id=N` channels; it is a 24/7 channel list, and the vendored OnDemand code shows the same network uses a short-lived `hls-token` call. Not traced further. |
| livetv.sx | not ported | `eventinfo` pages lead to a script-driven web player; not traced. |
| sportsbite.org | not ported | The only `.m3u8` on the front page is an "all streams" playlist link (`/_ds/all-streams.m3u8`); event pages not traced. |
| ntv.cx, crackstreams.io, strmcrnr.st | not ported | ntv.cx is a small server-rendered app that was not traced; crackstreams answers with category pages only; strmcrnr.st is a 2.7 KB single-page app (a JavaScript bundle renders everything). |
| www.fctv33go.quest | resolver marker fixed | It answers (title "FCTV33 live sports today", per-sport `.html` pages). The earlier "fails its content check" was the resolver's 5 s timeout, now 8 s. Not ported (fctv.py is in NOT-IMPORTED.md; pages not traced). |

## Live rig run (desktop Kodi rig 21.3 on Linux, sandbox network, Saturday 2026-12-05 about 14:55-15:15 UTC)

Label: **desktop Kodi rig, sandbox network**; not the phone. A game was live: Serie A, Monza vs Como (`espn:SERA:401874975`). Own sources were found for it by the extractors (one stream each from FawaNews, TopSurge, StreamEastCool and OnDemand; none from StreamsCenter, StreamsEast (page `isLive "in"` but no embed offered for this match) or StreamEastGa). Each stream was played with `Player.Open` for 120 s with the headers the app would send (the address with its pipe headers). Sampler: 1 Hz JSON-RPC `Player.GetProperties time` of the active player; "freeze" = clock not advancing for more than 2.5 s; "stalled" = Kodi log lines `stream stalled`. No picture review (screenshots stay out of Git, and none were compared).

| Site | Clock at 120 s wall | First picture | Freezes (longest) | Kodi "stalled" | Notes |
|---|---|---|---|---|---|
| FawaNews | 108.8 s | 8.4 s | 1 (5 s) | 0 | plain `http://` address on a bare IP, direct |
| TopSurge | 103.7 s | 15.6 s | 1 (8 s) | 0 | direct, signed playlist |
| StreamEastCool | 103.5 s | 11.6 s | 1 (4 s) | 0 | direct |
| Kingdome (via own_proxy, F1/Chelsea-Liverpool slot) | 109.0 s | 1.5 s | 1 (4 s) | 0 | 14 refreshes ok, 0 failed, 0 stale served, 3 segment misses of 12 fetched; PNG strip works (100 % TS sync bytes on a real 2 MB segment) |
| OnDemand | 0 s | none | - | 0 | Kodi's ffmpeg got **HTTP 403** on the segments (`messi.damitv.st`, through a `/live-hls/proxy?url=` rewrite) with the headers the app sends; not worked around. Owner says it works on the phone: unproven here. |
| StreamsCenter | not run | | | | no listing matched this game; its channel list showed a block (403) in the checker runs |
| StreamsEast | not run | | | | for this game it listed the match as live but offered no embed; the earlier hand check on Chelsea-Liverpool gave a direct 1080p HLS, but its file name did not match the game and **the picture was not compared**, so it is not shown to be that game's feed |

An earlier pass of this run had a bug (the sampler read player id 1; the player is id 0), so its "clock 0" lines for TopSurge and StreamEastCool were discarded and the runs repeated above.

Through the real provider with the switch on (`KODIIOS_OWN_SOURCES=1`, host Python, not the Sports page UI): requesting the Monza game gave 2 own sources about 4 s after the request, appearing alongside the others as they finish (`sports_hybrid` own thread), named by the page as "Source N". **The Sports page itself was not driven in the rig** (no documented route to open it from the command line); checking, ranking and Play on that page are covered by host tests only.

## Kingdome (kingdome.li), verified

The embed page loads `v7-decoder` scripts (a "stego loader" for hls.js) but its segments are plain PNG images (on a TikTok image CDN) with MPEG-TS after the IDAT chunks: the existing `own_segment._strip_png` recovers them (10,688 packets, 100 % sync bytes at 188-byte spacing, about 2 MB per 4 s, about 3.8 Mbps). The playlist address `https://<media host>/<channel>?x=.m3u8` answers with no header or cookie (the media host is read from the embed script, `dovomin.cyou` today). Ported as key j, routed through own_proxy (the embed address is the playlist itself, which `walk` accepts). The decoder script itself was not read; only its effect was measured.

## Owner leads checked (2026-12-05, sandbox network)

- **TheDaddy (thedaddy.li):** confirmed the chain `/stream/stream-46.php` -> `dembed.st/premiumtv/daddy.php?id=46` -> `const SRC = "https://edge.wedd48c.top/premium46/index.m3u8"` (readable in the page). The playlist answers **403** (`forbidden`) also with the player's own `Referer`/`Origin` (`https://dembed.st`) and a phone UA; recorded and left alone. The player is a 650 KB minified, string-obfuscated bundle with a bot check (a `headless` user-agent test and other fingerprint probes), a P2P engine and its own `fetch` calls, so whatever it adds to be let in (cookie, token, key request) is not readable here and a plain script cannot reproduce it. Stopped, as instructed. What the owner could send: the request headers of the `index.m3u8` call from a browser network tab.
- **RockyLive:** `/embed/waiting.php?id=N` -> `rockyembed.st/source/fetch.php?full=N` -> script-made iframe `taifood-blog.asia/embed/<name>`. A `/embed/<name>` path on that host is exactly the case the vendored resolver sends to the taifood mint (protobuf POST with a network API key, encrypted answer), so it is the same mint; the page itself holds no playlist. Stays on the "needs the owner's network-tab address" list.
- **SportsBite (sportsbite.org):** `/_ds/all-streams.m3u8` is only a link inside an inert `<template>` on the front page; it answered 403 once and 404 on a second try with the page's own headers, so it is not a usable playlist. The real catalogue is plain JSON, `/api/forestgump/matches` (days -> events with `slug` such as `ppv-33350`, `live`, `category`, `popular`), same-origin with `Accept: application/json` (`/api/board/streams` is a compressed binary). The site is a React app (393 KB bundle) whose stream path goes through `/spb/manifest/...`, several helper hosts and a login/"premium coins" API; no game -> embed -> playlist chain was traced to a playlist. Not ported.
