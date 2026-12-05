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
