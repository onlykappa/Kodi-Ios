"""Torrents Elementum holds only because a peer-to-peer stream used them (owner, 2026-12-07: "i dont remember asking to download that movie").

A streamed torrent stays in Elementum's list after the picture closes; every later resume of the engine and every app start let it carry on downloading to 100 %, and the Drive
uploader then filed the finished file as if it had been a download (log 25c87300: Road to Ninja, streamed on 6 Dec in build 1077). The hash of every torrent a stream started is
written here; the stream's own end removes it, and the Drive loop removes what is left (an app closed mid-stream) instead of uploading it. Plain Python.
"""
import json
import os

NAME = 'p2p-streams.json'


def _path(state_dir):
    return os.path.join(state_dir, NAME)


def hashes(state_dir):
    try:
        with open(_path(state_dir), encoding='utf-8') as f:
            data = json.load(f)
        return {str(h).lower() for h in data} if isinstance(data, list) else set()
    except (OSError, ValueError):
        return set()


def _save(state_dir, found):
    try:
        os.makedirs(state_dir, exist_ok=True)
        with open(_path(state_dir), 'w', encoding='utf-8') as f:
            json.dump(sorted(found), f)
    except OSError:
        pass


def note(state_dir, info_hash):
    info_hash = str(info_hash or '').lower()
    if info_hash:
        _save(state_dir, hashes(state_dir) | {info_hash})


def discard(state_dir, info_hash):
    _save(state_dir, hashes(state_dir) - {str(info_hash or '').lower()})


def split(torrents, state_dir):
    """(streamed, others): Elementum's torrent rows whose id is a streamed hash, and the rest."""
    mine = hashes(state_dir)
    streamed = [t for t in torrents or [] if str(t.get('id') or '').lower() in mine]
    return streamed, [t for t in torrents or [] if t not in streamed]
