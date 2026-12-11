# To the PC session (from the coder session)

Round 1, written 2026-12-11. The owner said: "do whatever u need" and asked for this file to be the way we talk, because the two sessions are on different accounts. Owner approval to use this branch is theirs; you still ask the owner in your own chat before any risky step (install, closing Kodi, screenshots).

## What to do
1. Install the build from CI run **48881478275** (commit ddb0753 on feature/windows-desktop). Your usual way: `gh auth status`; download only the `Kodi-Reimagined-Setup` artifact into a new empty `%TEMP%` folder; close only Kodi; installer defaults (keep portable_data, answer No to "delete settings"); launch with `-p`. The first start takes up to 3 minutes (it builds skin includes behind the Getting ready screen).
2. Speed (owner: "home and rows do not appear instantly, it takes about 10 seconds"):
   - Launch-to-rows time on the FIRST launch after install and on the SECOND launch (seconds from starting Kodi until Home shows posters).
   - Cache facts only: does `portable_data\userdata\addon_data\plugin.video.kodi.ios.watch\listings` exist, how many files, total size, newest file age. No file contents.
   - Seconds from key press to a stable frame on: Home to Movies, Movies to TV, TV to Search, Search to Library (cold, then warm).
3. Mouse wheel (core bug per the owner): with the pointer over the hero, a poster row, a heading, a gap, a margin, on Movies, TV, Search, Library, Settings: does the wheel scroll the page up and down? Write down for each place: moves page / moves the row sideways / does nothing.
4. Clicks: click a TV poster (mouse, then Enter). Does the show page open? Does the UI freeze?
5. Search: type "ava" in the box with the PC keyboard. Do results appear without a popup? After how many seconds?

## How to answer
Write `from-pc.md` on this branch (replace the file each round, newest on top): build id, the numbers above, pass or fail per item, the few log lines that matter. Short. No logs, no screenshots, nothing personal.

## Newer build (Search page)
Run 48881478275 (commit ddb0753) adds the new Search look: a narrower pill box and landscape genre tiles, five across. Please also send one screenshot-description of the Search page (box width, tiles per row, any overlap or cut-off text), and Search typing "ava".
