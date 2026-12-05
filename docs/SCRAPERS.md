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
