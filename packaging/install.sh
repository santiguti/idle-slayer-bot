#!/usr/bin/env bash
# Installs Idle Slayer Bot for the current user and adds it to the application menu.
# Run it from the extracted IdleSlayerBot folder. Installing again upgrades the program and keeps config.toml,
# state.json and logs/. An Idle Runner install (the name before v3.0.0) is moved over the first time.
set -euo pipefail

src="$(dirname "$(readlink -f "$0")")"
data="${XDG_DATA_HOME:-$HOME/.local/share}"
dest="$data/idle-slayer-bot"
desktop="$data/applications/idle-slayer-bot.desktop"
old="$data/idle-runner"
old_desktop="$data/applications/idle-runner.desktop"
kept=(config.toml state.json logs)  # the user's, never replaced by an upgrade

if [ -d "$old" ] && [ ! -e "$dest" ]; then
    mkdir -p "$dest"
    for name in "${kept[@]}"; do
        if [ -e "$old/$name" ]; then mv "$old/$name" "$dest/"; fi
    done
    rm -rf "$old" "$old_desktop"
    echo "Moved your settings and logs over from $old"
fi

if [ "$src" != "$dest" ]; then
    mkdir -p "$dest"
    # Drop the old program files, but not the user's settings, state and logs.
    find "$dest" -mindepth 1 -maxdepth 1 ! -name config.toml ! -name state.json ! -name logs -exec rm -rf {} +
    for entry in "$src"/* "$src"/.[!.]*; do
        [ -e "$entry" ] || continue
        case "$(basename "$entry")" in config.toml | state.json | logs) continue ;; esac
        cp -a "$entry" "$dest/"
    done
fi

mkdir -p "$(dirname "$desktop")"
cat > "$desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Idle Slayer Bot
Comment=Idle Slayer bot
Exec="$dest/IdleSlayerBot"
Icon=$dest/_internal/idle_runner/ui/assets/icon.png
Terminal=false
Categories=Game;
DESKTOP

echo "Installed in $dest"
echo "To uninstall: rm -rf \"$dest\" \"$desktop\""
