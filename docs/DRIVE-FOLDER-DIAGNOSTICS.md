# Drive library discovery and diagnostic interpretation

## Confirmed source path

`prepare_downloads.Queue.scan` calls `library_scan.remote_files`.
For BOTH Movies and TV Shows, `drivelibrary.find_folders` starts at Drive `root`,
queries exact `Kodi Downloads` folder names, then the exact section name under each
matching parent. Each query follows pagination and returns all matching folder IDs;
IDs are deduplicated. It is a fresh GET, not `Drive.folder`'s uploader cache. The scan
then walks all discovered descendant folders, accepting supported video extensions
with positive sizes. Shortcuts are classified but not traversed. Trashed folders,
other names/parents and inaccessible entries are outside that discovery path.
`Queue.unique` subsequently selects one media copy; this pre-existing behavior is
separate from exact file-ID discovery and the UI worker duplication fixed in PR #75.

## Phone evidence and limits

Build 885 initially listed 17 movies and one TV video. After the owner moved episodes
into the newer TV folder, a fresh scan listed 17 movies and 105 TV videos. The owner
confirmed immediate visibility. Earlier screenshots showed two differently capitalized
TV folders. This supports a location/discovery mismatch; neither old logs nor moving
files establishes which exact name, parent ID or grant visibility originally excluded
all episodes. `drive.file` restricts visibility, but the older movies were visible:
“all old files are inaccessible” is not justified. No automatic renaming, scope change,
folder creation, migration or deletion is added by these diagnostics.

## New log records

- `library folder probe:` runs whenever the background scan supplies its diagnostic
  callback, even when an exact TV root exists. Per-section counts preserve selected
  root references, omitted-reference count, folders/empty folders/revisits, video and
  entry-kind counts. Parent-list candidates identify movies/TV by fixed categories,
  exact/case/spacing match, selected flag, anonymous parent and candidate reference.
  This reveals a selected empty exact folder beside a visible differently named one.
- References are truncated HMACs with a random in-memory process key. They correlate
  IDs only during that Python process; they reset after restart and cannot be compared
  across independently running interpreters. No raw Drive IDs, names, account details,
  access tokens, page tokens or response bodies are returned by the new probe.
- `library reconciliation:` counts listed entries, distinct/repeated IDs, retained
  media candidates, added/missing previous scan IDs, listing-only and inspection mode.
  A missing ID means absent from this scan, NOT proof of deletion or lost permission.
- `library scan result:` counts indexed videos, ready items, metadata failures and
  pending inspection. “Ready” is library classification, not verified phone playback.

## Bounds and uncertainty

Parent sampling remains at most three parent roots/three child-list pages, with a
10-second inter-request budget and 24 candidate summaries. Overflows are explicit;
`complete` describes parent-list coverage, while `candidate_overflow` separately
indicates summarized candidates omitted. Selected-root references are capped at 24
per section. The ordinary exact-name lookup and recursive media scan retain existing
pagination/timeouts; an in-flight diagnostic request also retains transport retries.
`scan_ms` includes discovery and the probe. Sequential lookups can observe changes
between calls. Zero candidates cannot distinguish invisible entries from absent ones.
No extra file metadata requests, mutations or broad Drive-wide search are introduced.

Host fixtures verify both sections, healthy-root probing, selected-ID correlation,
redaction, empty folders, caps, pagination, failures, cancellation and the real scan
logger wiring. Updated diagnostic output has not been exercised on the owner's phone.
