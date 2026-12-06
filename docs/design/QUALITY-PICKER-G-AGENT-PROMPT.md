# Prompt for the agent: build the compact quality picker (option G)

Copy everything below the line and paste it to the agent.

---

You are working in the Kodi iOS repo (`onlykappa/kodi-ios`). Task: replace the look of the stream quality picker with the owner-approved compact pop-up, "option G". Behaviour stays the same: one tap on a quality plays it. UI work, so follow the project rules.

## Before you start (mandatory)

1. Read `AGENTS.md`, `docs/design/APPLE-UI-POLICY.md` (all of it), then `.agents/skills/kodi-ios-ui/SKILL.md` and what the policy §3 routing table names.
2. Resume by reading `ROADMAP.md`, `docs/PROGRESS.md`, `docs/ISSUES.md`, `docs/DECISIONS.md` (especially DEC-096 and DEC-099, the current picker).
3. Work on a new branch from the latest `main`, for example `claude/quality-picker-g`. **Do not open a PR, merge, release or build/publish an IPA unless the owner says so in the current request.** Never commit secrets, logs, rig screenshots or media.

## The design (the source of truth)

Approved mockup: `docs/design/quality-picker-v2-mockups.html`. Open it in a browser (or render with Playwright) and match these boards exactly:

- **Board G** (G1 pick, G2 loading), the layout.
- **Board J** (best fit 4K, best fit 1080p) and **board K** (best fit 720p, best fit SD), every best-fit case.

The mockup is evidence class "mockup", not Kodi. Your rig screenshots are "desktop rig". Label them so, and say plainly that the phone is not proven.

What the owner approved:

- A compact **card that pops up over the current page** (the page behind stays visible, dimmed), not a full-screen page. This replaces the full-screen picture page of DEC-099 (mockup C3). Say so in a new DEC (next free number) and keep DEC-099's behaviour notes.
- Card text: title **"Tap a quality to play"**; sub line **"Best fit is highlighted"**; footer **"Always pick for me · Settings › Streaming"** (small, grey, under Cancel).
- **Four boxes in a 2 by 2 grid, in fixed places: 4K and 1080p on the top row, 720p and SD on the bottom row.** The order does NOT change with the best fit (this replaces `stream_quality.arrange`, which put the best first). Each box: the quality big (19 to 24 pt, bold), the size under it ("3.2 GB").
- **No Play button.** Tapping a box plays it.
- **Best fit** (the quality Best match would play): box has a green outline and a soft green fill, and a small green **"BEST FIT"** pill centered on the box's top edge (straddling the border, so it never touches the quality text). It works in all four boxes.
- **A quality nothing was found for** stays in its place, grey and dimmed, showing "Not found" instead of a size. Tapping it does nothing.
- **Cancel** is a full-width rounded button under the grid. On the pick card it is dark (`#1c1c1e`). On the loading card it turns **red** (red text, soft red fill).
- **Loading state (G2)** after a tap: sub line becomes **"Opening 1080p…"** (the tapped quality; the size was already shown, so a source is already known: it says Opening, never Finding). The tapped box shows a spinner next to its name and "Opening…" under it, and keeps its BEST FIT pill and green outline if it is the best fit. The other three boxes dim. The footer line goes. Cancel is red.
- MAY BUFFER (a quality too heavy for the measured connection, DEC-096) is not in the mockup. Keep the behaviour; show it as the same pill shape in the orange token (`#ff9f0a`, dark text) in the same place. Flag it in your report as "not mocked, owner has not seen it".
- The optional mockup sub lines "Slow connection: 720p starts fastest" and "Very slow connection: SD starts fastest" only appear if the existing `fit` data really says so. If it does not, use "Best fit is highlighted" everywhere. Do not invent a measurement.

Tokens (already in the project, reuse them, do not add variants): green `#30d158`, orange `#ff9f0a`, red `#ff453a`, surfaces `#1c1c1e` / `#2c2c2e`, card radius about 28 pt, box radius 16 pt, Cancel is a capsule. Boxes are about 82 pt tall, 10 pt apart. Touch targets are at least 44 pt. Text must never be cut off: test the longest real strings ("12.4 GB", "Not found", "Opening 1080p…").

## Where the code is

- `migration/bundled-bootstrap/resources/lib/stream_quality.py`: `model()` (the four cards, tags, kinds), `arrange()` (reorder: stop using it for the screen order), `props()` (fills `q.N.*` window properties; slot N must now mean the fixed order 4K, 1080p, 720p, SD, and keep a `top`/best flag for the pill), `Sheet` (the window class and tap handling). Change `BUSY_NOTE` from "Finding the best %s source…" to "Opening %s…" and keep `NOTE` in sync with the new wording (update any test that checks the old text).
- `migration/bundled-bootstrap/resources/lib/pages.py`: `stream_quality_sheet(p)` (around line 1084) generates `IOSStreamQuality.xml`. Rewrite it for the compact card. Look at how the other sheets (for example `season_quality_sheet`, `choice_sheet`) draw a dimmed overlay card, and reuse their helpers and tokens (`portrait.py`, `pages.py`). If the window currently hides the page behind it, change it so the page shows through the dim (a dialog-style window), and check how it is opened in `own_play.py` and `Sheet`.
- Tests: `scripts/test_stream_quality.py` (update the `arrange`/slot-order tests to the fixed order; add tests for each best-fit case, the not-found grey box, and the busy state), and the rig: `scripts/rig_smoke.py stream_quality_sheet stream_quality_busy` plus `scripts/rig_smoke_sheet.py`.
- Remove the full-screen fanart/clearlogo/meta line from this page only if nothing else uses them; if `props()` callers still pass `art` and `meta`, leave the arguments accepted (ignored) so nothing breaks.

## Check your work

1. Host tests: `python3 -B scripts/test_stream_quality.py`, `python3 -B scripts/test_own_pipeline.py`, then `python3 -B scripts/check_ui_guidance.py` and `python3 -B scripts/check_project.py` (must pass before committing).
2. Desktop rig (guide: `docs/design/KODI-RIG.md`): `python3 -B scripts/kodi_rig.py setup` once, then render the pick state and the busy state. Capture the **four best-fit cases** (4K, 1080p, 720p, SD best fit), a case with 4K not found, and the busy state. Look at every screenshot yourself and compare it to the mockup boards G, J and K. A passing test is not visual verification. Fix anything cut off, misaligned, or different, then re-shoot.
3. Report each screenshot as "desktop rig", next to its mockup, and state that nothing is proven on the iPhone.

## Finish

- Update `docs/DECISIONS.md` (new DEC: compact card replaces the C3 page, fixed order, best-fit pill, red Cancel on loading), `docs/PROGRESS.md`, and `docs/ISSUES.md` if anything failed along the way (never erase failures).
- Commit with clear messages and push the branch. **Stop there.** Do not open a PR, merge, or start a build. Ask the owner whether they want a test IPA.
- Final report: what changed, which tests and rig cases ran, screenshots, what is not proven (phone), and anything you were unsure about.
