# Settings redesign: where it stands and what is left (2026-11-29)

Branch `claude/settings-readability` (one pull request for all of it). Mockups (owner-approved with changes): `docs/design/settings-redesign-mockups.html`, made by `scripts/mock_settings_redesign.py`.
Evidence so far is the desktop Kodi rig and host tests; nothing here has been checked on the phone.

## Done
- **Test subtitles** (Settings > Player > Test subtitles, mockup board J): `subtitle_test.py`, `resources/lib/subtitle_style.py`, `subtitle_test_page.py` (portrait/IOSSubtitleTest.xml), `subtitle_clip.py`. Three tabs (Text, Colour, Background); numbers step with minus and plus, choices with arrows; Preview hides the panel; Apply keeps the values (Kodi has one subtitle style), Cancel restores. Tests: `scripts/test_subtitle_test.py`. Rig comparison: `scripts/rig_subtitle_compare.py` (a test with size 48, yellow, no border matched a separately played file exactly, 0 differing pixels; Cancel restored every value). Box and "Box (text)" with visible colours matched a played file with 0 differing pixels, Top + bold italic within 1 px (ISSUE-536).
- **Category pages** (mockup boards C, D, E, K): `settings_category.py` + `resources/lib/settings_catalog.py`. Section page rows open it; groups come from Kodi's `system/settings/settings.xml`, settings and values from JSON-RPC. Switch toggles in place, choices use `choice_sheet`, numbers and text use Kodi's keyboard, folders / add-ons / actions / multi-choice open Kodi's own page. Drawn in `IOSSkinList.xml` (`settings_page.skin_list_page`, now one line in a smaller text). Tests: `scripts/test_settings_catalog.py`.

## Update 2026-11-29 (late): boards E, F, J, L, M approved and built (ISSUE-542)
No Cancel or Done on add-on pages (saved as changed), checkmark pickers, number stepper sheet, add-on page with icon rows, Settings level row on section pages, group headers fixed. Items 3 and 4 below are done; 2 is done.

## Left, in this order
1. **Look**: rounded groups are done on the category, add-on and Fuse list pages; still to check: the value never cut ("Default DejaVu S…" was cut before `short_value`; check the longest real labels with Umbrella and Elementum), disabled rows at 65 % grey.
2. ~~Number rows~~ done: `IOSNumberStepper.xml` (ISSUE-537).
3. ~~Add-on settings~~ done (ISSUE-538; `addon_settings.py`). Before it was: TMDb Helper, Trakt, Umbrella, Elementum use `DialogAddonSettings.xml` (`settings_page.addon_settings_window`, Kodi's own template: tabs and flat rows). Needs our own window: the add-on page (icon, name, version, categories as rows, Cancel and Done) then category pages, content from the add-on's `resources/settings.xml` and `strings.po`, saved with `xbmcaddon.Addon.setSetting` on Done.
4. **Settings level** (board F): the picker is done on the category pages (ISSUE-539); the open question is a row on the section pages. Before it was: only a row at the end of a page ("N more settings in Expert", level in `settings-level.json`; Kodi's own level is not exposed to JSON-RPC). Owner decisions pending: a Settings level row at the bottom of each section page or keep a pill; keep Cancel and Done on add-on pages; a mark for unsaved changes.
5. **Hold**: the Settings home page (board B) is not part of this round. Customisation and the other Fuse list pages (board H) now have the same rounded row look (ISSUE-540); the AI Upscale pages (no pos) are still flat.
6. **Device check** of everything, with the owner's phone: the category pages, taps, the test player and the subtitle match.
7. Known unrelated failure on `main`: `scripts/test_settings_sections.py::test_every_section_has_a_window_and_the_home_rows_route_to_it` (no PVR route on the Settings home).

## Rig gotchas (kodi_rig.py, Kodi 21.3 desktop)
- Kodi takes 1 to 2 minutes to answer JSON-RPC after `start`; wait for `JSONRPC.Ping` before any script. A stale process can hold port 8089 ("Address already in use"): `stop`, `pkill -f kodi-x11`, start again. Do not run two scripts against the rig at once.
- `<flipy>` on an image crashes Kodi 21. Stopping a video that shows subtitles on a Box background crashed it (use `subtitle_style.safe_stop`).
- Subtitle colour pickers (`subtitles.colorpick`, `bordercolorpick`, `bgcolorpick`) and `bgopacity` are not in `Settings.GetSettings` but read and write by name.
- Never commit rig screenshots (they can show artwork). Label evidence as rig, not device.
