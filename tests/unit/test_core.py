from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from typing import Any
from unittest import mock

import pytest

from deptry.core import Core
from deptry.dependency import Dependency
from deptry.dependency_getter.base import DependenciesExtract
from deptry.imports.location import Location
from deptry.module import Module
from deptry.violations import (
    DEP001MissingDependencyViolation,
    DEP002UnusedDependencyViolation,
    DEP003TransitiveDependencyViolation,
    DEP004MisplacedDevDependencyViolation,
)
from tests.utils import create_files, run_within_dir


@pytest.mark.parametrize(
    ("known_first_party", "root_suffix", "experimental_namespace_package", "expected"),
    [
        (
            (),
            "",
            False,
            {
                "local_file",
                "module_with_init",
                "module_without_init",
            },
        ),
        (
            ("module_with_init", "module_without_init"),
            "",
            False,
            {
                "local_file",
                "module_with_init",
                "module_without_init",
            },
        ),
        (
            ("module_without_init",),
            "module_with_init",
            False,
            {
                "foo",
                "module_without_init",
                "subdirectory",
            },
        ),
        (
            (),
            "",
            True,
            {
                "local_file",
                "module_using_namespace",
                "module_with_init",
                "module_without_init",
            },
        ),
        (
            ("module_with_init", "module_without_init"),
            "",
            True,
            {
                "local_file",
                "module_using_namespace",
                "module_with_init",
                "module_without_init",
            },
        ),
        (
            ("module_without_init",),
            "module_with_init",
            True,
            {
                "foo",
                "module_without_init",
                "subdirectory",
            },
        ),
    ],
)
def test__get_local_modules(
    tmp_path: Path,
    known_first_party: tuple[str, ...],
    root_suffix: str,
    experimental_namespace_package: bool,
    expected: set[str],
) -> None:
    with run_within_dir(tmp_path):
        create_files([
            Path("directory_without_python_files/foo.txt"),
            Path("module_using_namespace/subdirectory_namespace/foo.py"),
            Path("module_with_init/__init__.py"),
            Path("module_with_init/foo.py"),
            Path("module_with_init/subdirectory/__init__.py"),
            Path("module_with_init/subdirectory/foo.py"),
            Path("module_without_init/bar.py"),
            Path("local_file.py"),
        ])

        assert (
            Core(
                root=(tmp_path / root_suffix,),
                config=Path("pyproject.toml"),
                no_ansi=False,
                per_rule_ignores={},
                ignore=(),
                exclude=(),
                extend_exclude=(),
                using_default_exclude=True,
                ignore_notebooks=False,
                requirements_files=(),
                requirements_files_dev=(),
                known_first_party=known_first_party,
                json_output="",
                package_module_name_map={},
                optional_dependencies_dev_groups=(),
                non_dev_dependency_groups=(),
                using_default_requirements_files=True,
                experimental_namespace_package=experimental_namespace_package,
                github_output=False,
                github_warning_errors=(),
                enforce_posix_paths=False,
            )._get_local_modules()
            == expected
        )


def _core_for(root: Path) -> Core:
    return Core(
        root=(root,),
        config=Path("pyproject.toml"),
        no_ansi=False,
        per_rule_ignores={},
        ignore=(),
        exclude=(),
        extend_exclude=(),
        using_default_exclude=True,
        ignore_notebooks=False,
        requirements_files=(),
        requirements_files_dev=(),
        known_first_party=(),
        json_output="",
        package_module_name_map={},
        optional_dependencies_dev_groups=(),
        non_dev_dependency_groups=(),
        using_default_requirements_files=True,
        experimental_namespace_package=False,
        github_output=False,
        github_warning_errors=(),
        enforce_posix_paths=False,
    )


