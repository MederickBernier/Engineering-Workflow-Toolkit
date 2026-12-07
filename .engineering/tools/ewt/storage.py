"""Run-local guarded writes and a persistent kernel-locked writer marker."""

from contextlib import contextmanager
from datetime import datetime, timezone
import errno
import os
from pathlib import Path
import socket
import stat
import uuid

from .errors import Blocked, InvalidInput
from .paths import safe_path
from .records import bytes_digest, canonical_bytes


def now():
    return datetime.now(timezone.utc).isoformat()


def checked(root, path, must_exist=False):
    root, path = Path(root).absolute(), Path(path)
    if root.resolve() != root:
        raise InvalidInput("run root moved through an alias; refusing the write")
    for component in [*reversed(root.parents), root]:
        info = component.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise InvalidInput("run root has a symlink/junction/reparse ancestor")
    try:
        name = path.relative_to(root).as_posix()
    except ValueError as exc:
        raise InvalidInput("write target is outside its run directory") from exc
    return safe_path(root, name, must_exist=must_exist)


def make_directory(root, path):
    root, path = Path(root).absolute(), Path(path)
    if path == root:
        if root.resolve() != root or not root.is_dir():
            raise InvalidInput("run root is unavailable or aliased")
        return
    checked(root, path)
    missing = []
    current = path
    while current != root and not current.exists():
        missing.append(current)
        current = current.parent
    for directory in reversed(missing):
        checked(root, directory)
        try:
            directory.mkdir()
        except FileExistsError:
            pass
        if not checked(root, directory, must_exist=True).is_dir():
            raise InvalidInput(f"not a directory: {directory}")


def synced_write(fd, raw):
    position = 0
    while position < len(raw):
        count = os.write(fd, raw[position:])
        if not count:
            raise OSError("short write")
        position += count
    os.fsync(fd)


def atomic_json(root, path, value, *, replace=False, before_replace=None):
    """Flush a unique sibling, then publish it. Failed temporaries are retained."""
    path = checked(root, path)
    make_directory(root, path.parent)
    raw = canonical_bytes(value) + b"\n"
    if not replace and path.exists():
        if path.read_bytes() != raw:
            raise InvalidInput(f"immutable checkpoint artifact differs: {path.name}")
        return  # Reconciled identical orphan; no successful state transition inferred.
    temporary = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    checked(root, temporary)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(temporary, flags, 0o600)
    try:
        synced_write(fd, raw)
    finally:
        os.close(fd)
    checked(root, temporary, must_exist=True)
    checked(root, path)
    if before_replace:
        before_replace()
    # Cooperating writers hold the same persistent kernel lock throughout.
    if not replace and path.exists():
        if path.read_bytes() != raw:
            raise InvalidInput(f"immutable checkpoint target appeared: {path.name}")
        temporary.unlink()
        return
    checked(root, path)
    os.replace(temporary, path)
    if os.name != "nt":
        descriptor = os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)


def kernel_lock(fd, release=False):
    os.lseek(fd, 0, os.SEEK_SET)
    try:
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(fd, msvcrt.LK_UNLCK if release else msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_UN if release else fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as exc:
        if not release and (exc.errno in (errno.EACCES, errno.EAGAIN, errno.EDEADLK) or
                            getattr(exc, "winerror", None) in (32, 33, 36)):
            raise Blocked("another writer holds this run's kernel lock") from exc
        raise


class WriterLock:
    def __init__(self, run, fd, path):
        self.run, self.fd, self.path = run, fd, path
        self.owner = False
        self.identity = os.fstat(fd)

    def check_identity(self):
        info = checked(self.run, self.path, must_exist=True).stat()
        if (info.st_dev, info.st_ino) != (self.identity.st_dev, self.identity.st_ino) or info.st_nlink != 1:
            raise InvalidInput("writer lock inode changed or is hard-linked; inspect ownership before recovery")

    def payload(self):
        self.check_identity()
        os.lseek(self.fd, 0, os.SEEK_SET)
        raw = os.read(self.fd, 65538)
        if len(raw) > 65536:
            raise InvalidInput("writer marker is too large; explicit operator repair required")
        if not raw:
            return b""
        if raw[:1] != b"\0":
            return raw  # Corrupt marker still needs explicit digest-bound recovery.
        return raw[1:]

    def set_payload(self, payload):
        self.check_identity()
        os.lseek(self.fd, 0, os.SEEK_SET)
        synced_write(self.fd, b"\0" + payload)
        os.ftruncate(self.fd, len(payload) + 1)
        os.fsync(self.fd)

    def claim(self):
        old = self.payload()
        if old:
            raise Blocked("unclean writer marker; inspect state and recover explicitly using lock digest " + bytes_digest(old))
        marker = {"schema_version": "0.1.0", "token": uuid.uuid4().hex,
                  "pid": os.getpid(), "host": socket.gethostname(), "acquired_at": now()}
        self.set_payload(canonical_bytes(marker))
        self.owner = True


@contextmanager
def writer_lock(run, *, recovery=False):
    """Never unlink the lock inode. Crash markers are not cleared on acquisition."""
    path = Path(run) / ".ewt/writer.lock"
    make_directory(run, path.parent)
    checked(run, path)
    fd = os.open(path, os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0) |
                 getattr(os, "O_NOFOLLOW", 0), 0o600)
    acquired = False
    lock = None
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise InvalidInput("writer lock must be a regular non-hard-linked file")
        kernel_lock(fd)
        acquired = True
        lock = WriterLock(Path(run), fd, path)
        lock.check_identity()
        if not recovery:
            lock.claim()
        yield lock
    finally:
        try:
            if lock is not None and lock.owner:
                lock.set_payload(b"")
        finally:
            try:
                if acquired:
                    kernel_lock(fd, release=True)
            finally:
                os.close(fd)
