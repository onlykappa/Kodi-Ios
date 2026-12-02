"""Normalize autoconf's quoted compiler commands into Meson argument arrays."""
import ast
from pathlib import Path
import shlex
import sys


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
            line = key + ' = ' + repr(command) + '\n'
            found.add(key)
        result.append(line)
    if found != {'c', 'cpp'}:
        raise ValueError('Pinned Meson compiler configuration changed')
    return ''.join(result)


if __name__ == '__main__':
    for name in sys.argv[1:]:
        path = Path(name)
        path.write_text(normalize(path.read_text()))
