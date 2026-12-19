<div align="center">

# Kodi Reimagined

### Kodi, rebuilt for iPhone and Windows. Your library. Your accounts. Any screen.

[![iPhone build](https://img.shields.io/github/v/release/onlykappa/Kodi-Reimagined?include_prereleases&filter=build-*&label=iPhone&color=0a84ff)](https://github.com/onlykappa/Kodi-Reimagined/releases)
[![Windows test build](https://img.shields.io/github/v/release/onlykappa/Kodi-Reimagined?include_prereleases&filter=windows-*&label=Windows%20test%20build&color=bf8700)](https://github.com/onlykappa/Kodi-Reimagined/releases)
![Status](https://img.shields.io/badge/status-beta-bf8700)
![iOS](https://img.shields.io/badge/iOS-15.4%2B-111827)
![Kodi](https://img.shields.io/badge/Kodi-21.3_Omega-1f9ce0)
[![CI](https://img.shields.io/github/actions/workflow/status/onlykappa/Kodi-Reimagined/import-review.yml?label=CI)](https://github.com/onlykappa/Kodi-Reimagined/actions/workflows/import-review.yml)

https://github.com/user-attachments/assets/f3a96726-c508-493f-bc9b-ba9c70755876

<sub>A one-minute tour, built from the app's design boards. Windows builds are test builds.</sub>

### [Download from Releases](https://github.com/onlykappa/Kodi-Reimagined/releases)

[Install](#install) · [Features](#features) · [Setup](#first-launch) · [FAQ](#faq) · [Report a bug](#reporting-a-bug)

</div>

---

## What it is

A customized **Kodi 21.3** with its own skin for each screen:

- **iPhone:** a portrait, touch-first app. One unsigned IPA that sets itself up on first launch. **Works on iOS 15.4 and later (tested).**
- **Windows:** a wide, mouse-and-keyboard app. Test builds.

Free. No account needed for Live TV and Sports. Bring your own accounts for the rest.

## Features

| Feature | What it does | What you need |
| --- | --- | --- |
| **Streaming** | Pick a title, pick a quality, and the app picks the best source. | Needs your own **AllDebrid or TorBox** account |
| **Downloading** | Save titles to your own Google Drive, or to the phone's Files. Library shows what is ready and what is working. | Needs **AllDebrid or TorBox** |
| **Live TV** | Free channels from Pluto, Plex, Samsung, Roku, Tubi and more in one list. If one source fails, the app tries the next. | **No account** |
| **Sports** | Live and upcoming games from ESPN, a page per game with its sources, reminders and league filters. | **No account** |
| **AirPlay** | Send the player to your TV. | iPhone (Windows: on hold) |

**P2P streaming and downloading are in development.** Until then, streaming and downloading need AllDebrid or TorBox.

<details open>
<summary><b>iPhone and Windows, side by side</b></summary>
<br>

<table>
<tr>
<th width="26%">iPhone</th>
<th width="74%">Windows</th>
</tr>
<tr>
<td align="center"><img src="docs/images/live.png" width="210" alt="iPhone Live TV"><br><sub><b>Live TV</b></sub></td>
<td align="center"><img src="docs/images/win/live-for-you.png" width="640" alt="Windows Live TV"><br><sub><b>Live TV</b></sub></td>
</tr>
<tr>
<td align="center"><img src="docs/images/sports.png" width="210" alt="iPhone Sports"><br><sub><b>Sports</b></sub></td>
<td align="center"><img src="docs/images/win/sports-live-now.png" width="640" alt="Windows Sports, Live Now"><br><sub><b>Sports: Live Now</b></sub></td>
</tr>
<tr>
<td align="center"><img src="docs/images/settings.png" width="210" alt="iPhone Settings"><br><sub><b>Settings</b></sub></td>
<td align="center"><img src="docs/images/win/settings-windows.png" width="640" alt="Windows Settings"><br><sub><b>Settings</b></sub></td>
</tr>
<tr>
<td align="center"><img src="docs/images/home.png" width="210" alt="iPhone Home"><br><sub><b>Home</b></sub><br><br><img src="docs/images/library.png" width="210" alt="iPhone Library"><br><sub><b>Library status</b></sub></td>
<td align="center"><img src="docs/images/win/movie-details.png" width="640" alt="Windows movie page"><br><sub><b>Movie page</b></sub><br><br><img src="docs/images/win/sports-game.png" width="640" alt="Windows sports game page"><br><sub><b>Sports game page</b></sub></td>
</tr>
</table>

<sub>Design boards with made-up titles, not device screenshots. Windows boards: [docs/design/windows](docs/design/windows).</sub>

| | iPhone | Windows |
| --- | --- | --- |
| **Layout** | Portrait, touch first, native tab bar | Wide top bar: Home, Movies, Live, TV, Library, Search |
| **Controls** | Tap and swipe | Mouse hover and click, right-click menu, arrow keys |
| **AirPlay** | From the player | From the player |
| **Get it** | Unsigned IPA, install with SideStore | Installer or portable zip (test builds) |

</details>

<details>
<summary><b>More details: streaming, downloading, Live TV, Sports</b></summary>

**Streaming.** Tap a movie or episode and the app asks *How would you like to watch?* A title you downloaded once opens straight from its copy. Sources are found by the app itself once a debrid account is connected, with no add-on to install.

**Downloading.** **Download** on a movie, or **Download Season** on a show. The source is fetched through your debrid account, uploaded to a *Kodi Downloads* folder in your Google Drive, checked and prepared for Kodi and AirPlay, then shown as ready in Library. Nothing large is kept on the phone. A failed check keeps the original and explains the problem in Notifications. More: [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md).

**Live TV.** For you, Local, Sports, News and More, with an Edit page to choose what shows. Local news follows the area you type in. You can add your own playlists; yours rank first. ABC, CBS, NBC, Fox, CNN, ESPN and similar channels are not free outside their own apps, so they are not here. Free alternatives are listed under their own names (ABC News Live, CBS News 24/7, NBC News NOW, NFL Channel).

**Sports.** Each game page lists the sources found for that exact game (same league, both teams, start time). If one will not open, try another from the list. Set a reminder before a game starts.

</details>

## Install

| Device | Requirement | Tested on | Cost |
| --- | --- | --- | --- |
| **iPhone** | iOS 15.4 or later | iOS 15.4 (Iphone 7), and iOS 27.0.1 (Iphone 16 Pro) | Free |
| **Windows** | Windows 10/11, x64 | A real PC | Free |

**iPhone**

1. Download the IPA from [Releases](https://github.com/onlykappa/Kodi-Reimagined/releases). It is **unsigned** on purpose.
2. Install it with **SideStore**: tap **+**, choose the file and wait for it to sign and install.
3. Open the app and let first-launch setup finish. That's it.

**Windows (test builds, published as pre-releases)**

1. Download `Kodi-Reimagined-Setup-x64.exe` from [Releases](https://github.com/onlykappa/Kodi-Reimagined/releases) (the `windows-N` entries).
2. Run it. The build is unsigned, so SmartScreen warns you: choose **More info**, then **Run anyway**.
3. Newer builds install over the old one and keep your accounts and library. **Check for updates** is also inside the app.

> The portable zip has run on a real PC. The installer and the in-app updater are built by CI but not yet confirmed on a clean PC.

## First launch

A short **Set up Kodi** checklist lets you sign in to only what you want. Each sign-in is a short **code**: open the link, enter the code, and the step gets a green tick. Anything you skip comes back later as a card on Home.

| Service | Needed for |
| --- | --- |
| **AllDebrid or TorBox** | Streaming and downloading (either one) |
| **Google Drive** | Your download library (otherwise downloads stay in Files) |
| **Trakt** | A personalized Home (optional) |
| **Notifications** | Sports and new-episode alerts (optional) |

Live TV and Sports work without signing in to anything.

## FAQ

<details>
<summary><b>The app stopped opening after a week.</b></summary>

Apps signed with a free Apple account expire after seven days. SideStore can refresh them in the background once it is set up with its pairing file. If it has already expired, open SideStore and refresh.
</details>

<details>
<summary><b>The first launch looks frozen.</b></summary>

First launch installs the bundled add-ons and turns on the skin. Let it finish before closing the app.
</details>

<details>
<summary><b>Do I need AllDebrid or TorBox?</b></summary>

For streaming and downloading titles, yes: either one. P2P is in development. Live TV and Sports need no account.
</details>

<details>
<summary><b>A live channel will not play.</b></summary>

The app tries the channel's other sources for you. If none start within about 30 seconds you get a message, and a channel that keeps failing is hidden for a day.
</details>

<details>
<summary><b>Where is ESPN, CNN or HBO?</b></summary>

Those channels are not free outside their own apps, so they are not included. Free alternatives are listed under their own names.
</details>

## Status

- **iPhone (beta):** works on iOS 15.4 and later. Expect rough edges.
- **Windows (test builds):** runs on a real PC. Known issues: mouse-wheel steps on some pages, double-clicking an episode row.
- **In development:** P2P streaming and downloading.
- Every change is built and tested by CI. Account state, tokens, logs and media are never committed.

Roadmap and day-to-day notes: [ROADMAP.md](ROADMAP.md) · [docs/PROGRESS.md](docs/PROGRESS.md) · [docs/ISSUES.md](docs/ISSUES.md)

## Reporting a bug

1. In the app, open **Settings → Export diagnostic log** (Windows: **Settings → Tools and help → Export diagnostic log**).
2. On iPhone, find it in **Files → On My iPhone → Kodi → Kodi Logs**. On Windows, use the folder the message names.
3. [Open an issue](https://github.com/onlykappa/Kodi-Reimagined/issues/new): say what you tapped, what you expected and what happened, and drag the `.log` in (zip it if it is over 25 MB).
4. **Read the log first.** Common passwords and tokens are hidden, but not everything can be caught, and this repo is public.

## Your content, your responsibility

Kodi Reimagined is a **player**. It ships no movies, shows, sports or subscriptions. You choose what you connect (Google Drive, AllDebrid, TorBox, Trakt), under those services' own terms. Live TV lists are public streams from third parties and can change at any time. The app does not bypass logins, DRM or region limits. Copyright and licensing where you live are your responsibility; if you use torrent sources, use a P2P VPN. Not affiliated with or endorsed by Kodi, Apple, ESPN or any service named here.

## Credits and license

Built on [Kodi](https://kodi.tv) (GPL-2.0-or-later) and a skin originally based on Arctic Fuse. Sports data from ESPN. Channel lists from [BuddyChewChew/app-m3u-generator](https://github.com/BuddyChewChew/app-m3u-generator) and [iptv-org](https://github.com/iptv-org/iptv), guides from [i.mjh.nz](https://i.mjh.nz). Bundled add-ons keep their own licenses.

The project's own code is under the [GNU GPL v2](LICENSE). Built with AI coding agents; their rules and logs are open in [docs/ai](docs/ai/README.md).
