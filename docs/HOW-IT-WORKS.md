# How Kodi iOS works

A plain-language tour of what the app does and where each piece goes. The diagrams below draw themselves on GitHub; the same
pictures are in [docs/images](images/) for places that do not draw them. Everything here comes from the project's own docs and
code (links at the end of each section). Where something is not confirmed on the owner's phone, it says so.

> **In the app:** Settings, How it works shows the same steps in words (DEC-071; host-tested only, not yet seen on the phone).
>
> **Evidence:** diagrams are drawn from the documentation and source. They are not recordings of the app. Phone results need
> the owner's iPhone; see each section's note.

## The screens

Approved mockups (evidence class: mockup, rendered from `docs/design/`, not recordings of the app): how to watch, picking a quality,
the download queue, the activity sheet, Library status, a movie being prepared, the finished movie with Play on TV, the bell, and
the Favourites import. All are in [docs/images](images/) as `mock-*.png`.

| | | | |
|---|---|---|---|
| ![](images/mock-how-to-watch.png) | ![](images/mock-pick-quality.png) | ![](images/mock-season-qualities.png) | ![](images/mock-queue.png) |
| ![](images/mock-activity-sheet.png) | ![](images/mock-library-status.png) | ![](images/mock-movie-detail.png) | ![](images/mock-ready-play-on-tv.png) |
| ![](images/mock-bell-off.png) | ![](images/mock-bell-sheet.png) | ![](images/mock-import-report.png) | ![](images/mock-favourites-grid.png) |

## 1. Watching something

Tapping a movie or episode asks **How would you like to watch?** and lists what is available for that title. Umbrella is
optional: it appears only if you installed it yourself.

```mermaid
flowchart TD
    A([Tap a movie or episode]) --> B{How would you like to watch?}
    B --> U[Umbrella<br/>only if you installed it]
    B --> E[Elementum<br/>download, then watch]
    B --> G[Google Drive<br/>a copy you already have]
    B --> L[Files on this phone]
    U --> U1[Finds a live stream<br/>through its scrapers]
    U1 --> U2[Plays live<br/>no prepared copy, no AI Upscale]
    E --> E1[Pick a source] --> E2[Downloads and prepares it<br/>see section 2]
    E2 --> G
    G --> G1[Plays the prepared copy from Drive]
    L --> L1[Plays from phone storage]
    classDef opt fill:#2c2c2e,stroke:#0a84ff,color:#fff
    class U,U1,U2 opt
```

**With Umbrella:** a stream plays live from the sources Umbrella finds. Nothing is kept afterwards, so there is no prepared
copy for AirPlay and no AI Upscale (the upscaler works on prepared copies of downloads).

**Without Umbrella:** you still have Elementum downloads, your Google Drive library and files on the phone. A title you
downloaded once opens straight from its copy, and Continue Watching checks completed copies before it looks for a provider.

Sources: [ISSUES.md](ISSUES.md) (ISSUE-046, 047, 055, 091), [DECISIONS.md](DECISIONS.md) (DEC-039).

## 2. Downloading

**Download** on a movie, or **Download Season** on a show, runs the same pipeline. A season asks **Full season** or **Choose
episodes**. After you pick a source you choose **Download only** or **Download and watch after preparation**.

```mermaid
flowchart LR
    A([Download]) --> B[Elementum finds<br/>a source]
    B --> C[AllDebrid fetches it]
    C --> D[Original uploaded to<br/>Google Drive<br/>Kodi Downloads]
    D --> E[Prepare for Kodi<br/>and AirPlay]
    E --> F{Checks pass?}
    F -- yes --> G[The same Drive file is<br/>replaced by the prepared copy]
    F -- no --> H[Original kept<br/>problem shown in Notifications]
    G --> I([Ready in Library])
```

Nothing large stays on the phone: the movie is not stored locally. Cancelling, bad metadata or a missing account leaves
nothing behind.

Sources: [elementum-cloud-downloads.md](elementum-cloud-downloads.md), [DOWNLOAD-PREPARATION.md](DOWNLOAD-PREPARATION.md).

## 3. Preparing (conversion)

Preparing makes one file that plays in Kodi and over AirPlay, without a second copy and without lowering the picture.

