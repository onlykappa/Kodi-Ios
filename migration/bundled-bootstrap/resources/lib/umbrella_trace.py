"""One log line per source Umbrella's playItem tries (owner logs fb4b51dc and 21fa3ad1, Black Clover S02E09: Umbrella went through 20+ sources and never started the
player, and its own code logs nothing). Adds only xbmc.log calls to Umbrella's sources.py; no behaviour changes. A line says the source's number, whether the resolve gave
a link, why that link was skipped (no link / not a video type) or that the player was handed it, and any exception's type. Never a link, name or token.
Best effort: an Umbrella version whose playItem differs is left alone and the app carries on."""
MARK = '# KODI-IOS-PLAYITEM-TRACE'
def _log(indent, expression):
    """A try/except around one xbmc.log call, so a trace can never break Umbrella."""
    return (indent + "try: __import__('xbmc').log('Kodi iOS umbrella play: ' + (" + expression + "), __import__('xbmc').LOGINFO)\n"
            + indent + "except Exception: pass\n")


def install(path):
    """True when Umbrella's playItem now logs; False when already done or when the anchors are not found."""
    from pathlib import Path
    path = Path(path)
    if not path.is_file():
        return False
    text = path.read_text(encoding='utf-8')
    if MARK in text:
        return False
    start = text.find('\tdef playItem(')
    end = text.find('\n\tdef ', start + 10) if start >= 0 else -1
    if start < 0 or end < 0:
        return False
    body = text[start:end]
    lines = body.splitlines(keepends=True)
    out, done = [], {'none': False, 'type': False, 'play': False, 'err': False}
    for number, line in enumerate(lines):
        stripped = line.strip()
        indent = line[:len(line) - len(line.lstrip())]
        if stripped == 'if not self.url: continue' and not done['none']:
            out.append(indent + 'if not self.url:\n')
            out.append(_log(indent + '\t', "'source %d of %d: resolve gave no link' % (i + 1, len(resolve_items))"))
            out.append(indent + '\tcontinue\n')
            done['none'] = True
        elif stripped.startswith("log_utils.log('Playback not supported for (playItem())") and not done['type']:
            out.append(_log(indent, "'source %d of %d: link has no video file type, skipped (ends .%s)' % (i + 1, len(resolve_items), str(self.url).split('?')[0].rsplit('.', 1)[-1][:6])"))
            out.append(line)
            done['type'] = True
        elif stripped == 'from resources.lib.modules import player' and not done['play']:
            out.append(_log(indent, "'source %d of %d: handing the link to the player' % (i + 1, len(resolve_items))"))
            out.append(line)
            done['play'] = True
        elif stripped == 'except: log_utils.error()' and number > 0 and 'return self.url' in ''.join(lines[max(0, number - 3):number]) and not done['err']:
            out.append(indent + 'except Exception as _kodi_error:\n')
            out.append(indent + '\tlog_utils.error()\n')
            out.append(_log(indent + '\t', "'source %d: exception %s' % (i + 1, type(_kodi_error).__name__)"))
            done['err'] = True
        else:
            out.append(line)
    if not (done['none'] and done['play']):
        return False
    patched = text[:start] + ''.join(out) + text[end:] + '\n\n' + MARK + '\n'
    try:
        compile(patched, str(path), 'exec')
    except SyntaxError:
        return False
    path.write_text(patched, encoding='utf-8')
    return True
