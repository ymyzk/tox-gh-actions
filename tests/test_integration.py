from itertools import takewhile
import sys

import pytest
from pytest import MonkeyPatch
import tox.pytest as tox_pytest
from tox.pytest import ToxProjectCreator, init_fixture  # noqa: F401
import tox.run as tox_run

requires_cpython = pytest.mark.skipif(
    sys.implementation.name != "cpython", reason="Requires CPython to run this test"
)


@pytest.fixture(autouse=True)
def restore_tox_setup_state(monkeypatch: MonkeyPatch) -> None:
    # Some tox pytest helpers can capture a setup-state wrapper instead of the
    # original function on Python 3.15, causing recursive calls.
    if sys.version_info >= (3, 15):
        monkeypatch.setattr(
            tox_pytest, "previous_setup_state", tox_run.setup_state, raising=False
        )


@pytest.mark.integration
@requires_cpython
def test_sunny_day_with_legacy_command(
    monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("TOXENV", raising=False)
    env = f"py{sys.version_info[0]}{sys.version_info[1]}"
    version = f"{sys.version_info[0]}.{sys.version_info[1]}"
    tox_ini = f"""
[tox]
envlist = dummy, {env}

[testenv]
package = skip

[gh-actions]
python =
    2.6: dummy
    {version}: {env}
"""
    project = tox_project({"tox.ini": tox_ini})

    result = project.run()

    result.assert_success()
    assert f"py{sys.version_info[0]}{sys.version_info[1]}: OK" in result.out
    assert "dummy" not in result.out


@pytest.mark.integration
@requires_cpython
def test_sunny_day_with_run_command(
    monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("TOXENV", raising=False)
    env = f"py{sys.version_info[0]}{sys.version_info[1]}"
    version = f"{sys.version_info[0]}.{sys.version_info[1]}"
    tox_ini = f"""
[tox]
envlist = dummy, {env}

[testenv]
package = skip

[gh-actions]
python =
    2.6: dummy
    {version}: {env}
"""
    project = tox_project({"tox.ini": tox_ini})

    result = project.run("run")

    result.assert_success()
    assert f"py{sys.version_info[0]}{sys.version_info[1]}: OK" in result.out
    assert "dummy" not in result.out


@pytest.mark.integration
@requires_cpython
def test_sunny_day_with_list_command(
    monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("TOXENV", raising=False)
    env = f"py{sys.version_info[0]}{sys.version_info[1]}"
    version = f"{sys.version_info[0]}.{sys.version_info[1]}"
    tox_ini = f"""
[tox]
envlist = dummy, {env}

[testenv]
package = skip

[gh-actions]
python =
    2.6: dummy
    {version}: {env}
"""
    project = tox_project({"tox.ini": tox_ini})

    result = project.run("list")

    result.assert_success()
    # tox < 4.39 also lists keys of the [gh-actions] section as "additional
    # environments" after a blank line, so only compare the first block.
    assert [
        "default environments:",
        f"py{sys.version_info[0]}{sys.version_info[1]} -> [no description]",
    ] == list(takewhile(bool, result.out.splitlines()))


@pytest.mark.integration
@requires_cpython
def test_equals_mapping_separators(
    monkeypatch: MonkeyPatch, tox_project: ToxProjectCreator
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.delenv("TOXENV", raising=False)
    monkeypatch.setenv("PLATFORM", "ubuntu-latest")
    version = f"{sys.version_info[0]}.{sys.version_info[1]}"
    project = tox_project(
        {
            "tox.ini": f"""
[tox]
envlist = unit-linux, unit-macos, dummy

[gh-actions]
python =
    2.6 = dummy
    {version} = unit

[gh-actions:env]
PLATFORM =
    ubuntu-latest = linux
    macos-latest = macos
"""
        }
    )
    result = project.run("list")
    result.assert_success()
    assert result.out.splitlines() == [
        "default environments:",
        "unit-linux -> [no description]",
    ]
