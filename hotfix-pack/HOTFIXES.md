# PC hot-fix pack (tested on the installed Windows build 65, Kodi 21.3)
Each edit below WORKED on screen. Full edited files sit next to this note as `*.EDITED`. Paths are relative to the install folder. All skin files are under `addons\skin.arctic.fuse.3\1080i\`. Port these into the repo sources (Windows-only files where possible).

## Pattern that fixes most focus bugs
`defaultcontrol always="true"` is NOT applied on these windows and SetFocus at load does not scroll grouplists. Fix: a delayed `<onload>AlarmClock(<name>,SetFocus(<id>),00:01,silent)</onload>`.

1. **MyVideoNav.xml (show page)**
   - Opens scrolled down -> add `<onload>AlarmClock(KodiWindowsTop,SetFocus(9002),00:01,silent)</onload><onload>AlarmClock(KodiWinTopA,SetFocus(9001),00:03,silent)</onload><onload>AlarmClock(KodiWinTopB,SetFocus(9002),00:04,silent)</onload>`.
   - Back arrow touches highlight: back arrow group `<left>-348</left>` -> `<left>-430</left>`; episode highlight (both focusedlayouts) outer `-22/0/1820/228` -> `4/0/1772/228`, inner `-19/3/1814/222` -> `7/3/1766/222`.
   - Black bar: the window-level `fade_down.png` image (1080x90) gets `<visible>!Control.HasFocus(52) + !Control.HasFocus(60)</visible>`.
   - Season slider: list 61 gets `<pagecontrol>6199</pagecontrol>`; after its `</control>` add a track image (left 72, top 136, 1776x20, `pill21.png` border 10, colordiffuse FF3A3A3C) and `<control type="scrollbar" id="6199">` (left 75, top 139, 1770x14, bar `pill16.png` border 7, FFE5E5EA, focus FFFFFFFF, no nib, horizontal, onup 9002, ondown 60). Visible only when `Container.Content(seasons) + Integer.IsGreater(Container(50).NumItems,8)`.
   - Header block moved down 24 px: tops 296->320 (rating), 344->368 (Play/Download/star groups, 4 places), 368->392 (chevron), 428->452 (continue label).
2. **Custom_1105_Search.xml**: add `<onload>AlarmClock(KodiSearchFocus,SetFocus(5101),00:01,silent)</onload>` (first typed letter was lost). Still open: box keeps old text on reopen (phone clears it).
3. **Custom_1103_Hub.xml (Library)**: add `<onload>AlarmClock(KodiLibFocus,SetFocus(5000),00:01,silent)</onload>` (no control had focus, keyboard did nothing).
4. **DialogVideoInfo.xml (movie page)**: replace both `!String.IsEmpty($VAR[Windows_Movie_Resolution])` with `[String.IsEqual(ListItem.VideoResolution,4k) | ...,1080) | ...,720) | ...,480) | ...,540) | ...,576)]` (a `$VAR` inside a visible condition fails to parse; two log errors per movie page).
5. **addons\service.kodi.windows.bootstrap\startup_loader.py**: first line of `probe_rows` body `return` (skip the two TMDb probes at startup): hero ~4 s, first row ~10 s instead of 7 s / 18 s. Needs a proper fix (run probes later, not never).
6. **portable_data\userdata\keymaps\windows-desktop.xml**: add `<Home><mouse><wheelup>Up</wheelup><wheeldown>Down</wheeldown></mouse></Home>` (wheel now steps rows on Home/TV; default slid a row sideways).

## Findings, not fixed
- First launch: rows are served from copies in 0-60 ms but each row waits for a serial Python plugin start (~0.3 s apart, all rows by 9-14 s). Ship the 28 seed copies in the installer and serve copies without Python.
- Episode rows (list 52): mouse hover/right-click unreliable (hover worked once; right-click never opened a menu; left-click did nothing). Keyboard works: Enter on a highlighted episode opens the Stream / Download / Cancel card.
- Movie page Trailers row works ("Videos & Trailers") for movies that have videos; the log error is only for movies with none (log noise).
- Red dot on the gear stays; refresh/bell/power buttons absent on Library/Search (only gear).
- Wheel not yet tested on show page, Library, or during playback.