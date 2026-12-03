"""Watch schema opens during a Linux container build.

This is a build-time check. It reports descriptor names actually opened in an
OAS directory, even when the reader is a child process or catches an error.
Callers must treat a lost watch or a queue overflow as an incomplete trace.
"""
from __future__ import annotations

import ctypes
import errno
import os
from pathlib import Path
import struct


IN_OPEN = 0x00000020
IN_DELETE_SELF = 0x00000400
IN_MOVE_SELF = 0x00000800
IN_UNMOUNT = 0x00002000
IN_Q_OVERFLOW = 0x00004000
IN_IGNORED = 0x00008000
EVENT = struct.Struct("iIII")


class SchemaTraceError(RuntimeError):
    """The kernel could not produce a complete schema-open trace."""


class SchemaAccess:
    def __init__(self, directory: Path):
        libc = ctypes.CDLL(None, use_errno=True)
        libc.inotify_init1.argtypes = [ctypes.c_int]
        libc.inotify_init1.restype = ctypes.c_int
        libc.inotify_add_watch.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_uint32]
        libc.inotify_add_watch.restype = ctypes.c_int
        self.fd = libc.inotify_init1(os.O_NONBLOCK | os.O_CLOEXEC)
        if self.fd < 0:
            raise OSError(ctypes.get_errno(), "inotify_init1 failed")
        watch = libc.inotify_add_watch(self.fd, os.fsencode(directory),
                                      IN_OPEN | IN_DELETE_SELF | IN_MOVE_SELF | IN_UNMOUNT)
        if watch < 0:
            error = ctypes.get_errno()
            os.close(self.fd)
            self.fd = -1
            raise OSError(error, f"cannot watch schema directory {directory}")
        self.watch = watch

    def opened(self) -> set[str]:
        if self.fd < 0:
            raise SchemaTraceError("schema trace is closed")
        names: set[str] = set()
        while True:
            try:
                data = os.read(self.fd, 65536)
            except BlockingIOError:
                break
            except OSError as error:
                if error.errno == errno.EINTR:
                    continue
                raise SchemaTraceError("cannot read schema trace") from error
            if not data:
                raise SchemaTraceError("schema trace unexpectedly ended")
            offset = 0
            while offset < len(data):
                if len(data) - offset < EVENT.size:
                    raise SchemaTraceError("truncated schema event")
                watch, mask, _, length = EVENT.unpack_from(data, offset)
                offset += EVENT.size
                if offset + length > len(data):
                    raise SchemaTraceError("truncated schema event name")
                raw_name = data[offset:offset + length].split(b"\0", 1)[0]
                offset += length
                if mask & (IN_Q_OVERFLOW | IN_UNMOUNT | IN_IGNORED | IN_DELETE_SELF | IN_MOVE_SELF) or watch != self.watch:
                    raise SchemaTraceError("schema access trace was interrupted")
                name = os.fsdecode(raw_name)
                if mask & IN_OPEN and name.lower().endswith(".oad"):
                    names.add(name)
        return names

    def close(self) -> None:
        if self.fd >= 0:
            os.close(self.fd)
            self.fd = -1

    def __enter__(self) -> "SchemaAccess":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
