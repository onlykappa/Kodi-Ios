# The open record: what each open was (ISSUE-775)

Owner, 2026-12-15: the log of build 1366 held seven Drive opens (first picture 1.3 / 3.5 / 4.6 / 4.7 / 5.1 / 6.2 / 6.2 s) with no title, size or source, so nobody could say which open was which or whether a number was a first or a second open. The existing line `Kodi iOS open record:` (open_timing.record) now carries the missing facts, and the same fields go out once as a JSON diagnostic (`Kodi iOS diagnostic {"component":"open","event":"record",...}`, `diagnostics.event`). Host-tested only; not yet seen on a phone.

## Where it comes from
- `open_facts.py` (pure): one Home window property `KodiIOS.OpenFacts` (small JSON) is reset at every tap, noted by whoever knows something, read by the service at the first picture. `clean()` and `file_name()` take out addresses, queries, bars and long id-like runs (24 or more letters, digits, `_`, `-`).
- Notes at the source: `own_play._main` (title, kind, season, episode, type, then file name, size and quality of the chosen release; hits `source_list` and `link_cache`), `remote_media.for_kodi` (route, first block time, hit `resume_cache`), `ios_library.mark_open(via, hit, **facts)` (library, Continue: title, kind, season, episode, hit `link_cache`), `live.mark_opening` (type live).
- Stage marks: `own_pipeline.line` marks `found` (`find total=`), `ranked` (`rank top=`) and `picked` (`quality wanted=`) through `own_pipeline.TRACE`; `open_trace` already marks `link` and `handover`; `open_trace.finish` keeps the seconds since the tap for the record.
- At the first picture the service (`open_collect.fields`, called by `open_timing.check_moving`) reads what Kodi reports (title, codec, resolution, duration), the file size (disk for a downloaded file, the Drive proxy's size table for a proxy URL, the cache's `size` for a hand-over), requests and bytes (the cache's `http_requests` and `read_bytes`; the Drive proxy's request count since the open began), the network (`cache_tune.link_kind`), and the open number (`open_facts.open_number`, per title in this session).

## Fields (added after the existing ones, in this order; `-` means unknown, a field is left out when it does not apply)
| Field | Meaning |
|---|---|
| `open` | first, second, third, 4th ... open of this title in this session (kind, title, season, episode; else the file name) |
| `via` | how the open started (library, own, umbrella, continue, live ...) |
| `type` | Drive, debrid stream, downloaded, live, sports |
| `route` | proxy (Drive proxy), prepared, cache or direct (stream hand-over), local |
| `net` | wifi, cellular, other |
| `title`, `kind`, `season`, `episode` | movie or episode; show title for an episode |
| `file` | file or release name as opened (no address, no id) |
| `size` | bytes |
| `container` | from the file name extension (mkv, mp4 ...) |
| `vcodec`, `res` | what Kodi reports for the playing video |
| `kbps`, `dur` | average bitrate (size over duration) and duration in seconds |
| `frag_index` | yes when the Drive proxy holds the file's fragment index (mfra), no when it does not, `-` for other routes |
| `caches` | layers that answered: resume_cache, link_cache, source_list, drive_warm (the Drive proxy's warm head or cached blocks); `none` |
| `t_find`, `t_rank`, `t_pick`, `t_resolve`, `t_handover` | seconds since the tap when the search finished, ranking finished, the person picked, the link was resolved, the link was handed to Kodi |
| `t_first_block` | seconds the first opening block of the cache took (its own duration, not since the tap) |
| `t_ready` | seconds since the tap when Kodi's streams were ready |
| `kodi_s` | Kodi's own open: streams ready minus hand-over (a duration) |
| `t_picture` | seconds from the tap to the first picture (same as the old `first picture`) |
| `reqs`, `bytes` | requests and bytes read through the cache or proxy before the picture |
| `proxy_warm` | yes or no: the Drive proxy answered from warm data during this open |

All `t_` fields except `t_first_block` are marks in seconds since the tap, so the stages read as a timeline. The existing `stages` text and `first picture` stay as before, so older tools still parse the line.

## Sample (sanitized, placeholder title)
```
Kodi iOS open record: via=own | source=- | route=cache 3/3 wait 0.0 s | tap=- | streams ready 9.6 s | stages resolve 6.2 s, handoff 1.7 s | first picture 14.3 s | open=second | via=own | type=debrid stream | route=cache | net=wifi | title=Title A | kind=episode | season=2 | episode=9 | file=Title.A.S02E09.2160p.mkv | size=2621445839 | container=mkv | vcodec=hevc | res=2160 | kbps=14716 | dur=1425 | frag_index=- | caches=resume_cache,link_cache | t_find=2.1 | t_rank=2.4 | t_pick=5.0 | t_resolve=6.2 | t_handover=7.9 | t_first_block=2.3 | t_ready=9.6 | kodi_s=1.7 | t_picture=14.3 | reqs=14 | bytes=31457280
```
The JSON diagnostic carries the same fields (`open`, `via`, `type`, ... `proxy_warm`) plus the build context the diagnostics module adds.

## Windows
Windows runs the same shared `open_timing`, `open_trace`, `open_facts` and `own_play` code, so the field names are the same. Fields that need the iPhone's Drive proxy counters or the app's cache hand-over are present only where those run. Nothing here is guarded by `os.name`.

## Not covered / limits
- Sports opens carry `type=sports` only where the open names it in `via`; no sports-specific facts are noted.
- A Drive open's title comes from Kodi's labels (the library entry's name); the file name is the proxy URL's last part.
- `frag_index` is only known for Drive proxy URLs. `proxy_warm` counts warm head, tail and cached-block answers together.
- Counts of requests are per cache source or per proxy since the open began; a second open on the same cache source continues its counters.
