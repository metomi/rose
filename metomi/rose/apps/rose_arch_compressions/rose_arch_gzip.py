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

from shlex import quote

from metomi.rose.apps.rose_arch_compressions import RoseArchCompressor


class RoseArchGzip(RoseArchCompressor):
    """Compress archive sources with gzip.

    N.B. Python's gzip library is slow, so this always uses the command
    line tool instead.

    TODO: Investigate whether this is still true in 2026 rather than 2013;
    it would be nice to just use stdlib functionality.
    """

    SCHEMES = ["gz", "gzip"]

    @classmethod
    def compress(cls, app_runner, in_path, out_path, threads=1):
        """Compress "in_path" into "out_path" with the gzip CLI."""
        command = f"gzip -c {quote(in_path)} > {quote(out_path)}"
        app_runner.popen.run_simple(command, shell=True)
