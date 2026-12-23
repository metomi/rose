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
"""Unit tests for the "rose_arch" compression handlers."""

import sys
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from metomi.rose.apps.rose_arch_compressions import (
    RoseArchCompressThreadsError,
)
from metomi.rose.apps.rose_arch_compressions.rose_arch_gzip import RoseArchGzip
from metomi.rose.apps.rose_arch_compressions.rose_arch_tar import RoseArchTar
from metomi.rose.apps.rose_arch_compressions.rose_arch_zstd import RoseArchZstd


HANDLERS = {
    "gz": RoseArchGzip,
    "gzip": RoseArchGzip,
    "zst": RoseArchZstd,
    "zstd": RoseArchZstd,
}


def skip_if_stdlib_zstd_missing():
    """Skip test if the standard-library zstd module is not available.

    Required while we support version of Python older than 3.14.
    """
    try:
        __import__("compression.zstd")
    except ImportError:
        pytest.skip("Python's compression.zstd module is not available")


@pytest.fixture
def app_runner(tmp_path):
    """A mock AppRunner which records the commands it is asked to run."""
    runner = MagicMock()
    runner.fs_util.dirname = lambda path: str(tmp_path)
    return runner


@pytest.fixture
def target(tmp_path):
    """A minimal stand in for a file RoseArchTarget."""

    def _inner(compress_scheme, name="hello.txt", text="Hello World"):
        path = tmp_path / name
        path.write_text(text)
        source = SimpleNamespace(name=name, path=str(path))
        return SimpleNamespace(
            name="dummy",
            sources={"checksum": source},
            compress_scheme=compress_scheme,
            work_source_path=None,
        )

    return _inner


@pytest.mark.parametrize(
    "scheme, tool",
    [
        ("gz", "gzip"),
        ("gzip", "gzip"),
    ],
)
def test_compress_sources_command(app_runner, target, tmp_path, scheme, tool):
    """Each source is compressed by the expected command line tool."""
    a_target = target(scheme)
    HANDLERS[scheme](app_runner).compress_sources(a_target, str(tmp_path))

    command = app_runner.popen.run_simple.call_args[0][0]
    assert command.startswith(tool + " ")
    assert a_target.sources["checksum"].path.endswith("hello.txt." + scheme)


@pytest.mark.parametrize("scheme", ["zst", "zstd"])
def test_compress_sources_library(app_runner, target, tmp_path, scheme):
    """Each source is compressed in process where a library is available."""
    if "zst" in scheme:
        skip_if_stdlib_zstd_missing()

    a_target = target(scheme)
    HANDLERS[scheme](app_runner).compress_sources(a_target, str(tmp_path))

    # Didn't shell out.
    app_runner.popen.run_simple.assert_not_called()
    path = a_target.sources["checksum"].path
    assert path.endswith(f"hello.txt.{scheme}")
    with open(path, "rb") as handle:
        assert handle.read()  # Some compressed bytes were written.


@pytest.mark.parametrize(
    "scheme,handler",
    [
        ("gz", RoseArchGzip),
        ("gzip", RoseArchGzip),
        ("zst", RoseArchZstd),
        ("zstd", RoseArchZstd),
        ("tar", RoseArchTar),
        ("pax", RoseArchTar),
        ("tgz", RoseArchTar),
        ("tar.gz", RoseArchTar),
        ("tzst", RoseArchTar),
        ("tar.zst", RoseArchTar),
    ],
)
def test_compress_sources_skips_compressed(
    app_runner, target, scheme, handler, tmp_path
):
    """A source which is already compressed is left alone."""
    a_target = target(scheme, name=f"hello.{scheme}")
    orig_path = a_target.sources["checksum"].path
    handler(app_runner).compress_sources(a_target, str(tmp_path))

    assert a_target.sources["checksum"].path == orig_path


@pytest.mark.parametrize("scheme", ["tar", "pax"])
def test_tar_compress_sources_uncompressed(
    app_runner, target, tmp_path, scheme
):
    """A plain tar/pax target is not passed to a compressor."""
    a_target = target(scheme)
    RoseArchTar(app_runner).compress_sources(a_target, str(tmp_path))

    assert a_target.work_source_path.endswith(".tar")


@pytest.mark.parametrize("scheme", ["tgz", "tar.gz", "tzst", "tar.zst"])
def test_tar_compress_sources_tar_compressed(
    app_runner, target, tmp_path, scheme
):
    """A compressed tar target is passed to a compressor."""
    if "zst" in scheme:
        skip_if_stdlib_zstd_missing()
    a_target = target(scheme)
    RoseArchTar(app_runner).compress_sources(a_target, str(tmp_path))

    assert a_target.work_source_path.endswith(f".{scheme}")


def test_zstd_compression_requires_python_314(
    app_runner, tmp_path, monkeypatch
):
    """Requesting zstd compression without the stdlib module errors clearly."""
    monkeypatch.setitem(sys.modules, "compression.zstd", None)

    with pytest.raises(
        RuntimeError,
        match="zstd compression is only supported with Python 3.14 or newer",
    ):
        RoseArchZstd.compress(
            app_runner, str(tmp_path / "input"), str(tmp_path / "output")
        )


@pytest.mark.parametrize("scheme", ["gz", "gzip", "tar.gz", "tar"])
def test_multi_threading_not_supported(app_runner, target, tmp_path, scheme):
    """Only zstd may be asked for more than one thread."""
    handler = HANDLERS.get(scheme, RoseArchTar)(app_runner)

    assert not handler.supports_threads(scheme)
    with pytest.raises(
        RoseArchCompressThreadsError, match="does not support multi-threading"
    ):
        handler.compress_sources(target(scheme), str(tmp_path), threads=4)


@pytest.mark.parametrize("scheme", ["zst", "zstd", "tar.zst", "tzst"])
def test_multi_threading_supported(app_runner, target, tmp_path, scheme):
    """zstd schemes accept more than one thread."""
    handler = HANDLERS.get(scheme, RoseArchTar)(app_runner)
    assert handler.supports_threads(scheme)

    skip_if_stdlib_zstd_missing()
    handler.compress_sources(target(scheme), str(tmp_path), threads=2)
