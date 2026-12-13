"""Unpack the ffmpeg.exe the Windows converter uses into the Windows bootstrap add-on's bin folder.

Run by the package workflow before the package is built; it needs only pip and the network. The executable comes from the `imageio-ffmpeg` Windows wheel on PyPI (pip checks the wheel's hash
against PyPI's), so no other download host is needed. Nothing is written into Git: the folder is ignored. Licence: that build is GPL; it is run as a separate program, never linked.
Usage: python scripts/windows_ffmpeg.py [--target DIR]
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'migration/windows/service.kodi.windows.bootstrap/bin'
REQUIREMENT = 'imageio-ffmpeg==0.8.2'      # its win_amd64 wheel holds ffmpeg-win-x86_64-v9.0.2.exe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=Path, default=TARGET)
    args = parser.parse_args()
    if args.target.exists():
        shutil.rmtree(args.target)
    args.target.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as wheels:
        subprocess.check_call([sys.executable, '-m', 'pip', 'download', REQUIREMENT, '--dest', wheels, '--platform', 'win_amd64', '--python-version', '3.11.7',
                               '--implementation', 'cp', '--abi', 'cp311', '--only-binary=:all:', '--no-deps', '--quiet'])
        wheel = next(Path(wheels).glob('*.whl'))
        with zipfile.ZipFile(wheel) as archive:
            names = [n for n in archive.namelist() if n.startswith('imageio_ffmpeg/binaries/ffmpeg') and n.endswith('.exe')]
            if len(names) != 1:
                raise SystemExit('The wheel holds %d ffmpeg executables, expected 1' % len(names))
            with archive.open(names[0]) as source, open(args.target / 'ffmpeg.exe', 'wb') as target:
                shutil.copyfileobj(source, target)
    size = (args.target / 'ffmpeg.exe').stat().st_size
    print('ffmpeg.exe: %.1f MB in %s' % (size / 1e6, args.target))


if __name__ == '__main__':
    main()
