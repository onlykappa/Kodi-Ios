# Parity: our own movie and TV pipeline against the Loop, the Crew, Umbrella and Elementum (Phase 4)

Written 2026-12-05 on branch `claude/own-tv-movies`. **Verdict: not green, so there is no removal proposal.** Nothing here is removed, and nothing is proven on a phone.
How to read a cell: **host** = host test on fixtures; **rig** = desktop Kodi 21.3 rig with fixtures (no live site, no account, no sound); **code** = read in the repo or the extracted add-on, never run; **phone?** = only the owner's iPhone can say (needs a debug-logging `kodi.log`); **no** = not built.
Scraper names never appear in UI text. See [TV-MOVIES-PIPELINE.md](TV-MOVIES-PIPELINE.md) for the flows and gaps.

## 1. Who does what today

| Add-on | Role for movies and TV on the phone | Evidence |
|---|---|---|
| Umbrella | The Stream player in the chooser: scrape (CocoScrapers 1.0.45, 26 torrent modules), cache check, version picker, resolve, play. Owner-installed, patched by our hooks. | code |
| Elementum + Burst | The Download player (to Drive) and the peer engine (84 Burst definitions, 61 enabled). | code |
| The Crew | Backup adapter only, not a TMDb Helper player (18 torrent + 17 hoster scrapers, source not in Git). | code |
| The Loop | Sports/IPTV only. Its movie and TV scrapers are not installed on the phone, so there is nothing to match for movies and TV. | code (`reports/phone-addon-inventory.json`) |
| Own pipeline (new) | Opt-in TMDb Helper player "Own sources" (movies and episodes); 12 torrent/magnet site adapters. | host + rig |

## 2. The table

| Feature | Umbrella | Elementum | The Crew | Own pipeline | Green? |
|---|---|---|---|---|---|
| **Sources (breadth)** | 26 CocoScrapers torrent modules (code) | 61 Burst definitions (code) | 18 torrent + 17 hoster (code) | 12 torrent/magnet adapters; **no hosters** (deferred, DEC-091) | **no**: fewer sources, no hosters; which ones answer on the phone is unknown (phone?) |
| **Sources answering on the phone** | phone? | phone? | phone? | phone? (sandbox cannot reach sites; per-site log lines exist: `Kodi iOS own: find site=...`) | phone? |
| **Right title / episode** | its own filter | its own filter | its own filter | `source_match` identity, anime absolute numbers, JP shows as anime (host + rig); ISSUE-629 bare absolute-range packs rejected | partial |
| **Season packs / right file in a pack** | picks file in its resolver (code) | picks file in the torrent (code) | n/a | `alldebrid.pick` with season offset (host, rig: file 015 of 24) | yes on fixtures; phone? |
| **Cache check** | yes, per service (code) | n/a (P2P) | n/a | TorBox batched `checkcached` (host, rig); AllDebrid rows stay "unchecked" (no availability call in our client; whether one exists is NOT known) | **no**: half the picture for AllDebrid |
| **Ranking** | its sort + our deck hooks ("BEST MATCH", "fits your connection") (code) | n/a | n/a | cached, resolution, size (GB, cap 40), audio/HDR, seeders (host). **Does not use the learned connection speed** (`connection_speed.py`) or the owner's quality choice | **no** |
| **Quality choice / settings read** | reads Umbrella settings (code) | reads Elementum settings (code) | n/a | reads **none** of them: no quality preference, no filters, no debrid-order setting (it uses the signed-in keys only) | **no** |
| **Speed to first picture** | phone? (ISSUE-624 showed a 20 s resolve then silence) | phone? | phone? | phone? (log lines carry seconds per step: `check`, `resolve ... took=`) | phone? |
| **Uncached torrent** | service fetches or Umbrella waits (code) | peers (code) | n/a | "preparing" state, up to 120 s with a progress box (host, rig) | yes on fixtures; phone? |
| **No debrid account** | does not play | peer stream behind the torrent prompt (code) | n/a | VPN notice, then the same gated peer stream. Hand-off tested with a stub only (rig); a real swarm is NOT tested | **no**: not proven end to end |
| **Download to Drive** | n/a | yes (code) | n/a | **no**: Download stays Elementum's | n/a (not replaced) |
| **Subtitles** | our `auto_subtitles` runs on any video start, independent of the source (code) | same | same | same player-event path, so it should apply; not exercised on an own play (rig has no subtitle provider) | phone? |
| **Resume** | position saved by our Continue store while playing (code) | same | n/a | saved position becomes the start offset (host, rig: starts at 65 s or later) | yes on rig; phone? |
| **Continue Watching** | entry player `umbrella` (code) | `elementum` (code) | n/a | entry player `own`; replay goes to the own route (host, rig) | yes on rig; phone? |
| **Watched / Trakt / TMDb Helper progress** | via TMDb Helper's player monitor (code) | same | n/a | play item carries media type, show/season/episode and TMDb ids so the monitor should see it; NOT checked | phone? |
| **Next Episode** | Next Episode button, same player (code) | same | n/a | button stays on the own route, crosses seasons (host). Auto-play at the end (binge) not built | partial |
| **Failure behaviour** | its own dialog; our backup sheet follows (code) | its own dialog | n/a | notice + the choose-source sheet opens; never a dead end (rig) | yes on rig |
| **Logging (no hashes or names)** | none inside Umbrella (ISSUE-624 cause 2 still NOT known) | its own log | none | one line per site, check, rank, attempt (host test asserts no link/hash/name) | yes |

## 3. What would turn it green (proposals; each needs the owner's go)

1. **Phone evidence first.** One run each of: a movie, a TV episode, an anime episode (Black Clover S02E09), a title with no sources, with debug logging on; upload `kodi.log`. Look for `Kodi iOS own:` lines: `find site=` (which sites answer), `check`, `rank`, `route=own ... outcome=`, `play result=`, `continue:`.
2. **Use the learned connection speed** in the ranking ("fits your connection"), as the Umbrella hooks already do.
3. **Read the owner's quality choice** (Settings) instead of a fixed order.
4. **AllDebrid cache check**: find out whether its API still offers an availability call; until then its rows stay "unchecked".
5. **Hosters** (the Crew's 17): only if the phone log shows the torrent family misses titles; the Crew source is not in Git (DEC-091).
6. **Real peer-swarm test** of the no-account path on the phone (with a VPN).
7. **Binge** auto-play and the Trakt/watched check.
8. **ISSUE-629** (bare absolute-range packs) only if the log shows anime episodes with no sources.

## 4. Removal

No removal is proposed. The Loop, the Crew, Umbrella and Elementum stay installed and working. A removal proposal would come only when this table is green for the owner's own titles on the phone and the owner approves. Download to Drive (Elementum) is not replaced at all, so Elementum cannot go on this evidence.

## 5. Phone test list (short)

1. In TMDb Helper's player list pick **Own sources** for: one movie, one TV episode, Black Clover S02E09, and a title that surely has no sources.
2. Note: did it start, how long to the first picture, did resume/subtitles/Next Episode work, did Continue Watching show it.
3. Settings > Logging: debug on before the run; upload the log after.