def test__get_local_modules__skips_child_that_cannot_be_stat_ed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A source child that cannot be stat'ed (e.g. a symlink into an unreadable directory) must be
    skipped instead of aborting the scan with PermissionError, and names that cannot be modules
    (`.env`) must not be stat'ed at all."""
    (tmp_path / "mod.py").write_text("")
    (tmp_path / ".env").write_text("")

    statted: list[str] = []
    real_is_file = Path.is_file

    def is_file(self: Path) -> bool:
        statted.append(self.name)
        if self.name == ".env":
            raise PermissionError(13, "Permission denied", str(self))
        return real_is_file(self)

    monkeypatch.setattr(Path, "is_file", is_file)

    assert _core_for(tmp_path)._get_local_modules() == {"mod"}
    assert ".env" not in statted


def test__get_local_modules__skips_directory_that_cannot_be_stat_ed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An identifier-named directory whose stat fails is skipped, while valid modules are found."""
    (tmp_path / "mod.py").write_text("")
    (tmp_path / "some_package").mkdir()
    (tmp_path / "some_package" / "foo.py").write_text("")

    real_is_dir = Path.is_dir

    def is_dir(self: Path) -> bool:
        if self.name == "some_package":
            raise PermissionError(13, "Permission denied", str(self))
        return real_is_dir(self)

    monkeypatch.setattr(Path, "is_dir", is_dir)

    assert _core_for(tmp_path)._get_local_modules() == {"mod"}


def test__get_local_modules__skips_directory_that_cannot_be_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An identifier-named directory that can be stat'ed but not read (glob raises) is skipped."""
    (tmp_path / "mod.py").write_text("")
    (tmp_path / "some_package").mkdir()
    (tmp_path / "some_package" / "foo.py").write_text("")

    real_glob = Path.glob

    def glob(self: Path, pattern: str) -> Any:
        if self.name == "some_package":
            raise PermissionError(13, "Permission denied", str(self))
        yield from real_glob(self, pattern)

    monkeypatch.setattr(Path, "glob", glob)

    assert _core_for(tmp_path)._get_local_modules() == {"mod"}


def test__get_local_modules__with_unreadable_symlink_child(tmp_path: Path) -> None:
    """Regression test for the reported crash: a symlink in the source root pointing into a
    directory without read permission must not abort the scan."""
    if sys.platform == "win32" or (hasattr(os, "geteuid") and os.geteuid() == 0):
        pytest.skip("requires a non-root POSIX user to make a directory unreadable")

    source = tmp_path / "src"
    source.mkdir()
    (source / "mod.py").write_text("")
    locked = tmp_path / "locked"
    locked.mkdir()
    (locked / "secret").touch()
    (source / ".env").symlink_to(locked / "secret")
    locked.chmod(0o000)
    try:
        assert _core_for(source)._get_local_modules() == {"mod"}
    finally:
        locked.chmod(0o755)


def test__get_stdlib_packages_with_stdlib_module_names() -> None:
    assert Core._get_standard_library_modules() == sys.stdlib_module_names


@pytest.mark.parametrize(
    "version_info",
    [
        (sys.version_info[0], sys.version_info[1] + 1, 0),
        (sys.version_info[0], sys.version_info[1] + 1, 13),
        (sys.version_info[0] + 1, sys.version_info[1], 0),
        (sys.version_info[0], sys.version_info[1] + 1, 0, "beta", 1),
        (sys.version_info[0], sys.version_info[1] + 1, 0, "candidate", 1),
    ],
)
def test__get_stdlib_packages_with_stdlib_module_names_future_version(version_info: tuple[int | str, ...]) -> None:
    """Test that future versions of Python not yet tested on the CI will also work."""
    with mock.patch("sys.version_info", (sys.version_info[0], sys.version_info[1] + 1, 0)):
        assert Core._get_standard_library_modules() == sys.stdlib_module_names


