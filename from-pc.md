# From the PC: HOT-EDIT RESULTS (build 65 installed, skin file edited in place)

File for all four: `addons\skin.arctic.fuse.3\1080i\MyVideoNav.xml` (one long line). Tested on the Law and Order SVU show page, mouse click from the TV tab. Backup of the original kept outside the install.

## 1. WORKS: show page opens at the top (title, Play, Download, star, season chips visible)
Why it failed: focus already lands on 9002 (Play) but the grouplist 9900 does not scroll up for a SetFocus made at load. It DOES scroll when focus moves INTO the grouplist from outside (back arrow 9001 then Down to 9002 does it by hand). onfocus hooks on lists 52/60 never fired. AlarmClock at 1 s alone (what build 65 has) is too early and only logs "Control 9002 ... can't focus".
```
old: <onload>AlarmClock(KodiWindowsTop,SetFocus(9002),00:01,silent)</onload>
new: <onload>AlarmClock(KodiWindowsTop,SetFocus(9002),00:01,silent)</onload><onload>AlarmClock(KodiWinTopA,SetFocus(9001),00:03,silent)</onload><onload>AlarmClock(KodiWinTopB,SetFocus(9002),00:04,silent)</onload>
```
On screen: page shows episodes first, at about 4 s jumps up to the full header. A shorter delay may work once the folder is loaded earlier (not tried below 3 s).

## 2. WORKS: back arrow no longer touches the episode box
```
old: <left>-348</left><top>16</top><width>108</width><height>108</height>   (group around button 9001)
new: <left>-430</left><top>16</top><width>108</width><height>108</height>
```

## 3. WORKS: episode row grey highlight tighter (starts at the left margin, ends at the right margin), in BOTH list focusedlayouts (50/60 and 52)
```
old: <left>-22</left><top>0</top><width>1820</width><height>228</height>
new: <left>4</left><top>0</top><width>1772</width><height>228</height>
old: <left>-19</left><top>3</top><width>1814</width><height>222</height>
new: <left>7</left><top>3</top><width>1766</width><height>222</height>
```

## 4. WORKS: black bar over the first episode row is gone
It was the window-level top fade image (1080 x 90) drawn on top of the rows.
```
old: <control type="image"><left>0</left><top>0</top><width>1080</width><height>90</height><texture colordiffuse="FFFFFFFF">special://skin/extras/portrait/fade_down.png</texture></control>
new: same control with <visible>!Control.HasFocus(52) + !Control.HasFocus(60)</visible> added before </control>
```

## Tried, did not work
- SetFocus(9002) from an onfocus on lists 52/60 (never fired, no effect).
- Hiding the 4 header art images while the list has focus (did nothing about the black bar).
- 1 s delayed SetFocus(9002), and SetFocus(9001) plus Action(Down) from onfocus (never fired).

## Not yet done
TV page empty about 3 to 16 s after Back from a show page; Search first letter lost.

---
# UPDATE 2 (hot-edit, same build 65)

## 5. WORKS: first launch much faster: hero 7 s, full first poster row by about 10 s (was hero 7 s, titles 13 s, posters done 18 s)
Cause: `probe_rows` in `startup_loader.py` runs two synchronous TMDb Helper reads at start-up (log: "rows probe ... 5 items in 6.5s" and "... in 3.2s", 17:32:40 to 17:32:44) exactly while the first poster row is filling in; they compete with the rows' own TMDb Helper work. With them skipped the row is complete 4 to 8 s sooner (same machine, same warm profile, 28 copies). Rest of the launch unchanged: win_check 1.7 s, "22 rows served from copies" about 8 s after the first log line.
File: `addons\service.kodi.windows.bootstrap\startup_loader.py`
```
old: (first body line of probe_rows, right after its docstring)
     for path in ('plugin://plugin.video.themoviedb.helper/?info=discover&tmdb_type=movie&sort_by=popularity.desc',
new: return    # skip the two TMDb probes at start-up
     for path in ('plugin://plugin.video.themoviedb.helper/?info=discover&tmdb_type=movie&sort_by=popularity.desc',
```
(Better: keep the probes but run them 30 s after start, or only when Home is empty.)

## (b) Back from a show page to TV: the empty page is NOT there on this launch
Back from the show page showed the TV page again in under 1 second, with the focus rim on the poster I had clicked (Law and Order). The slow empty page I logged before happened only on the FIRST run after the install: opening the show then logged "Unloaded skin" (skin reload 1.2 s after the click: the one-time includes build). This launch there was no skin reload on opening the show (only the one at start-up). So (b) is the first-run includes build; building them before Home is first shown (install or first start) should fix the first run too.

## Still open
Search first letter lost; wheel (TV page, row stepping); Library rows get no keyboard focus; Trailers row (themoviedb.helper videos list errors).

---
# UPDATE 3 (hot-edit)

## 6. WORKS: Search box no longer loses the first typed letter
Before: opening Search (mouse click on the tab or keyboard) and typing "ava" gave "va". Later keys always worked, even after moving the mouse, so only the FIRST key after the page opens was swallowed (the edit control shows its focus rim already, so defaultcontrol alone is not enough).
File: `addons\skin.arctic.fuse.3\1080i\Custom_1105_Search.xml`
```
old: <onload>ClearProperty(Portrait.Title,home)</onload>
new: <onload>ClearProperty(Portrait.Title,home)</onload><onload>AlarmClock(KodiSearchFocus,SetFocus(5101),00:01,silent)</onload>
```
On screen: "ava" typed right after opening gives "ava"; leave and reopen, type "xyz": all three kept (the box keeps its old text, that is separate: the field is not cleared on reopen).
Note: the search box keeps the previous text when you come back to the page; the phone page clears it, probably worth the same here.

---
# UPDATE 4 (hot-edit, owner request)

## 7. WORKS: draggable slider bar under the season chips (owner: "put a slider bar under it so people know to slide")
File: `addons\skin.arctic.fuse.3\1080i\MyVideoNav.xml`. Two changes:
```
(a) list 61 (season chips): add <pagecontrol>6199</pagecontrol> right after <orientation>horizontal</orientation>

(b) insert right after list 61's closing </control> (after its <content target="videos">...</content>):
<control type="scrollbar" id="6199"><left>72</left><top>126</top><width>1776</width><height>8</height>
 <texturesliderbackground colordiffuse="FF2C2C2E">special://skin/extras/portrait/white.png</texturesliderbackground>
 <texturesliderbar colordiffuse="FF8E8E93">special://skin/extras/portrait/white.png</texturesliderbar>
 <texturesliderbarfocus colordiffuse="FFFFFFFF">special://skin/extras/portrait/white.png</texturesliderbarfocus>
 <textureslidernib /><textureslidernibfocus /><orientation>horizontal</orientation><showonepage>false</showonepage>
 <onup>9002</onup><ondown>60</ondown>
 <visible>Container.Content(seasons) + Integer.IsGreater(Container(50).NumItems,8)</visible></control>
```
On screen: a thin grey track with a lighter thumb under the chips, only for shows with more than 8 seasons; dragging the thumb with the mouse scrolls the chips (tested: Season 1-9 to Season 12-20 on a 29-season show). It sits in the 8 px gap above the episode list, nothing moves. Do NOT use round_s.png here: with a thin height it draws a tapered sliver.