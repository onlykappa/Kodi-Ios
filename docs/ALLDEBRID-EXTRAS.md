# AllDebrid recovery and supported-host checking

Owner authorization: 2026-12-01, following review of PR #62. This implementation
extends the existing integrated AllDebrid-to-Drive worker. No IPA/release/merge.

## What changes for a download

A newly submitted magnet retains its AllDebrid ID and a private SHA-256 credential
fingerprint. This is an association, not exclusive ownership. If AllDebrid reports
failure while fetching, read back the magnet and verify ID, hash, credential
association and failed status. One restart may be sent. The attempt marker is saved
before POST, merged across concurrent queue writes and shared by episode jobs using
the same account/ID/hash. Reset fetch-progress timers after successful restart.
If it fails again, normal Download problems behavior applies. A network timeout
cannot cause repeated restart POSTs. Ready/processing, wrong-account, wrong-hash and
legacy unverified records never qualify. Existing Retry still works; old records
can acquire an association when resubmitted. No account-wide recovery sweep is added.

For non-internal HTTP(S) links that the worker unlocks, consult cached public host,
streaming-service and redirector domains before unlocking. A fresh authoritative
unlisted result gives the existing unsupported-host error path without sending the
source link to the metadata endpoint. Match exact domains or subdomains, never
suffix lookalikes. Cache success six hours; missing/invalid/offline metadata is
unknown for five minutes and normal unlock proceeds. Internal AllDebrid domains
bypass the lookup. Optional metadata failure does not change account/source health.
This is unlock-stage checking, not pre-ranking every Umbrella source or checking
account quota. Direct-source downloads retain their existing bypass.

## Deliberately deferred

- Automatic remote deletion: upload may return an existing/shared magnet. No reliable
  exclusive-ownership contract was established, so this change never calls delete.
- Instant batch torrent cache lookup: current public documentation has no magnet/instant
  endpoint, but Umbrella's own client still calls it (POST magnet/instant). 2026-12-06: the owner's log showed it refused. `AllDebrid.cached` now uploads up to 12 chosen hashes through `magnet/upload`, reads `ready` and deletes the not-ready ones (ISSUE-639). Not verified on a live account. Uncached does not mean dead.
- Streaming quality picker: unlock documents alternate streams for some supported
  video links, not general transcoding of torrent files. A controlled eligible-link
  and Kodi playback experiment is needed before promising that feature.

## API evidence

Reviewed https://docs.alldebrid.com/ on 2026-12-01:
`GET /v4.1/magnet/status` (id, hash, statusCode), `POST /v4/magnet/restart`
(single id; MAGNET_PROCESSING rejects ready/processing), and `GET /v4/hosts/domains`
(hosts/streams/redirectors). Streaming qualities use `link/unlock` then
`link/streaming` where stream metadata exists. Public docs are not live account tests.

## Verification and limits

Synthetic API tests and real disk-backed queue tests cover recovery, one-shot durable
POST behavior, shared records, wrong account/hash/ID/status, legacy records, concurrent
enqueue writes, timer reset, host metadata caching/expiry/failure/malformed replies,
domain boundaries, redirects/stream domains, internal links and source-health behavior.
No real account calls, remote deletion, API keys or media fixtures are used. Existing
queue, source, token, terminal-error and Drive-copy suites are checked separately.
Phone behavior, actual service acceptance and eligible alternate-stream playback
remain unverified. No new UI or layout is introduced.

## Merged with the TorBox pool (2026-12-05)

The download service no longer builds a plain AllDebrid client: it uses `debrid_pick.drive_api`, one pool over AllDebrid and TorBox. Host checking is switched on
there with `services(..., validate_hosts=True)` (other callers keep it off). The pooled api passes `account_key`, `magnet_info` and `restart` through to AllDebrid
only: a TorBox id (tagged `tb:`) never gets an account key recorded, has no recovery record and cannot be restarted, and a failed TorBox torrent ends with
TorBox's own wording. Tests: `WithTorBoxPool` in `scripts/test_alldebrid_extras.py`.
