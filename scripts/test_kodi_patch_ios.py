"""Roadmap 2.4/2.5: the Kodi patch drops the "- " sub-setting prefix and sends number/PIN prompts to the iPhone's
keyboard on iOS only (other platforms keep Kodi's behaviour)."""
import unittest
from pathlib import Path

PATCH = (Path(__file__).resolve().parents[1] / 'migration/ios-portrait/kodi-21.3-portrait.patch').read_text()


class KodiPatch(unittest.TestCase):
    def section(self, path):
        start = PATCH.index('diff --git a/%s ' % path)
        end = PATCH.find('\ndiff --git ', start + 1)
        return PATCH[start:end if end > 0 else None]

    def test_sub_settings_have_no_dash_on_ios(self):
        s = self.section('xbmc/settings/dialogs/GUIDialogSettingsBase.cpp')
        self.assertIn('+#if defined(TARGET_DARWIN_EMBEDDED)', s)
        self.assertIn('+    label = indentation + label;', s)

    def test_number_and_pin_prompts_use_the_iphone_keyboard(self):
        s = self.section('xbmc/dialogs/GUIDialogNumeric.cpp')
        self.assertIn('+#include "guilib/GUIKeyboardFactory.h"', s)
        self.assertEqual(s.count('CGUIKeyboardFactory::ShowAndGetInput('), 2)
        self.assertIn('if (c >= \'0\' && c <= \'9\')', s)

    def test_kodis_ffmpeg_skips_mkv_attachment_data(self):
        """Roadmap 1B.1: the depends build patches its FFmpeg so an MKV's fonts/covers are not read before playing."""
        make = self.section('tools/depends/target/ffmpeg/Makefile')
        self.assertIn('+\tcd $(PLATFORM); patch -p1 -i ../kodi-ios-mkv-skip-attachments.patch', make)
        self.assertIn('kodi-ios-mkv-skip-attachments.patch\n', make.split('+DEPS = ')[1])
        ff = self.section('tools/depends/target/ffmpeg/kodi-ios-mkv-skip-attachments.patch')
        self.assertIn('++    { MATROSKA_ID_FILEDATA,     EBML_NONE },', ff)
        self.assertIn('+--- a/libavformat/matroskadec.c', ff)
        # the embedded patch is the same change the AirPlay FFmpeg uses
        airplay = (Path(__file__).resolve().parents[1] / 'migration/airplay-ios/ffmpeg-mkv-skip-attachments.patch').read_text()
        embedded = ''.join(l[1:] + '\n' for l in ff.split('@@ -0,0 +1,', 1)[1].splitlines()[1:])
        self.assertEqual(embedded, airplay)

    def test_plugin_rows_do_not_reload_when_a_video_starts_or_stops(self):
        """Roadmap 1D.1/1D.2: CDirectoryProvider::Announce refreshed every sort-less plugin row on OnPlay/OnResume/
        OnStop and on library updates; on iOS only the watch add-on's rows refresh, and not at the start."""
        s = self.section('xbmc/guilib/listproviders/DirectoryProvider.cpp')
        self.assertIn('+#if defined(TARGET_DARWIN_EMBEDDED)', s)
        self.assertIn('StartsWithNoCase(m_currentUrl, "plugin://")', s)
        self.assertIn('"plugin://plugin.video.kodi.ios.watch/"', s)
        self.assertIn('message != "OnStop"', s)
        self.assertIn('"action=cached"', s)
        self.assertIn('+#endif', s)

    def test_probe_limits_follow_the_connection_with_a_safe_retry(self):
        """Roadmap 1B.2: 3 MB / 3 s for http(s) sources, 20 MB / 10 s for files on the phone; one retry with FFmpeg's
        defaults if the short probe left a video stream without a picture size."""
        s = self.section('xbmc/cores/VideoPlayer/DVDDemuxers/DVDDemuxFFmpeg.cpp')
        self.assertIn('+      const int64_t probeBytes = probeRemote ? 3 * 1024 * 1024 : 20 * 1024 * 1024;', s)
        self.assertIn('+      const int64_t probeMicros = probeRemote ? 3000000 : 10000000;', s)
        self.assertIn('probeUrl.IsProtocol("http") || probeUrl.IsProtocol("https")', s)
        self.assertIn('+        av_opt_set_int(m_pFormatContext, "probesize", 5000000, 0);', s)
        self.assertIn('par->width == 0 || par->height == 0', s)
        self.assertIn('use_mfra_for', s)   # the earlier hunk of the same file is intact

    def test_embedded_openssl_workaround_has_explicit_int(self):
        script = (Path(__file__).resolve().parents[1] / 'migration/ios-portrait/build-kodi-ios.sh').read_text()
        self.assertIn('static volatile int intr_signal;', script)
        self.assertIn('if source.count(old) != 1:', script)
        self.assertIn('Pinned OpenSSL workaround changed', script)

    def test_meson_compiler_command_preserves_arguments(self):
        from fix_meson_compiler import normalize, pin_c_standard
        self.assertEqual(pin_c_standard("CC=clang -std=gnu23\nCXX=clang++ -std=c++17\n"),
                         "CC=clang -std=gnu17\nCXX=clang++ -std=c++17\n")
        result = normalize("c = '/sdk/clang -std=gnu23'\ncpp = '/sdk/clang++'\n")
        self.assertIn("c = ['/sdk/clang', '-std=gnu17']", result)
        self.assertEqual(normalize(result), result)
        with self.assertRaises(ValueError):
            normalize("c = '/sdk/clang'\n")

    def test_site_file_cannot_restore_c23_after_configuration(self):
        import subprocess
        from fix_meson_compiler import configure_source
        marker = 'platform_cxxflags="${platform_cxxflags} -std=c++17"'
        program = configure_source(marker)
        program = ('CC="/sdk/clang -std=gnu23"; CPP="/sdk/clang -std=gnu23 -E"; '
                   'platform_cflags="-O3"; platform_cxxflags="";\n' + program +
                   '\n' + 'printf "%s\\n" "$CC" "$CPP" "$platform_cflags" "$platform_cxxflags"')
        values = subprocess.check_output(['sh', '-c', program], text=True).splitlines()
        self.assertEqual(values, ['/sdk/clang -std=gnu17', '/sdk/clang -E', '-O3', ' -std=c++17'])
        with self.assertRaises(ValueError):
            configure_source('changed upstream compiler setup')

    def test_configured_c_and_cpp_both_compile(self):
        import subprocess, tempfile, shutil
        from fix_meson_compiler import configure_source
        if not shutil.which('cc') or not shutil.which('c++'):
            self.skipTest('C and C++ host compilers required')
        marker = 'platform_cxxflags="${platform_cxxflags} -std=c++17"'
        setup = configure_source(marker)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/'probe.c').write_text('void g(){}\nint main(void){g(1);return 0;}\n')
            (root/'probe.cpp').write_text('#include <cstddef>\nint main(){return 0;}\n')
            program = ('CC="cc -std=gnu23"; CPP="cc -std=gnu23 -E"; CXX="c++"; '
                       'platform_cflags="-O2"; platform_cxxflags="";\n' + setup + '\n' +
                       'CFLAGS="$platform_cflags"; CPPFLAGS="$platform_cflags"; '
                       'CXXFLAGS="$platform_cxxflags";\n'
                       '$CC $CFLAGS -c probe.c -o probe.o && '
                       '$CXX $CXXFLAGS $CPPFLAGS -E probe.cpp -o probe.ii')
            subprocess.run(['sh','-ec',program], cwd=root, check=True, capture_output=True)

    def test_cmake_accepts_c_only_compiler_argument(self):
        import subprocess, tempfile, shutil
        if not shutil.which('cmake'):
            self.skipTest('CMake required')
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/'probe.c').write_text('void g(){}\nint main(void){g(1);return 0;}\n')
            (root/'probe.cpp').write_text('#include <cstddef>\nint main(){return 0;}\n')
            (root/'toolchain.cmake').write_text('set(CMAKE_C_COMPILER cc -std=gnu17)\nset(CMAKE_CXX_COMPILER c++)\n')
            (root/'CMakeLists.txt').write_text('cmake_minimum_required(VERSION 3.16)\nproject(Probe C CXX)\nadd_executable(cprobe probe.c)\nadd_executable(cppprobe probe.cpp)\n')
            for args in (['cmake','-S',folder,'-B',folder+'/build','-DCMAKE_TOOLCHAIN_FILE='+folder+'/toolchain.cmake'],
                         ['cmake','--build',folder+'/build']):
                subprocess.run(args, check=True, capture_output=True)

    def test_meson_builds_both_languages_with_compiler_array(self):
        import subprocess, tempfile, shutil
        from fix_meson_compiler import normalize
        if not shutil.which('meson') or not shutil.which('ninja'):
            self.skipTest('Meson and Ninja required')
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/'probe.c').write_text('void g(){}\nint main(void){g(1);return 0;}\n')
            (root/'probe.cpp').write_text('#include <cstddef>\nint main(){return 0;}\n')
            (root/'native.ini').write_text(normalize("[binaries]\nc = 'cc -std=gnu17'\ncpp = 'c++'\n"))
            (root/'meson.build').write_text("project('probe', 'c', 'cpp')\nexecutable('cprobe', 'probe.c')\nexecutable('cppprobe', 'probe.cpp')\n")
            for args in (['meson','setup',folder+'/build',folder,'--native-file',folder+'/native.ini'],
                         ['meson','compile','-C',folder+'/build']):
                subprocess.run(args, check=True, capture_output=True)

    def test_build_script_rebuilds_a_cached_ffmpeg_once(self):
        script = (Path(__file__).resolve().parents[1] / 'migration/ios-portrait/build-kodi-ios.sh').read_text()
        self.assertIn('.ffmpeg-mkv-skip-', script)
        self.assertIn('rm -f "$DEPS/.depends-built"', script)


if __name__ == '__main__':
    unittest.main()
