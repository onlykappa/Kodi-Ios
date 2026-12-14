
## Build 144 retest (windows-pc-speed d3d0cc26 hot-copied: remote_media.py + runtime.py)
1. Bounce fix: Stream then quality pick: get-it page shown once, sheet then holds ring + Opening to the picture, no loader, no "Finding sources" on the get-it page. PASS (contact sheet frames).
2. Back from episodes page lands on the show page (seasons), not TMDb root; back guard log silent. PASS by RPC (episodes opened directly, so a full user path is not covered).
3. Scroll bar visible on the episodes page. Plot fade/first-unwatched and PVR guard not verified visually (no log line seen).
4. First open, 3 non-downloaded Breaking Bad episodes, driver tap to picture: 15.0 / 15.6 / 18.2 s (median 15.6, target 10: FAIL). About 4 s of that is the sources search, 4 to 5 s Kodi open of 4K debrid link.
5. Re-entry (kept opening served from disk, 25 s after the stop so the capture finished): 4.3 / 3.8 / 4.3 s tap to picture (target 5: PASS). Immediately re-opening after stop while the capture still runs: 10.5 / 19.3 / 13.1 s (capture contends).
6. No Drive downloads. Kodi stopped.
BATON: advisor
