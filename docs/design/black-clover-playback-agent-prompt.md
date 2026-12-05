# Agent prompt: version pick fails to play, backup list shows bytes as GB

Investigate and fix (or instrument, where the cause is unknown) a playback regression seen on the owner's iPhone, build 1037, Black Clover S02E09 through Umbrella. Read `AGENTS.md`, `ROADMAP.md`, `docs/PROGRESS.md`, `docs/ISSUES.md`, `docs/DECISIONS.md` first. Evidence below comes from two owner logs (not in Git; the owner can re-upload): one at info level, one at debug level.

## What the logs show (facts)
1. Pick flow: the version list opens (`Choose a version: ... kept 18`), the owner picks the top row (`1.72 GB · AllDebrid, Torrentio, unchecked · BEST MATCH`), Umbrella's `source_progress` window opens, then it closes about 20.6 s later (12:25:54.7 to 12:26:15.3).
2. In that window nothing is logged. The same Umbrella script thread then logs `provider fallback: provider=local status=search count=0`, then `status=ready count=28`, then opens a second "Choose a version" list (`kept 28`).
3. At debug level there is no `VideoPlayer`, no fullscreen video window, no OnPlayBackStarted/Stopped/Error line at all. The player never started. So "the video loads, then closes" is the resolving screen ending without a stream, not a stream that opened and died.
4. Why the pick failed is NOT in the log. Candidate causes (unproven): AllDebrid links marked `unchecked` (not confirmed cached) stalling then timing out; a timeout constant in `provider_fallback.py` (`RESOLVE_SECONDS = 15`, `PROVIDER_SECONDS = 12`, `TOTAL_SECONDS = 60`); a failure inside the code that resolves the picked row. The build says `source_ref: claude/torbox-debrid`, so check what that branch changed in the pick/resolve path.
5. Confirmed bug, separate from (4): rows from the `local` backup search show byte counts as gigabytes, e.g. `704328499.20 GB`, `425260482.56 GB`, `12884901888.00 GB`; the "Pick a quality" sheet shows the same ("from 704328499.20 GB"). Cause: `independent_search.py:36` stores sizes in bytes (`UNITS = {'kb': 1<<10, 'mb': 1<<20, 'gb': 1<<30, ...}`), `provider_fallback.picker_items` passes `c['size']` straight to `umbrella_picker.label` (line 38 formats `%.2f GB`), and the deck expects GB. Knock-on: `deck_picker.too_heavy` (`HEAVY_GB = 40`) marks every backup row `MAY STUTTER` and sorts them last, and `BEST MATCH` / "Fits your connection" disappear. `scripts/test_independent_search.py:37` asserts `size > 2e9`, which bakes in the bytes behaviour.
6. Noise, not causes: iOS suspended Kodi for about 9.5 minutes in the first log (JSONRPC accept errors, Elementum restart), TMDb Helper `players` directory errors, "Control ... can't focus", AllDebrid "URLError" for the Elementum list.

## Do
1. **Fix the unit bug.** Convert bytes to GB where backup rows are built (`provider_fallback.picker_items`, or `normalize`; decide where it is least surprising and say why). Keep `independent_search` byte-accurate if other code depends on it (check `torrent_hash` and `cast_cache` users). Update `test_independent_search.py` and add a test that a 1.72 GiB local candidate reads `1.72 GB` in the deck row and is not `MAY STUTTER`.
2. **Add logging so the next run names the cause.** One info-level line per pick: provider, row quality/size, `debrid` and cache state (`cached` / `unchecked`), seconds spent, and the outcome (`resolved`, `timeout`, `error:<ExceptionType>`, `no_link`, `fallback_started`). Also log when the 20 s window ends and why the fallback was entered. Never log URLs, tokens, magnet hashes or Drive IDs (only provider names, counts, timings and exception class names). Add a test that the lines exist and contain no URL.
3. **Do not guess the root cause.** If the logging shows the pick times out because the row is `unchecked`, propose (do not silently ship) a change: prefer cached rows for the BEST MATCH badge, or show "may take a while to prepare". Owner approval first for any behaviour change.
4. Look at what `claude/torbox-debrid` changed in the pick/resolve path and say whether it plausibly caused the regression (compare with an older build that played). Report, do not revert.

## Verify
- Run the tests that touch these modules (`scripts/test_deck_picker.py`, `test_independent_search.py`, provider fallback tests) and `python3 -B scripts/check_project.py` (22 failures from preserved archives are normal).
- If the desktop rig can show the deck, check the backup sheet reads sane sizes; label evidence honestly (test / desktop rig / device). Nothing here is proven on the iPhone until the owner reruns it.
- Log the failure in `docs/ISSUES.md` (root cause, fix, retest, regression protection) and add a `docs/PROGRESS.md` entry.

## Ask the owner to run next (after a build with the new logging)
Settings, System, Logging, enable debug logging. Play Black Clover S02E09, pick the top version, wait for the resolving screen to close, then upload `kodi.log`. The new pick line says exactly why it failed.

## Rules
Branch from `main`, push, but do not open a PR, merge, release or build an IPA without the owner's explicit approval. Keep logs, tokens and IDs out of Git.
