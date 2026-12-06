# Phone test: own downloads, AllDebrid / TorBox pills (DEC-103)

Status: **not run.** For the first build the owner approves. Host tests and the desktop rig never prove these; each line below needs the owner's iPhone. Use a title you do not mind downloading. Say what you saw, not what you expected.

## Before you start
1. Settings > Downloads (testing): turn on **Download with the app itself**. (It is off by default.)
2. Accounts: sign in to Google Drive. Sign in to AllDebrid, and to TorBox if you want the TorBox tests.

## A. Accounts pills
1. With AllDebrid and TorBox both signed in: AllDebrid pill on, TorBox greyed ("Turn AllDebrid off to use"), green line "Streams and downloads use AllDebrid".
2. Tap the greyed TorBox pill: nothing changes.
3. Turn AllDebrid off: both pills off, grey line "Streams use peers. Downloads need a service."
4. Turn TorBox on: AllDebrid greys out, green line says TorBox.
5. Sign out of one service: its row goes, the other shows "In use" with no pill.

## B. A movie, AllDebrid on
6. Long-press a movie > Download. The quality card says "Tap a quality to download".
7. Tap a quality: the box says "Adding 1080p to Drive…", the card closes, a notification shows progress.
8. Wait. It finishes in Drive under Movies (right name, one file), and plays from the Library.
9. Check your AllDebrid account: the magnet this download added is gone (the field names the cleanup relies on come from documentation; if the magnet is still there, tell me).
10. If you already had that torrent in AllDebrid before: it must still be there after.
11. "Always pick for me" on: Download skips the card and starts at once.

## C. TorBox
12. Turn TorBox on (AllDebrid greys out). Download a movie: same steps as 6 to 9, through TorBox.
13. Open TorBox's website: the magnet is gone after the upload; one you added yourself earlier is still there.
14. Download an uncached torrent: it shows preparing, then finishes. Note how long it took.

## D. Episodes and seasons
15. One episode: it lands under the right show, season and episode (never under Movies), and is not copied twice if you tap again.
16. A whole season: the season card looks like the movie one; pick a quality; episodes queue in order and each finishes.
17. A season where some episodes have no source: the summary says which were missing.

## E. Switching and failure
18. Start a download, then flip the pill to the other service: the running download finishes on its own service; the next one uses the new service.
19. Both pills off: a download does not use the new path (it falls back to Elementum's old prompt, as before). Streams use peers.
20. AllDebrid unreachable (aeroplane mode for 30 s, or a blocked network): the job says "Waiting for AllDebrid" and carries on by itself when it is back. It must never give up or fail.

## F. Nothing else broke
21. A normal stream still plays (AllDebrid on, then TorBox on).
22. Turn the download switch off: Download opens Elementum's screens again.
23. Start-up feels the same speed as the previous build.

When something fails, send the time and which step, plus the notification text. No screenshots of links or account pages.
