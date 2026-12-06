# Dependency check: Umbrella, The Loop, The Crew (2026-12-06)

Written for the owner's order of work: Umbrella first (to prove our providers find sources), then Elementum, and the Loop and Crew cut now.
Read from the code on branch `claude/own-tv-movies`. **Nothing in this file is proven on the phone**; "ours" means code and host or desktop-rig tests.

## The Loop: nothing left to remake

| What it did | Today |
|---|---|
| Sports sources for a game | Off since DEC-090 (`sports_provider.CREW_AND_LOOP = False`). Our 16 sports providers feed every game; the owner's phone test of build 1046 opened every game. |
| Live TV / IPTV | Never the Loop's job here: DEC-082 designs Live from the owner's own playlist, drawn by the app. |
| Movies and TV | Never (its movie scrapers are not on the phone). |
| Part of the Sports play engine | **Yes, by name only.** `sports_loop_router.play` is the router that plays our own sports sources too (the source check and game page call it). That engine is kept and renamed, not deleted. |

**Result: the Loop can be cut.** Its add-ons, startup hooks, notice hiding, source walk and Loop routes go; the play engine stays under a neutral name.

## The Crew: remade

| What it did | Today |
|---|---|
| Sports sources | Off (same switch). Remade by our 16 sports providers. |
| Movie and TV sources (backup adapter in `provider_fallback`, 18 torrent and 17 hoster scrapers) | Our 22 torrent providers (all 17 of Umbrella's working public ones, plus more; live check 2026-12-06). **Hosters are not remade** (DEC-091: deferred until a phone log shows what the torrent family misses). |
| Notices hidden, DNS and host checks, dialog hider | Only exist to keep its own pop-ups away from the person. Gone with it. |
| Sports `warm`/walk of its listings | Dead since the switch. Gone with it. |

**Result: the Crew can be cut.** The one thing it had that we do not is its 17 hoster scrapers; the owner chose torrents-only and said our scrapers are proved, so that is a known, accepted gap.

## Umbrella: what must be remade before it can go (the next step, not done)

| Umbrella job | Ours today | Status |
|---|---|---|
| The "Stream" player in the chooser (`ios.umbrella.json`) | `ios.own.json` "Own sources" exists, but is opt-in (priority 100); Stream still goes to Umbrella | **Done (2026-12-06, rig/host only):** the chooser's Stream row is Own sources (`ios_watch_dialog`); an older saved Umbrella choice continues with Own sources; Umbrella stays only as the way back if `ios.own.json` is missing |
| Finding sources (26 CocoScrapers) | 22 providers in `independent_sites` | Done (sandbox-checked; the first phone log is the check) |
| Cache check | TorBox batched; AllDebrid rows "unchecked" (no availability call in our client) | **Done in code (2026-12-06):** `AllDebrid.cached` checks through `magnet/upload` (`ready`), because `magnet/instant` no longer exists (ISSUE-639). **Not verified against a live AllDebrid account** (public docs list no such endpoint, ALLDEBRID-EXTRAS.md); if it is refused the rows show `unknown` and play as before |
| Choosing the stream (Deck "Choose a version" page, BEST MATCH, "fits your connection", the quality choice setting) | Own ranking auto-picks; ignores the learned connection speed and the quality choice; the choose-source sheet opens only after a failure | **Done in code:** the automatic order stays (cached, resolution, size, audio/HDR, seeders) and now also puts files too heavy for the connection after lighter ones, files that never opened on this phone last, and sources that opened fast first; **Choose source + Stream** shows a version sheet (BEST MATCH, MAY BUFFER, fits-your-connection line). **No separate quality setting**: picking by hand replaces it |
| Resolving and playing (AllDebrid/TorBox) | `own_pipeline.resolve`, `debrid_pick` | Done on host and rig |
| Debrid keys | App keeps its own copy (`debrid_token`, `torbox_token`) and its own sign-in; Umbrella's setting is only read first | Done (the copy is used when Umbrella is missing) |
| Link recovery and unlock cache (`umbrella_recovery`) | Own resolve gets a fresh link each play; **a title played lately reopens from its remembered link (DEC-098, host-tested)** | Not needed once it is gone |
| "Getting ready to play" screen (`umbrella_ready`) | Own "Preparing" box (up to 120 s for an uncached torrent) | Done on rig |
| Source-speed memory (`source_speed`), play tracing (`umbrella_trace`, `pick_trace`) | Own log lines per site, check, rank, attempt | Speed memory now used and written by the own ranking |
| Continue Watching and resume | Own entry player `own`; resume offset (rig) | Done on rig |
| Next Episode | Stays on the own route, crosses seasons | Auto-play at the end of an episode: `binge.py` (DEC-097); host-tested, not proven on the phone |
| Backup providers (`provider_fallback` adapters Jacktook, POV, Otaku, Prism) | Our pipeline replaces the search; the adapters are other add-ons | Decide when Umbrella goes |
| Settings pages that edit Umbrella's settings (`addon_settings`, defaults, "notices seen") | none | **Done (2026-12-06):** the app no longer writes Umbrella's settings (notices seen, CocoScrapers default, streaming-only) or hands it the debrid keys; the Watching guide says Stream / Download; sign-in texts no longer mention Umbrella. Umbrella's own hooks (play tracing, link recovery) stay until it is removed |
| Subtitles, Trakt, watched | TMDb Helper's player monitor and our `auto_subtitles` act on any video; not exercised on an own play | Phone check needed |

Umbrella can go once a phone log shows `find site=` lines answering, the AllDebrid check answering, and the settings rows below are removed (not done). Elementum is separate: it is still the download engine and the no-account peer path.
