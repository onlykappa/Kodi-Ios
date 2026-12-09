"""Real processes must serialize profile updates on Linux and Windows."""
import multiprocessing
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'migration/bundled-bootstrap/resources/lib'))
from file_lock import exclusive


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


if __name__ == '__main__':
    unittest.main()
