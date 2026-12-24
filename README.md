<p align="center">
  <img src="docs/images/banner.png" alt="Idle Slayer Bot: plays Idle Slayer for you, by reading the screen. Windows and Linux." width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-blue"></a>
  <img alt="Linux and Windows" src="https://img.shields.io/badge/platform-Linux%20%7C%20Windows-brightgreen">
  <img alt="Python 3.12+" src="https://img.shields.io/badge/python-3.12%2B-3776ab">
</p>

<p align="center"><b>English</b> | <a href="README.es.md">Español</a></p>

# Idle Slayer Bot

**An Idle Slayer bot for Windows and Linux.** It plays [Idle Slayer](https://store.steampowered.com/app/1353300/Idle_Slayer/) for you. It jumps, collects boxes, buys upgrades, plays the minigames, ascends when it's worth it and spends your Slayer Points on the Ascension Tree.

It only **looks at the game window and presses keys**, the same way you would. It never reads the game's memory or saves, and never changes its files.

**[⬇️ Download for Windows or Linux](https://santiguti.github.io/idle-slayer-bot/)** (or grab the files from [Releases](../../releases))

> [!NOTE]
> **Idle Runner is now Idle Slayer Bot** (v3.0.0). Coming from Idle Runner 2.x? On Windows, copy `config.toml` and `state.json` from your old `IdleRunner` folder into the new `IdleSlayerBot` folder before the first start. On Linux, run the new `./install.sh`: it moves them for you.

<p align="center">
  <img src="docs/images/ui-dashboard.png" alt="The Idle Slayer Bot window: the bot is running, with this run's purchases, ascensions and latest events" width="80%">
</p>

<p align="center">
  <img src="docs/images/gameplay.png" alt="The bot running through the hills while a silver box appears" width="49%">
  <img src="docs/images/shop.png" alt="The shop's upgrade list, which the bot reads to buy upgrades" width="35%">
</p>

## ✨ What it does

| | |
|---|---|
| 🏃 **Runs** | Jumps and boosts nonstop, at the rate you choose. |
| 🎁 **Collects** | Silver and orange boxes, two extra Daily Quests and the minions' Daily Bonus every day. Sends your minions on their missions. |
| 🛒 **Buys** | Upgrades and equipment every few minutes, and claims quest rewards. Right after an ascension it buys as soon as you have 6 coins, then slows down gradually. |
| 🌀 **Travels** | Takes portals, cycling through the zones if you want. |
| 😡 **Rages** | Uses rage at Megahordes, optionally only with Soul Bonus. |
| 🎮 **Plays minigames** | Chest hunts, Bonus Stages 2 and 3, Ascending Heights and the Victor boss fight. |
| ⬆️ **Ascends** | As soon as the Ascend button's **"+X% CpS bonus"** reaches 20%, or every 30 minutes at the latest. You can change both, or turn it off. |
| 🌳 **Spends SP** | Optional. Buys Ascension Tree nodes in the wiki's order (or yours), at start and after every ascension, and saves up for the next one. |

## 🔒 Safety

- It only reads pixels from the game window and sends keys and mouse clicks. It never reads the game's memory, saves or network traffic, and never changes its files. The only thing it reads there is the game's preferences (its keys and display options), to check how the game is set up.
- It never spends jewels (they cost real money): it presses Buy in the Ascension Tree only when the game shows enough Slayer Points, and closes any jewel offer.
- It never Ultra Ascends.
- Tree buying is off until you turn it on. Ascending is on from the start (at a +20% CpS bonus, at the latest every 30 minutes); turn it off on the Settings page if you'd rather ascend yourself.

## 📦 Install

On Linux you need the **Steam version of Idle Slayer for Linux**. On Windows, see *Windows* below.

**1. Install it.** The easiest way: download `IdleSlayerBot-…-linux-x64.tar.gz` from [Releases](../../releases), extract it and run `./install.sh` inside the `IdleSlayerBot` folder. That adds *Idle Slayer Bot* to your application menu (no Python needed; Ubuntu 22.04 / Fedora 36 or newer).

Or, with Python 3.12 or newer and [pipx](https://pipx.pypa.io/):

```bash
pipx install git+https://github.com/santiguti/idle-slayer-bot
idle-slayer-bot        # opens the window
```

Or from a clone, in a virtual environment:

```bash
git clone https://github.com/santiguti/idle-slayer-bot.git
cd idle-slayer-bot
python3 -m venv .venv
.venv/bin/pip install -e .
```

**2. Set up the game:** run it in a window and open the bot (step 3). Its Dashboard lists what the game needs, says how to fix what's wrong, and can set the window to 1280x720 for you. And don't buy the **Vertical Magnet** by hand: with it, the bot can't get the floating Random Boxes.

<details>
<summary>The full list</summary>

- Windowed, **1280x720**, in **English** or **Spanish**.
- Keybinds: jump = **Up arrow**, boost = **Right arrow**, rage = **R**.
- Disable the custom cursor, the portal dialogue and scientific notation.
- Enable *rounded bulk* and *hide locked quest rewards*.

The Dashboard measures the window and reads the rest from the game's preferences, except the portal dialogue, which the bot checks after Start. The game may save a change only when it closes, so it can take until then to show.

</details>

At the first start of each day the bot opens the game's Settings, reads these options (it only reads them, then presses Cancel) and lists any that are wrong on the Activity page. Once they're all right it doesn't look again that day; **Check game settings now** on the Settings page makes it look again.

**3. Start it:** `idle-slayer-bot` (or `.venv/bin/python -m idle_runner`) opens the window.

Press **Start**, then click on the game. The bot only plays while the game window is focused: switch to another window to pause it, and click the game again to resume. The window shows:

- **Dashboard:** what's left to set up in the game, what the bot is doing, whether the game is found at the right size, this run's numbers and the latest events.
- **Settings:** every option in plain words, saved as you change it.
- **Tree order:** which Ascension Tree nodes the bot buys, and in what order. Drag them, add or remove them, or go back to the recommended order.
- **Activity:** everything the bot did, filtered by purchases, ascensions, minigames or problems.
- **Help:** the game setup above, what the bot never does, and links.

The window is in English or Spanish, following your system's language; change it in *Settings → Window → Language*.

<details>
<summary>Windows</summary>

Download `IdleSlayerBot-…-windows-x64.zip` from [Releases](../../releases), unzip it anywhere and double-click `IdleSlayerBot.exe`. The exe isn't code-signed, so SmartScreen may say "Windows protected your PC": choose **More info → Run anyway**.

Or run it from source in PowerShell (Python 3.12 or newer):

```powershell
git clone https://github.com/santiguti/idle-slayer-bot.git
cd idle-slayer-bot
py -m venv .venv
.venv\Scripts\pip install -e .
.venv\Scripts\idle-slayer-bot
```

</details>

> [!WARNING]
> **The bot ascends on its own from the start** (at a +20% CpS bonus, or after 30 minutes), and an ascension can't be undone: it resets your run. Turn *Ascend automatically* off on the Settings page if you'd rather do it yourself. Tree buying, which spends your SP, stays off until you turn it on.

<details>
<summary>The game boots to a black screen?</summary>

Steam's runtime is missing a library the game needs. In Steam, open Idle Slayer's **Properties → Launch options** and paste this (adjust the path to your Steam library):

```
"<steam library>/steamapps/common/Idle Slayer/Idle Slayer.x86_64" # %command%
```

Also make sure the game uses X11/XWayland: `~/.config/unity3d/Pablo Leban/Idle Slayer/Player.log` should say `Selected window backend: x11`. Don't launch it with `-force-wayland`.

</details>

<details>
<summary>KDE asks for "remote control" permission?</summary>

The first time the bot presses a key after every reboot, KDE Plasma on Wayland asks whether to allow it. Accept, then click on the game again.

</details>

## 🛡️ Built to run unattended

| | |
|---|---|
| 👀 **Always watching** | Checks for Megahordes, chest hunts, quests and silver boxes all the time, with no blind spots. |
| 🎯 **Easy to control** | Plays while the game is focused. Switch windows to pause it, come back to resume. No hotkeys, no focus stealing. **Buy now** sends it to the shop at once. |
| 🛡️ **Safe ascending** | Never clicks the **Ultra Ascend** button: it confirms on a safe spot, and only once the "Are you sure?" dialog is up. It never Ultra Ascends. |
| ♻️ **Ultra Ascension aware** | Handles the game after an Ultra Ascension: a shop without the Quests tab, no Minions tab, a single Ascend button. |
| 🔧 **Never gets stuck** | A screen that never shows up is logged with a screenshot and skipped. After 5 errors in a row it stops safely. |
| 📼 **Black box** | Keeps the last 10 minutes of gameplay. Press **Mark problem** and that moment is saved for good. |
| 📐 **Window check** | Pauses with a warning while the window isn't 1280x720. |
| 🧪 **Automated tests** | Over 600 tests, many replaying real game screenshots. |

<details>
<summary>All the details</summary>

- Focus = run, alt-tab = pause, Ctrl+C = stop. Closing the terminal or `kill` also stops it cleanly, and held keys are released (a long key hold ends as soon as the game loses focus).
- The window size is checked continuously (e.g. if the window gets maximized).
- An unexpected error is logged with its traceback and the bot keeps going; it stops after 5 errors in a row. Loops that could hang forever give up after a timeout and log a `stuck` event with a screenshot.
- The jumper pauses as soon as a menu routine starts.
- Clicks outside the game window are refused.
- **Shop:** every tab click is checked before buying, so a click meant for one tab can't land on another (e.g. "Max" in Equipment is "Buy all available" in Upgrades). If the shop doesn't open (e.g. a minigame's results screen still covers it), it tries again 15 s later. The shop is closed only while it shows, and the bot waits for it to finish closing: a second click while it closes leaves an empty panel that blocks every later click.
- **Quests:** blue event-quest rows are skipped while their button is the grey "Quest Reward", and bought once claimed. Without a Quests tab (after an Ultra Ascension, until quests are unlocked again) it doesn't claim, so it never opens the Jewels shop by mistake. A folded section of the Quests list (such as Event Quests) is opened, so its rewards are claimed too.
- **Random Box:** if a silver or orange box shows up while shopping or claiming quests, the bot stops, lets the jumper grab it and buys again shortly after.
- **After an ascension:** the coin counter is read, and the bot buys as soon as it shows 6 coins (the sword's first level), by the bot's ascension or yours. Then buying restarts at `post_ascend_first_buy_seconds` (default 15 s) and the wait doubles up to `auto_buy_minutes`.
- **Ascend by %:** every `ascend_bonus_sample_minutes` the bot opens the Ascension tab and reads the button's "+X% CpS bonus" (SP gained by ascending ÷ SP earned so far). With `auto_ascend_percent` set, it ascends at the first reading that reaches it; `auto_ascend_minutes` stays as the cap. A bonus it can't read is logged with a screenshot, never guessed.
- **Ascension Tree:** with `auto_buy_tree`, the bot zooms the tree all the way out (where every node has a fixed place) and reads every node's state from its colour: bought, buyable with the SP you have, too expensive, or locked. Following `tree_order` (see Settings), it skips bought and locked nodes without touching them, buys the first one it can afford and reads the tree again from the start of the order, and stops at the first node that costs more SP than you have, so it saves up for it. An Ultra Ascension needs nothing special: the tree shows the reset. It runs at start, after each ascension by the bot, and after one by hand.
- **Minions:** at start, after each tree run and when a mission it started should be over, the bot claims the minions back from their missions and sends every minion whose mission your unspent SP covers. It knows each mission's length from its cost (the wiki's table); tick the Divinities that speed missions up (Work Benefits, Improved Work Conditions, Greeks Blessing) on the Settings page. Missions it didn't start are looked at every hour. It reads the mission's cost on the button and your SP in the header first, so the game never gets to offer jewels for the rest. On game versions where missions are free (the button shows no cost), it sends them all and looks again every hour. Once a day, after sending them, it takes the free Daily Bonus (3 hours off every mission running) while a minion is away.
- **Bonus Stage 1** (while the tree's "Bonus Stage 2" node isn't bought) is skipped: the bot lets its first section run out and closes it.
- **Bonus Stage 3:** sections 1 and 4 are played by looking at the platforms (the original's timed jumps no longer fit the game); sections 2 and 3 keep the original's jumps.
- One-shot crafts (Dimensional/Bidimensional staff) apply once per run. The portal rotation restarts from `circle_portals_count`.
- Bonus-stage sync markers that never show up are logged as `Sync timeout` events with a screenshot.
- The Knight boss fight is disabled.

</details>

## 🧠 How it works

```mermaid
flowchart LR
    A["📸 Looks at the<br/>game window"] --> B{"🤔 What's on screen?"}
    B -->|nothing special| C["⬆️ Keeps jumping"]
    B -->|silver box, Megahorde,<br/>portal, minigame...| D["🖱️ Presses the keys<br/>and clicks you would"]
    C --> A
    D --> A
```

## ⚙️ Settings

Every setting is in the window's Settings page, with what it does. You can also copy `config.example.toml` to `config.toml` and edit it. Each line is explained in the file.

<p align="center">
  <img src="docs/images/ui-settings.png" alt="The Settings page" width="49%">
  <img src="docs/images/ui-tree-order.png" alt="The Tree order page" width="49%">
</p>

To ascend by percentage, set both `ascend_bonus_sample_minutes` (how often the bonus is read, e.g. 5) and `auto_ascend_percent`. To change which tree nodes are bought, and in what order, list them under `tree_order` in the `[tree]` section of `config.toml` (every valid name is in [`idle_runner/tree_nodes.py`](idle_runner/tree_nodes.py)). Without it, the bot uses the recommended order, the wiki's; a list Idle Runner 2.x saved as its own recommended order counts as no list.

---

<details>
<summary><b>🛠️ For developers</b>: terminal use, logs, calibration and tests</summary>

### Setup and tests
```bash
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
.venv/bin/python -m pytest
```

### Running from a terminal
```bash
cp config.example.toml config.toml   # then edit it
.venv/bin/python -m idle_runner run
```
The bot only sends input while the Idle Slayer window is focused. Alt-tab away to pause it and focus the game again to resume. Stop it with Ctrl+C in the terminal (or Stop in the window). Saving from the window rewrites `config.toml` without comments; `config.example.toml` keeps them.

### Calibration and debugging: `probe`
```bash
.venv/bin/python -m idle_runner probe                     # window info, grab timings, probe.png
.venv/bin/python -m idle_runner probe --find 830399       # where is this exact colour?
.venv/bin/python -m idle_runner probe --pixel 640 360     # colour at a client pixel
.venv/bin/python -m idle_runner probe --delay 3 --key Up  # input test (focus the game within 3 s)
```

Coordinates in the code are in the original AutoIt script's frame (window including the Windows title bar); `Game` subtracts the offset (8, 31). Measured on the development machine (2026-10-21):
- Window: 1280x720 client area, frame offset (8, 31), colour tolerance needed: 0. Verified with the portal button pixel (AutoIt (1180, 166) is exactly `0x830399`) and the chest-hunt grid.
- Grab timings: 1 px 0.23 ms, full frame 5.1 ms.

### Logs
- `logs/idle_runner.log`: human-readable, millisecond timestamps. With `log_level = "DEBUG"` it also traces every pixel search.
- `logs/events.jsonl`: one JSON object per event (`ts`, `event`, extra fields), for analysis. Ascend-bonus readings are `Ascend bonus` events with a `percent` field.
- `logs/frames/`: PNG screenshots at minigame start/end, safety-net timeouts (`stuck-*`), crashes (`crash-*`), unreadable ascend bonuses and tree nodes that weren't bought.
- `.venv/bin/python -m idle_runner stats`: event counts and routine durations.
- `logs/blackbox/`: the black box. While the bot runs, a separate process saves the game window `blackbox_fps` times a second (default 2, about 100 KB a frame) and keeps the last `blackbox_minutes` (default 10, about 120 MB).
- `logs/marks/<time>-<why>/`: frames kept after the black box moves on, with a `note.txt`:
  - by the black box itself around every anomaly the bot logs (a minute before to 30 s after; see `ANOMALIES` in `idle_runner/blackbox.py`);
  - by **Mark problem** in the window, or `.venv/bin/python -m idle_runner mark "what you saw"`: the last 5 minutes. Mark as soon as you notice something.

  The frames are hard links, so a mark costs no extra space until the black box prunes its copy.
- `recordings_max_mb` (default 500, 0 = no limit) caps `frames/`, `blackbox/` and the automatic marks together: past it, black box frames older than 10 minutes are deleted first, then the oldest of everything. Marks you make yourself are never deleted; remove them by hand. To debug with the longer history of before, use `blackbox_fps = 4`, `blackbox_minutes = 60` and `recordings_max_mb = 0`.
- `.venv/bin/python -m idle_runner blackbox`: only the black box, e.g. while you play by hand.
- Every click, wheel notch and key hold the bot sends is in `idle_runner.log` (not on the console). The jumper's taps are only there at `log_level = "DEBUG"`.

</details>

## 💛 Support

Idle Slayer Bot is free and always will be. If it saves you some clicks and you'd like to say thanks, you can [buy me a coffee on Ko-fi](https://ko-fi.com/santiguti). Bug reports and ideas in [Issues](../../issues) help just as much.

## 🤝 Contributing

Bug reports and fixes are welcome. For a bug, open an [issue](../../issues) with the matching part of `logs/idle_runner.log`, or send a pull request with a test that fails without the fix. For a new feature, open an issue first so we can agree on it before you write the code.

Thanks to everyone who has [contributed code](../../graphs/contributors):

- [@lukezamboni](https://github.com/lukezamboni): Bonus Stages recognised again after a game update, and fixes to the game settings check and the Minions tab.

## 🙏 Credits

- This project started as a Linux port of [Devil4ngle](https://github.com/Devil4ngle)'s [Idle Runner](https://github.com/Devil4ngle/Idle_Slayer_Script), a Windows AutoIt script, and kept its name until v3.0.0. Its detection logic, coordinates and timings are still the base of the bot.
- **Idle Slayer** is made by Pablo Leban. This project isn't affiliated with or endorsed by the game or its developer. Use it at your own risk.

Released under the [MIT license](LICENSE).
