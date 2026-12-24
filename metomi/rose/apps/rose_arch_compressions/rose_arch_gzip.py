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
"""Compress archive sources with gzip."""

import gzip
import io

from metomi.rose.apps.rose_arch_compressions import RoseArchCompressor


class RoseArchGzip(RoseArchCompressor):
    """Compress archive sources with gzip."""

    SCHEMES = ["gz", "gzip"]

    @classmethod
    def compress(cls, out_path, threads=1) -> io.BufferedWriter:
        """File object for writing into "out_path" with gzip."""
        # Implements enough of the BufferedWriter protocol for our purposes.
        return gzip.open(out_path, "wb", compresslevel=6)  # type: ignore
