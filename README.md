<div align="center">

# Kodi Reimagined

### Kodi, rebuilt for iPhone and Windows. One app. Your accounts.

**Stream. Download. Live TV. Sports.**

A customized Kodi 21.3 with its own skin for each screen: a portrait, touch-first app for **iPhone** (one unsigned IPA that sets itself up on first launch) and a wide, mouse-and-keyboard app for **Windows** (test builds). Free. Bring your own accounts.

[![CI](https://github.com/onlykappa/Kodi-Reimagined/actions/workflows/import-review.yml/badge.svg)](https://github.com/onlykappa/Kodi-Reimagined/actions/workflows/import-review.yml)
![Kodi](https://img.shields.io/badge/Kodi-21.3_Omega-1f9ce0)
![Platform](https://img.shields.io/badge/platform-iPhone_%C2%B7_Windows-111827)
![IPA](https://img.shields.io/badge/IPA-unsigned,_sideload-6b7280)
[![Release](https://img.shields.io/github/v/release/onlykappa/Kodi-Reimagined?include_prereleases&label=release)](https://github.com/onlykappa/Kodi-Reimagined/releases)
![Status](https://img.shields.io/badge/status-beta-bf8700)
![Windows](https://img.shields.io/badge/Windows-test_builds-bf8700)

[**Download**](https://github.com/onlykappa/Kodi-Reimagined/releases) · [iPhone](#-iphone) · [Windows](#-windows) · [Install](#install) · [Streaming](#streaming) · [Downloading](#downloading) · [Live TV](#live-tv) · [Sports](#sports) · [FAQ](#faq-and-troubleshooting) · [Report a bug](#reporting-a-bug) · [Your responsibility](#your-content-your-responsibility)

<table>
<tr>
<td align="center" width="50%"><h3>📱 iPhone</h3><sub>Portrait. Touch first. Native tab bar.</sub></td>
<td align="center" width="50%"><h3>🖥️ Windows</h3><sub>Wide. Mouse and keyboard. Test builds.</sub></td>
</tr>
</table>

### 📱 iPhone

<table>
<tr>
<td align="center" width="25%"><img src="docs/images/home.png" width="190" alt="iPhone Home"><br><sub><b>Home</b></sub></td>
<td align="center" width="25%"><img src="docs/images/live.png" width="190" alt="iPhone Live TV"><br><sub><b>Live TV</b></sub></td>
<td align="center" width="25%"><img src="docs/images/sports.png" width="190" alt="iPhone Sports"><br><sub><b>Sports</b></sub></td>
<td align="center" width="25%"><img src="docs/images/library.png" width="190" alt="iPhone Library"><br><sub><b>Library</b></sub></td>
</tr>
</table>

<sub>iPhone: the project's approved design mockups, not device screenshots.</sub>

### 🖥️ Windows

<table>
<tr>
<td align="center" width="33%"><img src="docs/images/win/live-for-you.png" width="380" alt="Windows Live TV"><br><sub><b>Live TV</b></sub></td>
<td align="center" width="33%"><img src="docs/images/win/sports-live-now.png" width="380" alt="Windows Sports, Live Now"><br><sub><b>Sports: Live Now</b></sub></td>
<td align="center" width="33%"><img src="docs/images/win/sports-game.png" width="380" alt="Windows Sports game page"><br><sub><b>Sports: game page</b></sub></td>
</tr>
<tr>
<td align="center" width="33%"><img src="docs/images/win/movie-details.png" width="380" alt="Windows movie page"><br><sub><b>Movie page</b></sub></td>
<td align="center" width="33%"><img src="docs/images/win/show-page.png" width="380" alt="Windows show page"><br><sub><b>Show page</b></sub></td>
<td align="center" width="33%"><img src="docs/images/win/settings-windows.png" width="380" alt="Windows Settings"><br><sub><b>Settings</b></sub></td>
</tr>
</table>

<sub>Windows: rendered from the approved design boards in [docs/design/windows](docs/design/windows), with made-up titles. Not PC screenshots.</sub>

</div>

## What you get

Four things are at the heart of the app:

| | |
| --- | --- |
| **Streaming** | Pick a title and choose how to watch. You need your own AllDebrid or TorBox account (either one works), because P2P streaming is still in development. |
| **Downloading** | Save titles to your Google Drive library, or to the phone's Files if you skip Drive. Library shows what is ready, being prepared and uploading now. |
| **Live TV** | Works out of the box, no account. Free channels from Pluto, Plex, Samsung, Roku, Tubi and more in one list, with automatic fallback to another source. |
| **Sports** | Works out of the box, no account. Live and upcoming games from ESPN, a page per game with its sources, reminders and league filters. |

### iPhone and Windows side by side

| | iPhone | Windows |
| --- | --- | --- |
| **Layout** | Portrait, touch first, native tab bar | Wide, mouse and keyboard, a top bar with Home, Movies, Live, TV, Library, Search |
| **Streaming and downloading** | Pick a title, choose how to watch, save to Google Drive or Files | Same flow on a wide page: click to play, right-click for the menu, Details for the full page |
| **Live TV** | Free channels in one list, with automatic fallback | A one-page Live tab: Continue watching, Quick switch, Your channels, categories |
| **Sports** | Live now, Upcoming, Leagues, a page per game | Live Now, a game page with the best sources, an All sources pop-up, Leagues and Upcoming |
| **AirPlay** | Cast to the TV from the player | On hold |
| **Get it** | Unsigned IPA, install with SideStore | Installer or portable zip (test builds) |

And the rest:

- **Made for each screen.** On iPhone: big touch targets, a hero with Play and Info, continue watching and a native tab bar.
- **AirPlay (iPhone).** Cast to the TV from the player. On Windows it is on hold.
- **Made for the PC (Windows).** A wide top bar (Home, Movies, Live, TV, Library, Search), mouse hover and click, keyboard arrows, a right-click menu, scroll bars and a one-page Live tab.
- **Make Home yours.** Choose which tabs and rows appear and drag them into the order you want.
- **Notifications that explain themselves.** Each one has its own page: what happened, which title, what to do.
- **Settings that read like iOS Settings.** Menus inside menus, rounded groups, a Settings level from Basic to Expert.

## Streaming

Tap a movie or episode and the app asks **How would you like to watch?**, then lists what is available for that title.

- A title you downloaded once opens straight from its copy, and Continue Watching checks finished copies before it looks anywhere else.
- Streaming titles needs a debrid account, AllDebrid or TorBox, either one. Live TV and Sports need none.
- Pick a quality and the app picks the best source for it.
- Watch on the phone, or send it to the TV with AirPlay.

| Where things play from | Status |
| --- | --- |
| **Live TV** | Works out of the box |
| **Sports** | Works out of the box |
| **Your debrid account** (AllDebrid or TorBox) | **Required** for streaming titles and downloading, because P2P is still in development |
| **Built-in source search** | Built in: once a debrid account is connected, the app finds sources for a title itself. There is no add-on to install |
| **Google Drive library** | Built in: a copy you already have plays straight from Drive (needs your Google account) |
| **Files on this phone** | Built in |
| **Elementum engine** | In development: used for downloading today; P2P downloading and P2P streaming are coming |

## Downloading

**Download** on a movie, or **Download Season** on a show (Full season, or Choose episodes). After you pick a source you choose **Download only** or **Download and watch after preparation**.

1. **Pick a source.** Choose what to download.
2. **Fetch.** The source is fetched through your debrid account, AllDebrid or TorBox.
3. **Upload.** The original is uploaded to Google Drive, into a Kodi Downloads folder. Nothing large is kept on the phone.
4. **Prepare.** The file is checked and prepared for Kodi and AirPlay.
5. **Ready.** If the checks pass, the same Drive file is replaced by the prepared copy and the title shows as ready in Library.

Library shows what is ready, what is being checked or prepared, and what is uploading now, one file at a time. Drag Up next into the order you want. Without Drive, downloads stay in the phone's Files.

If something goes wrong, a failed check keeps the original file and shows the problem in Notifications. Cancelling, bad metadata or a missing account leaves nothing behind. More: [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md).

## Live TV

**Works out of the box.** No account, no setup. Free channels from several services, merged into one list. Pick a channel once: if its first source won't start, the app tries the next. You can also add your own playlists; yours rank first.

- For you, Local, Sports, News and More, with an Edit page to choose what shows.
- Local news follows the area you type in.
- Free alternatives are labelled as what they are, never as the original network.

| Service | Channels | Container decode test | Notes |
| --- | --- | --- | --- |
| Pluto TV | 458 | 8 of 8 | Fresh address on every play |
| Roku Channel | 253 | 8 of 8 | |
| Xumo Play | 76 | 8 of 8 | |
| Plex Live TV | 699 | 7 of 8 | One failure, cause not diagnosed |
| Samsung TV Plus | 593 | 7 of 8 | DRM channels are not played |
| Stirr | 62 | 7 of 8 | |
| Local stations | 166 | 6 of 8 | Many are community channels |
| Tubi Live | 177 | 5 of 8 | Some streams refused |
| PBS stations | 11 | 4 of 8 | |
| ABC News Live | 20 | 4 of 8 | |
| CBS News | 20 | 2 of 8 | Local feeds often refuse |

<sub>Channel counts are from a 2026-12-09 snapshot. The decode test played 8 random channels per service from a build container, not from a phone, so it shows a stream can decode, not that it plays on your iPhone.</sub>

**What it is not.** ABC, CBS, NBC, Fox, CNN, ESPN and similar channels are not free outside their own apps, so they are not here. You get free alternatives under their own names (ABC News Live, CBS News 24/7, NBC News NOW, BBC News, NFL Channel).

## Sports

**Works out of the box.** No account, no setup. Live and upcoming games from ESPN, with a page for every game. Library, then Sports.

- Live right now, Upcoming and Leagues, with league filters.
- Each game page lists the sources found for that exact game: same league, both teams, start time.
- If a source will not open, try another from the list.
- Remind me before a game starts.
- Sports channels from your Live TV list are under Library, Sports, Live channels.

**How a game gets to your screen:** ESPN lists the games, the app looks for the same game (league, both teams, start time), you pick one of the sources it found, and if one will not open you try another.

Live playback is still being tested on the phone and is not confirmed for every game.

## Install

| Device | Tested on | Cost |
| --- | --- | --- |
| iPhone | iPhone 16 Pro, iOS 27.0.1 | Free |
| Windows 10/11 (x64) | A real PC (test builds) | Free |

**iPhone**

1. Download the IPA from the [Releases](https://github.com/onlykappa/Kodi-Reimagined/releases) page (a build is published when the owner approves it). The IPA is **unsigned** on purpose.
2. Install it with **SideStore**: tap **+**, choose the downloaded file and wait for it to sign and install. With another sideloader, sign and install it there and trust the profile in Settings if your tool asks.
3. Open the app and let the first-launch setup finish. It installs the bundled add-ons and turns on the skin. No file copying or profile import is needed.

**Windows (test builds, published as pre-releases)**

1. Download `Kodi-Reimagined-Setup-x64.exe` from [Releases](https://github.com/onlykappa/Kodi-Reimagined/releases) (the `windows-N` entries).
2. Run it. The build is **unsigned**, so Windows SmartScreen shows a warning: choose **More info**, then **Run anyway**.
3. A newer build installs over the old one and keeps your accounts and library. Updates also come from **Check for updates** inside the app.

> **Honest note:** the portable zip has run on a real PC. The installer and the in-app updater are built by CI, but nobody has reported installing with them on a clean PC yet.

## First things to do

After the app opens, a short **Set up Kodi** checklist lets you sign in to what you want. Live TV and Sports work without signing in to anything. Streaming and downloading need a debrid account; the rest can be finished later from Home.

| Service | You need | Why |
| --- | --- | --- |
| **1 · Google Drive** | A Google account | Where your media is stored. Without it, downloads stay in the phone's Files |
| **2 · AllDebrid or TorBox** | An account with either service | **Required** for streaming titles and for downloading. Either one works |
| **3 · Trakt** | A Trakt account | Personalizes your Home pages |
| **4 · Notifications** | Allow them when iOS asks | For sports and episode releases |

Each sign-in uses the same page: a **code** and an **Open link** button that opens the service in Safari. Enter the code there, come back to Kodi, and the step gets a green tick. Anything you skip comes back as a **Finish setting up** card on Home.

<table>
<tr>
<td align="center" width="33%"><img src="docs/images/setup-checklist.png" width="200" alt="Set up Kodi checklist"><br><sub>1 · The checklist</sub></td>
<td align="center" width="33%"><img src="docs/images/setup-drive.png" width="200" alt="Google Drive sign-in"><br><sub>2 · Google Drive sign-in</sub></td>
<td align="center" width="33%"><img src="docs/images/setup-alldebrid.png" width="200" alt="AllDebrid sign-in"><br><sub>3 · AllDebrid sign-in</sub></td>
</tr>
</table>

## FAQ and troubleshooting

<details>
<summary><b>The app stopped opening after a week.</b></summary>

Apps signed with a free Apple account expire after seven days. SideStore can refresh them in the background when it is set up with its pairing file. If it already expired, open SideStore and refresh.
</details>

<details>
<summary><b>The first launch looks frozen.</b></summary>

First launch installs the bundled add-ons and turns on the skin. Wait for it to finish before closing the app.
</details>

<details>
<summary><b>A live channel will not play.</b></summary>

The app tries the channel's other sources for you. If none start after about 30 seconds you get a message, and a channel that keeps failing is hidden for a day.
</details>

<details>
<summary><b>Where is ESPN, CNN or HBO?</b></summary>

Those channels are not free outside their own apps, so they are not included. Free alternatives such as ABC News Live and NFL Channel are listed under their own names.
</details>

<details>
<summary><b>Do I need an AllDebrid or TorBox account?</b></summary>

To stream titles or download them, yes: either one. P2P streaming and downloading are in development. Live TV and Sports need no account.
</details>

<details>
<summary><b>Can I turn the free channel services off?</b></summary>

Not from the screen yet. It is a hidden setting for now.
</details>

<details>
<summary><b>How do I send you a log?</b></summary>

See [Reporting a bug](#reporting-a-bug).
</details>

## Status

- **Builds and host tests:** every change is built and tested by CI (the `import-review` workflow).
- **Beta (iPhone):** most pages have been tested on an iPhone 16 Pro (iOS 27.0.1), but expect rough edges. Live TV providers are verified from a build container, not yet on a phone.
- **Windows (test builds):** the portable zip runs on a real PC, with first launch, Home, arrow keys, the wheel on Home and the movie page checked. Sports and the new Live tab were tried by the project's tester on a PC. Known issues: mouse wheel steps on some pages, double-clicking an episode row, and AirPlay (on hold). The installer and in-app updater are untested on a clean PC.
- **In development:** P2P downloading and P2P streaming. Elementum is used for downloads only today.
- **Private data stays out of Git:** account state, tokens, Google Drive IDs, logs and media are never committed.

Day-to-day state: [ROADMAP.md](ROADMAP.md), [docs/PROGRESS.md](docs/PROGRESS.md), [docs/ISSUES.md](docs/ISSUES.md), [docs/DECISIONS.md](docs/DECISIONS.md).

## Reporting a bug

Please attach the app's log: it is the fastest way to find what went wrong.

1. In Kodi, open **Settings → Export diagnostic log** (on Windows: **Settings → Tools and help → Export diagnostic log**). A message says the log was saved.
2. On iPhone, open the **Files** app → **On My iPhone** → **Kodi** → **Kodi Logs**. On Windows, use the folder the message names. The newest file is named like `Kodi-build-N-YYYYMMDDTHHMMSSZ.log`.
3. [Open an issue](https://github.com/onlykappa/Kodi-Reimagined/issues/new). Say what you tapped, what you expected and what happened, then drag the `.log` file into the comment box. If GitHub says it is too big (25 MB), zip it first.
4. **Read the log before you post it.** It hides web links, magnets and common passwords and tokens, but it cannot catch everything, and this repository is public. Delete anything personal.

## What is in the repo

| Folder | What is in it |
| --- | --- |
| `migration/` | The app: the bundled bootstrap add-on, the portrait skin generator, bundled add-ons, iOS configuration |
| `scripts/` | Build, check, test and rig scripts |
| `docs/` | Decisions, progress, issues, design mockups, guides |
| `snapshot/`, `inventory/`, `reports/` | The sanitized configuration baseline, add-on inventory and validation reports |

## For AI agents and auditors

This project is built with AI coding agents. The rules they follow, the skills they use and the logs they keep are all in the open: start at [docs/ai](docs/ai/README.md), or point your own agent at it and ask what it would be told to do.

## Your content, your responsibility

- **Kodi Reimagined is a player.** It ships no movies, shows, sports or subscriptions of its own.
- **You choose what you connect.** Google Drive, AllDebrid, TorBox and Trakt are your own accounts, under their own terms.
- **Free channels are public streams.** Live TV lists come from third parties. Channels can change, move or stop at any time, and some are not available in every country.
- **No workarounds.** The app does not bypass logins, DRM or region limits, and DRM channels are not played.
- **Follow the law where you live.** Copyright, licensing and the terms of the services you use are your responsibility. If you use torrent sources, use a P2P VPN.
- **Not affiliated.** This project is not affiliated with or endorsed by Kodi, Apple, ESPN or any channel or service named here. Names are used only to say what works with what; they belong to their owners.

## Credits and licenses

Built on [Kodi](https://kodi.tv) (GPL-2.0-or-later) and a skin originally based on Arctic Fuse. Sports data from ESPN. Channel lists from [BuddyChewChew/app-m3u-generator](https://github.com/BuddyChewChew/app-m3u-generator) and [iptv-org](https://github.com/iptv-org/iptv), guides from [i.mjh.nz](https://i.mjh.nz). Bundled add-ons keep their own licenses.

**License:** the project's own code is released under the [GNU GPL v2](LICENSE), matching Kodi. Bundled third-party add-ons and libraries stay under their own licenses; check each one before reusing it.
