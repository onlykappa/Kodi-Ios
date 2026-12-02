#!/usr/bin/env bash
# Build Kodi 21.3-Omega for iPhoneOS with the r11 portrait patch (rotation, partly visible rows take taps) and export only the main executable.
# Usage: build-kodi-ios.sh <work-dir> <out-dir>
set -euo pipefail
WORK=$1; OUT=$2
HERE=$(cd "$(dirname "$0")" && pwd)
TAG=21.3-Omega
COMMIT=$(python3 -c "import json;print(json.load(open('$HERE/source-lock.json'))['commit'])")
mkdir -p "$WORK" "$OUT"
SRC=$WORK/xbmc; DEPS=$WORK/depends; BUILD=$WORK/build
if [ ! -d "$SRC/.git" ]; then
  git clone --quiet --depth 1 --branch "$TAG" https://github.com/xbmc/xbmc.git "$SRC"
fi
test "$(git -C "$SRC" rev-parse HEAD)" = "$COMMIT" || { echo "Kodi tag $TAG moved"; exit 1; }
# A restored cache holds a previously patched tree; start from the pinned tag each time.
git -C "$SRC" checkout --quiet -- xbmc tools/depends
# checkout restores tracked files but leaves files created by the previous patch.
# Clean only the two known patch-created paths; retain the expensive depends cache.
git -C "$SRC" clean -f -- xbmc/guilib/IOSScrub.h tools/depends/target/ffmpeg/kodi-ios-mkv-skip-attachments.patch
git -C "$SRC" apply --check "$HERE/kodi-21.3-portrait.patch"
git -C "$SRC" apply "$HERE/kodi-21.3-portrait.patch"
# The existing r36 executable remains pinned until this candidate is built and checked.
git -C "$SRC" apply --check "$HERE/reimagined-skin-id.patch"
git -C "$SRC" apply "$HERE/reimagined-skin-id.patch"
# Kodi's embedded OpenSSL workaround strips sig_atomic_t, leaving implicit int.
# C23 rejects that declaration even with -Wno-error=implicit-int. Preserve the
# workaround's int type explicitly rather than changing the compiler dialect.
python3 -B - "$SRC/tools/depends/target/openssl/Makefile" <<'PYOPENSSL'
from pathlib import Path
import sys
path = Path(sys.argv[1])
source = path.read_text()
old = 's|static volatile sig_atomic_t intr_signal;|static volatile intr_signal;|'
new = 's|static volatile sig_atomic_t intr_signal;|static volatile int intr_signal;|'
if source.count(old) != 1:
    raise SystemExit("Pinned OpenSSL workaround changed; review before building")
path.write_text(source.replace(old, new))
PYOPENSSL
python3 -B "$HERE/../../scripts/test_seek_release.py" --source-tree "$SRC"
JOBS=$(getconf _NPROCESSORS_ONLN)
cd "$SRC/tools/depends"
# Kodi's FFmpeg skips MKV attachment data (performance 1B.1). A restored depends cache built without that patch must
# rebuild FFmpeg: drop its build state and the "depends built" marker once per patch version.
FF_MARK="$DEPS/.ffmpeg-mkv-skip-$(shasum -a 256 "$HERE/kodi-21.3-portrait.patch" | cut -c1-12)"
if [ -f "$DEPS/.depends-built" ] && ! ls "$DEPS"/.ffmpeg-mkv-skip-* >/dev/null 2>&1; then
  rm -f "$DEPS/.depends-built"
  rm -rf "$SRC"/tools/depends/target/ffmpeg/.build-* "$SRC"/tools/depends/target/ffmpeg/.installed-*
  find "$SRC/tools/depends/target/ffmpeg" -mindepth 1 -maxdepth 1 -type d -exec rm -rf {} +
fi
# Set compiler/dialect once at the source of Makefile, site, CMake and Meson
# generation; changing Makefile.include alone is overwritten by CONFIG_SITE.
python3 -B "$HERE/../../scripts/fix_meson_compiler.py" "$SRC/tools/depends/configure.ac"
C17_MARK="$DEPS/.depends-c17-site-v1"
if [ -f "$DEPS/.depends-built" ] && [ ! -f "$C17_MARK" ]; then
  rm -f "$DEPS/.depends-built"
