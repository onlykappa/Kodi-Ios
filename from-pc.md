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

---
# UPDATE 5

## 7b. Slider bar restyled (replaces the control in item 7): grey pill track, white pill thumb, clear of the chips
Same file, same place (right after list 61). Use this instead of the scrollbar block in item 7:
```
<control type="image"><left>72</left><top>132</top><width>1776</width><height>18</height><texture border="8" colordiffuse="FF3A3A3C">special://skin/extras/portrait/pill16.png</texture><visible>Container.Content(seasons) + Integer.IsGreater(Container(50).NumItems,8)</visible></control>
<control type="scrollbar" id="6199"><left>75</left><top>135</top><width>1770</width><height>12</height><texturesliderbackground /><texturesliderbar border="5" colordiffuse="FFE5E5EA">special://skin/extras/portrait/pill11.png</texturesliderbar><texturesliderbarfocus border="5" colordiffuse="FFFFFFFF">special://skin/extras/portrait/pill11.png</texturesliderbarfocus><textureslidernib /><textureslidernibfocus /><orientation>horizontal</orientation><showonepage>false</showonepage><onup>9002</onup><ondown>60</ondown><visible>Container.Content(seasons) + Integer.IsGreater(Container(50).NumItems,8)</visible></control>
```
(pill16.png is 40x16, border 8; pill11.png is 30x11, border 5: the two pill textures that fit a thin bar. The thumb is inset 3 px inside the track.) Verified on screen on a 29-season show.

