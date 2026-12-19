"""CirclePortals from Idle Runner.au3: take the next portal destination whenever the portal is ready."""
from idle_runner.game import STUCK_MS, Game
from idle_runner.log import event
from idle_runner.shop import ASCEND_YES, CANT_ASCEND_CLOSE, SCROLLBAR_GRAY, scroll_to_top

PORTAL_COLORS = {
    1: 0x00CBF8,  # hills
    2: 0xBD4348,  # hot desert
    3: 0x009D93,  # jungle
    4: 0x6FF5F8,  # frozen fields
    5: 0xB362C7,  # funky
    6: 0x000173,  # modern city
    7: 0x00F8B5,  # factory
    8: 0xE198BF,  # valley
    9: 0x4F0085,  # castle
}


# With the game's "Confirm dialogue when activating the Portal" on, the portal button opens "Spawn Portal / Are you
# sure?" with a green Yes (client x 493-624, y 527-575) and a red Cancel (654-788), the colours of the Ascend
# dialog's. It opens stretching sideways from the middle, whole within 1 s (live 2026-12-18 18:52). Without the
# destination list (it comes with an Ascension upgrade) Yes spawns the portal to wherever the game picks.
SPAWN_YES, SPAWN_CANCEL = (518, 582), (676, 582)  # left of their text
DIALOG_WAIT_MS = 1500


def portal_button(game: Game) -> bool:
    """The portal button shows: glowing when ready, dark while it counts down (no dialog dims it)."""
    return game.pixel_is(1180, 166, 0x830399) or game.pixel_is(1180, 166, 0x290130)


def countdown(game: Game) -> bool:
    return game.pixel_search(1154, 144, 1210, 155, 0xFFFFFF, variation=9) is not None


def portal_ready(game: Game) -> bool:
    """The portal button is visible and shows no countdown."""
    return portal_button(game) and not countdown(game)


def spawn_dialog(game: Game) -> bool:
    return game.pixel_is(*SPAWN_YES, ASCEND_YES) and game.pixel_is(*SPAWN_CANCEL, CANT_ASCEND_CLOSE)


def confirm_spawn(game: Game, wait_ms: float) -> bool:
    """Click Yes in the "Spawn Portal" dialog if it opens within `wait_ms`; True once it has gone."""
    deadline = game.now() + wait_ms
    while not spawn_dialog(game):
        if game.now() >= deadline or (portal_button(game) and countdown(game)):
            return False
        game.sleep(50)
    game.click(*SPAWN_YES)
    deadline = game.now() + DIALOG_WAIT_MS
    while spawn_dialog(game):
        if game.now() > deadline:
            event("Portal dialog not closed")
            game.save_frame("portal-dialog-not-closed")
            return False
        game.sleep(50)
    return True


def take_portal(game: Game, count: int) -> None:
    """Click the portal button and take destination `count` from its list. With the game's confirm dialogue on, Yes
    is clicked, after the destination or straight away: without the destination list the portal button asks at
    once, and it goes wherever the game picks. A portal that comes without either (no list, no dialogue) is fine."""
    color = PORTAL_COLORS[count]
    game.click(1180, 150)  # portal button
    game.sleep(300)
    if confirm_spawn(game, DIALOG_WAIT_MS) or (portal_button(game) and countdown(game)):
        event("CirclePortals", count=count, chosen=False)  # no list: the game picks
        game.sleep(10_000)
        return
    game.move(867, 300)  # over the destination list's scrollbar
    game.sleep(200)
    scroll_to_top(game, 875, 250, "portals")
    game.sleep(400)
    deadline = game.now() + STUCK_MS
    while True:
        found = game.pixel_search(470, 230, 470, 540, color, variation=10)
        if found is None:
            if not game.pixel_is(875, 536, SCROLLBAR_GRAY):  # bottom of the list: give up
                event("Portal destination not found", count=count)
                game.save_frame("portal-not-found")
                game.click(600, 600)  # off the list, to close it
                break
            game.sleep(100)
            game.move(867, 300)
            game.wheel(up=False, notches=1)
        else:
            game.sleep(300)
            game.wheel(up=False, notches=1)
            game.wheel(up=False, notches=1)
            game.click(found[0] + 300, found[1])  # the destination's travel button
            confirm_spawn(game, DIALOG_WAIT_MS)
            break
        if game.now() > deadline:
            game.stuck("portals", count=count)
            break
    event("CirclePortals", count=count)
    game.sleep(10_000)
