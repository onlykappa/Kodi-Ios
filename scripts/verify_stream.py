"""Does a live stream really play? ffmpeg opens the address (following redirects, master and media playlists, init segments and keys exactly as a player does), decodes
SECONDS of picture AND sound, and this script counts the decoded frames and audio. A reachable address is not a working stream.
Run: python3 -B scripts/verify_stream.py [--seconds N] URL [URL ...]  -> one line per stream (PASS/FAIL, why, size, frames, time); exit 1 if any failed.
Proves the stream decodes from THIS machine (one IP, one country, ffmpeg not Kodi); says nothing about the iPhone. DRM streams are not attempted."""
import os
import re
import subprocess
import sys
import time

CA = '/root/.ccr/ca-bundle.crt'
UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15'


def check(url, seconds=8):
    env = dict(os.environ)
    if env.get('HTTPS_PROXY'):
        env['http_proxy'] = env['HTTPS_PROXY']           # ffmpeg tunnels https through this
    cmd = ['ffmpeg', '-hide_banner', '-nostdin', '-v', 'info', '-user_agent', UA, '-rw_timeout', '15000000']
    if os.path.exists(CA):
        cmd += ['-tls_verify', '1', '-ca_file', CA]
    cmd += ['-i', url, '-t', str(seconds), '-map', '0:v:0', '-map', '0:a:0', '-f', 'null', '-']
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=seconds + 60)
    except subprocess.TimeoutExpired:
        return False, 'timed out'
    err = p.stderr
    took = time.time() - t0
    if re.search(r'SAMPLE-AES|keyformat|widevine|fairplay', err, re.I):
        return False, 'DRM: not played'
    frames = re.findall(r'frame=\s*(\d+)', err)
    size = re.search(r'Stream #0:\d.*Video: (\w+).*?, (\d{3,4}x\d{3,4})', err)
    audio = re.search(r'Stream #0:\d.*Audio: (\w+)', err)
    if p.returncode != 0 or not frames or int(frames[-1]) < 5:
        tail = [l for l in err.splitlines() if re.search(r'error|failed|invalid|403|404|forbidden|denied', l, re.I)]
        return False, (tail[-1].strip()[:90] if tail else 'no picture decoded (rc %d)' % p.returncode)
    if not audio:
        return False, 'picture only, no audio stream'
    return True, 'ok %s %s + %s, %s frames in %.1fs' % (size.group(1) if size else '?', size.group(2) if size else '?', audio.group(1), frames[-1], took)


if __name__ == '__main__':
    args, seconds = sys.argv[1:], 8
    if args[:1] == ['--seconds']:
        seconds, args = int(args[1]), args[2:]
    bad = 0
    for u in args:
        ok, why = check(u, seconds)
        bad += not ok
        print('%s  %s  %s' % ('PASS' if ok else 'FAIL', why, re.sub(r'(X-Plex-Token=)[\w-]+', r'\1<redacted>', u)[:100]))
    sys.exit(1 if bad else 0)
