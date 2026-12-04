# Free archive source (idea, owner 2026-12-03). Not built.

**Goal:** a source that needs no account, no AllDebrid and no VPN, so a fresh install with no sign-in still has something to play and the app has a backup if AllDebrid or Drive fail.

**Candidate:** Internet Archive Theater (IAT), a Kodi add-on for archive.org by PythonTrousers (page: https://pythontrousers.github.io/kodi/iat, v1.0.0). Read from its web page only; the add-on's code and licence were not read (the repository was outside this session's GitHub access).

**What the page says it does:** movies, TV and audio search, curated collection shortcuts, favourites, resume data, a background download manager, stream choice by resolution and size, settings for preferred formats. It calls itself a rewritten fork of gujal's `plugin.video.archive.org`.

**Limits:** archive.org is public-domain and archived material (old films, classic TV, VHS and Laserdisc rips), so it is a bonus source, not a replacement for AllDebrid or TMDb Helper search. Its pages are Kodi's standard lists, so they need wrapping to match the portrait skin (a Home row or a Library entry). The page has an "HTTP2 troubleshooting" section.

**To check before building anything:**
1. Licence: may we bundle it, or must we link to its own repository?
2. Install route: a zip we can ship in the IPA, or its repository only (needs internet at set-up).
3. Works on iOS Kodi 21.3 and the bundled Python.
4. Where it appears (a Home row, Library, or a source choice), and whether it can use our Drive download path.
5. Confirm on the iPhone 7 (fresh install, no VPN) that archive.org streams play.

**Status:** nothing coded, nothing tested on a phone. Add a ROADMAP and ISSUE entry when work starts.
