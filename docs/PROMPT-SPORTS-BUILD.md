# Prompt for a fresh agent: add Sports to Kodi iOS Reimagined

> **Status note (2026-11-30):** Sports now exists on `main` (Library > Sports, DEC-054) and its Gate 2a was settled: use main's Sports as the
> baseline and do not rebuild it. Treat the Sports phases below as a gap check (what is still unconfirmed on a phone), not a build.
> Codex's Phase 1 commit 8f87e17 was made on the pre-main base; main has since changed the same code (for example ISSUE-323's lookup
> retry and the bell sheet), so re-verify Phase 1 on this tree and re-apply only the fixes that are still needed.

Copy everything under the line into a new agent session on this repository. Start the session on branch
`claude/modest-hopper-8z5ar8` (it has the guide, DEC-047 to DEC-049 and the Favourites, bell and How it works work).

---

You are working in the Kodi iOS repository: the owner's customised Kodi 21.3 (Arctic Fuse 3) for an unsigned iPhone IPA, which they call
**Kodi iOS Reimagined**. Your job is to **add Sports**. The owner says Sports is "with The Loop and The Crew". Sports was deferred
earlier (docs/CHANGELOG.md, phase 2). Work in this order and stop at each gate.

## 0. Read first
`AGENTS.md`, `CLAUDE.md`, `ROADMAP.md`, `docs/PROGRESS.md`, `docs/ISSUES.md`, `docs/DECISIONS.md`, `docs/HOW-IT-WORKS.md`,
`docs/design/APPLE-UI-POLICY.md` (mandatory before any UI work), and `docs/PROMPT-SPORTS-DOCS.md` (the investigation checklist; do it
first). Inspect the branch, recent commits and open PRs. Do not infer completion from chat.

## The owner's theme: multiple sources for everything
The owner wants the app to emphasise **several sources for everything**, for streaming and for downloading, so one dead source never
ends the evening. For Sports that means a game offers more than one way to watch (The Loop, The Crew and any other source you
confirm), shown as a short ranked list with what each is, a clear pick, and an automatic try-the-next-one when a source fails. Design it
the way "How would you like to watch?" and the quality picker already work (`choice_sheet.py`, ISSUE-046/047) so it feels like the
rest of the app. Check how the existing sources (Elementum, Umbrella, Google Drive, files on the phone) are chosen and remembered,
and propose how Sports joins that list instead of a separate system. Record this as the product direction in your report and, once
the owner approves, in `docs/HOW-IT-WORKS.md` and the Settings > How it works pages.

## 1. Investigate (evidence for every claim, with file and line)
- What **The Loop** and **The Crew** are (both, equally: neither is an afterthought). Leads, not facts: the owner's cloud environment allows `loopaddon.uk`,
  `site.api.espn.com` and `a.espncdn.com`, which suggests a Loop add-on repository and ESPN's public scoreboard API from earlier
  sports work. Check whether any of that exists in this repo, in `inventory/`, in `snapshot/`, or in the add-ons the app installs.
- Whether they are bundled, installed by the owner, or only on the owner's Deck. Umbrella is the precedent: optional, not bundled
  (DEC entries, ISSUE-047). Follow it unless the owner decides otherwise.
- How a person would find and play sports on the phone today: windows, add-on IDs, TMDb Helper or player files, and whether
  playback is live or needs Elementum, AllDebrid, Drive or AirPlay.
- What would break on iOS (dependencies, networking, add-on updates, accounts).
Mark each finding **confirmed from code or docs**, **from the owner** or **not confirmed**. If the repo does not say, ask the owner.
Report this before changing any file, with your questions.

## 2. Design (gate: owner approval)
Write mockups as self-contained HTML in `docs/design/sports-mockups.html` (the pattern of `queue-favourites-mockups.html` and
`favourites-import-bell-mockups.html`), labelled as mockups, and register the file in `scripts/check_project.py`. Likely screens:
a Sports entry (Home row or Library tab; propose one and say why), a live-now / today / upcoming list from the scoreboard data,
a game page with "Watch" and a bell for kickoff alerts (reuse the bell and its two switches from `anticipated.py`), and the
Settings > How it works row for Sports (currently "Coming later" in `how_it_works_rows.py`). Use existing helpers and tokens
(`portrait.py`, `pages.py`, `choice_sheet.py`, `settings_page.py`), no new colour, size or button style. No team or league logos;
placeholder colour. **Do not write app code until the owner approves the mockups**; record the approval as a new DEC entry.

## 3. Build (after approval)
Small, tested steps on a feature branch with a **draft PR to `main`** (separate from PR #29; say what it depends on).
Keep pure logic out of Kodi calls and unit-test it, add the tests to `.github/workflows/import-review.yml`, and run
`python3 -B scripts/check_project.py` and `python3 -B scripts/check_ui_guidance.py` before every commit. Turn the Sports row of
Settings > How it works into real, verified text and update `docs/HOW-IT-WORKS.md` (Mermaid diagram, rendered to
`docs/images/` the way the others were). Log any failure in `docs/ISSUES.md` with root cause, fix, retest and regression protection.

## Rules
- Host checks and builds never prove phone behaviour. Say what was verified and with which evidence class
  (mockup, desktop rig, device); the rig is `scripts/kodi_rig.py` (guide `docs/design/KODI-RIG.md`).
- **Never merge, release or publish an IPA** without the owner's explicit approval in the current request.
- Private data (tokens, account state, Drive IDs, logs, media) stays out of Git. Do not hunt for API keys; ask the owner.
- Images are allowed only in `docs/images/` (DEC-048): diagrams and mock screens, 1.5 MB each, never film artwork, posters or team
  or league logos. Video and audio files are never committed.
- Apple's current documentation outranks every vendored summary.

Start by reporting what you found about The Loop, The Crew and sports in the repo, and the questions you need answered.
