# Prompt for a fresh agent: a two-minute preview video of Kodi iOS Reimagined

Copy everything under the line into a new agent session on this repository (branch `claude/modest-hopper-8z5ar8`). Run it in a session that
has Chromium with Playwright, `ffmpeg` and Node. Do it after Sports lands if the owner wants Sports in the video.

---

Make a **two-minute preview video** of **Kodi iOS Reimagined** (the owner's name for their customised Kodi for iPhone). It must feel like
a product launch trailer, **not a slideshow that zooms in on pictures**. Reference: the owner's screenshots of the Nuvio "sneak peek"
video: cinematic dark scenes, the app drawn large and alive, short captions in a lower strip ("STREAMS · Torrents wait for the swarm
and show seeds, peers and speed"), real film artwork, quick purposeful cuts.

## The message of the video: more sources, more ways to watch
The owner's theme is **multiple sources for everything**: streaming (Umbrella, The Crew and The Loop where confirmed, Elementum,
Google Drive, files on the phone) and downloading (several torrent sources, AllDebrid, Google Drive). Make that the spine: every
feature scene shows a choice of sources and the app picking the next one when one fails. Do not claim a source or fallback the
code does not have; check `docs/HOW-IT-WORKS.md` and the source, and tell the owner what is planned rather than built.

## Read first
`AGENTS.md`, `docs/PROGRESS.md`, `docs/DECISIONS.md` (DEC-047 to DEC-049), `docs/HOW-IT-WORKS.md` (what is true about each feature),
`docs/design/APPLE-UI-POLICY.md`, and the approved mockups in `docs/design/` (queue-favourites, favourites-import-bell,
library-status, activity-mockups-r4, season-pack, settings-pages, how-it-works).

## What good looks like
- **The UI moves.** Progress bars fill, "Finding versions" ticks through its sites, toggles flip, the bell fills, sheets slide up, lists
  scroll, taps press. Build screens as live HTML/CSS you drive with a time function, or use real footage. Never just pan over a still.
- **Camera work with intent.** Smooth zooms and pans onto the feature being described, parallax between the phone and the background,
  spring or cubic easing, a short settle at the end of each move, light motion blur if you can. Transitions slide and fade; no hard cuts
  except on a beat.
- **Real artwork** on every poster, hero, download circle and Library tile, in titles the owner can show. The owner prefers
  non-anime, mainstream titles (for example Dune, Spider-Man, Inception, Interstellar). The made-up titles in the mockups (Fall 2
  Deadpoint, Lanterns, Scary Movie 2026, Phony) must be replaced with real ones.
- **Pace.** Title card at most 2.5 seconds ("Kodi iOS" with "Reimagined" under it). Roughly 2:00 total. Each feature gets 8 to 14 seconds.
- **Clean highlights.** No blue outline boxes. Spotlight the target (dim the rest) with a rounded cut-out that matches the element exactly,
  or a soft glow. Measure target rectangles from the DOM of the real board, **after** the screenshot (scrolling moves boxes), and use the
  row's container rather than its text.
- **Sound:** the owner supplies music, or leave it silent. Do not use copyrighted tracks you were not given.

## Sources of the app on screen, best first
1. **The owner's iPhone screen recordings** (device evidence). Ask the owner to attach or place them; composite them in a device
   frame, crop, zoom and annotate.
2. **The desktop Kodi rig** (`python3 -B scripts/kodi_rig.py setup`, then `start`; record with `ffmpeg -f x11grab`). Label it desktop
   rig, not device.
3. **The approved mockups rendered live** (what the previous attempts used). Fine as a fallback; say so in your report.

## Library status: the owner's chosen showcase
The owner picked `docs/images/mock-library-status-showcase.jpg` as the look for the Library status scene (evidence class: mockup).
It has three states: **1 While checking** ("Checking your library", tiles instead of numbered circles, shows grouped by season, the
first row says Next), **2 Uploading** ("Uploading now · 1 at a time", one card, one bar, the queue below says what starts when it
finishes) and **3 Edit order** (a drag handle on every row, Done goes back). Rebuild these three screens from the approved
library-status mockups in `docs/design/` and animate the move between them (the bar fills, a row slides up to Uploading now, the
handles appear). Use real poster art on the tiles in place of the letter squares, with real titles.

## Storyboard (about 2:00)
Title (≤2.5 s) · Home and the activity pill · Watching: How would you like to watch? (with or without Umbrella) · Downloading: season
quality, Finding versions, the Queue filling, the Activity sheet with poster circles · Preparing: Library status, one movie's stages,
Ready · On a TV: Play on TV, Roku and AirPlay · The bell: top right, Alert me and Add to downloads · Favourites: paste a Notes list,
the report, the grid with ranks · Sports with The Loop and The Crew (if built) · Close. Use the sources theme as the thread between scenes.

## Tools that work here
Node and npm install work. **Remotion** (React to video, spring animations) is a good fit, or write a page with `window.seek(t)` and
step it with Playwright at 30 fps in four parallel workers, then `ffmpeg -c:v libx264 -crf 19 -pix_fmt yuv420p -movflags +faststart`
(4 CPUs: about 6 minutes for 147 seconds at 1080x1920). Export portrait 1080x1920; also landscape 1920x1080 if the owner wants YouTube.

## Rules
- Film artwork, posters, logos and the video itself **never go into Git** (`.mp4` and film art are forbidden; images only in
  `docs/images/`, DEC-048, and never film art). Keep them in the scratchpad and deliver the file to the owner with SendUserFile.
- Art sources: the owner's images, or the owner's TMDb key through `request_credential` (they declined once: do not ask again, and never
  look for keys in the add-on or repo), or Wikipedia (allowed in the owner's environment; posters are low resolution, so keep them
  below about 250 px on screen). Put a small credit line on the end card.
- Honest labels: say in the end card whether the footage is device, desktop rig or mockup. The owner removed the "concept" tag and the
  bottom line from the screens; keep the one small line on the end card unless they say otherwise.
- **Never merge, release or publish an IPA.** Do not change app code for this task.
- Check your own work: render sample frames, view them, fix overlaps and misaligned highlights, then render the full video, encode,
  ffprobe it (duration, size) and look at frames from the encoded file before sending.

## Lessons from the first attempt (avoid these)
Boxes measured before the page scrolled pointed at the wrong place; `display:block` overrode the flex centring of the title cards;
scene headings overlapped at transitions (the old one must finish fading before the next starts); text-only target rectangles cropped
rows at the edge; a 5-second intro felt slow.

Start by writing the storyboard with timestamps and the list of titles and art you need, and ask the owner for anything you cannot
get yourself (recordings, images). Then build a 20-second test scene and show it before rendering the rest.
