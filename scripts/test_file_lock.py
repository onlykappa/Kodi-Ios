"""Real processes must serialize profile updates on Linux and Windows."""
import multiprocessing
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'migration/bundled-bootstrap/resources/lib'))
from file_lock import exclusive, replace


def increment(folder):
    path = Path(folder) / 'counter'
    for _ in range(30):
        with exclusive(str(path) + '.lock'):
            value = int(path.read_text())
            path.write_text(str(value + 1))


def try_locked(path, queue):
    try:
        with exclusive(path, blocking=False):
            queue.put('acquired')
    except BlockingIOError:
        queue.put('busy')


class ProfileLock(unittest.TestCase):
    def test_processes_do_not_lose_updates(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'counter'
            path.write_text('0')
            processes = [multiprocessing.get_context('spawn').Process(target=increment, args=(folder,)) for _ in range(4)]
            for process in processes:
                process.start()
            for process in processes:
                process.join(30)
                if process.is_alive():
                    process.terminate()
                    process.join()
                    self.fail('profile lock deadlocked')
                self.assertEqual(process.exitcode, 0)
            self.assertEqual(path.read_text(), '120')

    def test_nonblocking_contention(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / 'lock')
            context = multiprocessing.get_context('spawn')
            queue = context.Queue()
            with exclusive(path):
                process = context.Process(target=try_locked, args=(path, queue))
                process.start()
                try:
                    self.assertEqual(queue.get(timeout=10), 'busy')
                finally:
                    process.join(10)
                    if process.is_alive():
                        process.terminate()
                        process.join()
                self.assertEqual(process.exitcode, 0)
            queue.close()

    def test_exception_releases_lock(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / 'lock')
            with self.assertRaises(ValueError):
                with exclusive(path):
                    raise ValueError('cancelled update')
            with exclusive(path):
                pass

    def test_preparation_imports_without_posix_modules(self):
        import prepare_downloads, driveupload, debrid_drive, episode_watch
        self.assertTrue(callable(prepare_downloads.check_request))
        self.assertTrue(callable(driveupload.transfer_lock))


REAL_REPLACE = __import__('os').replace


class AtomicReplace(unittest.TestCase):
    """Windows refuses to replace a file a reader has open (ISSUE: season upload made a 4th folder, PR 102 run 48430316840)."""
    def busy(self, times):
        calls = {'n': 0}
        def flaky(source, target):
            calls['n'] += 1
            if calls['n'] <= times:
                error = PermissionError(13, 'in use')
                error.winerror = 32
                raise error
            return REAL_REPLACE(source, target)
        return calls, flaky

    def test_windows_waits_out_a_reader_then_replaces(self):
        import os
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as folder:
            a, b = Path(folder) / 'a', Path(folder) / 'b'
            a.write_text('new'); b.write_text('old')
            calls, flaky = self.busy(3)
            naps = []
            with patch.object(os, 'replace', flaky):
                replace(a, b, windows=True, sleep=naps.append)
            self.assertEqual((b.read_text(), calls['n'], len(naps)), ('new', 4, 3))

    def test_windows_gives_up_after_the_deadline(self):
        import os
        from unittest.mock import patch
        ticks = iter([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
        calls, flaky = self.busy(99)
        with patch.object(os, 'replace', flaky):
            with self.assertRaises(PermissionError):
                replace('a', 'b', windows=True, clock=lambda: next(ticks), sleep=lambda s: None)
        self.assertEqual(calls['n'], 3)    # clock 0 sets the 3 s deadline; tries at 1 and 2 retry, the one at 3 raises

    def test_posix_and_other_errors_raise_at_once(self):
        import os
        from unittest.mock import patch
        calls, flaky = self.busy(99)
        with patch.object(os, 'replace', flaky):
            with self.assertRaises(PermissionError):
                replace('a', 'b', windows=False)
        self.assertEqual(calls['n'], 1)
        def missing(source, target):
            raise FileNotFoundError(2, 'gone')
        with patch.object(os, 'replace', missing):
            with self.assertRaises(FileNotFoundError):
                replace('a', 'b', windows=True, sleep=lambda s: self.fail('must not wait'))


if __name__ == '__main__':
    unittest.main()
