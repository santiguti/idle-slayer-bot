"""Idle Slayer's own preferences (Unity's PlayerPrefs), for the window's setup checklist: its keys, language and
display options. Read-only, and only the names in WANTED are kept: the same place also holds account ids. The bot
itself doesn't use them: while it plays it still reads the settings from the screen (game_settings.py).

The game may write them only when it closes, so a change made in the running game can show up late.
"""
import base64
import re
import sys
from pathlib import Path
from xml.etree import ElementTree

WANTED = re.compile(r"KeyBind_\d+ .+|Permanent Language Selected|Scientific Notation|Disable Custom Cursor"
                    r"|Rounded Bulk Buy|Hide Locked Quest Rewards")


def _linux_prefs() -> dict[str, int | str]:
    """~/.config/unity3d/…/prefs: XML, with its texts in base64."""
    path = Path.home() / ".config" / "unity3d" / "Pablo Leban" / "Idle Slayer" / "prefs"
    prefs: dict[str, int | str] = {}
    for pref in ElementTree.parse(path).getroot():
        name, text = pref.get("name", ""), pref.text or ""
        if WANTED.fullmatch(name):
            prefs[name] = int(text) if pref.get("type") == "int" else base64.b64decode(text).decode()
    return prefs


def _windows_prefs() -> dict[str, int | str]:
    """The registry: each name ends in "_h" and a hash, and the texts are bytes that end in a 0."""
    import winreg
    prefs: dict[str, int | str] = {}
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Pablo Leban\Idle Slayer") as key:
        i = 0
        while True:
            try:
                full_name, value, _ = winreg.EnumValue(key, i)
            except OSError:  # no more values
                return prefs
            i += 1
            name = re.sub(r"_h\d+$", "", full_name)
            if WANTED.fullmatch(name):
                prefs[name] = value.rstrip(b"\0").decode() if isinstance(value, bytes) else value


def read_prefs() -> dict[str, int | str]:
    """The preferences by name; {} when there are none (e.g. the game under Proton) or they can't be read."""
    try:
        return _windows_prefs() if sys.platform == "win32" else _linux_prefs()
    except (OSError, ValueError, ElementTree.ParseError):
        return {}
