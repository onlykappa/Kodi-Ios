# TV and movies: our own pipeline (Phase 0 map)

Status: **Phase 0 only (read-only map).** Nothing here is built. Written 2026-12-05 on branch `claude/own-tv-movies` (from `claude/own-scrapers`).
Nothing in this document is proven on the iPhone. It comes from reading the repo and from extracting the add-ons (never executing them).
The agent sandbox cannot reach any scraper host (the proxy answers 403 "no rule allows this host"), so **which sources work on the phone is not known from the repo**; it needs a debug-logging `kodi.log` from the owner.
Nothing is removed. The Loop, Crew, Umbrella and Elementum stay installed and working until the owner says otherwise.

## 1. What the brief assumed, and what the code says

| Brief | Code |
|---|---|
| The Crew and the Loop are TMDb Helper players | **No.** Only two player files ship: `migration/bundled-bootstrap/resources/players/ios.umbrella.json` and `ios.elementum.json` (installed by `bootstrap.install_players`, `resources/lib/bootstrap.py:103`). |
| The Crew is a movie/TV source | The Crew (`plugin.video.thecrew` + `script.module.thecrew`) is bundled but is used **only as a backup adapter** (`provider_adapters/thecrew.py`, 77 lines) inside `provider_fallback`. Its source is not in the repo. Extracted from build 874: 18 torrent scrapers (incl. Easynews) and 17 hoster/DDL scrapers. |
| The Loop is a movie/TV source | The Loop is a Sports/IPTV add-on. Its movie/TV scrapers (`microjenscrapers`) are **not installed on the phone** (`reports/phone-addon-inventory.json`). Sports already uses our own pipeline (`CREW_AND_LOOP=False`, DEC-090). |
| Umbrella is bundled | Owner-installed, not in the IPA. We patch it at build time and at every start (`scripts/build_customized_ipa.py:224`, `service.py:432`). |

## 2. Current flow (what happens when the owner taps Play on a movie or episode)

```
TMDb Helper (patched chooser: ios_watch_dialog.choose_player, import-overlays/plugin.video.kodi.ios.watch/.../ios_watch_dialog.py ~100-175)
 ├─ "Local library file"  -> downloaded_item (~50-80)  -> Kodi plays the Drive/library file
 ├─ "Download"            -> ios.elementum.json         -> plugin://plugin.video.elementum/... -> elementum_cloud.route (/download, elementum_cloud.py:104)
 └─ "Stream"              -> ios.umbrella.json          -> plugin://plugin.video.umbrella/?action=play...
       Umbrella (not ours): scrape (its own providers, CocoScrapers 1.0.45 pin) -> filter + debrid cache check -> picker window
         ├─ our patches: source_results.py / sources.py / debrid/alldebrid.py  (umbrella_picker.py: label 21-40, run 239)
         ├─ pick -> Umbrella resolver (AllDebrid key shared by debrid_token.share_with_umbrella) -> play_source
         └─ if nothing plays: provider_fallback_hooks (65-295) starts the backup
              provider_fallback.search (171): adapters jacktook, pov, otaku, thecrew, prism, then independent_sites (12 adapters, independent_sites.py COVERAGE 357-374)
                -> verified (132, source_match: strict title/episode, absolute anime numbering)
                -> picker_items (313)  [size_gb 302, ISSUE-624]
                -> resolve (266) -> integrated_stream -> debrid_pick (AllDebrid, then TorBox) -> xbmc.Player
Uncached torrents / "Download": Elementum 0.1.114 + Burst (in-process elementum.framework, lazily started via Home prop KodiIOS.ElementumEngine, ports 18220/18221).
  Burst: 84 definitions / 61 enabled. direct_stream.py is the gated P2P path.
State: Continue Watching and resume are our own JSON (ios_continue.py), not Kodi's library DB.
```

Scrapers in play today (all inside add-ons we do not own, except the last row):

| Family | Where | Count |
|---|---|---|
| CocoScrapers (Umbrella) | `migration/elementum-ios/source-lock.json` pin 1.0.45 | 26 torrent modules (16 sites + 10 aggregators) |
| Burst (Elementum) | `BURST_PATCHES` build_customized_ipa.py:671 | 84 defs / 61 enabled |
| Crew (backup only) | extracted from IPA | 18 torrent + 17 hoster |
| Ours | `independent_sites.py`, `independent_search.py` | 12 adapters, torrent/magnet only |

## 3. Target flow

```
TMDb Helper
 └─ ios.own.json (new) -> plugin://service.kodi.ios.bootstrap/?action=play&type=movie|episode&tmdb=..&season=..&episode=..
       (ios.umbrella.json, ios.elementum.json, Loop/Crew files stay selectable)
resolver entry point (new, thin)
 1. FIND   parallel scrapers, per-scraper timeout + total budget, one log line each (found / no match / failed:<ExceptionType>)
           family A torrent/magnet: Torrentio-style + independent_sites       family B direct hosters: ported from Loop/Crew
 2. CHECK  AllDebrid then TorBox, batched; rows cached / unchecked / uncached / unknown
 3. RANK   cached > resolution > bitrate (size_gb) > audio/HDR preference > seeders
 4. RESOLVE cached -> integrated_stream + debrid_pick;  uncached -> debrid add-magnet "preparing" state;
           HLS/direct needing headers -> own_proxy
 5. PLAY   xbmc.Player().play(listitem)  with subtitles, resume point, watched state through the normal Kodi path
 failure  -> existing backup sheet, never a black screen
Own torrent streaming without a debrid account: separate owner decision, not built first.
```

