# Handoff prompt: build the approved Live page redesign

Copy everything below the line into the implementing agent.

---

You are working in `onlykappa/Kodi-Ios` (customised Kodi 21.3 for an unsigned iPhone IPA). Build the **Live page redesign** the owner approved on 2026-12-08.

## Read first, in this order
1. `AGENTS.md`, `ROADMAP.md`, `docs/PROGRESS.md`, `docs/ISSUES.md`, `docs/DECISIONS.md` (especially **DEC-082** and its addenda, DEC-050 no cut-off text, DEC-054/055 Sports).
2. `docs/design/APPLE-UI-POLICY.md` (mandatory for UI work) and the pages its routing table names. Use the `kodi-ios-ui` skill.
3. **The approved mockup: `docs/design/live-page-redesign-mockups.html`.** Open it in a browser and use every control. It is the spec. Also see `docs/design/live-tv-mockups.html` (earlier approved boards: channel sheet, add-playlist, Accounts).
4. The existing Live code from DEC-082 (find it with `grep -ril "live" migration/bundled-bootstrap/resources/lib/`; it is rows, chips, See all, channel sheet, favourites, can't-load). This task **redesigns it**; do not start a second implementation.

Work on a feature branch with a PR to `main`. **Never merge, release or publish an IPA without explicit owner approval.** Device behaviour needs the owner's iPhone evidence; the desktop Kodi rig (`scripts/kodi_rig.py`) proves layout and text fit only. Label screenshots by evidence class (policy §9). Run `python3 -B scripts/check_project.py` (note: it already reports `invalid-preserved-*` archive issues on `main`, unrelated) and `python3 -B scripts/check_ui_guidance.py` before committing.

## What was approved (build this)
- **Top navigation without pills.** For you · Local · Sports · News · More ▾. Default: **plain text tabs with a 3 pt white underline** on the selected one and a hairline below. The mockup also offers a 2×2 **tile** variant (Local/Sports/News/More with counts). The owner approved the mockups but did not say which; **build text tabs, and ask the owner whether they want the tile variant** before spending time on it.
- **No sideways-scrolling rows and no half-visible cards.** Sections are a 2-across grid of 16:9 cards, or list rows. No "…", no clipped text anywhere (DEC-050): names wrap to two lines.
- **For you:** Continue watching (wide card, Watch capsule), Your channels (4 square tiles), Local news (3 list rows), Sports on now (2×2), then one 2-card block per category with See all.
- **Local:** its own tab, driven by a single "Your area" setting (sheet, with Not set). States: area not set, area set but no channels found.
- **Sports:** sport filters (text, wrapping), a "4 live games" row that opens Library › Sports, On now grid, Up next list with times.
- **More** sheet lists only categories that have shown channels, with counts.
- **Progress bar only when the guide knows the show.** No empty grey bar.
- **Channel sheet:** art, name, category · quality, NOW with bar, NEXT, white **Watch** capsule, Favourite, "Hide this channel" with an Undo toast. Opening state with an indeterminate bar, then a "This channel isn't working" sheet (Try again / Hide).
- **Edit page** (top right "Edit", Reset top right): a search field over **all** channels (native field in the app), and three text tabs:
  - **Quick picks:** one switch per pack (Broadcast networks, National news, Documentary and lifestyle, Sports networks, Kids, Movie channels), "N found · Choose individually" expands per-channel ticks. Matching is by channel name against the user's playlist; where several versions exist, the **best working one is used**.
  - **Categories:** a switch per playlist group with "N channels · M shown", plus "Hide channels that don't work".
  - **All channels:** A–Z with tick boxes; must stay smooth with ~3,000 rows (recycling Kodi list).
  - Empty states: nothing selected, no search results. The Live page subtitle reads "N of 2,939 channels · Updated …".
- Tokens and helpers: reuse `portrait.py` / `pages.py` (policy §8). No new colours, radii or font sizes. Green switches, blue progress fill, `4FA8FF` for text links, orange "Not working". Touch targets ≥ 118 Kodi units (44 pt).

## Two additions the owner asked for (not in the mockup)

### 1. Metadata must flow through and look clean
- Parse from the M3U: `tvg-id`, `tvg-name`, `tvg-logo`, `group-title`, `tvg-country`/`tvg-language` where present; from XMLTV: now/next, start/stop, title, sub-title, description, **programme `<icon>`**, category. Per DEC-082 read the guide as a **stream** and keep only now and next; never hold the 38 MB unpacked file.
- Cards, rows, the sheet and Edit rows must show: channel name, quality, Now title with a progress bar and times, Next title. A missing guide shows quality only (no empty bar, no placeholder text).
- Movies and episodes on a channel get year, rating and plot from TMDb through TMDb Helper (already built in DEC-082). Keep that, and show the year in the title line as the mockup does.
- Clean titles: strip tags like `[HD]`, `(720p)`, country prefixes and duplicated quality text from display names; keep the raw name in the log. Merge duplicate channels into one entry ("best of N sources") and choose the best working source.
- Raw IDs, URLs and exceptions never reach the screen; log them.

### 2. Channel pictures that look clean, and a freeze frame for live channels
The mockup draws coloured monogram tiles as stand-ins. **The real UI must not show a flat coloured box.** Use this chain, first that works wins, and cache every result on disk with a size cap and expiry:
1. **A freeze frame of what is on now**, for live channels (spike below).
2. **Programme art** from the guide (`<icon>`) or a TMDb backdrop for the matched movie/show.
3. **The channel logo (`tvg-logo`)** centred, aspect-preserved (contain, never stretched or cropped), on a neutral `SURFACE`→`SURFACE2` backing with generous padding, inside the card's rounded mask. Do not tint behind it with a per-category colour.
4. **Monogram** on the neutral backing, only when there is no logo.
Rules: logos/frames are fetched at runtime and **never committed** (policy §5.4; `check_project.py` rejects images). Downscale to the card size before caching. Show the LIVE badge (90 % opaque) over the art. Text never sits directly on a busy frame: use the bottom gradient or keep text below the art as the mockup does. Round corners with the existing masks.

**Freeze-frame spike (do this first, report before building on it).** Prove on the desktop rig whether a still can be produced from a live HLS stream without playing it on screen, for example Kodi's own thumbnail extraction (`image://video@…` for the stream URL, or a short hidden probe), and whether it works on iPhone's Kodi build (no ffmpeg binary is bundled; do not add one). Measure time, data used per frame, and failures. Budget: only for channels **on screen**, lazily, a few at a time, never on cellular without the existing data setting, refreshed no more than every few minutes, dropped when the user leaves the page. If it cannot be done reliably, ship fallbacks 2–4 and log the finding in `docs/ISSUES.md`. **Do not claim a freeze frame works from rig results alone**; it needs the owner's iPhone.

## Decisions to record (DECISIONS.md, you write them)
- Owner approved the Live redesign mockup on 2026-12-08.
- **Sports channels return to the Live tab as a Sports tab**, reversing the DEC-082 line that kept them out because Library › Sports has them. The Library › Sports "Live channels" row stays. Confirm with the owner if anything about this conflicts with DEC-054/055.
- Local news depends on a user-chosen area; playlists carry no location, so matching uses channel names, groups and `tvg-country`. State the real accuracy you measure.

## Do not
Change playback, AirPlay, Drive, accounts or the native tab bar. Add tabs (the native glass bar still holds five). Restyle Fuse. Add SF fonts or Apple marks. Commit artwork or logos. Treat a passing test as visual verification.

## Report back with
What you built, which helpers/tokens you reused, rig screenshots (labelled desktop Kodi rig, with the longest real channel name and a 3,000-row playlist), the freeze-frame spike results, tests added, and what still needs the owner's iPhone.
