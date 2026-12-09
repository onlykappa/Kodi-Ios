# Sports stream sources: what the repository records (2026-12-04)

Built from docs/ISSUES.md (to ISSUE-515, 2026-11-29), docs/archive/SPORTS-HANDOFF.md, docs/PROGRESS.md and reports/*.json by a read-only review. "Phone" = an owner iPhone log; "rig" = the desktop
Kodi rig; "host" = unit tests only. Only a few log lines back the phone entries; the raw logs are not in the repository. Newer phone logs may change this table.

| Source | Via | Played a picture | Failed | Status |
|---|---|---|---|---|
| Crew TS | Crew | phone: 1088p 59 fps, 9.6 s tap to picture (ISSUE-393 timing) | none found | works |
| Crew MUT | Crew | phone: picture 7.4 s after dispatch (ISSUE-510) | none found | works |
| Crew 720 | Crew | none found | phone: `parseDOM` missing, then unplayable `$doregex` (ISSUE-393) | the app skips to the next source; Crew's own defect remains |
| LiveFeeds | own and Loop | phone: "verified playlist, playing" (ISSUE-510) | ISSUE-511: wrong content type through JetProxy | fix host-tested only; needs a phone retest |
| 720pStream | own and Loop | none found | ISSUE-511 as LiveFeeds; no verified stream for two hockey games (ISSUE-513) | fix host-tested only; needs a phone retest |
| FawaNews | Loop and own | rig and Deck only, never an iPhone | one link: upstream 403 | unproven on the phone |
| Embedsport2 | Loop | none found | phone: SSL error (ISSUE-366) | not fixed |
| EmbedHD API | Loop | none found | listed, "fetched 0 items" (ISSUE-505) | not working |
| ReedStreams, XYZAlt, StreamEastVG, MethStreams | Loop | none found | "Empty response" (ISSUE-501) | not working |
| StreamsCenter | own | none found | HTTP 403 (ISSUE-509) | dropped |
| Foxxy / CDNLiveTV | Loop | none found | modal dialog over Sports | excluded |

Counts: The Loop's priority list names 9 sites (38-43 routes discovered, at most 12 read per search); The Crew is read through its own menus (NFL, NHL, NBA, MLB, college
football and basketball, soccer, UFC, F1, golf, and "Full live sites"), whose underlying sites this review did not open; JetExtractors has 62 modules, none live-tested.
Where the time goes: a Crew search walks up to 24 folders (150 s cap; about 110 s with no match was logged), a Loop search 11-18 s to discover routes and 13-27 s to the first
site, the own scrapers 25 s; a Crew stream that works starts in about 7-10 s.
Rights (docs/SOURCE-PRESERVED-ARCHIVES-RIGHTS.md, DEC-066): JetExtractors is MIT (its `jsunpack.py` is GPL-3 and not copied); The Loop 8.4 is GPL-2.0-or-later; Crew's remote
modules have no declared licence and stay private. DEC-062 says not to import the protected JetExtractors on the Crew path.
Reading: only Crew TS, Crew MUT and LiveFeeds are recorded as playing on the phone, so a port of the other Loop sites has no play evidence to build on.
