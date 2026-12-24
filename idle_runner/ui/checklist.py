"""The setup checklist on the dashboard: what Idle Slayer needs for the bot to play, one row each, from the game's
preferences (game_prefs.py) and its window's size. It only informs: Start works with rows still wrong."""
import tkinter as tk
from collections.abc import Callable
from dataclasses import dataclass
from tkinter import ttk

from idle_runner.game_settings import SETTINGS
from idle_runner.ui.i18n import t
from idle_runner.ui.theme import PALETTE, panel

# The keys the bot presses, by the name of the action in the preferences: (label, Unity's name of the key).
# A and D (Ascending Heights) aren't here: which action they are in the preferences isn't known for sure.
KEYS = {"jump": ("Jump", "UpArrow"), "boost": ("Boost", "RightArrow"), "ragemode": ("Rage", "R")}
KEY_NAMES = {"UpArrow": "Up arrow", "DownArrow": "Down arrow", "LeftArrow": "Left arrow", "RightArrow": "Right arrow",
             "Space": "Space", "LeftShift": "Left Shift", "RightShift": "Right Shift", "Mouse0": "Left click",
             "Mouse1": "Right click"}
# The settings' names in the preferences. The portal dialogue isn't here: its "Show Portal Confirm" was 1 on
# 2026-12-23 with the option seen off that same day, so only the bot's own look (checked) tells.
PREFERENCES = {"Use scientific notation": "Scientific Notation", "Disable custom cursor": "Disable Custom Cursor",
               "Rounded bulk buy": "Rounded Bulk Buy", "Hide locked Quest rewards": "Hide Locked Quest Rewards"}
MARKS = {"ok": ("✓", "#2FD158"), "wrong": ("✗", PALETTE.danger_text), "unknown": ("?", PALETTE.warning)}


@dataclass(frozen=True)
class Row:
    state: str  # "ok", "wrong" or "unknown" (it couldn't be read)
    label: str
    detail: str = ""  # what to do, unless it's ok


def _key_name(key: str) -> str:
    return t(KEY_NAMES.get(key, key))


def _key_row(prefs: dict[str, int | str], action: str) -> Row:
    label, needed = KEYS[action]
    label = f"{t(label)}: {_key_name(needed)}"
    slots = [prefs[name] for name in (f"KeyBind_{i} {action}" for i in (1, 2, 3)) if name in prefs]
    if not slots:
        return Row("unknown", label, t("Couldn't be read: check it in the game."))
    if needed in slots:
        return Row("ok", label)
    keys = ", ".join(_key_name(str(key)) for key in slots if key != "None")
    if not keys:
        return Row("wrong", label, t("It has no key. Set one of its keys to {key}.", key=_key_name(needed)))
    return Row("wrong", label, t("Now on {keys}. Set one of its keys to {key}.", keys=keys, key=_key_name(needed)))


def _setting_row(prefs: dict[str, int | str], name: str, checked: bool) -> Row:
    needed = SETTINGS[name][1]
    label = t("“{setting}” on", setting=t(name)) if needed else t("“{setting}” off", setting=t(name))
    value = prefs.get(PREFERENCES.get(name, ""))
    if value is None:
        return Row("ok", label) if checked else Row("unknown", label, t("Check it in the game. The bot looks too, after Start."))
    if bool(value) == needed:
        return Row("ok", label)
    return Row("wrong", label, t("Turn it on in the game's Settings.") if needed
               else t("Turn it off in the game's Settings."))


