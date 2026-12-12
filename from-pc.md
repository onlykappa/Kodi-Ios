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