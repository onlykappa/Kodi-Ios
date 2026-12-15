# Performance baseline (owner targets, both editions, all future versions)

Set by the owner on 2026-12-14. Applies to the Windows edition and the iPhone edition, and to every future build of either.

## Targets (tap to first picture)

| What | Target | Notes |
|---|---|---|
| Stream, first open, 1080p or lower (debrid) | 10 s or under | Aim for 5 s. Includes find, resolve, hand-over, open, demuxer. Time spent choosing a quality in the sheet does not count. |
| Stream, first open, 4K (debrid) | 15 s or under | Owner, 2026-12-14. Best match stays by the usual ranking; the 1080p-first rule was dropped (no speed gain measured). |
| Downloaded film or episode (Drive) | under 3 s | Warm (page was open or recently played) and cold alike is the goal. Until the cache and open path are fixed, a cold first open of a big file may exceed it: report it, do not hide it. |
| Continue / re-enter a stream or film already played (exit, come back in, resume) | under 5 s | Same link and route as before, remembered and saved, so it must be faster than a fresh open: reuse the remembered link, the remembered hand-over route and the resume cache, do not search or resolve again unless the link expired. iPhone log 2026-12-14: Black Clover continue 14.4 s, FAIL; logs show 'Continue did not use the remembered link' on both editions. |
| Sports and Live streams | under 5 s | Sports opening card must never delay the stream. |
| Stream to AirPlay (tap Play on TV to the first picture on the TV, streamed title) | 30 s or under (relaxed from 20 s, owner 2026-12-15; AirPlay work comes last) | Owner, 2026-12-15. iPhone today takes about 30 s all together (owner estimate, not yet measured with a log). Includes find, resolve, prepare or convert for the TV, connect, first picture on the TV. Measure on both editions, 3+ runs, Bedroom (2) only. |
| Title, show, movie and search page content | 1 s | First useful content drawn, the rest may fill in. |

## How it is measured (same on both editions)

1. Start: the user's tap or click that starts playback. End: first picture with the playback clock moving.
2. Source of truth: the app's own log line. iPhone: `Kodi iOS open timing: ... first picture ... after the tap`. Windows must log the same line format (the PC engineer adds it if missing). Stopwatch numbers are fine as a cross-check, labelled as such.
3. Each check is at least 3 runs per case. Report the median and the worst run. A case passes when the median meets the target and the worst run is within 1.5 times the target.
4. Cases: stream (a 1080p source and a 4K source), Continue of a stream, downloaded film (warm and cold), downloaded episode, a live channel, a live sports game. Use titles that were not hammered, because Google limits downloads per file and account.
5. Evidence class: PC log (Windows, "proven on the PC"), iPhone log (the owner's device). Rigs and code reading are not proof.
6. Every release candidate gets one table: case, target, median, worst, PASS or FAIL, log line. A FAIL stays on the list and is never erased.

## Rules

- A change that makes any case slower than its last measurement is a regression and must be reported before the build goes out.
- Shared code (`migration/bundled-bootstrap`) changes need a measurement on both editions or a guard that keeps the other edition unchanged.
- Do not trade away a target by waiting: no hand-over or warm-up step may wait more than 1 s before falling back to the direct route.
