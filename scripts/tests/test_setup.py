"""Exercise the real setup script and uv offline, without model credentials."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path / "mini harness"
    (root / "scripts").mkdir(parents=True)
    shutil.copy(Path(__file__).parents[1] / "setup.sh", root / "scripts")
    (root / ".env.example").write_text("# local example\n")
    (root / "pyproject.toml").write_text(
        '[project]\nname = "setup-test"\nversion = "1"\nrequires-python = ">=3.12"\n'
        "[project.optional-dependencies]\ndev = []\n"
    )
    return root


@pytest.fixture
def offline(project: Path, tmp_path: Path) -> dict[str, str]:
    # Stub only the SDK imports. uv creates and synchronizes a real Python 3.12 venv.
    modules = tmp_path / "modules"
    modules.mkdir()
    for name in ("anthropic", "openai", "httpx", "pydantic", "structlog", "rich"):
        (modules / f"{name}.py").write_text('__version__ = VERSION = "test"\n')
    env = {
        "HOME": str(tmp_path),
        "PATH": f"{Path(sys.executable).resolve().parent}:{os.environ['PATH']}",
        "PYTHONPATH": str(modules),
        "UV_OFFLINE": "1",
        "UV_PYTHON_DOWNLOADS": "never",
        "UV_NO_CONFIG": "1",
    }
    subprocess.run(["uv", "lock", "--python", "3.12"], cwd=project, env=env, check=True)
    return env


def run_setup(project: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [project / "scripts/setup.sh"],
        cwd=project.parent,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_repeat_setup_keeps_config_and_environment(project: Path, offline: dict[str, str]) -> None:
    lock = project / "uv.lock"
    original = lock.read_bytes()
    first = run_setup(project, offline)
    assert first.returncode == 0, first.stderr
    config = project / ".env"
    assert config.read_bytes() == (project / ".env.example").read_bytes()
    assert config.stat().st_mode & 0o077 == 0
    config.write_text("# private override\n")
    # Record a locally installed package that exact sync would remove.
    extra = project / ".venv/lib/python3.12/site-packages/local_demo-1.dist-info"
    extra.mkdir()
    (extra / "METADATA").write_text("Metadata-Version: 2.1\nName: local-demo\nVersion: 1\n")
    (extra / "RECORD").write_text(f"{extra.name}/METADATA,,\n{extra.name}/RECORD,,\n")

    second = run_setup(project, offline)
    assert second.returncode == 0, second.stderr
    assert (extra / "METADATA").exists()
    assert config.read_text() == "# private override\n"
    assert lock.read_bytes() == original
    assert "imports OK" in second.stdout
    assert "docs/daily/day01.md" in second.stdout
    assert "python experiments/" not in second.stdout


def test_setup_only_targets_local_venv(project: Path, offline: dict[str, str]) -> None:
    outside = project.parent / "other-venv"
    result = run_setup(project, {**offline, "UV_PROJECT_ENVIRONMENT": str(outside)})
    assert result.returncode == 0, result.stderr
    assert not outside.exists()
    assert (project / ".venv/bin/python").is_file()


@pytest.mark.parametrize("name", [".env", ".venv"])
def test_setup_rejects_unexpected_directories(
    project: Path, offline: dict[str, str], name: str
) -> None:
    directory = project / name
    directory.mkdir()
    result = run_setup(project, offline)
    assert result.returncode != 0
    assert name in result.stderr
    assert not list(directory.iterdir())
    assert "Next steps" not in result.stdout


def test_setup_leaves_stale_lock_for_review(project: Path, offline: dict[str, str]) -> None:
    lock = project / "uv.lock"
    original = lock.read_bytes()
    metadata = project / "pyproject.toml"
    metadata.write_text(metadata.read_text().replace('version = "1"', 'version = "2"'))
    result = run_setup(project, offline)
    assert result.returncode != 0
    assert lock.read_bytes() == original
    assert "Next steps" not in result.stdout


def test_setup_refuses_a_linked_venv(project: Path, offline: dict[str, str]) -> None:
    first = run_setup(project, offline)
    assert first.returncode == 0, first.stderr
    local = project / ".venv"
    external = local.rename(project.parent / "other-venv")
    local.symlink_to(external, target_is_directory=True)
    second = run_setup(project, offline)
    assert second.returncode != 0
    assert ".venv" in second.stderr
    assert local.is_symlink()
    assert (external / "bin/python").is_file()


def test_failed_import_stops_setup(project: Path, offline: dict[str, str]) -> None:
    del offline["PYTHONPATH"]
    result = run_setup(project, offline)
    assert result.returncode != 0
    assert "ModuleNotFoundError" in result.stderr
    assert "Next steps" not in result.stdout
