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

import os


class RoseArchCompressor:
    """Compress each source of an archive target individually.

    Subclasses should set ``SCHEMES`` to the compression schemes they handle
    and override ``compress`` and/or ``compress_sources`` as appropriate.
    """

    # N.B. An empty SCHEMES keeps this base class out of the handlers
    #      discovered by rose.scheme_handler.SchemeHandlersManager.
    SCHEMES: list[str] = []

    # The amount of data read at once, in bytes.
    # Tradeoff between memory usage and compression function call overhead.
    CHUNK_SIZE = 16 * 1024 * 1024  # 16 MiB

    def __init__(self, app_runner, *args, **kwargs):
        self.app_runner = app_runner

    @classmethod
    def check_available(cls, scheme=None):
        """Raise an error if this compressor is unavailable."""

    @classmethod
    def compress(cls, app_runner, in_path, out_path):
        """Compress "in_path" into "out_path" with this compressor."""
        # Basic copy with no compression.
        with open(in_path, "rb") as f_in, open(out_path, "wb") as f_out:
            while chunk := f_in.read(cls.CHUNK_SIZE):
                f_out.write(chunk)

    def compress_sources(self, target, work_dir):
        """Compress each source into target.

        Use work_dir to dump results.
        """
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
            self.compress(self.app_runner, source.path, work_path)
            source.path = work_path
