"""Normalize autoconf's quoted compiler commands into Meson argument arrays."""
import ast
from pathlib import Path
import shlex
import sys


def configure_source(source):
    """Set the dialect before autoconf renders *all* compiler consumers."""
    anchor = 'platform_cxxflags="${platform_cxxflags} -std=c++17"'
    if source.count(anchor) != 1:
        raise ValueError('Pinned depends compiler setup changed')
    addition = r'''
# Kodi iOS: old dependency probes require pre-C23 function declarations.
# Keep flags out of executable names used by Meson and CMake.
CC="$(printf '%s\n' "$CC" | sed 's/ -std=gnu23//g') -std=gnu17"
CPP=$(printf '%s\n' "$CPP" | sed 's/ -std=gnu23//g')
# C-only flags must stay out of platform_cflags: CONFIG_SITE also uses it
# for CPPFLAGS, which are passed to C++ preprocessing.
'''
    return source.replace(anchor, anchor + addition)


def pin_c_standard(source):
    # Autoconf now opts legacy depends into C23. GMP 6.2.1's compiler probe
    # depends on pre-C23 empty-parameter-list semantics. Retain C17.
    return source.replace('-std=gnu23', '-std=gnu17')


def normalize(source):
    result = []
    found = set()
    for line in source.splitlines(keepends=True):
        key, sep, value = line.partition(' = ')
        if sep and key in ('c', 'cpp'):
            command = ast.literal_eval(value.strip())
            if isinstance(command, str):
                command = shlex.split(command)
            if not isinstance(command, list) or not command or not all(isinstance(x, str) for x in command):
                raise ValueError('Invalid Meson compiler command')
            command = [pin_c_standard(arg) for arg in command]
            line = key + ' = ' + repr(command) + '\n'
            found.add(key)
        result.append(line)
    if found != {'c', 'cpp'}:
        raise ValueError('Pinned Meson compiler configuration changed')
    return ''.join(result)


if __name__ == '__main__':
    for name in sys.argv[1:]:
        path = Path(name)
        source = path.read_text()
        if path.name == 'configure.ac':
            path.write_text(configure_source(source))
            continue
        path.write_text(pin_c_standard(source) if path.name == 'Makefile.include' else normalize(source))
