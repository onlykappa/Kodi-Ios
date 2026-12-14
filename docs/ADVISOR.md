# Advisor handoff (Windows team)

Start here when the Advisor session is restarted. Short, plain, numbered reports are what the owner wants.

## Team (cloud sessions; ids change on restart, ask the owner)
- Advisor: reviews, approves builds, makes mockups, runs the desktop rigs. Locked to the owner's trusted devices.
- Coder: works in `feature/windows-desktop`, cannot message the Advisor (trusted-device lock). It ends its turn with "REPORT FOR ADVISOR:" and "BATON: advisor"; the Advisor reads its session itself.
- Tester: runs on the owner's PC (bridge session), can message the Advisor. Uses Bedroom (2) only for AirPlay.

## Rules from the owner
- One agent works at a time. Order: tester, coder, advisor (review, approve build), tester.
- Builds only when the Advisor or the owner approves. Never merge, release or publish without the owner.
- Windows first, iOS after. Windows evidence comes from the owner's PC; rigs and mockups are not proof.
- Keep the owner's sign-in data when installing a new build until the owner says fresh.
- Efficiency: one script per test, grep logs instead of re-reading, three tries per idea, short reports, restart an agent whose context passes about 250k to 500k tokens.

## Review checklist for a coder report
1. Fetch, fast-forward `/root/rigs/win-src`, delete `__pycache__`, run `test_windows_*`, `test_sports_*`, `test_drive_proxy.py`, `check_project.py` (21 known `invalid-preserved` errors), `check_ui_guidance.py`.
2. Shared files (`migration/bundled-bootstrap/**`) must be guarded by `os.name == 'nt'` or be phone-safe; flag the rest.
3. UI changes: render on the Windows rig and compare with the approved mockup.
4. Dispatch the build with `gh api` on `windows-package.yml`; hand it to the tester.

## Open findings (2026-12-14)
- Seek: the TV answers 200 to `/scrub`, `setProperty currentTime`, `PUT /setProperty`, re-send with start position, and three `setRate` variants, and does not move. The owner's phone can seek the same TV, so a different message is needed.
- Opening speed: the Windows Drive proxy starts without the disk cache and filler the phone uses (`runtime.py` `proxy()`). Fix is Windows-only.
- Play on TV works only from the player's corner button. Chooser order changes between scans.