Reusable pieces already in the repo: `own_sources` (extractors, `walk`, circuit `Breaker`), `own_proxy` (127.0.0.1 HLS proxy, PNG unwrap), `sports_source_probe`, `sports_jet.play_one` (1067), `integrated_stream`, `debrid_pick`, `debrid_token`, `pick_trace` (log lines without links, tokens, hashes or names), `source_match` (title/episode identity, absolute anime numbering; ~150-365, 673), `drivelibrary.absolute_offset` (342), `provider_fallback.size_gb`, `independent_sites`, `independent_search`.
Existing host-test patterns to copy: `scripts/test_own_strm.py`, `scripts/test_sports_own_play.py`.

## 4. Gap list (for the owner to agree before any build)

| # | Gap | Evidence | Proposed piece | Phase |
|---|---|---|---|---|
| G1 | No resolver entry point; TMDb Helper can only reach Umbrella (stream) or Elementum (download) | only two player files | `action=play` route in the bootstrap service + `ios.own.json` | 1 |
| G2 | No direct-hoster scrapers outside Sports; family B exists only inside the Crew/Loop add-ons (Crew source not in repo) | `own_sources` is Sports-only | port the hoster extractors we can verify; decide which with the owner | 2 |
| G3 | Search is serial/backup-shaped, not a parallel budgeted fan-out with per-scraper log lines | `provider_fallback.search` | new fan-out using `Breaker` + `pick_trace` style lines | 2 |
| G4 | Cache check, ranking and the picker live inside Umbrella, which we only patch | umbrella_picker hooks | own batched check (AllDebrid then TorBox) and own ranking, using `size_gb` | 2 |
| G5 | Uncached torrents depend on Elementum's in-process engine; no debrid "preparing" state | `elementum_cloud`, `direct_stream` | add-magnet-and-wait state via `debrid_pick`; own streaming = separate decision | 2 |
| G6 | Resume, watched and next-episode: our own JSON, not Kodi's library, so TMDb Helper progress and Trakt may not see our plays | `ios_continue.py` | write through the normal library path; needs a test on the phone | 2-3 |
| G7 | Season packs and file choice within a pack, absolute anime numbering (Black Clover S02E09) are split across `source_match`, `alldebrid.pick`, `drivelibrary.absolute_offset` | ISSUE-623/624 | one file-picker with fixtures for known cases | 3 |
| G8 | Which sources actually work on the phone is unknown (sandbox cannot reach hosts); ISSUE-624 cause 2 still NOT known | docs/ISSUES.md ISSUE-624 | ship logging first, ask for a debug `kodi.log` | 1 |
| G9 | Next-episode / binge for the new route | Umbrella does it today | decide: our own, or keep Kodi's | 3 |
| G10 | No parity table, so no basis for any removal | — | table for Loop/Crew/Umbrella/Elementum (sources, quality, speed, subtitles, resume, next-episode, settings read) | 4 |

Questions for the owner: (a) is G2 worth doing, given that only the Crew's hoster list exists and its source is not in Git; (b) is own torrent streaming without a debrid account wanted at all; (c) is it fine to start Phase 1 with logging + the entry point only (movies, cached torrents).

## 4b. Status after Phase 2 (2026-12-05, branch claude/own-tv-movies; host tests + desktop rig with fixtures, nothing on a phone)

| # | Status |
|---|---|
| G1 entry point | Built for movies: `plugin://service.kodi.ios.bootstrap/?action=play&type=movie&...`, player file `ios.own.json` (opt-in, priority 100). TV: Phase 3. |
| G2 hosters | Deferred by the owner's answer (DEC-091). |
| G3 parallel search with logs | Reused `independent_sites.search_all` (11 site adapters, Torrentio among them, plus the 1337x search, in parallel, per-site timeout, total budget, early return); one `Kodi iOS own: find site=` line per site. |
| G4 check and rank | Built: TorBox `checkcached` in one batch; AllDebrid rows stay `unchecked` (no availability call in this app's client; whether AllDebrid still offers one is NOT known). Rank: cached, resolution, size in GB (cap 40), audio/HDR, seeders. |
| G5 uncached torrents | Built: "preparing" state (service fetches, up to 120 s, progress box). Peer streaming with no account: VPN notice, then the existing gated peer stream (`provider_fallback_hooks.direct`); only the hand-off is rig-tested with a stub, not a real swarm. |
| G6 resume / watched | Resume: the saved Continue Watching position becomes the start offset. Continue entry is written without a player name; whether Continue Watching can replay such an entry is NOT checked. Trakt/TMDb Helper watched state: not checked. |
| G6 (update) | Own plays are saved with player `own`: Continue Watching and Next Episode send them back to the own route (DEC-093). Rig: the entry is saved with `own`. Trakt / TMDb Helper watched state: still NOT checked. |
| G7 packs, anime | Built (Phase 3): episode requests; Japanese shows searched as anime; episodes-before-the-season passed to the file picker (`integrated_stream` now passes `offset`); uncached single episodes ranked before uncached packs. Rig: a 24-file pack numbered straight through gives file 015 for S02E03. Known gap: ISSUE-629. |
| G8 phone sources | Still unknown: needs a phone log. |
| G9 next episode / binge | Next Episode button works for own plays (host-tested). Auto-play at the end of an episode (binge) is not built. |
| G10 parity tables | Written: [TV-MOVIES-PARITY.md](TV-MOVIES-PARITY.md). Not green; no removal proposed. |

## 5. Not proven

Everything above is from reading code. No scraper host was reachable from the sandbox. Phone behaviour (sources found, speed, resume, Trakt) is not proven; the first phone test list will ask for movie, TV episode, anime episode and a failure case with a debug-logging `kodi.log`.
