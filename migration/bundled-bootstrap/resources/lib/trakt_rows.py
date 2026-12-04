"""Hides the Trakt "Recommended ... For You" rows (TMDb Helper trakt_becauseyouwatched) until Trakt is signed in (owner, 2026-12-03).

Without a Trakt sign-in those rows are empty, so a fresh install shows a blank gap on Home. The rows are hidden with the same
"disabled" flag Tabs & Rows uses, and marked "auto_hidden" so this module only ever undoes its own hiding: a row the person
turned off stays off, and a row they turn back on while signed out stays on. Pure logic: no Kodi modules."""
import rows_editor

LISTS = tuple(lst for _, _, lst in rows_editor.TABS)
NEEDS = ('info=trakt_becauseyouwatched', 'info=trakt_recommendations')     # both return nothing (and log an error) until Trakt is signed in
MARK = 'auto_hidden'


def needs_trakt(row):
    path = str(row.get('path') or '')
    return any(n in path for n in NEEDS)


def apply(rows, signed):
    """(rows, changed): the list with the Trakt rows hidden (not signed in) or put back (signed in, and only if this module hid them)."""
    out, changed = [], False
    for row in rows:
        if needs_trakt(row):
            hidden = str(row.get('disabled') or '').lower() in ('true', '1')
            if not signed and not hidden and MARK not in row and not row.get('kept_on'):
                row = dict(row, disabled='true')
                row[MARK] = 'trakt'
                changed = True
            elif not signed and MARK in row and not hidden:
                row = {k: v for k, v in row.items() if k != MARK}      # the person turned it on: it stays on
                row['kept_on'] = 'true'
                changed = True
            elif signed and MARK in row:
                row = {k: v for k, v in row.items() if k not in ('disabled', MARK)}
                changed = True
        out.append(row)
    return out, changed


def sync(profile, signed):
    """Hide or restore the rows in every tab's list; the lists that changed (empty when nothing did)."""
    changed = []
    for lst in LISTS:
        rows = rows_editor.load(profile, lst)
        if not rows:
            continue
        new, did = apply(rows, signed)
        if did:
            rows_editor._write(rows_editor.path_of(profile, lst), new)
            changed.append(lst)
    return changed
