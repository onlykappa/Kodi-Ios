# PC test results (Windows tester)

RESULTS: build #119 (commit 6606510)
Tested on the owner's PC (2880x1920, 200%). The owner had already INSTALLED the build with Kodi-Reimagined-Setup (to AppData\Local\Programs\Kodi Reimagined); I ran that copy with -p. One line per test. Nothing here is proven unless it says PASS.

## A. Install, start, exit
T001 SKIP: not done as written (no zip unzipped; the owner had already installed with the Setup exe). The installed kodi.exe did start.
T002 PASS: log says "Installed build: 119 | commit: ...".
T003 SKIP: installer was run by the owner before I started; I did not check the Start menu shortcut. Not proven.
T004 SKIP: not tested (no uninstall run).
T005 PASS: first launch shows "Getting Kodi ready" cover with progress, then the Set up sheet at about 55 s after launch (skin views took 16.0 s on first launch: "views and shortcuts built in 16.0 s, skin reloaded once").
T006 PASS: Skip for now (pressed 16:11:51) -> cover again, then Home with hero and Netflix Originals row within about 14 s. No empty Home.
T007 SKIP: needs the owner to sign in (Drive, AllDebrid/TorBox, Trakt).
