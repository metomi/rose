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
"""Integration tests for Rose Arch."""

import sys
from textwrap import dedent
from types import SimpleNamespace
from typing import Dict

import pytest

from metomi.rose.reporter import Reporter
from metomi.rose.task_run import TaskRunner


ZIP_METHODS = {
    "nozip": "nozip",
    "tarme": "tarme.tar",
    "gunzipme": "gunzipme.gz",
    "targunzipme": "targunzipme.tar.gz",
    "zstdme": "zstdme.zst",
    "tarzstdme": "tarzstdme.tar.zst",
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
def setup_rose_arch_env(monkeypatch, tmp_path):
    """Mock the environment variables needed for a rose_arch task."""
    tmp_path_str = str(tmp_path)
    # Avoids leaving rose database and rose-app-run.conf files in your CWD.
    monkeypatch.chdir(tmp_path_str)
    monkeypatch.setenv("CYLC_WORKFLOW_ID", "foo")
    monkeypatch.setenv("CYLC_TASK_ID", "test_rose_arch")
    monkeypatch.setenv("CYLC_TASK_NAME", "baz")
    monkeypatch.setenv("CYLC_TASK_CYCLE_POINT", "qux")
    monkeypatch.setenv("CYLC_TASK_LOG_ROOT", tmp_path_str)
    monkeypatch.setenv("ROSE_SUITE_NAME", tmp_path_str)
    monkeypatch.setenv("ROSE_SUITE_DIR", tmp_path_str)
    monkeypatch.setenv("CYLC_RUN_DIR", tmp_path_str)
    yield


@pytest.fixture
def setup_rose_arch_task(tmp_path):
    """Set up a rose_arch task with a given config and source files."""

    def _inner(
        config: str,
        source_files: Dict[str, str],
    ):
        (tmp_path / 'archive').mkdir()
        (tmp_path / 'source').mkdir()
        for source_file in source_files:
            (tmp_path / 'source' / source_file).write_text(
                source_files[source_file]
            )
        (tmp_path / 'rose-app.conf').write_text(dedent(config))

    return _inner


@pytest.fixture
def run_rose_arch_task(tmp_path, setup_rose_arch_env):
    """Run a rose_arch task."""

    def _inner():
        # Create a crude options object:
        opts = SimpleNamespace()
        for key in TaskRunner.OPTIONS:
            setattr(opts, key, None)
        opts.conf_dir = str(tmp_path)

        # Run our task:
        runner = TaskRunner(event_handler=Reporter())
        return runner(opts, [])

    return _inner


@pytest.mark.parametrize("source_file, expected", list(ZIP_METHODS.items()))
def test_rose_arch(
    tmp_path, setup_rose_arch_task, run_rose_arch_task, source_file, expected
):
    """Test the rose_arch app against different compression methods.

    Possible future enhancements:
        - More checks on the compressed files, ensuring that the compression
          has worked as expected.
    """
    if expected.endswith((".zst", ".tar.zst")):
        skip_if_stdlib_zstd_missing()

    setup_rose_arch_task(
        f"""
            mode=rose_arch

            [arch]
            command-format=cp %(sources)s %(target)s
            target-prefix={tmp_path}/archive/
            source-prefix={tmp_path}/source/

            [arch:{expected}]
            source={source_file}
        """,
        ZIP_METHODS,
    )
    run_rose_arch_task()
    assert (tmp_path / 'archive' / expected).exists()


@pytest.mark.parametrize('archiver', ['gz', 'tar.gz', 'tar'])
def test_raises_too_many_threads_err(
    tmp_path, setup_rose_arch_task, run_rose_arch_task, archiver
):
    """Test that the target is reported as bad if an archiver does not
    support threads, but a thread number (other than 1) is passed in.
    """
    setup_rose_arch_task(
        f"""
            mode=rose_arch

            [arch]
            command-format=cp %(sources)s %(target)s
            target-prefix={tmp_path}/archive/
            source-prefix={tmp_path}/source/

            [arch:zipme.{archiver}]
            source=zipme
            compress-threads=2
        """,
        {"zipme": "Any old text file"},
    )

    # One bad target is reported, and nothing is archived.
    assert run_rose_arch_task() == 1
    assert not (tmp_path / 'archive' / f'zipme.{archiver}').exists()


@pytest.mark.parametrize(
    'archiver',
    [
        'zst',
        'tar.zst',
        'tzst',
    ],
)
def test_zstd_accepts_threads(
    tmp_path, setup_rose_arch_task, run_rose_arch_task, archiver
):
    """Test that zstd schemes accept a thread count other than 1."""
    skip_if_stdlib_zstd_missing()
    setup_rose_arch_task(
        f"""
            mode=rose_arch

            [arch]
            command-format=cp %(sources)s %(target)s
            target-prefix={tmp_path}/archive/
            source-prefix={tmp_path}/source/

            [arch:zipme.{archiver}]
            source=zipme
            compress-threads=2
        """,
        {"zipme": "Any old text file"},
    )

    run_rose_arch_task()
    assert (tmp_path / 'archive' / f'zipme.{archiver}').exists()


@pytest.mark.parametrize("scheme", ["zst", "tar.zst"])
def test_zstd_unavailable_fails_only_its_target(
    tmp_path, setup_rose_arch_task, run_rose_arch_task, monkeypatch, scheme
):
    """Unavailable zstd is reported without stopping other archive targets."""
    monkeypatch.setitem(sys.modules, "compression.zstd", None)
    target_name = f"bad.{scheme}"
    setup_rose_arch_task(
        f"""
            mode=rose_arch

            [arch]
            command-format=cp %(sources)s %(target)s
            target-prefix={tmp_path}/archive/
            source-prefix={tmp_path}/source/

            [arch:{target_name}]
            source=bad

            [arch:good.txt]
            source=good
        """,
        {"bad": "zstd unavailable", "good": "still archived"},
    )

    assert run_rose_arch_task() == 1
    assert not (tmp_path / "archive" / target_name).exists()
    assert (tmp_path / "archive" / "good.txt").read_text() == (
        "still archived"
    )
