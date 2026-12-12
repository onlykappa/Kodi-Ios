# Handoff: iPhone work, from the Windows agent

Written 2026-12-12. I (the Windows-edition agent) only worked on `feature/windows-desktop` (draft PR #102). Everything iPhone is yours from here.

## Rules that still apply (owner)
- Never merge, release or publish an IPA without the owner's explicit approval in the current request. The owner said: no merge to `main` until there is a great working foundation. Do not ask again about merging.
- Read `docs/design/APPLE-UI-POLICY.md` before any UI change. Run `python3 -B scripts/check_project.py` and the tests before committing. `check_project` exits 1 on a clean checkout here (16 `invalid-preserved-addon-archive`, 5 `invalid-preserved-source-archive`): not caused by new work.
- Log failures in `docs/ISSUES.md` with root cause, fix, retest. Never erase entries. Device behaviour needs the owner's iPhone evidence.
- Keep tokens, logs, Drive ids and screenshots out of Git and chat.
- Ask the owner before every push.

## What is in this branch on top of `claude/ios-details-show-page`
1. **Stream fix (shared file, phone runs it too), commit 8f4a058** (also on the Windows branch as fe803ea). `own_pipeline.py`: `UNCHECKED_SECONDS` 25 -> 8; when the chosen quality is only fetchable (`slow_fetch`) and stored rows of another quality exist, those are tried before peers. Fixes a 104 s "Opening..." hang (720p with nothing stored while stored 1080p existed). ISSUE-STREAM-1. Tests: `test_own_pipeline_edges.py` (two new). **Not proven on a phone or the PC.** Merge it with your pause/play and lag work and check that you do not clash in `own_pipeline.py`.
2. **Mockup index (docs only)**: `docs/design/mockups/` groups every mockup page by section for iPhone and Windows, with approvals taken from the repo records. Update statuses as the owner approves more.

## The iPhone show page (boards 5 and 6)
- Approved mockup: `migration/windows/mockups/show-page-approved.html` (boards 5 and 6 are the iPhone page; approved 2026-12-12).
- Code is on `claude/ios-details-show-page`: season chips instead of the dropdown, Play and Download side by side, tighter episode rows, Starring / Crew / More Like This, Favourite star and Watched eye (`portrait.py`, `item_state.py`).
- **Never rendered or compared against the board, never on an iPhone.** Next step: render with the desktop rig (`scripts/kodi_rig.py`, guide `docs/design/KODI-RIG.md`) next to boards 5 and 6, fix gaps, then ask the owner to test on the phone.

## Known iPhone-side items I did not touch
- iPhone boards 4 and 5 and the "All" search sections: not approved, shared files.
- Pause/play and lag fixes belong to you.
- Display note: a screenshot with an orange glow around the screen was Claude's computer control, not Kodi.

## Windows side, so you do not break it
Windows-only code lives in `migration/windows/**`, `scripts/windows_*` and `scripts/test_windows_*`. Shared files (`navigation.py`, `portrait.py`, `sports_*.py`, `own_pipeline.py`, `remote_media.py`) are run by both apps: tell the Windows owner session when you change one. The Windows pages are placed by `migration/windows/ui/*.py` from the shared portrait pages.