fi
[ -f "$DEPS/.depends-built" ] || ./bootstrap
[ -f "$DEPS/.depends-built" ] || ./configure --host=aarch64-apple-darwin --with-platform=ios --disable-debug --prefix="$DEPS" > "$WORK/configure.log" 2>&1 || { tail -50 "$WORK/configure.log"; exit 1; }
# Keep legacy dependencies on C17, and give Meson a compiler command array.
# C23 breaks GMP 6.2.1 compiler probes even when warnings are relaxed.
python3 -B "$HERE/../../scripts/fix_meson_compiler.py" "$SRC/tools/depends/Makefile.include"
for cross_file in "$DEPS"/*/share/cross-file.meson; do
  [ ! -f "$cross_file" ] || python3 -B "$HERE/../../scripts/fix_meson_compiler.py" "$cross_file"
done
if [ ! -f "$DEPS/.depends-built" ]; then
  # Exercise CONFIG_SITE before the expensive build: it used to restore C23
  # after Makefile.include was corrected. No target execution/signing needed.
  printf 'void g(){}\nint main(void){g(1);return 0;}\n' > "$WORK/legacy-c-probe.c"
  (
    set +u # autoconf site scripts expect unset environment variables
    . "$SRC/tools/depends/target/config.site"
    $CC $CFLAGS -c "$WORK/legacy-c-probe.c" -o "$WORK/legacy-c-probe.o"
    printf '#include <cstddef>\nint main(){return 0;}\n' > "$WORK/legacy-cxx-probe.cpp"
    $CXX $CXXFLAGS $CPPFLAGS -E "$WORK/legacy-cxx-probe.cpp" -o "$WORK/legacy-cxx-probe.ii"
  )
  if ! make -j"$JOBS" > "$WORK/depends.log" 2>&1; then
    # Parallel output interleaves; rerun the failing part on one job so the real error is last.
    grep -n "\*\*\* \[\|error:\|Error [0-9]" "$WORK/depends.log" | grep -v "/Help/" | head -40
    # A failed Meson setup leaves a directory without build.ninja; retain its
    # original diagnostics before the serial retry obscures the first failure.
    find "$SRC/tools/depends" -path '*/meson-logs/meson-log.txt' -type f -exec tail -100 {} \;
    python3 -B - "$WORK/depends.log" <<'PYDIAG'
from pathlib import Path
import sys
lines = Path(sys.argv[1]).read_text(errors='replace').splitlines()
for i, line in enumerate(lines):
    if 'ERROR:' in line or 'error:' in line or 'Undefined symbols' in line:
        print('\n'.join(lines[max(0, i-12):i+8]))
PYDIAG
    make -j1 > "$WORK/depends-j1.log" 2>&1 || { grep -v "Installing: " "$WORK/depends-j1.log" | tail -150; exit 1; }
  fi
  touch "$DEPS/.depends-built"
  touch "$FF_MARK"
  touch "$C17_MARK"
fi
make -C "$SRC/tools/depends/target/cmakebuildsys" BUILD_DIR="$BUILD" > "$WORK/cmake.log" 2>&1 || { tail -80 "$WORK/cmake.log"; exit 1; }
cd "$BUILD"
if ! xcodebuild -config Release -target kodi -jobs "$JOBS" -sdk iphoneos CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO > "$WORK/xcode.log" 2>&1; then
  grep -n "error:" "$WORK/xcode.log" | head -60; tail -40 "$WORK/xcode.log"; exit 1
fi
APP=$(find "$BUILD" -path '*Release-iphoneos/Kodi.app' -type d | head -1)
test -n "$APP" && test -f "$APP/Kodi"
cp "$APP/Kodi" "$OUT/Kodi"
otool -L "$OUT/Kodi" > "$OUT/Kodi.dylibs.txt"
lipo -info "$OUT/Kodi"
( cd "$OUT" && shasum -a 256 Kodi > Kodi.sha256 )
shasum -a 256 "$HERE/kodi-21.3-portrait.patch" | cut -d' ' -f1 > "$OUT/patch.sha256"
shasum -a 256 "$HERE/reimagined-skin-id.patch" | cut -d' ' -f1 > "$OUT/skin-id-patch.sha256"
echo "$COMMIT" > "$OUT/kodi-commit.txt"
cat "$OUT/Kodi.sha256"
