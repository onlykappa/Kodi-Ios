# Agent prompt: sports streams section of the game page

Implement the approved redesign of the streams section on the Sports game page in this repository.

## Read first (in this order)
1. `AGENTS.md`, `ROADMAP.md`, `docs/PROGRESS.md`, `docs/ISSUES.md`, `docs/DECISIONS.md`.
2. `docs/design/APPLE-UI-POLICY.md` and the skills it routes to (UI work is mandatory reading).
3. The approved mockup: `docs/design/sports-streams-mockups.html` (open it, five frames, label: mockup).
4. Current code: `migration/bundled-bootstrap/resources/lib/sports_game_page.py` (`_sources`) and `sports_game.py` (`model()` and its states). Reuse existing helpers and tokens in `portrait.py` and `pages.py`; do not add variants.

## What to build (only the streams section; scoreboard, tabs and odds stay as they are)
- **Rows, no grey boxes:** quality title (e.g. `1080p`, small green `HD` for 720p and above), under it `6.1 Mb/s · 214 watching`, and a slim round play button on the right (about 34 pt, 1 pt outline, small triangle). Hairline separators. No language and no source names (not The Loop, not The Crew).
- **Speed bars (option A):** three small bars before the Mb/s number. Green three bars at 4 Mb/s or more, yellow two bars at 2 to under 4, red one bar under 2. Colour is never the only cue. Put the thresholds in one named constant.
- **Big button is the star:**
  - Loading pill ("Finding a good stream", spinner, not pressable) until a stream of 2 Mb/s or more is ready.
  - Then it turns into the white **Play** capsule with a line under it: `1080p · 6.1 Mb/s · 214 watching`. If a better stream appears later it switches to it until pressed.
  - After 20 seconds with nothing at 2 Mb/s or more, it becomes white **Play anyway** with an orange `Slow` note under it.
  - Nothing found at all: message "No streams yet" and one **Check again** button.
- **List states:** ready (bars shown), checking (dim title, `Checking…`, small spinner in the play-button slot), not reached yet (soft placeholder lines). Bars appear only after a real speed is measured. Show the best 3 rows and a `Show N more` link. Header `Sources` with a right-hand count (`2 ready · 3 checking`, then `5 found`) and a thin blue progress bar while searching.
- Round play button on a row plays that stream. The filled white round button marks the stream the big Play uses.

## Data rules (do not invent numbers)
Find where speed (Mb/s) and watch count come from. If a source cannot provide one, leave that part out of its row; never show a made-up value, and show no bars without a measured speed. Say plainly in your report what is and is not measurable.

## Constraints from the owner
- No text cut off with "…" (use wrapped text boxes).
- Mockups were approved; follow them. If you must deviate, say so and update the mockup first.
- Test in the desktop Kodi rig (`python3 -B scripts/kodi_rig.py`), every state above, and look at the screenshots. Label evidence honestly: mockup / desktop Kodi rig / device. Nothing about the iPhone is proven by the rig.
- Add or extend tests (`scripts/test_*.py`), log any failure in `docs/ISSUES.md` (root cause, fix, retest), add a `docs/PROGRESS.md` entry.
- Run `python3 -B scripts/check_project.py` (22 failures from preserved archives are normal) and `python3 -B scripts/check_ui_guidance.py`.
- Branch from `main`, push, but do **not** open a PR, merge, release or build an IPA without the owner's explicit approval. Rig screenshots with artwork never go into Git.