@mock.patch("deptry.reporters.TextReporter.report")
@mock.patch("deptry.reporters.JSONReporter.report")
@mock.patch("deptry.reporters.GithubReporter.report")
def test_text_reporter_only(
    mock_github_reporter_report: Any, mock_json_reporter_report: Any, mock_text_reporter_report: Any
) -> None:
    with pytest.raises(SystemExit):
        Core(
            root=(Path(),),
            config=Path("pyproject.toml"),
            no_ansi=False,
            per_rule_ignores={},
            ignore=(),
            exclude=(),
            extend_exclude=(),
            using_default_exclude=True,
            ignore_notebooks=False,
            requirements_files=(),
            requirements_files_dev=(),
            known_first_party=(),
            json_output="",
            package_module_name_map={},
            optional_dependencies_dev_groups=(),
            non_dev_dependency_groups=(),
            using_default_requirements_files=True,
            experimental_namespace_package=False,
            github_output=False,
            github_warning_errors=(),
            enforce_posix_paths=False,
        ).run()

    mock_text_reporter_report.assert_called()
    mock_json_reporter_report.assert_not_called()
    mock_github_reporter_report.assert_not_called()


@mock.patch("deptry.reporters.TextReporter.report")
@mock.patch("deptry.reporters.JSONReporter.report")
@mock.patch("deptry.reporters.GithubReporter.report")
def test_all_reporters(
    mock_github_reporter_report: Any, mock_json_reporter_report: Any, mock_text_reporter_report: Any
) -> None:
    with pytest.raises(SystemExit):
        Core(
            root=(Path(),),
            config=Path("pyproject.toml"),
            no_ansi=False,
            per_rule_ignores={},
            ignore=(),
            exclude=(),
            extend_exclude=(),
            using_default_exclude=True,
            ignore_notebooks=False,
            requirements_files=(),
            requirements_files_dev=(),
            known_first_party=(),
            json_output="foo.json",
            package_module_name_map={},
            optional_dependencies_dev_groups=(),
            non_dev_dependency_groups=(),
            using_default_requirements_files=True,
            experimental_namespace_package=False,
            github_output=True,
            github_warning_errors=(),
            enforce_posix_paths=False,
        ).run()

    mock_text_reporter_report.assert_called()
    mock_json_reporter_report.assert_called()
    mock_github_reporter_report.assert_called()


def test__exit_with_violations() -> None:
    violations = [
        DEP001MissingDependencyViolation(Module("foo"), Location(Path("foo.py"), 1, 2)),
        DEP002UnusedDependencyViolation(Dependency("foo", Path("pyproject.toml")), Location(Path("pyproject.toml"))),
        DEP003TransitiveDependencyViolation(Module("foo"), Location(Path("foo.py"), 1, 2)),
        DEP004MisplacedDevDependencyViolation(Module("foo"), Location(Path("foo.py"), 1, 2)),
    ]

    with pytest.raises(SystemExit) as e:
        Core._exit(violations)

    assert e.type is SystemExit
    assert e.value.code == 1


def test__exit_without_violations() -> None:
    with pytest.raises(SystemExit) as e:
        Core._exit([])

    assert e.type is SystemExit
    assert e.value.code == 0


@pytest.mark.parametrize(
    ("dependencies", "dev_dependencies", "expected_logs"),
    [
        (
            [],
            [],
            [],
        ),
        (
            [
                Dependency("foo", Path("pyproject.toml")),
                Dependency("bar", Path("pyproject.toml")),
            ],
            [
                Dependency("dev", Path("pyproject.toml")),
                Dependency("another-dev", Path("pyproject.toml")),
            ],
            [
                "The project contains the following dependencies:",
                "Dependency 'foo' with top-levels: {'foo'}.",
                "Dependency 'bar' with top-levels: {'bar'}.",
                "",
                "The project contains the following dev dependencies:",
                "Dependency 'dev' with top-levels: {'dev'}.",
                "Dependency 'another-dev' with top-levels: {'another_dev'}.",
                "",
            ],
        ),
    ],
)
def test__log_dependencies(
    dependencies: list[Dependency],
    dev_dependencies: list[Dependency],
    expected_logs: list[str],
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.DEBUG):
        Core._log_dependencies(DependenciesExtract(dependencies, dev_dependencies))

    assert caplog.messages == expected_logs
