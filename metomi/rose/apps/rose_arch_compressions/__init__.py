# Copyright (C) British Crown (Met Office) & Contributors.
# This file is part of Rose, a framework for meteorological suites.
#
# Rose is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Rose is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Rose. If not, see <http://www.gnu.org/licenses/>.
# -----------------------------------------------------------------------------
"""Generic base class shared by the "rose_arch" compression handlers.

Each concrete compressor (e.g. gzip, zstd) lives in its own module, providing a
subclass of RoseArchCompressor that implements its compression strategy.
"""

import io
import os


class RoseArchCompressThreadsError(Exception):
    """Compressor cannot use requested number of threads."""

    def __str__(self):
        return f"{self.args}: does not support multi-threading"


class RoseArchCompressor:
    """Compress each source of an archive target individually.

    Subclasses should set ``SCHEMES`` to the compression schemes they handle
    and override ``compress`` and/or ``compress_sources`` as appropriate.

    A subclass that can use more than one thread to compress a single source
    should set ``MULTI_THREADED = True``.
    """

    # N.B. An empty SCHEMES keeps this base class out of the handlers
    #      discovered by rose.scheme_handler.SchemeHandlersManager.
    SCHEMES: list[str] = []
    MULTI_THREADED: bool = False

    # The amount of data read at once, in bytes.
    # Tradeoff between memory usage and compression function call overhead.
    CHUNK_SIZE = 16 * 1024 * 1024  # 16 MiB

    def __init__(self, app_runner, *args, **kwargs):
        self.app_runner = app_runner

    @classmethod
    def check_available(cls, scheme=None):
        """Raise an error if this compressor is unavailable."""

    @classmethod
    def supports_threads(cls, scheme=None) -> bool:
        """Return True if this compressor can use multiple threads."""
        return cls.MULTI_THREADED

    @classmethod
    def compress(cls, out_path, threads=1) -> io.BufferedWriter:
        """File object for writing into "out_path" with this compressor.

        threads -- the number of threads to compress with, 0 meaning one
                   per available CPU. Only supported where
                   cls.MULTI_THREADED is True.
        """
        # Basic copy with no compression.
        return open(out_path, "wb")

    def compress_sources(self, target, work_dir, threads=1):
        """Compress each source into target.

        Uses work_dir to temporarily store compressed files for transfer.
        """
        if threads != 1 and not self.supports_threads():
            raise RoseArchCompressThreadsError()
        for source in target.sources.values():
            if source.path.endswith(
                tuple(f".{scheme}" for scheme in self.SCHEMES)
            ):
                continue  # Assume already compressed.
            name = f"{source.name}.{target.compress_scheme}"
            work_path = os.path.join(work_dir, name)
            self.app_runner.fs_util.makedirs(
                self.app_runner.fs_util.dirname(work_path)
            )
            with (
                open(source.path, "rb") as f_in,
                self.compress(work_path, threads) as writer,
            ):
                while chunk := f_in.read(self.CHUNK_SIZE):
                    writer.write(chunk)
            source.path = work_path
