Idle Slayer Bot - an Idle Slayer bot for Windows and Linux
https://github.com/santiguti/idle-slayer-bot

HOW TO START
1. Extract the archive anywhere (a normal folder like Downloads is fine):
       tar xzf IdleSlayerBot-*-linux-x64.tar.gz
2. Optional: run ./install.sh from the extracted IdleSlayerBot folder. It copies the program to
   ~/.local/share/idle-slayer-bot and adds "Idle Slayer Bot" to your application menu.
   Without it, just run ./IdleSlayerBot from the extracted folder.
3. Start Idle Slayer in a 1280x720 window and keep it in front.
4. Open Idle Slayer Bot, fix what its Dashboard lists, check the settings, and press Start.

Your settings (config.toml) and the logs are saved in the folder the program runs from: the extracted folder,
or ~/.local/share/idle-slayer-bot if you used install.sh (installing again keeps them).
config.example.toml explains every setting.

UPDATING FROM IDLE RUNNER (2.x)
Idle Runner is now called Idle Slayer Bot. If you installed it with install.sh, run the new ./install.sh: it moves
your settings, state and logs from ~/.local/share/idle-runner and replaces the old menu entry. Otherwise copy
config.toml and state.json from your old IdleRunner folder into the new IdleSlayerBot folder.

REQUIREMENTS
- A distro with glibc 2.35 or newer (Ubuntu 22.04, Fedora 36 or newer).
- The game in a 1280x720 window under X11 or XWayland.

TO CHECK THE DOWNLOAD
Put the .sha256 file next to the archive and run:
    sha256sum -c IdleSlayerBot-*-linux-x64.tar.gz.sha256
The source code is on GitHub; you can also run it from source.

The bot looks at the pixels of the game window and sends keys and mouse clicks. It also reads the game's
preferences (its keys and display options) to check how the game is set up. It never reads the game's memory,
saves or network traffic, never changes its files, and it never spends jewels.
