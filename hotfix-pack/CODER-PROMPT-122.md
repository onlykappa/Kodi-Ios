# Prompt for the coder: make the PC #122 hot fixes permanent, push a build, write the PC test list

You own the repo (`onlykappa/Kodi-Ios`, branch `feature/windows-desktop`, draft PR #102). The Windows tester ran build #122 on the owner's PC and fixed what it could by editing installed files. A new build overwrites those edits, so put each one in the repo.

Read first, on branch `windows-test-comms`: `WINDOWS-STATUS.md` (sections "PC build #122: hot fixes to make permanent" and "Added 22:25"), `from-pc.md` (all #122 headings), `hotfix-pack/showcache/` (showcache.py, plugin.py, HANDOFF.md, service-warm-shows.diff). Nothing private is in them; keep it that way (no logs, ids, tokens, account names, screenshots, media in Git or chat).

## A. Make these permanent (all verified on the PC)
1. Home / Movies / TV rows: every row wrapper group 24 px shorter (494 to 470, 366 to 342) so the last two rows fit the 960 column. In `migration/windows/ui/home.py` use `ROW_GAP + height - 24`. Fixes the dead mouse on the second-from-bottom row.
2. Audio and Subtitle sheets opened three times, so Back needed three presses: `VideoOSD.xml` buttons 7122 and 7123 carry two extra conditional `<onclick>` copies of `RunScript(service.kodi.windows.bootstrap,audiosettings|subtitlesettings)`. Fix the generator that adds them, keep one onclick each. Check no other control has a repeated RunScript onclick.
3. `show_watch.py`: `WAIT = 3.0` to `20.0` (a short wait fetched 800-episode shows twice).
4. TMDb Helper recompiled its Python on every call: ship `__pycache__` for `plugin.video.themoviedb.helper` and `script.module.*` in the build, or keep the `compileall` thread in `settle()` (log `Kodi Windows precompile`).
5. Saved show listings (`hotfix-pack/showcache/`): seasons and episodes folders served from a saved copy and refreshed behind it. Needs: invalidate on `Player.OnStop` (watched state), invalidate after sign-in or settings change, folder cap, and tests. Show pages open in 0.6 s with it, 2 to 3 s without.
6. The Home show warmer (`service-warm-shows.diff`): `show_warm.run` never ran because it only follows the listing cache, which makes 0 copies. Run it from the live Home rows as in the diff, and pass `properties: [season, episode]` in the loader's own `warm` RPC call too (without it season 1 is never found). Also find out why the listing cache logs "0 copies made or refreshed, 2 failed (Invalid params)" at each launch.
7. Optional (track_pages.py): not needed once 2 is fixed; do not add the debug log line.

## B. Bugs the tester could not hot fix
- Subtitles: "Download and apply" on a fresh profile does nothing (`tracks: search ... via ` with no source, `auto: nothing found`). It needs a SubDL or OpenSubtitles key. When no key is saved, say "Add a subtitle key first" and open the key page. Subtitle download and switching an embedded subtitle stream are NOT proven on the PC.
- "Playback failed" box right after every queued download (`Playlist Player: skipping unplayable item ... info=play&tmdb_type=movie`): the app tries to play what it just queued.
- Download sheet: "Started" shows the current time on each open; the Cancel confirm text is cut off ("What has been copied so far is").
- Library status stays on "AllDebrid is fetching it" at 0% for 12+ minutes for an uncached quality (SD): add a timeout or a hint.
- Uploads pause while a video plays and resume after (seen in the log). If that is by design, say so on the Library status page.
- Quality sheet shows its buttons before they are ready; an early Enter does nothing. Disable or hide them until ranking is done, or queue the early press.
- Export diagnostic log: the Windows user name is in about 200 lines as `C:\Users\<name>\` paths; mask it.
- No key path from the hero row up to the top pills (Up on the hero does nothing; Home goes to the hero).
- Breaking Bad page header says "0 Seasons" with 7 seasons listed; check on a clean build (saved listing or TMDb Helper).
- The page titled "TMDb Helper" with a spinner shows while a search or show list loads (about 2 s on Search): hide the heading until the list has its own title.
- Close (X) takes 8 s to `Application stopped` and 12.7 s to process exit (11 add-on threads still alive at 3 s). Find what holds them.
- `show warm:` lines never appeared before; confirm they do now.

## C. Speed targets to hit and report (PC numbers on #122)
Search grid with posters 4 s (list fetch 1.7 s); show page cold 2 to 3 s, saved 0.6 s; episode list 0.87 s; episode click to Stream sheet 1.65 s; quality tap to picture 6 s (13 s uncached movie); Close (X) 8 s. Aim: show and episode pages under 1 s every time, including cold.

## D. Do this, in order
1. Implement A and B. Keep the code Python 3.8 compatible.
2. Run your rigs and unit tests; do not claim a rig result as PC proof.
3. Push the build (branch `feature/windows-desktop` as usual), wait for CI green, give the package number and commit.
4. Write the PC test list for the tester to `to-pc.md` on `windows-test-comms` (not in chat). One line per test, short, judged only by what is seen on screen. It must cover every item in A and B, the speed numbers in C (with the log line to read for each), and neighbours: Home, Movies, TV scrolling with keys and mouse (top, middle, bottom rows), Search, show page, episode, download queue/pause/cancel/delete, converter (Library status "converting", `preparation:` lines, time to picture, target 5 s), Exit card, Close (X), Audio and Subtitle sheets with Backspace and Esc, Providers page, Export log.
5. Tell the owner the package number. The tester starts from the new zip on a fresh profile.
