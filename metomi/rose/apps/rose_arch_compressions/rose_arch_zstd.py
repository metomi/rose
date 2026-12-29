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
"""Compress archive sources with zstandard."""

import os

from metomi.rose.apps.rose_arch_compressions import RoseArchCompressor


class RoseArchZstd(RoseArchCompressor):
    """Compress archive sources with zstd."""

    SCHEMES = ["zst", "zstd"]
    MULTI_THREADED = True

    @staticmethod
    def _get_zstd():
        try:
            import compression.zstd as zstd  # Python 3.14 and above.
        except ImportError as exc:
            raise RuntimeError(
                "zstd compression is only supported with Python 3.14 or newer."
            ) from exc
        return zstd

    @classmethod
    def check_available(cls, scheme=None):
        cls._get_zstd()

    @classmethod
    def compress(cls, app_runner, in_path, out_path, threads=1):
        """Compress "in_path" into "out_path" with this compressor.

        threads -- the number of threads to compress with, 0 meaning one
                   per available CPU.
        """
        zstd = cls._get_zstd()
        match threads:
            case 0:
                # As zstd is Python 3.14, we will also have process_cpu_count.
                workers = (
                    os.process_cpu_count()  # type: ignore[attr-defined]
                    or 0
                )
            case 1:
                # 0 workers means single-threaded.
                workers = 0
            case _:
                workers = threads
        zstd_opts: dict[int, int] = {
            zstd.CompressionParameter.nb_workers: workers
        }
        with (
            open(in_path, "rb") as f_in,
            zstd.open(out_path, "wb", options=zstd_opts) as f_out,
        ):
            while chunk := f_in.read(cls.CHUNK_SIZE):
                f_out.write(chunk)
