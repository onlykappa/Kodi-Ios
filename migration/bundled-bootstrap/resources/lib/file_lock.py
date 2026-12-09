"""Cross-process advisory lock for shared profile updates on POSIX and Windows.

The lock file persists; deleting it would allow two processes to lock different
files at the same path. Windows locks byte zero; POSIX retains whole-file flock.
"""
import contextlib
import errno
import os
import time


@contextlib.contextmanager
def exclusive(path, blocking=True):
    with open(path, 'a+b') as guard:
        if os.name == 'nt':
            import msvcrt
            # locking() can lock beyond EOF. Always use the same byte and retry
            # contention only (LK_LOCK itself gives up after ten seconds).
            guard.seek(0)
            while True:
                try:
                    msvcrt.locking(guard.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError as error:
                    if error.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                        raise
                    if not blocking:
                        raise BlockingIOError(error.errno, str(error)) from error
                    time.sleep(0.05)
            try:
                yield
            finally:
                guard.seek(0)
                msvcrt.locking(guard.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(guard, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
            try:
                yield
            finally:
                fcntl.flock(guard, fcntl.LOCK_UN)
