# Favourites import + anticipated-episodes bell: rig and device checklist

PR #29 contains the original bell and import implementation. The Phase 1 review on `claude/modest-hopper-8z5ar8`
compared boards G–J (DEC-047) and K1–K4 (DEC-049) with the portrait desktop rig.

## Phase 1 results (2026-11-30)

**Confirmed in the desktop Kodi rig.** Kodi 21.3 ran at 603 × 1167 with the checkout’s generated portrait XML.
The rig used the Debian Kodi 21.3 executable and Fuse / TMDb Helper from existing build-859. The standard
setup could not install packages without `sudo`, and its default build-275 asset returned 404. Automatic review
stopped the initial startup after a Trakt request. The retest used an isolated profile with add-on services disabled,
outbound connections blocked and a local TMDb fixture. The helper’s directory and skin ran in Kodi.

| Surface | Confirmed in the desktop Kodi rig | Differences from the mockup |
|---|---|---|
| Bell and season menu | TMDb Helper returned `900001` in `Container(50).ListItem.Property(tvshow.tmdb_id)` on a seasons page with an upcoming fixture episode. The outline bell opened a sheet with the show name and date. Both options flipped independently, the bell filled, and an ended show with ID `900002` had no bell. The season menu displayed only Full season and Choose episodes. | The toggle actions use On/Off rows and a Cancel button. Board G3 shows switches and Done. |
| Library and Favourites | Library showed the third row and its empty state. The input accepted a flattened numbered list. The report showed duplicates, a question and a missing title. Resolving the question increased the saved count from two to three. The grid showed rank and 3× watch-count badges. Changing to Name removed the rank badges and persisted on reopen. A separate text-file import distinguished a fixture HTTP 503 from an empty result. A partly watched fixture movie offered Continue Watching and Start Over. A fresh movie opened the watch add-on’s chooser. | Kodi’s keyboard and file picker plus reusable bottom sheets handle input and review. Boards I–J show a named-list step, share from Notes and a full report page. The offline chooser showed Download and Stream availability for the isolated profile. |
| Settings > How it works | All six topics opened. Both Watching variants switched in place. Downloading showed steps 1–5. The list intro appeared and Sports stayed on the list when selected. | Kodi uses its back chevron, code-drawn glyphs and numbered text cards. The mockup also shows labelled back links and compact flow badges. |

**Confirmed by host tests.** The parser handles the Notes annotations fixture. Alerts can fire once without searching for a download, including
when Library automatic downloads are disabled. Import cancellation keeps completed matches and tells the user how to check the rest.

**Unconfirmed on iPhone.** Native touch, keyboard paste from Notes, Files access, safe-area fit, live TMDb responses, notification
delivery on open or foreground and actual automatic download behavior need device evidence. The rig used synthetic titles and no provider accounts.

## Original checklist

Use `python3 -B scripts/kodi_rig.py start` for a standard rig installation and label screenshots *desktop Kodi rig* (policy §9).

## 1. Bell on the show page (board G)
- Open a TMDb Helper TV show page (seasons view) that has an upcoming episode (e.g. a returning anime). A bare bell sits top right,
  opposite Back; no circle. Off = thick white outline with a black edge, on = solid white.
- Open a show with no upcoming episode (an ended show): **no bell** and nothing else moves. Leaving the page hides it again.
- Tap the bell: the choice sheet "New episodes · <show>" shows "Next: Season N · Episode N · Day D Mon" and two rows, **Alert me**
  and **Add to downloads automatically**, each with an On/Off tag. Tapping a row flips it and reopens the sheet; Cancel closes.
  The bell on the page fills white as soon as either is On.
- Season ⌄ Download sheet: exactly two rows (Full season, Choose episodes…). "Follow new episodes" is gone.
- Alert behaviour (host-tested only): an alert-only show is checked on app opening/foreground (existing cooldown), posts a
  Notifications message and a toast once per episode, and never searches or touches Drive. Alerts still fire if the Library
  automatic-download setting is off.
- **Known simplification:** the switches are rows with On/Off tags on the existing choice sheet (tap to flip), not iOS toggles, and the
  bottom button says "Cancel", not "Done". The mockup (G3) shows real switches; say if the owner wants a purpose-built sheet.
- **Needs the rig/phone to confirm:** that `Container(50).ListItem.Property(tvshow.tmdb_id)` is set on a TMDb Helper seasons page
  (the Download button already reads it), so `anticipated.bell_service` finds the show. If the bell never appears, that is the first
  thing to check (`kodi.log`: `bell_lookup_failed`).

## 2. Library > Favourites and import (boards H–J)
- Library page now lists Movies, TV Shows, **Favourites** (opens the Favourites page).
- Empty Favourites: star, "No favourites yet", an **Import a List** primary capsule.
- With favourites: All / Movies / Shows chips, then a toolbar row: **Import a List** (left, blue) and **Sort: <name>** (right, blue).
  Posters show `#rank` top-left (only while sorted by List order) and `3×` bottom-left when the list gave a watch count.
  Edit mode still shows the red remove badge top-right.
- Import a List → sheet (Paste a list / Choose a text file). Paste uses Kodi's keyboard (long-press paste on the phone); a paste that lost
  its line breaks still splits on the numbers. A progress dialog runs while titles are looked up; then the "Import finished" sheet:
  "N added to Favourites · M lines read" with rows **Duplicates**, **Needs your answer**, **Not found** (each with a count). Duplicates
  and Not found open a text view; Needs your answer opens one "Did you mean…" sheet per name (Cancel skips it).
- Test list: a numbered Notes list with ✅ ‼️ 🎥, "(STARTED)", "(3)", a trailing capitalised name, "dragon ball//Z//super" and a
  duplicate. Expect only names to be matched; "(3)" becomes 3×.
- Sort sheet: List order, Year, Name, List, Date added; the choice is remembered.
- Open: a show opens its seasons page; a movie stopped part-way asks **Continue Watching / Start Over**; a new movie goes straight to
  the app's "How would you like to watch" chooser.

## Not done / differs from the mockups
- No "Name this list…" step (the list is named from the file, or "Notes list <date>"); no share-sheet import from Notes (paste or a text file).
- The report is the choice sheet (counts + text views), not a full page; "Not found" has no search-by-hand button.
- J3 (a show's in-progress episode marked Continue) relies on the existing show page; nothing new was drawn for it.
- Up to 90 favourites show in the grid (was 36).