```mermaid
flowchart TD
    S([Downloaded original]) --> V{Video}
    S --> A{Audio}
    S --> T{Subtitles}
    V -- H.264 or HEVC --> V1[Copied as it is<br/>same resolution, frame rate, HDR]
    V -- other --> V2[Converted<br/>source size, not 1080p]
    A -- AAC --> A1[Kept]
    A -- other --> A2[AAC, up to 5.1<br/>lossless and Atmos are not kept]
    T -- text --> T1[Kept as MP4 text tracks]
    T -- picture based --> T2[Cannot be kept in MP4<br/>original is kept and reported]
    V1 & V2 & A1 & A2 & T1 --> M[One MP4 with a seek index]
    M --> C{Duration, size, HDR,<br/>tracks and seeking checked}
    C -- all pass --> R[Replaces the original in Drive<br/>checksum verified]
    C -- any fail --> K[Original kept, job blocked and shown]
```

Preparing pauses while you play something, pauses when phone space is short, and carries on after a restart. It never deletes
the Drive movie before the new one is verified.

Sources: [DOWNLOAD-PREPARATION.md](DOWNLOAD-PREPARATION.md), [HANDOFF-R28.md](HANDOFF-R28.md).

## 4. Watching on a TV

```mermaid
flowchart TD
    A([Play on TV]) --> B{Which route?}
    B --> C[Roku with Media Assistant<br/>Kodi on the iPhone is the server]
    B --> D[Roku built-in AirPlay]
    C --> C1[HEVC within Roku limits<br/>keeps its picture]
    C --> C2[H.264 above 1080p<br/>is converted for the Roku]
    C --> C3[Video and audio sent in<br/>pieces of about six seconds]
    D --> D1[Prepared MP4 sent in<br/>byte ranges]
    D1 --> D2{Rejected?}
    D2 -- yes --> D3[One retry as 1080p H.264]
```

Use Media Assistant first for a 4K movie. Keep Kodi open on the iPhone while it plays: it is the server. Captions on a Roku
still follow the Roku's own setting.

**Not confirmed on the phone:** whether a given Roku decodes a given file. Host tests cannot show that.

Sources: [ROKU-STREAMING.md](ROKU-STREAMING.md), [AIRPLAY.md](AIRPLAY.md).

## 5. New episodes: the bell

A bell appears top right of a show page only when the show has an episode still to come.

```mermaid
flowchart LR
    A([Tap the bell]) --> B{Two switches}
    B --> C[Alert me<br/>a notification when it comes out]
    B --> D[Add to downloads automatically]
    C --> E[Checked when the app opens<br/>never searches or downloads]
    D --> F[Searched and downloaded<br/>through section 2]
```

Alert on with downloads off is for shows you only stream. Turning downloads off in Library settings leaves alerts working.

Sources: [DECISIONS.md](DECISIONS.md) (DEC-033, DEC-047), [FAVOURITES-IMPORT-BELL-RIG.md](FAVOURITES-IMPORT-BELL-RIG.md).

## 6. Favourites and list import

```mermaid
flowchart LR
    A([Library, Favourites]) --> B[Import a List]
    B --> C[Paste your list<br/>or choose a text file]
    C --> D[Only the names are read<br/>numbers, ticks and notes skipped]
    D --> E[Each name looked up with TMDb]
    E --> F[Added in list order<br/>first name is number 1]
    E --> G[Report at the end<br/>duplicates, questions, not found]
```

Sort by list order, year, name, list or date added. A movie you stopped part-way offers Continue Watching.

Sources: [FAVOURITES-IMPORT-BELL-RIG.md](FAVOURITES-IMPORT-BELL-RIG.md), [DECISIONS.md](DECISIONS.md) (DEC-047).

## 7. Sports

Library, then Sports (DEC-054). Evidence: drawn from `docs/SOURCE-SPORTS.md`, `docs/SPORTS-HANDOFF.md` and the code; **live playback is
still being tested on the phone and is not confirmed for every game**.

```mermaid
flowchart LR
    A([Library, Sports]) --> B[ESPN gives the games<br/>schedule, scores, live or upcoming]
    B --> C[Search for the same game<br/>league, both teams, start time]
    C --> D[The Crew]
    C --> E[The Loop<br/>where it is installed]
    D --> F[Sources listed for the game]
    E --> F
    F --> G[Pick one and watch]
    G --> H{Opens?}
    H -- no --> I[Try another source]
    H -- yes --> J([Playing])
    B --> K[Remind me<br/>before a game starts]
```

Sources: [SOURCE-SPORTS.md](SOURCE-SPORTS.md), [SPORTS-HANDOFF.md](SPORTS-HANDOFF.md).
