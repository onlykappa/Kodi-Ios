# Removal audit: Umbrella, The Crew, The Loop (and Elementum)

Status: **audit only, nothing removed yet** (2026-12-06, branch `claude/new-session-4tnirp`, from `main` d4e5557 = PR #85). Evidence is from the repo and from the
build-1062 IPA (`unzip -l` of `Kodi-iOS-Customized-Touch-r10.ipa`, 536 MB, 25,498 files). Host reading only: **not proven on the phone.**

## 0. Headlines (plain words)

1. **Umbrella is still inside the IPA** (1,980 files, 24.7 MB unpacked), plus `script.module.jetextractors` (234 files, 3.3 MB). The app deletes Umbrella on the phone at the first
   start after the AllDebrid key is saved (`retired_addons.py`), so every install carries 25 MB that is thrown away. The docstring in `retired_addons.py` and `service.py:59`
   says "the IPA does not carry them": that is true for The Crew and The Loop, **not for Umbrella**. Cause: `plugin.video.umbrella` is still a package in
   `migration/provider-fallback/source-lock.json`, so `provider_addons.install` bundles it (and `scripts/build_customized_ipa.py:937 hook_umbrella` then patches it).
2. **The Crew and The Loop add-ons are not in the IPA** (no `thecrew`, `the-loop`, `looptv`, `loopguide`, `jetproxy` folders). Their code in Sports is **branch code that only runs when
   the add-on folder exists** (`sports_jet.py:375,434,462,865` test `_folder('plugin.video.thecrew')` / `the-loop`). On a phone without them Sports uses its own `sports_independent`
   route. So it is dead on phones after retirement but still large (about 2,600 lines, 8 test files).
3. **Umbrella "helper" code is not all dead.** `provider_fallback_hooks.py` (named for Umbrella, 349 lines) holds the functions that the **Download** path and the **no-service peer
   offer** call today: `download_follow`, `season_fallback`, `direct`, `_resolved`, `dispatch`. And `umbrella_picker.load()` loads the Deck picker. Those must be replaced
   (by the own download pipeline) before the files can go. This ties Task B to Task A.
4. **Another session is editing the same Sports files.** `origin/claude/gifted-tesla-2t10ow` (71 files, +4,235 lines) changes `sports_loop_router`, `sports_loop_routes`,
   `sports_loop_proxy_compat` tests and many `sports_*` modules. Removing Crew/Loop from Sports now would collide with it. Recommendation: do the non-Sports parts now; do the Sports
   Crew/Loop removal only after that branch is merged (or with its owner's agreement).
5. **Elementum adds about 56 MB to the IPA:** add-on 13.1 MB (225 files), `script.elementum.burst` 8.8 MB (567 files), `elementum.framework` binary 34.2 MB.

IPA add-on sizes (unpacked, build 1062): Umbrella 24.7 MB; jacktook 17.6 MB; prism 17.3 MB; Elementum 13.1 MB; Burst 8.8 MB; otaku + context.otaku 12.6 MB; pov 3.4 MB; jetextractors 3.3 MB;
pyamf 2.2 MB; pytz 1.0 MB; tzdata 0.5 MB; dailymotion 0.4 MB. (jacktook, prism, otaku, pov are the "backup provider" add-ons for the old fallback; see §5.)

## 1. Umbrella

Classification key: **dead** safe to delete · **live** reachable code · **migration** needed once to clean an old phone · **mention** comment/key only · **test** only.

| Item | Evidence | Class | Plan |
|---|---|---|---|
| `plugin.video.umbrella` in the IPA | `migration/provider-fallback/source-lock.json` packages list (id `plugin.video.umbrella` 6.8.02); 1,980 files in build 1062 | **live (build)** | Drop it from the lock `packages`; keep `retired_addons` cleanup. Saves 24.7 MB per install and the first-start delete. |
| `hook_umbrella` | `scripts/build_customized_ipa.py:215-238, 937` (returns `[]` if Umbrella absent) | dead once the lock drops it | Delete function and the call; `import umbrella_picker, umbrella_recovery, provider_fallback_hooks` there goes too. |
| `umbrella_picker.py` (249 lines) | imported by `source_watch.py:6`, `provider_fallback.py:314`, `provider_fallback_hooks.py:220,246,277`; `.load()` loads the Deck picker | **live** (Download fallback, "Choose a version" page) | Replace by the own pipeline's quality card (Task A). `umbrella_hook` (line 239) is dead the moment Umbrella leaves the IPA. |
| `umbrella_recovery.py` (206 lines) | imported by `remote_media.py:8`, `umbrella_picker.py:194` | **live import**, behaviour only for Umbrella-origin links | Check what `remote_media` still calls (26 Umbrella mentions are mostly comments/ISSUE notes). Replace its call with the own route's remember/recovery, delete. |
| `umbrella_ready.py` (153 lines) | only a docstring mention in `pages.py:7`; no importer | **dead** | Delete (and `pages.umbrella_ready` if present, and `source_progress.xml` if only it uses it). |
| `provider_fallback_hooks.py` (349 lines) | importers: `own_play.py:483` (peer offer), `download.py:108`, `season_sources.py:189`, `source_watch.py:6`, `umbrella_picker.py:139` | **live** | Split: keep `direct`/peer behaviour only if the peer route survives (decision pending, Task C); `download_follow`/`season_fallback` die with Task A; the `umbrella_*` functions (`umbrella_selection`, `umbrella_empty`, `install`) are dead with Umbrella. |
| `source_watch.py` | `default.py:10` PAGES list; imports `umbrella_picker` + hooks | **live page** | Find who opens `source_watch` (no skin/route caller found in `migration/bundled-bootstrap`); if nothing, delete; else point to own pipeline. |
| `debrid_token.py`, `torbox_token.py`, `torbox_account.py`, `debrid_account.py`, `alldebrid.py`, `debrid_pick.py` | `debrid_token.py:3-31` reads Umbrella's `alldebridtoken` first when `System.HasAddon(plugin.video.umbrella)`; `service.py:64-67` saves keys before retirement | **live + migration** | The "read Umbrella's setting" branch is migration-only. Keep it until `retired_addons.removed2` has had time to run on upgraders, then drop. Not before. |
| `link_warm.py`, `continue_guard.py`, `resume_cache.py`, `source_speed.py`, `slowdown.py`, `pick_trace.py`, `open_timing.py`, `work_state.py`, `subtitle_memory.py`, `thumb_strip.py`, `next_episode.py`, `tracks.py`, `cast.py`, `addon_settings.py`, `accounts*.py`, `*_signin_page.py`, `settings_page.py`, `portrait.py`, `pages.py` | grep: names/keys such as `player == 'umbrella'` (`link_warm.py:194`, `resume_cache.py:277`), `KodiIOS.UmbrellaPick` (`source_speed.py:14`), file `umbrella-opening` / `umbrella-source-speed.json` | mostly **mention**; a few **live conditions** that are false once no Umbrella link exists | Per-file pass in a later commit: remove `player == 'umbrella'` branches and the files they alone keep alive (`link_warm`, `resume_cache`, `source_speed` look Umbrella-only: confirm by import graph). Do not rename saved-data file names on phones without a migration. |
| `bootstrap.py:104-134` `umbrella_defaults`, `umbrella_notices_seen` | settings written into Umbrella | **dead** (service no longer calls them after the 2026-12-06 change) | Delete + tests. |
| `retired_addons.py` | lists `plugin.video.umbrella` etc.; marker `retired_addons.removed2` | **migration** | Keep. Recommend deleting after a few releases, once nobody can still be on a build that has Umbrella. |
| `migration/umbrella/source-lock.json`, `scripts/fetch_umbrella.py`, `tests: test_fetch_umbrella, test_umbrella_bundled, test_umbrella_recovery, test_umbrella_early_exit` | CI step list `import-review.yml:319,320,402,426` | **dead after the lock change** | Delete with the files they test, same commit, and remove from the CI list. |
| `migration/addon-preserve/` (manifest + 17 Git-LFS pointer zips, 76 KB in Git; real files in LFS) | `manifest.json` header: archives of add-ons the phone has beyond the IPA | **dead** for Umbrella, Loop, Jet and their helper modules | Delete those entries and their LFS objects; check `docs/ADDON-BACKUP-GAPS.md` and `check_project.py` allowlists. |
| Docs / history (`docs/PROGRESS.md`, `ISSUES.md`, `DECISIONS.md`, `ADDON-BACKUP-GAPS.md`, reports) | many | **history** | Keep as written; add a "superseded by DEC-103" line only. |

## 2. The Crew

| Item | Evidence | Class | Plan |
|---|---|---|---|
| Add-on | not in the IPA; in `retired_addons.RETIRED` | **migration** | Keep retirement. |
| `sports_crew_routes.py` (699), `sports_crew_context.py` (96) | imported by `sports_native_routes.py:2`, `sports_jet.py:435,454,886,1088`; only runs if `_folder('plugin.video.thecrew')` | **live code, dead on phone** | Remove after `gifted-tesla` merges. Remove the branches in `sports_jet`, `sports_native_routes`, `sports_source_probe`, `sports_game`. |
| Tests | `test_sports_crew_routes.py` (+ parts of `test_sports_jet`, `test_sports_loop_router`) | test | Delete with code; keep tests of the independent route. |
| Sports behaviour | `sports_jet.py:375-376` falls back to `sports_independent` when Crew/Loop folders are absent | **replacement exists** | Verify on the rig (Sports pages) and with the owner's open complaint about missing team logos before and after. |

## 3. The Loop (The Loop, Loop Guide, Loop TV, JetProxy, Dailymotion, JetExtractors)

| Item | Evidence | Class | Plan |
|---|---|---|---|
| Add-ons `the-loop`, `looptv`, `loopguide`, `jetproxy` | not in the IPA; `retired_addons.RETIRED` | **migration** | Keep retirement. |
| `sports_loop_routes.py` (128), `sports_loop_router.py` (347), `sports_loop_proxy_compat.py` (35) | imported by `sports_crew_routes`, `sports_native_routes`, `sports_jet.py:463,801,846,897,981,995,1080`, `sports_game.py:659,674,694`, `sports_source_probe.py:121` | **live code, dead on phone** | Same as Crew (after `gifted-tesla`). `sports_loop_router.native_route` accepts only `TheCrewRoute`/`TheLoopRoute`. |
| **`script.module.jetextractors`** | In the IPA (3.3 MB). `sports_source_probe.py:91-95` imports `jetextractors.models.JetLink` (`JetLink.from_dict`); `sports_loop_routes.py:44`, `sports_loop_proxy_compat.py:26`; `retired_addons.py:17` says it is "NOT listed: Sports code still imports its link model" | **the one real live Loop-family dependency** | Replace the `JetLink` use with a small own class (the independent route already has `sports_independent.Link`), then drop the package from the lock and add it to `LEFTOVERS`. `sports_jet.py` mentions JetExtractors 21 times: needs its own commit. |
| Companion modules `go`, `pyamf`, `pytz`, `tzdata`, `tzlocal`, `defusedxml`, `pyjsparser`, `backports.zoneinfo`, `dailymotion_com` | in the lock only for Jet/Loop; IPA shows pyamf 2.2 MB, pytz 1.0 MB, tzdata 0.5 MB, dailymotion 0.4 MB | **dead after Jet goes** | Check each for another importer (`grep -r`) before dropping (pytz/tzdata/tzlocal may serve Umbrella/others). |
| `migration/loop-addons/source-lock.json`, `test_loop_addons_lock.py`, `test_stream_loop.py` | | dead / test | Delete with the above. |
| Hidden dependency risk | `own_sources.py`, `own_proxy.py` import `sports_independent` (live Sports); `dns_override.py`, `host_check.py`, `busy_watchdog.py`, `source_health.py`, `settings_page.py`, `notices.py` mention Loop/Crew | **mention vs depend not yet separated** | Do the import-graph pass (below) before each delete. |

## 4. Proving "nothing depends on it" (the method I will use per step)

1. Build an import graph of `migration/bundled-bootstrap` (AST, includes string imports like `__import__`, `importlib`, PAGES lists in `default.py`, skin XML `RunScript` targets).
2. A module is deleted only when (a) it has no importer, or (b) its importers are deleted in the same commit.
3. After each commit: focused tests, `test_bundle_syntax.py`, `test_service_start_order.py`, then the broad CI list; rig smoke for the pages touched.
4. Final: `grep -rIl -i umbrella|the-loop|thecrew|looptv|loopguide|jetproxy|jetextractors` over code (not docs/history) with every remaining hit explained here.
5. Measure before/after: IPA size and file count, bundled add-on list, startup log lines on the rig. (Baseline above: **536 MB, 25,498 files, 1,980 + 234 files of Umbrella/Jet.**)

## 5. Not asked, but found

- `plugin.video.jacktook` (17.6 MB), `prism`, `otaku`, `pov` + `magneto` are the **backup provider add-ons** of the older fallback (`provider_adapters/jacktook.py`, `provider_fallback_worker.py`, `independent_sites.py`
  imports `provider_fallback`). With the own pipeline they may be removable too, but `independent_*` and `debrid_drive.py:473,518` still import `provider_fallback`. Out of scope until the owner says so; flagged as the next biggest size win after Umbrella.
- Rig noise: the Elementum add-on's repository service hits GitHub rate limits inside the rig; it disappears with Elementum.

## 6. Elementum (audit now, removal only after the new download path is proven on the phone)

### 6.1 Where the add-on lives
- IPA: `plugin.video.elementum` 13.1 MB, `script.elementum.burst` 8.8 MB, `Frameworks/elementum.framework/elementum` 34.2 MB.
- Build: `scripts/build_customized_ipa.py` `ELEMENTUM_IOS` (:285), `ELEMENTUM_PATCHES` (:388), `ELEMENTUM_CLOUD` (:464), `add_elementum` (:738), `elementum` argument threaded through `prepare`/`build` (:906, :1012); `scripts/fetch_elementum_inputs.py`, `scripts/source_elementum_offline.py`, `migration/elementum-ios/` (`build-ios-engine.sh`, `probe-build.sh`, `source-lock.json`); CI `import-review.yml:20,23,77,80,520`.
- Code (behaviour): `elementum_download.py` (download entry points, `follow` talks to the engine on 127.0.0.1), `elementum_cloud.py` (intercept; calls `debrid_drive.queue` at line 193), `elementum_engine.py`, `direct_stream.py` (peer fallback), `lan_relay.py`, `backup_playback.py`, `cast.py`, `download.py`, `season_sources.py`, `provider_fallback*.py`, `episode_watch*.py`, `transfer_*`, `torrent_card.py`, `torrent_prompt.py`, `source_guard.py`, `pinned_addons.py`, `setup_state.py`, `skin_textures.py`, `slowdown.py`, `work_state.py`, `background*.py`.
- Probably labels/rows only (to confirm per file): `accounts*.py`, `addon_settings.py`, `addon_outdated.py`, `how_it_works_rows.py`, `notice_help.py`, `notices.py`, `notifications.py`, `navigation_menu.py`, `choose_source.py`, `providers_page.py`, `library_*`, `pages.py`, `portrait.py`, strings.po, `players/ios.elementum.json`.
- Add-on settings the app writes: `completed_movies_path` etc. (grep `retired_addons`, `setup_state`, `bootstrap`).

### 6.2 What only Elementum does today (needs a replacement or an explicit "gone")
Search UI and its picker; season/episode mapping; the peer-to-peer engine (no debrid account); its own queue UI. Everything after "a torrent was chosen" is already ours (`debrid_drive`, `driveupload`, `prepare_downloads`).

### 6.3 Peer-to-peer route
`own_play.py:480-487` shows "A VPN is needed to stream without a streaming service" and offers peers through the Elementum engine (`provider_fallback_hooks.direct`). Without Elementum there is no engine.
Options: **(A, recommended) AllDebrid required**: the notice says "Sign in to AllDebrid to stream"; simplest, removes the VPN prompt, `direct_stream`, `elementum_engine`, `lan_relay` peer parts. (B) keep a different peer engine: large new work, not recommended. **Owner to confirm A.**

### 6.4 Removal order (not started; waits for the owner's approval and a phone test of the new Download)
new path default → delete `elementum_cloud` interception → delete download entry points that talk to the engine → delete engine, `direct_stream`, framework → delete add-on, Burst and the build patch/CI fetch → tests/docs. Each step supersedes DEC-017/018/021 in a DEC with the owner's quote; expected effect: about **−56 MB** IPA, fewer start-up services, no rig rate-limit noise.

## 7. Proposed commit sequence for removal (small, each green)

1. Drop Umbrella from the lock + `hook_umbrella` + `fetch_umbrella` + its 4 tests + `addon-preserve` Umbrella entries (build can prove 24.7 MB gone). Needs the replacements below first for any *live* import.
2. Delete dead modules: `umbrella_ready`, `umbrella_hook`/`umbrella_defaults`/`umbrella_notices_seen`.
3. Replace `provider_fallback_hooks`/`umbrella_picker` users with the own pipeline (**this is Task A step c-d**), then delete them and `umbrella_recovery`.
4. Umbrella-only helpers (`link_warm`, `resume_cache`, `source_speed`, …) after the import-graph pass.
5. Sports Crew/Loop + JetExtractors replacement: **after `gifted-tesla` is merged** (or agreed with its owner).
6. Docs/inventory/`check_project.py` allowlists and report files.
