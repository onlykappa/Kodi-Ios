# Kodi iOS – Reimagined

**Kodi 21.3 rebuilt for the iPhone.** A portrait-first interface, your own Google Drive as a library, live sports with an automatic best-source button, AirPlay to your TV, and settings that look like they belong on an iPhone.

> **Status: test builds.** Everything here is tested on one owner's iPhone, one bug list at a time. Expect rough edges, and read [what is verified and what is not](docs/PROGRESS.md) before relying on a feature. Releases are unsigned IPAs for sideloading.

<!-- SCREENSHOTS: add the gallery here once the images are hosted (see docs/SCREENSHOT-GUIDE.md). Images are not stored in Git. -->

## Highlights

- **Made for a phone.** A portrait skin (Arctic Fuse 3 underneath) with a native tab bar and search, bigger iOS-style Settings pages, and sheets, pickers and steppers that behave like iOS.
- **Google Drive library.** Sign in once with a code, copy what you download straight to your Drive, and play it back from there. The app shows what is copying, waiting or needs you, in one place.
- **Sports.** Live games from ESPN, with the sources found for each game.
  - **Play** picks the best source for you and opens it.
  - Tap a source to see what was measured or how it did in past plays, then play it or check it again.
  - Sources are counted and ranked as they arrive ("Searched 3 of 7"), and the opening card names the teams and shows their crests.
- **Play on TV.** AirPlay with conversion, so more files start on the TV, with a clear status while it prepares.
- **Notifications that explain themselves.** A clean notification centre, plain-words detail sheets with "what happened" and the fix, and Technical details when you want the log.
- **Setup that tells you what is missing.** A card in Settings shows what still needs signing in (red = required, yellow = needs you, grey = optional) and hides itself when it is done.
- **Test subtitles.** A black sample player with a sample subtitle, to try size, colour, position, background and five bundled fonts, then apply the result to every video.
- **Updates.** The app checks this repository's releases and tells you when a newer build exists.

## Install

1. Download the newest `Kodi-iOS-Customized-Touch-r10.ipa` from [Releases](https://github.com/onlykappa/Kodi-Ios/releases).
2. Sign and install it with your own sideloader (the IPA is unsigned). Install it as an update over an earlier build to keep your data.
3. Open the app and follow the setup card in Settings.

More detail: [signing, setup and recovery](docs/customized-ipa.md).

## What is in the box

| Piece | What it does |
| --- | --- |
| Kodi 21.3 (Omega) | The player and library engine, as the official iOS build |
| Portrait skin | Generated pages for Home, Library, Sports, Settings, notifications and sheets (`migration/bundled-bootstrap`) |
| Native tab bar | A glass tab bar and search field in UIKit |
| Google Drive add-on | Library lists, copy and upload, with the app's own sign-in pages |
| Sports | ESPN schedule plus source add-ons, checked and ranked on the phone |
| AirPlay | Native framework for Play on TV |

## Build and test it yourself

```sh
python3 -B scripts/check_project.py      # repository checks (run before every commit)
python3 -B scripts/kodi_rig.py setup     # desktop Kodi rig, once (about 15 minutes)
python3 -B scripts/kodi_rig.py start
```

The rig shows pages in real Kodi on a desktop; it is not an iPhone. Guide: [docs/design/KODI-RIG.md](docs/design/KODI-RIG.md). IPA builds run in GitHub Actions (`.github/workflows/import-review.yml`, Run workflow on a branch).

## Working on it

- Plan and progress: [ROADMAP.md](ROADMAP.md), [docs/PROGRESS.md](docs/PROGRESS.md), [docs/ISSUES.md](docs/ISSUES.md), [docs/DECISIONS.md](docs/DECISIONS.md).
- UI work follows the [Apple UI policy](docs/design/APPLE-UI-POLICY.md). Agent instructions: [AGENTS.md](AGENTS.md).
- The original migration baseline (Steam Deck to iPhone) is kept as history in [docs/MIGRATION-BASELINE.md](docs/MIGRATION-BASELINE.md).

## Credits and licences

Built on [Kodi](https://kodi.tv) (GPL-2.0-or-later), the Arctic Fuse 3 skin, and the add-ons listed in [`migration/`](migration/) and [`inventory/addons.json`](inventory/addons.json), each under its own licence. Bundled subtitle fonts are Inter, Roboto, Open Sans, Noto Sans and Atkinson Hyperlegible, under the SIL Open Font License 1.1. This project is not affiliated with or endorsed by the Kodi Foundation or Apple.
