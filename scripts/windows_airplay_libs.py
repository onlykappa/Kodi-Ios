"""Download the AirPlay sender libraries (pyatv and what it needs) as Windows wheels for Kodi's own Python 3.8 and unpack them into the Windows bootstrap add-on's lib_airplay folder.

Run by the package workflow before the package is built; it needs only pip and the network. Nothing is written into Git: the folder is ignored. The wheels are pure Python or have
win_amd64 / cp38 builds, so nothing is compiled. Usage: python scripts/windows_airplay_libs.py [--target DIR]
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'migration/windows/service.kodi.windows.bootstrap/lib_airplay'
REQUIREMENT = 'pyatv==0.14.5'          # the last release that supports Python 3.8


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=Path, default=TARGET)
    args = parser.parse_args()
    if args.target.exists():
        shutil.rmtree(args.target)
    args.target.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as wheels:
        subprocess.check_call([sys.executable, '-m', 'pip', 'download', REQUIREMENT, '--dest', wheels, '--platform', 'win_amd64', '--python-version', '3.8.10',
                               '--implementation', 'cp', '--abi', 'cp38', '--only-binary=:all:', '--quiet'])
        count = 0
        for wheel in sorted(Path(wheels).glob('*.whl')):
            with zipfile.ZipFile(wheel) as archive:
                archive.extractall(args.target)
            count += 1
    size = sum(f.stat().st_size for f in args.target.rglob('*') if f.is_file())
    print('lib_airplay: %d wheels, %.1f MB, in %s' % (count, size / 1e6, args.target))


if __name__ == '__main__':
    main()
