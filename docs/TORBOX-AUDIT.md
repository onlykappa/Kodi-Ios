# TorBox audit: what exists for downloads (read-only, 2026-12-06)

Source reading only (`torbox.py`, `torbox_account.py`, `torbox_token.py`, `torbox_signin_ui.py`, `debrid_pick.py`, `debrid_drive.py`, `own_pipeline.py`) and the tests. **Nothing here is proven on the phone, and no TorBox
account has been used by this audit.** The owner decides about paying for it.

## What exists
| Piece | Where | State |
|---|---|---|
| TorBox API client (user, cached check up to 100 hashes, add magnet, status, files, direct link) | `torbox.py` | written, `test_torbox.py` passes (doubles) |
| Sign-in (device code), key kept in the app's profile, "TorBox unavailable" circuit after 3 failed calls | `torbox_account.py`, `torbox_token.py`, `torbox_signin_ui.py` | written; sign-in UI exists |
| Service choice and automatic failover (AllDebrid first, TorBox second; a service that failed 3 times in a row is moved to the end, not dropped) | `debrid_pick.services`, `drive_api` | written; used by `service.py:1062` for the Drive queue and by `integrated_stream` for streaming |
| Cache check for ranking (batched per service that can answer) | `own_pipeline.check` (line ~198) | written for both services |
| TorBox torrent ids in the Drive queue (`tb:<torrent>:<file>`), `service_of(job)` names the service in notices | `debrid_pick.TorBoxApi`, `debrid_drive.service_of` | written |

## Gaps and honest caveats
1. **A job stays on the service it started on.** A job already fetching on AllDebrid keeps polling AllDebrid; only a NEW job moves to TorBox (stated in `debrid_pick.py` header). So "AllDebrid died mid-download" does not hand over.
2. **TorBox failure states are undocumented in `torbox.py`**: a TorBox torrent that never finishes ends through the stall rule (`FETCH_STALL`), not immediately.
3. **TorBox file ids and links are not the same shape as AllDebrid's**; `TorBoxApi.files/unlock` adapt them. Pack/episode picking (`alldebrid.pick`) is shared, so a season pack on TorBox relies on that adaptation. There is no test that downloads a season pack through the TorBox double end to end (`test_debrid_drive*` use `FakeAPI` shaped like AllDebrid).
4. **Magnet cleanup after upload** is not implemented for either service (plan step 5); for TorBox it needs its own delete call, which `torbox.py` does not have.
5. **Own Download front door** (plan step b) must check cached state on both services; `own_pipeline.check` already does, but the queued job does not remember *which* service reported it cached, so a job could be added on the other service and not be instant.
6. Real-world unknowns (need an account and the phone): rate limits, how long TorBox takes on an uncached torrent, whether the direct link works with Drive's range reads, plan limits.

## Suggested next steps (when the owner wants them)
- Tests: a season pack and an episode through a TorBox double in `debrid_drive` (host only).
- Remember the cached service on the job so the same service is used.
- Add TorBox delete-after-upload with AllDebrid's.
- Then a phone test with a TorBox account the owner chooses to pay for.

## Related change made in this PR (order item a)
`debrid_drive.step`: when a service does not answer (`Busy`: offline, timed out, refused, unreadable) the job stays queued, shows "Waiting for AllDebrid" (or TorBox), retries on the usual 15 s to 5 min back-off and **never counts toward giving up**
(before, an HTTP 403/429/451 answer counted toward 20 tries and then failed the job). Queueing itself already needs no service. Tests: `test_debrid_drive.ServiceDown`. Not proven on the phone.
