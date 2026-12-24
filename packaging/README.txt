Idle Slayer Bot - an Idle Slayer bot for Windows and Linux
https://github.com/santiguti/idle-slayer-bot

HOW TO START
1. Unzip this folder anywhere (a normal folder like Downloads is fine; don't run it from inside the zip).
2. Start Idle Slayer in a 1280x720 window and keep it in front.
3. Double-click IdleSlayerBot.exe, fix what its Dashboard lists, check the settings, and press Start.

Your settings (config.toml) and the logs are saved in this same folder.
config.example.toml explains every setting.

UPDATING FROM IDLE RUNNER (2.x)
Idle Runner is now called Idle Slayer Bot. Before the first start, copy config.toml and state.json from your old
IdleRunner folder into this one; then you can delete the old folder.

WINDOWS SAYS "Windows protected your PC" OR AN ANTIVIRUS COMPLAINS
The exe is not code-signed (a certificate costs money), and any program that sends mouse and keyboard
input can look suspicious to antivirus software. In SmartScreen choose "More info" > "Run anyway".
To check the download, compare the SHA-256 of the zip with the .sha256 file next to it on the release page
(PowerShell: Get-FileHash IdleSlayerBot-*.zip). The source code is on GitHub; you can also run it from source.

The bot looks at the pixels of the game window and sends keys and mouse clicks. It also reads the game's
preferences (its keys and display options) to check how the game is set up. It never reads the game's memory,
saves or network traffic, never changes its files, and it never spends jewels.
