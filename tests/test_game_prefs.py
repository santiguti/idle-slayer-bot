import base64
import sys
import types
from pathlib import Path

from idle_runner import game_prefs
from idle_runner.game_prefs import read_prefs


def write_prefs(home: Path, prefs: dict[str, int | str]) -> Path:
    """The game's preferences file as Unity writes it on Linux (texts in base64)."""
    lines = []
    for name, value in prefs.items():
        text = value if isinstance(value, int) else base64.b64encode(value.encode()).decode()
        lines.append(f'\t<pref name="{name}" type="{"int" if isinstance(value, int) else "string"}">{text}</pref>')
    path = home / ".config" / "unity3d" / "Pablo Leban" / "Idle Slayer" / "prefs"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('<unity_prefs version_major="1" version_minor="1">\n' + "\n".join(lines) + "\n</unity_prefs>\n",
                    encoding="utf-8")
    return path


def test_linux_preferences_are_read_by_name(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    write_prefs(tmp_path, {"KeyBind_1 jump": "UpArrow", "Rounded Bulk Buy": 1, "Steam User": "someone"})

    assert read_prefs() == {"KeyBind_1 jump": "UpArrow", "Rounded Bulk Buy": 1}  # nothing personal


def test_missing_or_broken_preferences_are_empty(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    assert read_prefs() == {}

    write_prefs(tmp_path, {}).write_text("<unity_prefs><pref na", encoding="utf-8")  # caught halfway through a write

    assert read_prefs() == {}


def test_windows_preferences_come_from_the_registry(monkeypatch) -> None:
    # Unity's documented format: each name ends in _h and a hash, whole numbers are DWORD, texts are bytes with a 0.
    values = [("KeyBind_1 jump_h2784139", b"UpArrow\0", 3), ("Rounded Bulk Buy_h99", 1, 4), ("Steam User_h1", b"x\0", 3)]
    opened = []

    class Key:
        def __enter__(self) -> "Key":
            return self

        def __exit__(self, *exc: object) -> None:
            pass

    def enum_value(key: Key, i: int) -> tuple[str, object, int]:
        if i >= len(values):
            raise OSError("no more data")
        return values[i]

    monkeypatch.setitem(sys.modules, "winreg", types.SimpleNamespace(
        HKEY_CURRENT_USER="HKCU", OpenKey=lambda root, path: opened.append((root, path)) or Key(), EnumValue=enum_value))
    monkeypatch.setattr(game_prefs.sys, "platform", "win32")

    assert read_prefs() == {"KeyBind_1 jump": "UpArrow", "Rounded Bulk Buy": 1}
    assert opened == [("HKCU", r"Software\Pablo Leban\Idle Slayer")]
