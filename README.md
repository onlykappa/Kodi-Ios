<div align="center">

# Kodi iOS

### Kodi, rebuilt for iPhone. Portrait. Touch first. One app.

A customized Kodi 21.3 for iPhone with its own portrait skin, a native tab bar, Google Drive, AirPlay and a built-in sports hub, packed into one unsigned IPA that sets itself up on first launch.

[![CI](https://github.com/onlykappa/Kodi-Ios/actions/workflows/import-review.yml/badge.svg)](https://github.com/onlykappa/Kodi-Ios/actions/workflows/import-review.yml)
![Kodi](https://img.shields.io/badge/Kodi-21.3_Omega-1f9ce0)
![Platform](https://img.shields.io/badge/platform-iPhone_(iOS)-111827)
![IPA](https://img.shields.io/badge/IPA-unsigned,_sideload-6b7280)

[**Download**](https://github.com/onlykappa/Kodi-Ios/releases) · [Install](#install) · [Features](#features) · [How it works](docs/HOW-IT-WORKS.md) · [Status](#status) · [For contributors](#for-contributors) · [History](docs/PROJECT-HISTORY.md)

</div>

## Features

<table>
<tr>
<td width="46%" valign="top">

### 📱 Made for the phone

Home is built for touch: big targets, a hero with Play and Info, rows to continue watching, a live activity pill for downloads, and a native tab bar.

</td>
<td width="54%" valign="top" align="center">
<img src="docs/images/home.png" width="250" alt="Home">
</td>
</tr>
<tr>
<td width="54%" valign="top" align="center">
<img src="docs/images/customisation.png" width="250" alt="Customisation: Hubs and Widgets">
</td>
<td width="46%" valign="top">

### 🧩 Make Home yours

Customisation lets you choose which tabs and rows appear on Home and drag them into the order you want. Switch a tab off and it disappears.

</td>
</tr>
<tr>
<td width="46%" valign="top">

### 🎬 Library status

Your Google Drive library at a glance: how many titles are ready, what is being checked or prepared, and what is uploading now, one file at a time. Drag the Up next list into the order you want.

</td>
<td width="54%" valign="top" align="center">
<img src="docs/images/library.png" width="250" alt="Library status">
</td>
</tr>
<tr>
<td width="54%" valign="top" align="center">
<img src="docs/images/sports.png" width="250" alt="Sports">
</td>
<td width="46%" valign="top">

### 🏟️ Sports

Live and upcoming games from ESPN, a page for every game with its sources, reminders and league filters.

</td>
</tr>
<tr>
<td width="46%" valign="top">

### 🔔 Notifications that explain themselves

Every notification has its own page: what happened, which title, and what to do about it. Taps land where you press.

</td>
<td width="54%" valign="top" align="center">
<img src="docs/images/notifications.png" width="250" alt="Notifications">
</td>
</tr>
<tr>
<td width="54%" valign="top" align="center">
<img src="docs/images/settings.png" width="250" alt="Settings">
</td>
<td width="46%" valign="top">

### ⚙️ Settings that read like iOS Settings

Menus inside menus, rounded groups, one line per row, a Settings level from Basic to Expert, add-on settings pages and a Test subtitles player.

</td>
</tr>
</table>

<sub>The pictures are the project's approved design mockups, not device screenshots.</sub>

## Install

1. Download `Kodi-iOS-Customized-Touch-r10.ipa` from the [Releases](https://github.com/onlykappa/Kodi-Ios/releases) page (a build is published when the owner approves it).
2. Sign and install it with your own sideloader. The IPA is **unsigned** on purpose.
3. Open the app and wait for the first-launch setup to finish. It installs the bundled add-ons and turns on the skin. No file copying or profile import is needed.

Full steps, checksums and recovery: [docs/customized-ipa.md](docs/customized-ipa.md).

## First things to do

After the app opens, a short **Set up Kodi** checklist lets you sign in to what you want. Everything on it is optional, and anything you skip can be finished later from Home.

| Service | You need | Why |
| --- | --- | --- |
| **1 · Google Drive** | A Google account | Where all your media is stored. Without it, downloads stay in the phone's Files |
| **2 · AllDebrid** | An AllDebrid account with a subscription | Faster, higher-quality sources. Without it, Kodi finds torrent sources by itself (use a P2P VPN) |
| **3 · Trakt** | A Trakt account | Personalizes your Home pages |
| **4 · Notifications** | Allow them when iOS asks | For sports and episode releases |

Each sign-in uses the same page: a **code** and an **Open link** button that opens the service in Safari. Enter the code there, come back to Kodi, and the step gets a green tick. Anything you skip comes back as a **Finish setting up** card on Home until it is done.

<table>
<tr>
<td align="center" width="33%"><img src="docs/images/setup-checklist.png" width="200" alt="Set up Kodi checklist"><br><sub>1 · The checklist</sub></td>
<td align="center" width="33%"><img src="docs/images/setup-drive.png" width="200" alt="Google Drive sign-in"><br><sub>2 · Google Drive sign-in</sub></td>
<td align="center" width="33%"><img src="docs/images/setup-alldebrid.png" width="200" alt="AllDebrid sign-in"><br><sub>3 · AllDebrid sign-in</sub></td>
</tr>
</table>

## Status

- **Builds and host tests:** every change is built and tested by CI (the `import-review` workflow).
- **Beta:** the app is still in beta. Most pages have been tested on an iPhone 16 Pro (iOS 27.0.1), but expect rough edges. Found a bug? See [Reporting a bug](#reporting-a-bug).
- **Not included:** the native Elementum engine is deferred, with no substitute service.
- **Private data stays out of Git:** account state, tokens, Google Drive IDs, logs and media are never committed.

Day-to-day state: [ROADMAP.md](ROADMAP.md), [docs/PROGRESS.md](docs/PROGRESS.md), [docs/ISSUES.md](docs/ISSUES.md), [docs/DECISIONS.md](docs/DECISIONS.md).

## Reporting a bug

Please attach the app's log: it is the fastest way to find what went wrong.

1. In Kodi, open **Settings → Export diagnostic log**. A message says the log was saved.
2. Open the iPhone **Files** app → **On My iPhone** → **Kodi** → **Kodi Logs**. The newest file is named like `Kodi-build-N-YYYYMMDDTHHMMSSZ.log`.
3. [Open an issue](https://github.com/onlykappa/Kodi-Ios/issues/new). Say what you tapped, what you expected and what happened, then drag the `.log` file into the comment box. If GitHub says it is too big (25 MB), zip it first.
4. **Read the log before you post it.** It hides web links, magnets and common passwords and tokens, but it cannot catch everything, and this repository is public. Delete anything personal.

## For contributors

- **Work on a branch and open a pull request to `main`.** Never merge, release or publish an IPA without the owner's approval.
- **Check before you commit:** `python3 -B scripts/check_project.py`. CI runs the full test list in `.github/workflows/import-review.yml`.
- **UI changes** follow the [Apple UI policy](docs/design/APPLE-UI-POLICY.md). Most of the UI is Kodi skin XML generated by Python (`portrait.py`, `pages.py`), not SwiftUI.
- **See a page in real Kodi** with the desktop test rig: [docs/design/KODI-RIG.md](docs/design/KODI-RIG.md). Rig screenshots are for review only and are not committed.
- **Coding agents:** read [AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md) first.

| Folder | What is in it |
| --- | --- |
| `migration/` | The app: the bundled bootstrap add-on, the portrait skin generator, bundled add-ons, iOS configuration |
| `scripts/` | Build, check, test and rig scripts |
| `docs/` | Decisions, progress, issues, design mockups, guides |
| `snapshot/`, `inventory/`, `reports/` | The sanitized configuration baseline, add-on inventory and validation reports |

## Credits and licenses

Built on [Kodi](https://kodi.tv) (GPL-2.0-or-later). Bundled add-ons keep their own licenses. This repository has no single license file; check each component before reusing it.
