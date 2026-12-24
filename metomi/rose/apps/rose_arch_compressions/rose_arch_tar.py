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
"""Compress archive sources with tar."""

import os
import tarfile
from tempfile import mkstemp

from metomi.rose.apps.rose_arch_compressions import (
    RoseArchCompressor,
    RoseArchCompressThreadsError,
)

from metomi.rose.apps.rose_arch_compressions.rose_arch_gzip import RoseArchGzip
from metomi.rose.apps.rose_arch_compressions.rose_arch_zstd import RoseArchZstd


class RoseArchTar(RoseArchCompressor):
    """Compress archive sources with tar."""

    # Compression scheme: compressor class to apply to the tar file.
    COMPRESSORS = {
        "pax.gz": RoseArchGzip,
        "tar.gz": RoseArchGzip,
        "tgz": RoseArchGzip,
        "pax.zst": RoseArchZstd,
        "tar.zst": RoseArchZstd,
        "tzst": RoseArchZstd,
    }
    SCHEMES = ["pax", "tar"] + list(COMPRESSORS)
    SCHEME_FORMATS = {
        scheme: tarfile.PAX_FORMAT
        for scheme in SCHEMES
        if scheme.startswith("pax")
    }

    @classmethod
    def supports_threads(cls, scheme=None):
        """Return True if this compressor can use multiple threads."""
        compressor = cls.COMPRESSORS.get(scheme)
        return compressor is not None and compressor.supports_threads()

    @classmethod
    def check_available(cls, scheme=None):
        compressor = cls.COMPRESSORS.get(scheme)
        if compressor is not None:
            compressor.check_available()

    def compress_sources(self, target, work_dir, threads=1):
        """Create a tar archive of all files in target.

        Uses work_dir to temporarily store compressed files for transfer.
        """
        compressor = self.COMPRESSORS.get(target.compress_scheme, self)
        if threads != 1 and not compressor.supports_threads():
            raise RoseArchCompressThreadsError()
        sources = list(target.sources.values())
        suffix = (
            f".{target.compress_scheme if compressor is not self else 'tar'}"
        )
        if len(sources) == 1 and sources[0].path.endswith(suffix):
            target.work_source_path = sources[0].path
            return  # Assume already compressed.
        tar_format = self.SCHEME_FORMATS.get(
            target.compress_scheme, tarfile.DEFAULT_FORMAT
        )

        fd, work_path = mkstemp(suffix=suffix, dir=work_dir)
        os.close(fd)
        with (
            compressor.compress(work_path, threads) as writer,
            tarfile.open(
                mode="w", fileobj=writer, format=tar_format
            ) as tar_handle,
        ):
            for source in sources:
                tar_handle.add(source.path)
        target.work_source_path = work_path
