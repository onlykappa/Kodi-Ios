# Plan: our own Drive download system (no Elementum)

Status: **plan only, no code written** (2026-12-06, branch `claude/new-session-4tnirp`). Owner wants Download to work without Elementum, built on our own search, AllDebrid and the Drive
uploader; Elementum is removed later, only after this is proven on the phone. Nothing here is proven on the phone. Companion: `docs/REMOVAL-AUDIT.md`.

## 1. Today's Download, in order (function names are real)

**Entry (movie or one episode).** Long-press > Download → `download.py` (reads ids with `elementum_download.ids`, builds the plugin address with `elementum_download.plugin_url`,
e.g. `plugin://plugin.video.elementum/movie/<tmdb>/download`). It first tells `download_for.say` which show/season/episode the hand download is for (so a Naruto episode is not filed under
Movies and is not copied twice), then calls `provider_fallback_hooks.download_follow(url, exp, primary, ...)` with `primary = elementum_download.follow(url)`.

**Elementum searches.** `follow()` walks HTTP redirects on the local engine (127.0.0.1) up to 6 hops. Elementum + Burst search the sites and open **Elementum's** picker. When the owner
picks, Elementum redirects to a `/download` (or `/play`) address.

**Interception.** `elementum_cloud.route(url)` consumes that `/play` or `/download` redirect: `selected(url)` reads the chosen torrent (hash and name), checks `debrid_pick.signed_in()` and
Google Drive sign-in, asks "Download only / Download and watch", handles uploads paused, "already on Drive" (`existing_url`), `held_for_choice`, and calls
**`debrid_drive.queue(profile, {'id': hash, 'name': name}, kind, title, season, episode, watch=, show_tmdb=, quality=)`** (elementum_cloud.py:193). It fails closed: no account or unreadable
torrent means nothing starts.

**If Elementum finds nothing**, `provider_fallback_hooks.deck_fallback` → `umbrella_picker.load()` (Deck picker) → `provider_fallback` broker → candidate → `dispatch` → `debrid_drive.queue_direct`
(direct link) or the same queue. This is already a partial "own search for Download" path, built on the Deck picker (the old Umbrella-style picker), **not** on `own_pipeline`.

**Seasons.** Seasons page → `season_sources.run/_run/_build`: `request(...)` asks Elementum (`purpose='scan'|'packs'|'queue'`) per episode lane, collects qualities and packs, `season_sheet`
shows the Elementum-style season card, the owner picks a quality, then each episode (or a pack) is queued through the same `/download` interception with an `auto` receipt
(`episode_watch.RESULT`, `KodiIOS.AutoPick.Queued`). When Elementum returns nothing, `provider_fallback_hooks.season_fallback` does the same via the Deck picker.

**After the queue (all ours, unchanged by this work).** `debrid_drive.step` (service loop): AllDebrid `start_magnet` → `poll_fetching` (AllDebrid fetches uncached torrents on its servers) →
copy each video to Drive in bounded chunks with `driveupload` (resume, checksum before phone copy is deleted, `upload_pace`) → naming/placement (`folders`, `rehome`, `download_for`) →
`prepare_downloads` makes one indexed MP4 in the same Drive file → Library status pages (`library_*`, `transfer_*`).

## 2. Target flow

Download (movie/episode/season/pack) → **`own_pipeline.find` → `check` → `rank`** (the same functions Stream uses; AllDebrid cache check, source memory, season quality memory) → the **same compact
quality card** (`stream_quality`) with a Download wording, or Auto select when the owner has it on → a **selected candidate** `{hash, name, quality, size, season/episode…}` → one shared function
**`download_queue.queue_candidate(...)`** (extracted from `elementum_cloud.route`, containing: mode question, uploads-paused question, `existing_url`, `held_for_choice`, `download_for`,
`debrid_drive.queue`, the "no X version" notice) → unchanged `debrid_drive.step` → Drive. Elementum's `route()` becomes a thin caller of the same function, so both entry paths behave identically
until Elementum is deleted. Nothing about uploading changes.

For a season: `own_pipeline` finds per-episode candidates and packs with `source_match` (episode numbers, absolute anime numbers, packs); `season_sheet` (existing card) shows availability by quality;
queueing reuses `debrid_drive.queue` per episode and keeps `order_season`, `drop_duplicates`, `repick_packs`.

## 3. Gap table: what Elementum gives today vs what we have vs what is missing

| Thing | Elementum today | Own pipeline today | Missing |
|---|---|---|---|
| Search | Burst scrapers | `independent_sites.search_all` (~20 sites, Providers page) | nothing for movies/episodes; check pack search for seasons |
| Cached check | none (we ask AllDebrid after) | `own_pipeline.check` | – |
| Picker | Elementum's list / season card | `stream_quality` card + `season_sheet` | Download wording and Download-and-watch choice on the card (mockup needed if the card changes) |
| Season/episode mapping | Elementum + our `download_for` | `source_match`, `own_pipeline.request_from_params` (anime kind, absolute numbers) | pack → episode file mapping on AllDebrid side is already in `debrid_drive` (`pack_root`, `episode_name`); verify with a test using a real pack's file list as a fixture |
| Queue / progress / cancel / retry | `debrid_drive`, `transfer_control`, Library status | same (ours) | nothing |
| Uncached torrents | AllDebrid fetches them | `own_pipeline.resolve` has a "preparing" state for Stream (120 s) | for Download there is no wait: queue it and let `poll_fetching` show "Preparing on AllDebrid"; **cleanup of leftover magnets after the upload check is flagged unproven** (see risks) |
| No debrid account | peer engine (`direct_stream`, VPN prompt) | `Result.NO_SERVICE` | decision: AllDebrid required (see audit §6.3) |
| Add-on settings (paths) | `completed_movies_path`, etc. | – | none needed: nothing writes to phone media storage |
| Startup/service | Elementum service + engine thread | – | removal reduces start-up work |
| Notifications | via `notices` | same | – |

