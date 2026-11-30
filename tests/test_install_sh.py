"""packaging/install.sh ships in the Linux release: it copies the extracted folder under ~/.local/share and
adds a menu entry. Tested against a fake package, with a $HOME that has a space in it."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ICON = "_internal/idle_runner/ui/assets/icon.png"

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="install.sh is for Linux")


@pytest.fixture
def pkg(tmp_path: Path) -> Path:
    folder = tmp_path / "pkg dir"
    (folder / ICON).parent.mkdir(parents=True)
    (folder / ICON).write_bytes(b"png")
    (folder / "IdleSlayerBot").write_text("#!/bin/sh\n", encoding="utf-8")
    (folder / "IdleSlayerBot").chmod(0o755)
    shutil.copy(ROOT / "packaging" / "install.sh", folder / "install.sh")
    return folder


@pytest.fixture
def home(tmp_path: Path) -> Path:
    return tmp_path / "my home"


def install(pkg: Path, home: Path) -> subprocess.CompletedProcess[str]:
    env = {"HOME": str(home), "PATH": os.environ["PATH"]}
    return subprocess.run(["bash", str(pkg / "install.sh")], env=env, capture_output=True, encoding="utf-8", check=True)


def test_it_installs_and_adds_a_menu_entry(pkg: Path, home: Path) -> None:
    result = install(pkg, home)

    dest = home / ".local/share/idle-slayer-bot"
    assert (dest / "IdleSlayerBot").is_file() and os.access(dest / "IdleSlayerBot", os.X_OK)
    desktop = (home / ".local/share/applications/idle-slayer-bot.desktop").read_text(encoding="utf-8")
    assert f'Exec="{dest}/IdleSlayerBot"' in desktop
    assert f"Icon={dest}/{ICON}" in desktop
    for line in ("Type=Application", "Name=Idle Slayer Bot", "Terminal=false", "Categories=Game;"):
        assert line in desktop
    assert str(dest) in result.stdout


def test_reinstalling_keeps_the_config_state_and_logs(pkg: Path, home: Path) -> None:
    install(pkg, home)
    dest = home / ".local/share/idle-slayer-bot"
    (dest / "config.toml").write_text("mine", encoding="utf-8")
    (dest / "state.json").write_text("{}", encoding="utf-8")  # dropped on every upgrade before v3.0.0
    (dest / "logs").mkdir()
    (dest / "logs/events.jsonl").write_text("x", encoding="utf-8")

    install(pkg, home)

    assert (dest / "config.toml").read_text(encoding="utf-8") == "mine"
    assert (dest / "state.json").read_text(encoding="utf-8") == "{}"
    assert (dest / "logs/events.jsonl").read_text(encoding="utf-8") == "x"


def old_install(home: Path) -> Path:
    """Idle Runner as v2.x's install.sh left it."""
    old = home / ".local/share/idle-runner"
    (old / "logs").mkdir(parents=True, exist_ok=True)
    (old / "IdleRunner").write_text("old", encoding="utf-8")
    (old / "config.toml").write_text("mine", encoding="utf-8")
    (old / "state.json").write_text("{}", encoding="utf-8")
    (old / "logs/events.jsonl").write_text("x", encoding="utf-8")
    (home / ".local/share/applications").mkdir(parents=True, exist_ok=True)
    (home / ".local/share/applications/idle-runner.desktop").write_text("[Desktop Entry]\n", encoding="utf-8")
    return old


def test_an_idle_runner_install_is_moved_over(pkg: Path, home: Path) -> None:
    old = old_install(home)

    result = install(pkg, home)

    dest = home / ".local/share/idle-slayer-bot"
    assert (dest / "config.toml").read_text(encoding="utf-8") == "mine"
    assert (dest / "state.json").read_text(encoding="utf-8") == "{}"
    assert (dest / "logs/events.jsonl").read_text(encoding="utf-8") == "x"
    assert not old.exists() and not (home / ".local/share/applications/idle-runner.desktop").exists()
    assert str(old) in result.stdout


def test_an_idle_runner_install_never_replaces_newer_settings(pkg: Path, home: Path) -> None:
    install(pkg, home)
    dest = home / ".local/share/idle-slayer-bot"
    (dest / "config.toml").write_text("new", encoding="utf-8")
    old = old_install(home)

    install(pkg, home)

    assert (dest / "config.toml").read_text(encoding="utf-8") == "new"
    assert (old / "config.toml").read_text(encoding="utf-8") == "mine"  # left alone