def setup_rows(prefs: dict[str, int | str], window: tuple[str, str], checked: bool) -> list[Row]:
    """Every row, from the preferences, the window's status (GameProbe.status) and whether the bot's last look at the
    game's settings found them all right (state.json's `settings_ok_date`)."""
    level, text = window  # the dashboard already shows the text, with the window's size, above the list
    state = {"ok": "ok", "warning": "wrong"}.get(level, "unknown")
    detail = {"ok": "", "wrong": t("In a window, not fullscreen.")}.get(state, text)
    rows = [Row(state, t("Window: 1280×720"), detail)]
    language = prefs.get("Permanent Language Selected")
    label = t("Language: English or Spanish")
    if language is None:
        rows.append(Row("unknown", label, t("Couldn't be read: check it in the game.")))
    elif str(language).startswith(("en", "es")):
        rows.append(Row("ok", label))
    else:
        rows.append(Row("wrong", label, t("Change it in the game's Settings.")))
    rows += [_key_row(prefs, action) for action in KEYS]
    return rows + [_setting_row(prefs, name, checked) for name in SETTINGS]


def needs_attention(rows: list[Row], checked: bool) -> bool:
    """Whether to show the list: something is wrong, or something is unknown and the bot never saw the settings right
    (a new install). Once it did, a closed game or unreadable preferences don't bring the list back."""
    return any(row.state == "wrong" or (row.state == "unknown" and not checked) for row in rows)


class Checklist:
    """The panel. `outer` is what the dashboard packs."""

    def __init__(self, parent: tk.Misc, fit_window: Callable[[], None]) -> None:
        self.fit_window = fit_window
        self.rows: list[Row] = []
        self.shown: list[Row] = []  # the rows in the order they are drawn
        self.fit_button: ttk.Button | None = None  # only while the window's size is wrong
        body = panel(parent, t("Set up the game"))
        self.outer = body.outer
        self.notes = [
            ttk.Label(body, text=text, style="Muted.Panel.TLabel", justify="left") for text in (
                t("Fix what isn't ✓ in Idle Slayer. A change may show here only after you close the game."),
                t("Don't buy the Vertical Magnet by hand: with it, the bot can't get the floating Random Boxes."))]
        self.notes[0].pack(anchor="w", pady=(2, 8))
        self.grid = ttk.Frame(body, style="Panel.TFrame")
        self.grid.pack(fill="x")
        self.grid.columnconfigure((0, 1), weight=1, uniform="column")
        self.notes[1].pack(anchor="w", pady=(4, 0))
        self.labels: list[ttk.Label] = []
        self.grid.bind("<Configure>", lambda e: self.wrap(e.width))

    def wrap(self, width: int) -> None:
        """Break the lines where the panel ends, at any window size."""
        for label in self.notes:
            label.configure(wraplength=width)
        for label in self.labels:
            label.configure(wraplength=max(width // 2 - 40, 1))  # 40: the mark and a gap between the columns

    def show(self, rows: list[Row]) -> None:
        if rows == self.rows:
            return
        self.rows = rows
        # What's left to fix comes first: a small window cuts the end of the list.
        self.shown = sorted(rows, key=lambda row: ("wrong", "unknown", "ok").index(row.state))
        for child in self.grid.winfo_children():
            child.destroy()
        self.labels, self.fit_button = [], None
        columns = [ttk.Frame(self.grid, style="Panel.TFrame") for _ in range(2)]
        for i, column in enumerate(columns):
            column.grid(row=0, column=i, sticky="new")
        for i, row in enumerate(self.shown):
            cell = ttk.Frame(columns[i % 2], style="Panel.TFrame")
            cell.pack(anchor="w", pady=(0, 6))
            mark, colour = MARKS[row.state]
            ttk.Label(cell, text=mark, style="Strong.Panel.TLabel", foreground=colour, width=2).pack(side="left",
                                                                                                 anchor="n")
            text = ttk.Frame(cell, style="Panel.TFrame")
            text.pack(side="left")
            for line, style in ((row.label, "Panel.TLabel"), (row.detail, "Muted.Panel.TLabel")):
                if line:
                    self.labels.append(ttk.Label(text, text=line, style=style, justify="left"))
                    self.labels[-1].pack(anchor="w")
            if row is rows[0] and row.state == "wrong":  # the window's row
                self.fit_button = ttk.Button(text, text=t("Set it to 1280×720"), command=self.fit_window)
                self.fit_button.pack(anchor="w", pady=(4, 0))
        self.wrap(max(self.grid.winfo_width(), 640))