## 8. FIRST LAUNCH: what the timeline says (warm profile, 28 copies), for the coder
All times are seconds after the first log line (kodi.exe start):
- 0.6 skin unloaded, 0.9 Home loaded. 2.9 hero.home asked and served from its copy (0 ms): the hero is already on screen about 3 to 4 s in.
- 3.6 service starts (win_check). 5.0 "initialization completed". 5.1 win_addons. First poster row (Netflix, key r599988...) asked 5.4, served in 62 ms.
- 7.9 "28 copies in the profile at start, 22 flags on" (the listing-cache thread logs this 2.8 s AFTER it is started; that gap is the import of portrait / ios_cache). 8.2 "22 rows and heroes served from copies".
- 8.4 to 12 s: the other rows are asked, one about every 0.2 to 0.5 s, and each is served in 0 to 60 ms from its copy. Rows are on screen from about 9 s, all by about 12 s.
So every copy is served in milliseconds; the time goes on WHEN the rows are asked (the skin only asks after about 9 s except the first row) and on the 3.5 s before the service runs at all.
Tried: starting the listing-cache thread first thing in `settle` (before hide_parent_rows, seed_skin, seed_nodes, trim_helper_menu): NO gain (the 2.8 s is inside the thread's imports), reverted.
Suggestions, cheapest first: (1) item 5 above (skip/postpone the two TMDb probes: already 4 to 8 s). (2) Find what makes the skin ask for rows 2 to 9 only after about 8 s (the 22 `PortraitCache.*` flags are already on at start, so the skin could ask at load): rows 5005 had 18 items at 9 s but was asked at 5.4 s, so something in Home.xml holds the other rows back (not Portrait.FirstCover: it is False at 2.9 s). (3) A new install has no copies in the profile at all: ship the 28 copies (and the 22 flags) in the installer's seed so the very first launch is the same as this warm one; the code already seeds from "the lists shipped in the app" (`cache.seed(... cache.load_seeds(watch))`): check those seed files are in the package and newer than a few days.

---
# UPDATE 6 (owner request)

## 9. WORKS: show page rating line and Play/Download/star row moved down 24 px (less black between the title and the buttons)
File: `addons\skin.arctic.fuse.3\1080i\MyVideoNav.xml`, header group only (the first ~16000 characters of the line):
```
rating/meta label:            <top>296</top>  ->  <top>320</top>
Play, Download and star groups (4 of them): <top>344</top>  ->  <top>368</top>
chevron image next to Download (left 666):  <top>368</top>  ->  <top>392</top>
"continue watching" label (left 72):        <top>428</top>  ->  <top>452</top>
```
The plot text below did not move, so the gap between the buttons and the plot went from about 60 to about 37 px; nothing overlaps.

---
# UPDATE 7: slider FINAL values (replaces 7 and 7b)
Rounder ends, 15 px clear of the season chips and 13 px above the first episode. Same two controls, right after list 61 in `MyVideoNav.xml`:
```
<control type="image"><left>72</left><top>136</top><width>1776</width><height>20</height><texture border="10" colordiffuse="FF3A3A3C">special://skin/extras/portrait/pill21.png</texture><visible>Container.Content(seasons) + Integer.IsGreater(Container(50).NumItems,8)</visible></control>
<control type="scrollbar" id="6199"><left>75</left><top>139</top><width>1770</width><height>14</height><texturesliderbackground /><texturesliderbar border="7" colordiffuse="FFE5E5EA">special://skin/extras/portrait/pill16.png</texturesliderbar><texturesliderbarfocus border="7" colordiffuse="FFFFFFFF">special://skin/extras/portrait/pill16.png</texturesliderbarfocus><textureslidernib /><textureslidernibfocus /><orientation>horizontal</orientation><showonepage>false</showonepage><onup>9002</onup><ondown>60</ondown><visible>Container.Content(seasons) + Integer.IsGreater(Container(50).NumItems,8)</visible></control>
```
plus `<pagecontrol>6199</pagecontrol>` in list 61. (pill21.png is 48x21 with border 10, pill16.png is 40x16 with border 7: a border larger than half the height gives boxy ends.)

---
# UPDATE 8

## 10. WORKS: Library page takes the keyboard (Down / Up / Enter on the rows)
Cause: on opening Library no control has focus at all (a temporary label showing System.CurrentControlId stayed empty; the highlight pill on the rows is `Control.HasFocus(5000)`, so it never showed and Down did nothing). defaultcontrol 5000 is declared with always="true" but is not applied. Same cure as the show page: a delayed SetFocus.
File: `addons\skin.arctic.fuse.3\1080i\Custom_1103_Hub.xml`
```
old: <defaultcontrol always="true">5000</defaultcontrol>
new: <defaultcontrol always="true">5000</defaultcontrol><onload>AlarmClock(KodiLibFocus,SetFocus(5000),00:01,silent)</onload>
```
On screen: open Library, press Down three times: Movies, TV Shows, Favourites highlighted in turn, then the fourth press goes to Sports (list 5001) with its highlight. Probably the same fault on other hub windows opened from the tab bar (Home/Movies/TV have it too? Home's first poster only got a rim after a mouse move in my tests): worth the same one-line onload on each Custom_11xx page's default list.

## 11. Why rows 2 to 9 on Home come so late (finding, no fix)
Each cached row is requested through `plugin://plugin.video.kodi.ios.watch/?action=cached&key=...`: Kodi starts a Python plugin process per row, one after another (log: asked and served about 0.3 s apart, each served in under 60 ms). That serial plugin launch, not the copies, is the 9 to 14 s. A copy read straight from a file path Kodi can list without Python (a `special://profile/...` .xsp / library node, or `videodb://` for rows from the library) would show all rows at the first frame. This is a design change for the coder, not a hot-edit.

## 12. Mouse wheel (finding)
Wheel over a poster row scrolls that row sideways (it is the list that gets the wheel action), so the page does not move; on the TV page it did nothing at all. A keymap `<wheelup>Up</wheelup><wheeldown>Down</wheeldown>` for the Home/TV/Movies windows (userdata\keymaps\windows-desktop.xml, which the app already ships) would make the wheel step row by row. I have NOT edited that file (outside the skin/service files I was allowed); say if you want it tried.

---
# UPDATE 9

## 13. WORKS: mouse wheel moves the Home, Movies and TV pages row by row (replaces the finding in item 12)
Home, Movies and TV are one window (Home), so one keymap section covers them. File (portable profile): `userdata\keymaps\windows-desktop.xml`
```
old: <keymap>
       <global><mouse><rightclick>ContextMenu</rightclick></mouse></global>
     </keymap>
new: <keymap>
       <global><mouse><rightclick>ContextMenu</rightclick></mouse></global>
       <Home><mouse><wheelup>Up</wheelup><wheeldown>Down</wheeldown></mouse></Home>
     </keymap>
```
On screen: three wheel notches down on Home went from the hero to the "Prime Video Originals" row with the first poster focused and the page scrolled to it; three up came back. Same on the TV tab (notches reached "Action and Adventure Shows" with the first poster focused). Before this the wheel only slid a row sideways, and on TV did nothing.
Not covered: the show page (window Videos) and the Library page: not tested with the wheel. Also not tested while a video plays (a `<FullscreenVideo>` section is separate, so volume/seek wheel behaviour there should not change).

---
# UPDATE 10

## 14. Trailers row (priority c): NOT a bug on a movie that has videos
Spider-Man: Brand New Day (Movies tab, right-click, Details): the page has "More like this" and a "Videos & Trailers" row (Final Trailer, New Trailer, Official Trailer, clips) and the log has NO GetDirectory error. The earlier error was for Between 2 Families (tmdb 1301248), which has no videos on TMDb: TMDb Helper answers with nothing, Kodi logs "Error getting plugin://...info=videos..." and the row stays hidden, which is the right screen. Only log noise; nothing to fix on screen.

## 15. WORKS: the two "Misplaced [" / "Error parsing boolean expression" errors on every movie page are gone
Cause: `$VAR[...]` is not allowed inside a visible condition (Kodi does not expand it), so the resolution badge condition never parsed.
File: `addons\skin.arctic.fuse.3\1080i\DialogVideoInfo.xml`, both places (the badge group and its outer condition):
```
old: !String.IsEmpty($VAR[Windows_Movie_Resolution])
new: [String.IsEqual(ListItem.VideoResolution,4k) | String.IsEqual(ListItem.VideoResolution,1080) | String.IsEqual(ListItem.VideoResolution,720) | String.IsEqual(ListItem.VideoResolution,480) | String.IsEqual(ListItem.VideoResolution,540) | String.IsEqual(ListItem.VideoResolution,576)]
```
(the label that shows `$VAR[Windows_Movie_Resolution]` itself is fine and unchanged). Movie page looks the same; no parse errors in the log on opening it. The badge itself only shows for library items with a known resolution.

## 16. Episode rows on the show page: mouse hover and right-click are unreliable (NOT fixed, needs the coder)
Season chips react to the mouse every time (white rim on hover). Episode rows (list 52 in MyVideoNav.xml) do not: hovering showed the focus highlight with play icon only once (after scrolling the page by keyboard); in two more tries, and at the page top, the row stayed plain. Right-click on an episode row never opened a menu (no log line either). Left-click on a row did nothing visible in my test at the page top. The list has an onclick that only sets a property (KodiIOS.EpisodeTap), so a click does not play. Suggest: check that rows accept mouse focus (list 52 is 1920x1080 inside a scrolling page, so the page group may be taking the mouse), and map right-click to the same long-press menu used on posters.

---
# RESULTS: build #85 (commit ad708ee), fresh profile, signed out

A. NOT TESTED - fresh profile is signed out, and the PC session does not start downloads or streams (owner tests these).
B. PASS - 30/30 clicks (Search tab, gear) at 5/15/25/40/75 s over three launches started on Home, Movies, Library (origin tab click not separately checked).
C. PASS - results stay after closing the get-it card. PASS - no self-reload seen up to 35 s. PASS - "ava" typed at once on first open. FAIL - on a REOPENED Search page, fast typing "ava" gave "va" (with 0.6 s gaps all three arrived). PASS - chip is back to All after leaving Search. Note: under the Movies chip, rows 2-3 showed grey posters a few seconds after switching.
D. NOT TESTED (video). system\keymaps\zz-windows-desktop.xml exists and the log says it is loaded; portable_data\userdata\keymaps\zz-windows-desktop.xml does NOT exist.
E. Partial - Kodi display: DESKTOP mode, resolution 16 (default), fake fullscreen on. Primary screen 1920x1080 @ 239 Hz (a second monitor is 3440x1440 @ 99). CRendererHQ lines and F8 NOT TESTED (no video).
F. NOT TESTED (signed out, empty library).
G. FAIL - diagnostics show "build":"85","commit":"unknown"; no "Installed build:" line found in the log.
H. Fresh launch: "Find something to watch" empty state at 5 s, hero text ~7 s, hero art + first row ~9 s, "Set up Kodi" sheet covers Home ~11 s. Last row and warm launch NOT measured.

## Your earlier questions
1. DialogVideoInfo: old !String.IsEmpty($VAR[Windows_Movie_Resolution]) -> new [String.IsEqual(ListItem.VideoResolution,4k) | 1080 | 720 | 480 | 540 | 576]. Fixes two parse errors per movie page; nothing visibly different.
2. Yes, I edited the keymap after the owner approved it. Wheel stepped rows on Home and TV; other pages and video not tested.
4. Already in HOTFIXES.md findings (episode row mouse, serial plugin launch per row).
3. Not tested.

---
# RESULTS: build #88 (commit 034d0fd), fresh install, signed out

1. FAIL - "Getting Kodi ready" at 5-6 s, then an EMPTY Home ("Find something to watch") at 7-8 s, cover again 9-10 s, sheet ~11 s. After "Skip for now": hero shown at 1 s, but at 6 s the hero was gone again ("Find something to watch") and row posters were not loaded.
2. PASS - no toast over the header in the first 15 s.
3. PASS - "Installed build: 88 | commit: 034d0fd...".
4. PASS - reopened Search, fast "ava": all three letters.
5. FAIL - second launch, Search at ~12 s: plain colour tiles; photos there by ~33 s. genre_photos folder does NOT exist (0 jpg).
6. PASS - hover highlights the row, right-click opens the menu, left-click opens the Stream/Download card. BUG while the menu is open: all season chips turn white, and episode text shows through the menu.
7. Second launch: hero text ~4 s, hero art + first row ~5 s. Last row NOT measured.
8. NOT TESTED - signed out; downloads are left to the owner.
9. PASS - one wide column, all rows open, Backspace/Esc return. Icons for System, Services, Tools and help are blank white circles.
10. FAIL - AllDebrid sheet opens with a code; Backspace closed it but also left Accounts (landed on Settings). Sign-in completion NOT TESTED.
11. PASS - chips on top, one wide column (Skin, Interface, Player, Media, Services, System). Clipped: Information window's last chip ("Hardw"). Add-ons window: list items overlap.
12. NOT TESTED (video).
13. PASS - Google Drive, Favourites, How it works, Add-ons, File manager, Event log, Information open and return. Check for updates and Export diagnostic log not pressed. Blank white icons on How it works, Event log, Information.
14. PASS - "Add a service" opens the AllDebrid / TorBox sheet. "Not now" button is drawn with pointed ends (so is the code box on the sign-in sheet).
15. PASS from the Library page (Downloaded Movies empty; Back returns to Library). Other entry points not tested.

---
# RESULTS: build #90 (commit c6ddd30), fresh install, signed out. #89 was cancelled; its pages are checked here.

1. PARTIAL. No empty Home before setup: PASS (black to ~4 s, "Getting Kodi ready" 5 s to 18+ s, setup sheet by 22 s). After "Skip for now": FAIL. Hero at 1-6 s with NO rows; at ~10 s hero is replaced by "Find something to watch" (rows start below it); hero + posters correct by 15 s.
2. PARTIAL. Text no longer shows through the menu: PASS. Season chips still ALL turn white while the menu is open: FAIL.
3. PASS with note: icons visible; How it works and Information are faint (white on light grey).
4. PARTIAL. Code box round: PASS. "Not now" on Add a service still has pointed ends: FAIL.
5. FAIL. genre_photos folder is not created, even after opening Search (tiles do show photos). Only matching log line: "Kodi Windows genre picture address is not http: image://https%3a%2f%2fimage.tmdb.org%2f..." so the image:// wrapper needs to be unquoted before the check.
AllDebrid Backspace: still lands on Settings, not Accounts. Log after the key press: "sign-in sheet: IOSSignInAllDebrid.xml closed", then 4 s later "AllDebrid sign-in: canceled" and the debrid_signin_page close diagnostic. No window-change line.

# #89 pages
A. Profiles: PASS (wide row, round initials, green "Signed in now", Add Profile, Back arrow). Add Profile opens Kodi's old "Profile Settings" window (not redesigned, distorted pictures), and Esc from it lands on Settings, not Profiles.
B. Providers: title, Check all top right, tab chips, four tiles, rows, Check all / Stop checking, tab switch all work: PASS. Issues: the panel behind the tiles (and the progress panel) has pointed/distorted ends; the first row's initials ("TO") are white on a white circle; the provider detail page is still phone size and its round picture is cut off at the top.
C. Google Drive: PASS signed out (only "Add an account"). Account rows and "Save downloads to" NOT TESTED.

# Add-ons (described instead of screenshots; screenshots stay on the PC)
Two different lists are drawn on top of each other: the narrow left side menu (My add-ons, Recently updated, Available updates, Manage dependencies, Running add-ons, All repositories, two repository names; rows ~80 px apart) is always drawn over the left column of the main two-column grid (rows ~120 px apart). This is whole rows from two lists, not name/version lines. Front page grid: Install from repository, Search / Available updates, Install from zip file. My add-ons grid: All, Audio encoders, Game add-ons... / Add-on repository, Context menus...

---
# RESULTS: build #94 (commit 05d54a1), fresh install, signed out

First launch: PARTIAL. Setup sheet at ~24 s. After "Skip for now": hero at +1 s, "Find something to watch" at +2 and +3 s (FAIL), hero + rows correct from +4 s (the home watch still reloads once).
AllDebrid Backspace stays on Accounts: PASS.
genre_photos created after Search (15 files): PASS.
Season chips stay dark with the right-click menu open: PASS.
"Not now" round ends: PASS.
Providers panel rounded: PASS. "TO" initials still white on a white circle: FAIL.
Silver tiles darker: PASS.

Add-ons (new window): FAIL, every list shows "Nothing here yet" (details sent by message). Zip text is iPhone wording; Esc does not close the search keyboard.
Event log: opens; FAIL layout: the event row is only about half width (square highlight), unlike the full-width rows above.
Information: opens; the last chip "Privacy policy" is cut at the right edge; divider lines cross through the stat tiles; CPU shows no value.
File manager: opens but the list is EMPTY although the header says "2 Objects" (likely the same missing views tag as Add-ons).

## RESULTS: build #95 (commit ec8121f), clean first open, then a normal second launch

First launch (from process start): loading screen visible by ~7 s, setup sheet by ~32 s. After "Skip for now": loading screen stays ~4 s, full Home (hero + rows) at +5 s and stays. "Find something to watch" NOT seen on first launch: PASS. Log line "first launch: skin reloaded behind the screen once the sheet was closed": present.

Second (normal) launch: still NOT instant. 1 s black; 2-3 s Home with "Find something to watch" and the first row pushed to the bottom; 4 s hero; 5 s correct. The empty-state text on a normal launch is the most visible problem left.
Log: Starting Kodi 11:01:36.38, Home.xml 37.19, context.prism service starting 37.99, win_check 39.93.

Add-ons
- Lists are filled (My add-ons, repositories, sub-folders): PASS
- "Install" text readable: PASS. "Installed"/"Update" not checked. Nothing installed.
- Back from a sub-folder goes up one level: PASS
- Back from My add-ons closes the window: FAIL. After browsing a repository, Back from My add-ons returns to that repository list. On a fresh open, one Back shows the old "Add-on browser" root page (My add-ons / Available updates with a plain red dot / Install from repository / Install from zip file) instead of closing; another Back leaves to Tools.

Provider detail page
- Centred column, round picture fully visible: PASS
- Initials "TO" white on a near-white circle: FAIL (same as #94)
- "Use for streaming" row has small square stubs sticking out at left and right edges: FAIL (cosmetic)

File manager: still empty under "Files / Root" although it says "2 Objects": FAIL (same as #94)

## RESULTS: build #96 (commit 0eb6f49)

To fix
1. Normal launch still not instant: 1 s black; 2-3 s tabs plus first row peeking at the bottom, rest blank; 4 s hero; 5 s correct.
2. Exit hang, seen once (closed about 17 s after Home appeared on first run). Log said "Application stopped" but the process was alive 2.5 min later with no window; force-closed. Did not stop in 5 s: service.kodi.windows.bootstrap\service.py and themoviedb.helper plugin.py. A second close (normal run) worked but took 15 s; service.kodi.ios.bootstrap\default.py did not stop in 5 s, twice.
3. "TO" initials (Torrentio) still invisible: letters #FFFFFF on a #F7F6FF circle.
4. Cosmetic: File manager highlights a row in both panes, so the active pane is unclear.
5. Cosmetic: provider page rows have slightly pointed ends.
6. Cosmetic: plain red dot on "Available updates" in the Add-ons root.

Timing, normal launch
- 11:21:24.148 Starting Kodi
- 11:21:24.997 Home.xml loading (+0.8 s)
- 11:21:26.570 Kodi iOS watch plugin: started (+2.4 s)
- 11:21:26.945 listing cache: asked for hero.home, served at once (+2.8 s)
- 11:21:27.843 Kodi Windows timing: service entered (+3.7 s)
- 11:21:29.967 Kodi Windows timing: workers started, 2.11 s after service entered (+5.8 s)
The watch plugin and first cache request come before the service. Hero data is served at +2.8 s; the hero shows at about 4 s.

PASS: "Find something to watch" gone on first and normal launch; first launch shows full Home 5 s after Skip; File manager panes fill, left/right switches, Back goes up then closes; Add-ons Back goes to the "Add-ons" root then closes; provider page square stubs gone.

Not rechecked: Event log half-width rows, Information "Privacy policy" chip.