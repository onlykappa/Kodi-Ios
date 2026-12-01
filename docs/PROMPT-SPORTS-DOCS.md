# Prompt for a fresh agent: document how Sports works (The Loop and The Crew)

Copy everything under the line into a new agent session on this repository.

---

You are working in the Kodi iOS repository (a customised Kodi 21.3 / Arctic Fuse 3 for an unsigned iPhone IPA). Your job is to find
out, **from the repository and the owner's answers only**, how Sports works in this app, and to document it. The owner says Sports
is "with The Loop and The Crew". Do not assume what those are or how they work: establish it.

## Read first (in this order)
1. `AGENTS.md`, `CLAUDE.md`, `ROADMAP.md`, `docs/PROGRESS.md`, `docs/ISSUES.md`, `docs/DECISIONS.md`. Then check the branch, recent
   commits and open PRs. Do not infer completion from chat.
2. `docs/HOW-IT-WORKS.md` (the guide you will extend; section 7 is a placeholder saying Sports is planned) and
   `docs/design/how-it-works-mockups.html` (the approved in-app page layout, where Sports is greyed "Coming later").
3. `docs/CHANGELOG.md` (phase 2: the owner approved **sports deferral**) and `inventory/` and `snapshot/` for anything named Loop or
   Crew. Search the whole repo (`grep -ri "loop\|crew\|sport"`), including `migration/` and `docs/`.
4. `docs/design/APPLE-UI-POLICY.md` before touching anything visual.

## Find out (write down evidence for each, with file paths and line numbers)
- What are **The Loop** and **The Crew**: add-ons, sources, skins, widgets, something else? Are they in the bundle, installed by the
  owner, or only in the owner's original Deck setup? Are they excluded like Umbrella (DEC entries about the exclusion)?
- How does a person find and play sports in the app today, if at all: which windows, add-on IDs, player routes, TMDb Helper or
  player files? Does it go through Elementum, AllDebrid, Google Drive, AirPlay, Play on TV?
- What works live versus from a download; what happens with live streams, schedules, replays or highlights.
- What the owner means by "sports deferral" and what it would take to un-defer it.
- Anything that would break on iOS (dependencies, networking, add-on updates, account or token needs).

## Rules you must follow
- Mark every claim **confirmed from code or docs**, **from the owner**, or **not confirmed**. Never fill a gap by guessing. If the
  repo does not say, ask the owner.
- Host checks and builds never prove phone behaviour. Say so; ask for the owner's actual iPhone evidence.
- **Never merge, release or publish an IPA** without the owner's explicit approval in the current request. Work on a feature branch
  and a draft PR to `main`.
- Private data (tokens, account state, Drive IDs, logs, media) stays out of Git. Do not copy anything private into docs or images.
- UI work needs mockups the owner approves **before** code (see `docs/DECISIONS.md` DEC-045 to DEC-047 for the pattern). Mockups are
  self-contained HTML in `docs/design/`, labelled as mockups.
- Images are allowed in `docs/images/` only (DEC-048): rendered diagrams and mock screens, 1.5 MB each at most. Never film artwork,
  posters, team or league logos, Apple fonts or marks. Use placeholder colour.
- Run `python3 -B scripts/check_project.py` and `python3 -B scripts/check_ui_guidance.py` before committing; add new test scripts to
  `.github/workflows/import-review.yml`.

## Deliver
1. A short report: what The Loop and The Crew are, how Sports works today (or that it does not), with the evidence and the open
   questions for the owner.
2. A Mermaid diagram for Sports in the same style as `docs/HOW-IT-WORKS.md` (flowchart, plain words, labels such as "if you
   installed it"), replacing the section 7 placeholder only with what is confirmed. Render it to `docs/images/how-it-works-sports.png`
   the way the other diagrams were (see the Mermaid blocks in that file).
3. If the owner wants Sports in the app: a mockup board in a new `docs/design/sports-mockups.html` for the owner to approve. Do
   not write app code before approval.
4. Update `docs/PROGRESS.md` with what you did and what is still unconfirmed. Log any failure in `docs/ISSUES.md` with root cause,
   fix, retest and regression protection.

Start by listing what you found in the repo about Loop, Crew and sports, and the questions you need answered, before changing any file.