## 4. Smallest safe sequence (each step shippable and testable alone)

1. **Extract** `download_queue.queue_candidate` from `elementum_cloud.route` with **no behaviour change**. `test_elementum_cloud.py` stays green and is the regression net. (Host tests.)
2. **`own_download.py`** (Kodi-free, doubles injected like `own_pipeline`): `find/check/rank` → choose (card or auto) → `queue_candidate`. For one movie and one episode only. Behind a switch
   `own_downloads` (Settings, default **off**); on, `download.py` calls it instead of `download_follow`. Elementum route still exists. Unit tests: ranking parity with Stream, wrong-episode rejection
   (never "S01E01 under Movies", never copy twice), no-service result, cancel, nothing logged but counts and class names.
3. **Season / pack / episode mapping** through `own_download` and `season_sheet` (reuse `season_sources.aired/availability/pick_quality/pending_episodes` logic; replace only the
   `request(...)` calls that talk to Elementum). Tests with fixtures of real release names including anime.
4. **Progress, cancel, retry** need no new UI: they already show in Library status/activity. Add tests that a cancelled own download leaves no AllDebrid magnet and no Drive stub.
5. **Uncached + magnet cleanup**: queue shows "Preparing on AllDebrid"; after upload-check (size + checksum) delete the AllDebrid magnet (`alldebrid` delete endpoint) **only** after Drive confirms;
   failed or cancelled jobs delete theirs too. This is the currently unproven item: needs a unit test with an API double and an owner phone check.
6. **Owner phone test** (numbered list, after a build the owner approves). Then flip the switch default to **on**.
7. **Removal chain** (Task C, owner approval each): delete `elementum_cloud` interception → `elementum_download`/`elementum_engine`/`direct_stream`/`lan_relay` peer parts → framework → add-on, Burst, build patch,
   CI fetch → docs/tests. Also `provider_fallback_hooks`, `umbrella_picker` (from the Umbrella audit) can go once steps 2-3 replace `download_follow`/`season_fallback`.

Do not touch in this work: `driveupload`, `prepare_downloads`, `upload_pace` internals; the Sports branch.

## 5. Engineering rules (from the hand-over, restated)

Fail closed; never delete a phone copy before Drive shows the same size and checksum; never overwrite a Drive file; resumable; **no URLs, tokens, magnet hashes or Drive ids in logs** (provider names, counts, timings,
exception class names only, like the `Kodi iOS own:` lines). No new work at app start, no polling loops (`test_polling_loops.py`), no new always-on threads; I will compare startup log lines and thread counts
before/after. Match the indentation of each file. Keep `test_elementum_cloud`, `test_debrid_drive*`, `test_download*` green until the old route is removed on purpose. Any new owner-visible state needs a mockup
and approval first (`docs/design/APPLE-UI-POLICY.md`, `.claude/skills/kodi-ios-ui`): step 2 reuses the quality card with different wording, which I would mock first.

## 6. Risks and unknowns (honest)

| Risk | How I would test | Needs phone? |
|---|---|---|
| Release-name matching picks the wrong episode or a pack for one episode | fixtures of real names (incl. anime absolute numbers), parity with `source_match` | no |
| AllDebrid fetch of an uncached torrent can be slow or stall | API double for states; real behaviour only on the phone | **yes** |
| Magnet leftovers on AllDebrid after upload-check (flagged unproven earlier) | double asserts delete after checksum, and on cancel/fail | delete itself: **yes** |
| Own search finds fewer sources than Elementum+Burst for some titles | compare counts on the same titles (container network differs from the phone: Kick4ss answered here and 403'd on the phone) | **yes** |
| Download-and-watch ordering and the "Paused for playback" mark | existing tests plus a new one for the shared function | **yes** |
| The two paths drift while both exist | shared `queue_candidate` + one parity test | no |
| Peer-to-peer users lose the VPN/peer route | owner decision on option A | – |
| The `gifted-tesla` branch edits `sports_*` while we may remove Crew/Loop there | do non-Sports parts first | – |

## 7. Questions for the owner (recommended default first)

1. **Peer route:** when no AllDebrid account is signed in, show "Sign in to AllDebrid" and stop (recommended), or keep peers? Peers cannot exist without Elementum's engine.
2. **Card wording:** reuse the quality card for Download with the button text "Download" and a "Download and watch" option? I will mock it before any code (recommended), or keep Elementum's two-question dialog for now.
3. **Umbrella in the IPA:** OK to drop it from the build now (about −25 MB, first start no longer deletes it)? I recommend yes, as the first small PR step.
4. **Sports Crew/Loop code:** wait for the `gifted-tesla` Sports branch to merge before removing it (recommended), or ask me to coordinate with it now.
5. **DEC wording** (see `docs/DECISIONS.md` DEC-103, marked proposed): confirm that removing Elementum supersedes "Elementum primary / phone-local engine" (DEC-017/018/021).
