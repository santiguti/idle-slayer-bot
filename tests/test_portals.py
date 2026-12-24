from pathlib import Path

import pytest

from idle_runner.portals import PORTAL_COLORS, SPAWN_YES, list_shown, portal_ready, take_portal
from tests.fakes import read_png


def test_not_ready_when_the_portal_button_is_hidden(game) -> None:
    assert not portal_ready(game)


def test_not_ready_while_the_countdown_shows(game, fake) -> None:
    fake.paint(1180, 166, 0x830399)
    fake.paint(1160, 150, 0xFFFFFF)  # countdown text
    assert not portal_ready(game)


def test_ready_when_the_button_shows_without_countdown(game, fake) -> None:
    fake.paint(1180, 166, 0x290130)
    assert portal_ready(game)


def test_take_portal_clicks_the_destination(game, fake, event_names) -> None:
    fake.paint(470, 300, 0x00F8B5)  # factory = destination 7
    take_portal(game, 7)

    assert (770, 300) in fake.clicks()
    assert "CirclePortals" in event_names()


def test_take_portal_gives_up_when_the_destination_is_missing(game, fake, event_names) -> None:
    take_portal(game, 1)

    assert (600, 600) in fake.clicks()
    assert "Portal destination not found" in event_names()
    assert "CirclePortals" not in event_names() and fake.t < 5000  # no 10 s wait for a portal that isn't there


FIXTURES = Path(__file__).parent / "fixtures" / "portals"


def test_the_confirm_dialogue_is_answered_yes(game, fake, events) -> None:
    # The game's "Confirm dialogue when activating the Portal" on, no destination list (live 2026-12-18): the portal
    # button asks "Spawn Portal / Are you sure?" at once. The bot called the destination missing, and its click to
    # close the list, (600, 600), only spawned the portal because it is on Yes.
    def act(action: tuple) -> None:
        if action == ("click", 1180 - 8, 150 - 31):
            fake.frame[:] = read_png(FIXTURES / "spawn-dialog.png")
        elif action == ("click", SPAWN_YES[0] - 8, SPAWN_YES[1] - 31):
            fake.frame[:] = 0
            fake.paint(1180, 166, 0x290130)
            fake.paint(1160, 150, 0xFFFFFF)  # the countdown

    fake.on_action = act
    take_portal(game, 9)

    assert fake.clicks() == [(1180, 150), SPAWN_YES]
    assert [r["event"] for r in events()] == ["CirclePortals"]


def test_a_portal_that_spawns_at_once_needs_nothing_more(game, fake, events) -> None:
    # No list, no dialogue: the button counts down straight away. Not a missing destination.
    def act(action: tuple) -> None:
        if action == ("click", 1180 - 8, 150 - 31):
            fake.paint(1180, 166, 0x290130)
            fake.paint(1160, 150, 0xFFFFFF)

    fake.on_action = act
    take_portal(game, 7)

    assert fake.clicks() == [(1180, 150)]
    assert [r["event"] for r in events()] == ["CirclePortals"]


def paint_destination_list(fake) -> None:
    """The destination list recorded live (2026-12-19 15:23, client x 388-891, y 112-607), scrolled to its end: Valley's
    last rows, Hot Desert, the scrollbar with its thumb at the bottom, and Cancel."""
    fake.frame[112:608, 388:892] = read_png(FIXTURES / "destination-list.png")


def test_the_destination_list_is_told_from_the_dialogue(game, fake) -> None:
    factory = PORTAL_COLORS[7]  # not in sight on the recorded list: told by its scrollbar
    assert not list_shown(game, factory)
    paint_destination_list(fake)
    assert list_shown(game, factory)
    fake.frame[:] = read_png(FIXTURES / "spawn-dialog.png")
    assert not any(list_shown(game, color) for color in PORTAL_COLORS.values())


@pytest.mark.parametrize("opens_after_ms", [0, 400])
def test_a_destination_list_without_the_dialogue_costs_no_wait(game, fake, monkeypatch, opens_after_ms: int) -> None:
    # The recommended setup. Waiting for a dialogue that doesn't come took 3 s more a portal (11.3 s -> 14.4 s).
    clicked: list[float] = []

    def act(action: tuple) -> None:
        if action == ("click", 1180 - 8, 150 - 31):
            clicked.append(fake.t)

    def sleep(ms: float) -> None:
        fake.t += ms
        if clicked and fake.t >= clicked[0] + opens_after_ms:
            paint_destination_list(fake)
    fake.on_action = act
    monkeypatch.setattr(fake, "sleep_ms", sleep)
    take_portal(game, 2)  # Hot Desert

    assert [x for x, _ in fake.clicks()] == [1180, 770]
    assert fake.t < 11_400 + max(0, opens_after_ms - 300)  # 300 ms: the original's wait for the list


def test_the_dialogue_after_a_destination_is_answered_yes(game, fake) -> None:
    fake.paint(470, 300, 0x00F8B5)  # factory = destination 7
    answered: list[float] = []

    def act(action: tuple) -> None:
        if action == ("click", 770 - 8, 300 - 31):  # its travel button
            fake.frame[:] = read_png(FIXTURES / "spawn-dialog.png")
        elif action == ("click", SPAWN_YES[0] - 8, SPAWN_YES[1] - 31):
            fake.frame[:] = 0
            answered.append(fake.t)

    fake.on_action = act
    take_portal(game, 7)

    assert fake.clicks()[-2:] == [(770, 300), SPAWN_YES]
    assert fake.t - answered[0] >= 10_000  # the portal comes with the Yes: the whole walk is still ahead
