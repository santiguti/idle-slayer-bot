from pathlib import Path

import numpy as np
import pytest

from idle_runner.tree import HERE, LAYOUTS, Tree
from idle_runner.tree_nodes import NODES, RECOMMENDED_ORDER
from tests.fakes import OFFSET, read_png

FIXTURES = Path(__file__).parent / "fixtures" / "tree"
MIN_PIECE = read_png(HERE / "tree_min.png")

ORDER = [(n, NODES[n].point) for n in RECOMMENDED_ORDER]
# How FakeTree draws a node at minimum zoom, as measured 2026-11-19 (Tree.read): bought DA00AE, buyable 34A953,
# available (not enough SP) opaque in its own colour, locked at about 31% opacity (flat).
FILLS = {"bought": 0xDA00AE, "buyable": 0x34A953, "available": 0x6B6E73, "locked": 0x523E2A}


class FakeTree:
    """The ascension panel and its tree tab as measured on 2026-10-26, in AutoIt coordinates.

    The tree at minimum zoom shows every node in its state (FILLS): `bought`, `locked` (a prerequisite is
    missing), `poor` (can be bought, not enough SP) or else buyable; `looks` paints some nodes in another state
    than their own, as a misread would. Top nodes show under the header (Node.header). Buying a node in
    `unlocks` unlocks the nodes it maps to.

    A node click opens a modal: green Buy (468, 571) for a node whose prerequisites are met, red with the
    wide "Can't buy yet" text (white at 580, 582) for a locked one, red with "Close" for a bought one.
    Buy unlocks the node and closes the modal. For nodes in `poor` (not enough SP) it opens the offer to pay
    the difference with jewels instead (live, 2026-10-26): an unticked "I understand" box (white at 583, 521),
    the jewel button (094309 at 468, 571) and Close (758, 582). The modal dims the panel (its X tab at
    538, 681 turns 150202), and the dimming fades out for FADE_MS after the modal closes: clicks meanwhile
    are lost (live, 2026-10-26: the check after Village Key's Buy, 222 ms later).

    Hovering a node shows its tooltip: a 262626 box from x + 43, centred on the pointer, with "Cost: N" in
    11AA23 when the SP is enough and AD1111 when it isn't, next to the SP icon (6A31CA); a bought node's
    says "Unlocked", also 11AA23 (measured 2026-10-25). `tooltips=False` hides them; `lying_tooltips`
    shows green for every node. `press_ms` > 0: a purchase that goes through first shows the pressed Buy
    button for that long, in the jewel button's colour (live, 18:47 and 20:04 on 2026-10-26; its box
    stays dark).
    """

    FADE_MS = 300

    def __init__(self, fake, bought=(), locked=(), poor=(), tooltips: bool = True, lying_tooltips: bool = False,
                 press_ms: float = 0, looks: dict[str, str] | None = None,
                 unlocks: dict[str, set[str]] | None = None, offset: tuple[int, int] = (0, 0),
                 banner_over: str | None = None, broke: bool = False) -> None:
        self.fake = fake
        self.offset = offset  # where the tree shows, from where it was surveyed
        # After a purchase the game floats the node's name across the tree in big A675FE letters, from 1.1 s to
        # about 2.5 s after Buy (black box 2026-11-19 13:54:47, live 14:32:25): here over `banner_over`.
        self.banner_over = banner_over
        # With no SP at all a `poor` node's modal has no Buy: one wide red "Not enough" button with the SP icon
        # (live 2026-11-19 14:46:52, 0 SP).
        self.broke = broke
        self.banner_from = self.banner_until = -1.0
        self.bought, self.locked, self.poor = set(bought), set(locked), set(poor)
        self.tooltips, self.lying_tooltips = tooltips, lying_tooltips
        self.looks = looks or {}
        self.unlocks = unlocks or {}
        self.modal_for: str | None = None
        self.jewel_offer = False
        self.box_ticked = False
        self.tooltip_at: tuple[int, int] | None = None
        self.panel_open = False
        self.tree_shown = False
        self.fade_until = -1.0
        self.press_ms = press_ms
        self.bought_at: float | None = None  # when a pressed Buy goes through
        fake.on_action = self.act
        grab = fake.grab

        def grab_after_fade(x: int, y: int, w: int, h: int):
            if self.bought_at is not None and fake.t >= self.bought_at:
                self.bought_at = None
                self.buy(self.modal_for)
                self.hide()
            if self.panel_open and self.modal_for is None and fake.t >= self.fade_until:
                fake.paint(538, 681, 0xAD1111)
            if self.tree_shown and w >= 600:  # Tree.read's look at the whole tree; find_layout's piece stays clean
                saved = fake.frame.copy()
                self.paint_nodes()
                if self.banner_over and self.banner_from <= fake.t < self.banner_until:
                    bx, by = self.at(NODES[self.banner_over].point)
                    fake.paint(bx - 150, by - 20, 0xA675FE, w=300, h=40)
                image = grab(x, y, w, h).copy()
                fake.frame[:] = saved
                return image
            return grab(x, y, w, h)

        fake.grab = grab_after_fade

    def state(self, name: str) -> str:
        if name in self.looks:
            return self.looks[name]
        return ("bought" if name in self.bought else "locked" if name in self.locked
                else "available" if name in self.poor else "buyable")

    def paint_nodes(self) -> None:
        for name, node in NODES.items():
            x, y = self.at(node.header or node.point)
            state = self.state(name)
            self.fake.paint(x - 9, y - 9, FILLS[state], w=19, h=19)
            if state == "available":  # an opaque icon: black and white in it
                self.fake.paint(x - 2, y - 2, 0x000000, w=2, h=4)
                self.fake.paint(x, y - 2, 0xFFFFFF, w=2, h=4)

    def at(self, point: tuple[int, int]) -> tuple[int, int]:
        return point[0] + self.offset[0], point[1] + self.offset[1]

    def node_at(self, x: int, y: int) -> str | None:
        return next((n for n, point in ORDER if self.at(point) == (x, y)), None)

    def buy(self, name: str) -> None:
        self.bought.add(name)
        self.banner_from, self.banner_until = self.fake.t + 1100, self.fake.t + 2500
        self.locked -= self.unlocks.get(name, set())

    def act(self, action: tuple) -> None:
        if action[0] == "move":
            self.hover(action[1] + OFFSET[0], action[2] + OFFSET[1])
        if action[0] != "click" or self.fake.t < self.fade_until:
            return
        x, y = action[1] + OFFSET[0], action[2] + OFFSET[1]
        if (x, y) == (583, 521):
            self.box_ticked = True
        if (x, y) == (95, 90):  # the panel opens on its Ascension tab
            self.panel_open = True
            self.fake.paint(538, 681, 0xAD1111)
            self.fake.paint(260, 480, 0x58188D)
        elif (x, y) == (93, 680) and self.panel_open:  # the Ascension tab of an open panel
            self.fake.paint(260, 480, 0x58188D)
        elif (x, y) == (205, 696):
            self.fake.paint(158, 676, 0x5E261B)  # tree tab selected
            (x0, y0), (h, w) = LAYOUTS["min"][1], MIN_PIECE.shape[:2]
            self.fake.frame[y0 - OFFSET[1]:y0 - OFFSET[1] + h, x0 - OFFSET[0]:x0 - OFFSET[0] + w] = MIN_PIECE
            self.tree_shown = True
        elif (x, y) == (570, 694):
            self.panel_open = self.tree_shown = False
            self.fake.frame[:] = 0  # panel closed
        elif self.modal_for is None:
            name = self.node_at(x, y)
            if name:
                self.show(name)
        elif (x, y) == (534, 582) and not self.jewel_offer:  # Buy
            if self.modal_for in self.poor:
                self.jewel_offer = True
                self.fake.paint(468, 571, 0x094309)
                self.fake.paint(583, 521, 0xFFFFFF)
            elif self.press_ms:
                self.fake.paint(468, 571, 0x094309)  # pressed; the box at (583, 521) stays dark
                self.bought_at = self.fake.t + self.press_ms
            else:
                self.buy(self.modal_for)
                self.hide()
        elif (x, y) in ((648, 582), (758, 582)):  # a red modal's wide button / Close
            self.hide()

    def show(self, name: str) -> None:
        self.modal_for = name
        self.fake.paint(538, 681, 0x150202)
        if name in self.bought or name in self.locked or (self.broke and name in self.poor):
            self.fake.paint(468, 571, 0xAF0000)
            if name in self.locked:  # "Can't buy yet" is about 170 px wide, "Close" 61
                self.fake.paint(561, 582, 0xFFFFFF, w=170)
            elif name in self.poor:  # "Not enough", as wide as "Can't buy yet", then the SP icon
                self.fake.paint(561, 582, 0xFFFFFF, w=140)
                self.fake.paint(714, 575, 0x6A31CA, w=24, h=15)
        else:
            self.fake.paint(468, 571, 0x00A400)

    def hover(self, x: int, y: int) -> None:
        if self.tooltip_at:  # the old tooltip goes away
            tx, ty = self.tooltip_at
            self.fake.paint(tx + 43, ty - 30, 0, w=200, h=61)
            self.tooltip_at = None
        name = self.node_at(x, y)
        if name is None or not self.tooltips or self.modal_for:
            return
        self.tooltip_at = (x, y)
        self.fake.paint(x + 43, y - 30, 0x262626, w=200, h=61)
        if name not in self.bought:
            poor = name in self.poor and not self.lying_tooltips
            self.fake.paint(x + 80, y + 15, 0xAD1111 if poor else 0x11AA23, w=8, h=8)  # "Cost: N"...
            self.fake.paint(x + 95, y + 15, 0x6A31CA, w=8, h=8)  # ...and the SP icon
        else:
            self.fake.paint(x + 80, y + 15, 0x11AA23, w=30, h=8)  # "Unlocked": green too, no SP icon

    def hide(self) -> None:
        self.modal_for = None
        self.jewel_offer = False
        self.fake.paint(583, 521, 0)
        self.fade_until = self.fake.t + self.FADE_MS
        self.fake.paint(538, 681, 0x3C0606)
        self.fake.paint(468, 571, 0)
        self.fake.paint(561, 582, 0, w=170)
        self.fake.paint(714, 575, 0, w=24, h=15)


def nodes_clicked(fake) -> list[str]:
    names = {point: name for name, point in ORDER}
    return [names[c] for c in fake.clicks() if c in names]


def nodes_hovered(fake) -> list[str]:
    names = {point: name for name, point in ORDER}
    moves = [(a[1] + OFFSET[0], a[2] + OFFSET[1]) for a in fake.actions if a[0] == "move"]
    return [names[m] for m in moves if m in names]


def name(i: int) -> str:
    return ORDER[i][0]


# The tree right after the second Ultra Ascension, 2026-11-19 (black box, Linux): at 13:54:29 with 100 SP and at
# 13:57:32 with 244. "locked": every node whose modal said "Can't buy yet" that day (13:51-13:58); the bought,
# green and opaque ones as the frames show them (Portal Traveler, 200 SP: opaque at 100, green at 244).
LOCKED_AFTER_UA = (
    "Idle Earrings I", "Idle Earrings II", "Blessing of Cronus", "Green Ore", "Pink Ore", "Soul Gem", "Legendary Belt",
    "Sacred Book of Projectiles", "Stability", "Triple Shot", "Orange Ore", "Yellow Ore", "Dangerous While Alone",
    "Bullet Time", "Doesn't Matter to Me", "Soul Slash", "Axe Edge", "Minions", "Money Laundering", "Purple Ore",
    "Cheap Darkness", "Dagger Edge", "Stocks Buyer", "Every Day Counts", "Idle Earrings III", "Idle Earrings IV",
    "Idle Earrings of Death", "Bring Hell", "Mystic Valley", "Enchanted Arrows", "Dark Wand", "Dark Wizard",
    "Ethereal Wand", "Dual Randomness", "Coins In The Box", "Royalties", "Lunar Idle Earrings",
    "Solar Idle Earrings", "Book of Efficiency I", "Map")
BOUGHT_AFTER_UA = ("Permanent Slayer", "Soul Gatherer Bundle", "Stones of Time", "Village Key", "Portals", "Hot Desert")
GREEN_AFTER_UA = ("Soul Reaper", "True Idle Slayer", "Reinvest", "Mining Jewels", "Permanent Quests")
STATES = {
    "min-after-ua-100sp": {
        **dict.fromkeys(LOCKED_AFTER_UA, "locked"), **dict.fromkeys(BOUGHT_AFTER_UA, "bought"),
        **dict.fromkeys(GREEN_AFTER_UA, "buyable"), "Ancient Quests": "buyable", "Portal Traveler": "available"},
    "min-after-ua-244sp": {
        **dict.fromkeys(LOCKED_AFTER_UA, "locked"), **dict.fromkeys(BOUGHT_AFTER_UA, "bought"),
        **dict.fromkeys(GREEN_AFTER_UA, "buyable"), "Ancient Quests": "bought", "Portal Traveler": "buyable"},
    # 2026-11-17, before that Ultra Ascension: 11 M SP, nearly all bought. Opaque: Master Chest Souls, Gold Hammer
    # and Golden Tooth (150-180 M; their prerequisites bought, wiki) and the blue Ultra nodes; translucent ones.
    "min-new-layout": {
        **dict.fromkeys(("Master Chest Souls", "Gold Hammer", "Golden Tooth", "Chemical X", "Bad-Tempered",
                         "Rare Soul Vase", "Book of Efficiency VI", "Uncontrolled Anger", "Souls Surge I",
                         "Endless Aggression", "Bonus Stage 3"), "available"),
        **dict.fromkeys(("Generations", "Unique Soul Vase", "Shadow Essence", "Cyan Ore", "Reincarnation",
                         "Cleric's Staff", "Board The Platforms", "Souls Surge II", "Wander's Path",
                         "Magic Beetle Box", "Silver Spirit", "The Eye of Providence", "Triple Silvers",
                         "Mirror Force"), "locked"),
        **dict.fromkeys(("Village Key", "Portals", "Soul Silver", "Ultra Ascension", "Map", "Hot Desert",
                         "Ancient Quests", "Portal Dominum"), "bought")},
    # 2026-11-19 15:39:10 (black box): a bought parent's magenta link runs over Orange and Yellow Ore to their
    # centre, and blended with them it doubled their brightness range: both opened again after every purchase,
    # their modals "Can't buy yet" (6 and 2 times).
    "min-links-over-locked": {
        **dict.fromkeys(("Orange Ore", "Yellow Ore"), "locked"),
        **dict.fromkeys(("Red Ore", "Boost Coin", "Cheap Cooldown", "Augmented Soul Gatherer", "Slowmo Bonus"),
                        "bought")},
}


@pytest.mark.parametrize("frame", STATES)
def test_every_node_state_is_read_from_one_look_at_the_tree(game, fake, frame: str) -> None:
    fake.frame[:, :640] = read_png(FIXTURES / f"{frame}.png")
    tree = Tree(game, RECOMMENDED_ORDER)
    tree.offset["min"] = (-15, -7)

    states = tree.read()
    assert {n: states[n] for n in STATES[frame]} == STATES[frame]


def test_buys_in_order_skips_bought_and_locked_nodes_and_stops_without_enough_sp(game, fake, events) -> None:
    # The wiki's order doesn't follow the tree's links: a node locked by a later prerequisite is skipped.
    tree = FakeTree(fake, bought={name(0)}, locked={name(2)}, poor={name(4)})
    Tree(game, RECOMMENDED_ORDER).buy()

    assert tree.bought == {name(0), name(1), name(3)}
    assert [r["node"] for r in events() if r["event"] == "Tree node bought"] == [name(1), name(3)]
    assert [(r["node"], r["reason"]) for r in events() if r["event"] == "Tree stopped"] == [
        (name(4), "not enough SP")]  # wait for its SP, in the wiki's order
    assert nodes_clicked(fake) == [name(1), name(3), name(4)]  # name(4) only to see it isn't locked
    # The panel stays open: the runner sends the minions right after, and send_minions closes it.
    assert (570, 694) not in fake.clicks() and tree.panel_open


def test_bought_and_locked_nodes_are_never_touched(game, fake) -> None:
    # The whole order was hovered and opened, 1 s a node: 57 s after the Ultra Ascension (2026-11-19 13:57).
    FakeTree(fake, bought=set(RECOMMENDED_ORDER[:30]), locked=set(RECOMMENDED_ORDER[31:]),
             poor={name(30)})
    start = fake.t
    Tree(game, RECOMMENDED_ORDER).buy()

    assert nodes_hovered(fake) == nodes_clicked(fake) == [name(30)]
    assert fake.t - start < 5_000


def test_the_tree_is_read_again_from_the_start_of_the_order_after_a_purchase(game, fake, events) -> None:
    # A purchase may unlock a node earlier in the order: Soul Reaper unlocked by Soul Gatherer Bundle.
    tree = FakeTree(fake, locked={name(0)}, poor={name(2)}, unlocks={name(1): {name(0)}})
    Tree(game, RECOMMENDED_ORDER).buy()

    assert [r["node"] for r in events() if r["event"] == "Tree node bought"] == [name(1), name(0)]
    assert tree.bought == {name(0), name(1)}


def test_the_tree_is_read_once_the_name_of_the_node_just_bought_has_floated_away(game, fake, events) -> None:
    # Live 14:32:25: read 2 s after Buy, the "True Idle Slayer" letters covered Doomed and Mega Horde.
    FakeTree(fake, poor={name(2)}, banner_over=name(1))
    Tree(game, RECOMMENDED_ORDER).buy()

    assert [r["node"] for r in events() if r["event"] == "Tree node bought"] == [name(0), name(1)]


def test_a_node_the_modal_says_there_is_not_enough_sp_for_is_waited_for(game, fake, events) -> None:
    # Live 14:46:52 with 0 SP: the wide red "Not enough" was read as "Can't buy yet", so Reinvest, Sword Edge,
    # Mining Jewels and six more were remembered as locked and skipped after the next ascension (15:08).
    FakeTree(fake, poor={name(0), name(1)}, broke=True)
    tree = Tree(game, RECOMMENDED_ORDER)
    tree.buy()

    assert nodes_clicked(fake) == [name(0)]
    assert [(r["node"], r["reason"]) for r in events() if r["event"] == "Tree stopped"] == [
        (name(0), "not enough SP")]
    assert tree.locked == set()


def test_a_bought_node_read_as_available_is_skipped_not_waited_for(game, fake, events) -> None:
    # Live 2026-12-18: Every Day Counts read as unbought right after a purchase, its modal said Close, and the tree
    # stopped with "no modal" until the next ascension, 5 times in an afternoon.
    tree_ui = FakeTree(fake, bought={name(0)}, poor={name(2)}, looks={name(0): "available"})
    Tree(game, RECOMMENDED_ORDER).buy()

    assert tree_ui.bought == {name(0), name(1)}
    assert [r["node"] for r in events() if r["event"] == "Tree node already bought"] == [name(0)]
    assert [(r["node"], r["reason"]) for r in events() if r["event"] == "Tree stopped"] == [
        (name(2), "not enough SP")]


def test_a_node_that_only_looked_available_is_skipped_until_the_tree_changes(game, fake, events) -> None:
    tree_ui = FakeTree(fake, locked={name(0)}, poor={name(1)}, looks={name(0): "available"})
    tree = Tree(game, RECOMMENDED_ORDER)
    tree.buy()
    assert nodes_clicked(fake) == [name(0), name(1)]
    assert [r["node"] for r in events() if r["event"] == "Tree node locked"] == [name(0)]

    fake.actions.clear()
    tree.buy()  # nothing bought since: name(0) is still locked
    assert nodes_clicked(fake) == [name(1)]

    tree_ui.bought.add(name(5))  # bought by hand: it may have unlocked name(0)
    fake.actions.clear()
    tree.buy()
    assert nodes_clicked(fake) == [name(0), name(1)]


def test_an_ultra_ascension_needs_nothing_special(game, fake, events) -> None:
    # The tree shows the reset: what was bought before is bought again, from the start of the order.
    tree_ui = FakeTree(fake, bought={name(0), name(1)}, poor={name(2)})
    tree = Tree(game, RECOMMENDED_ORDER)
    tree.buy()
    tree_ui.bought.clear()
    tree_ui.poor = {name(1)}
    tree.buy()

    assert [r["node"] for r in events() if r["event"] == "Tree node bought"] == [name(0)]
    assert tree_ui.bought == {name(0)}


def test_zooms_all_the_way_out_before_reading_the_tree(game, fake) -> None:
    FakeTree(fake, poor={name(0)})
    Tree(game, RECOMMENDED_ORDER).buy()

    wheel_downs = [i for i, a in enumerate(fake.actions) if a == ("button", 5, True)]
    first_node = next(i for i, a in enumerate(fake.actions) if a == ("click", ORDER[0][1][0] - 8, ORDER[0][1][1] - 31))
    assert len(wheel_downs) >= 20 and wheel_downs[19] < first_node


def test_purchases_at_minimum_zoom_do_not_zoom_again(game, fake) -> None:
    # 21 purchases took 72 s (2026-11-19 15:38): 0.6 s of each was zooming out a tree already all the way out.
    FakeTree(fake, poor={name(3)})
    Tree(game, RECOMMENDED_ORDER).buy()

    assert fake.actions.count(("button", 5, True)) == 20  # the zoom out when the tree tab opened


def test_never_buys_a_node_whose_tooltip_shows_the_cost_in_red(game, fake, events) -> None:
    # Buy without enough SP offers to pay the difference with jewels, bought with real money (2026-10-26).
    tree = FakeTree(fake, poor={name(0)}, looks={name(0): "buyable"})  # green, as a misread
    Tree(game, RECOMMENDED_ORDER).buy()

    assert (534, 582) not in fake.clicks() and nodes_clicked(fake) == []
    assert [r["reason"] for r in events() if r["event"] == "Tree stopped"] == ["not enough SP"]
    assert not tree.box_ticked


def test_never_clicks_buy_without_seeing_the_cost_in_green(game, fake, events) -> None:
    tree = FakeTree(fake, tooltips=False)
    Tree(game, RECOMMENDED_ORDER).buy()

    assert (534, 582) not in fake.clicks() and nodes_clicked(fake) == []
    assert tree.bought == set()
    assert [r["reason"] for r in events() if r["event"] == "Tree stopped"] == ["cost not read"]


def test_closes_a_jewel_offer_at_once_and_never_ticks_its_box(game, fake, event_names) -> None:
    tree = FakeTree(fake, poor={name(0)}, lying_tooltips=True, looks={name(0): "buyable"})
    Tree(game, RECOMMENDED_ORDER).buy()

    assert "Tree jewel offer closed" in event_names()
    assert fake.clicks().count((534, 582)) == 1  # Buy, once
    assert fake.clicks()[fake.clicks().index((534, 582)) + 1] == (758, 582)  # then straight to Close
    assert not tree.box_ticked and tree.bought == set()


def test_a_purchase_the_tree_does_not_show_stops_the_run(game, fake, events, event_names) -> None:
    FakeTree(fake, looks={name(0): "buyable"}, poor={name(1)})
    Tree(game, RECOMMENDED_ORDER[:2]).buy()  # name(0) stays green after Buy: the tree didn't take it

    assert "Tree node not bought" in event_names()
    assert fake.clicks().count((534, 582)) == 1


def test_nothing_is_clicked_in_the_tree_when_its_tab_does_not_show(game, fake, event_names) -> None:
    tree = FakeTree(fake)
    fake.on_action = lambda a: None if a == ("click", 205 - 8, 696 - 31) else tree.act(a)
    Tree(game, RECOMMENDED_ORDER).buy()

    assert nodes_clicked(fake) == []
    assert "Tree not shown" in event_names()
    assert fake.clicks()[-1] == (570, 694)


def test_tree_follows_the_given_order(game, fake) -> None:
    FakeTree(fake, bought={"Green Ore"}, poor={"Pink Ore"})
    Tree(game, ("Green Ore", "Portals", "Pink Ore")).buy()

    assert "Green Ore" not in nodes_hovered(fake)  # bought: seen on the tree
    assert nodes_clicked(fake) == ["Portals", "Pink Ore"]


def test_nodes_outside_the_order_are_never_touched(game, fake) -> None:
    FakeTree(fake)
    Tree(game, ("Portals",)).buy()

    assert set(nodes_clicked(fake)) == {"Portals"}


def test_a_pressed_buy_button_is_not_a_jewel_offer(game, fake, events, event_names) -> None:
    # Live 2026-10-26 (Portal Traveler 18:47, Legendary Belt 20:04): the purchases went through, but the
    # pressed Buy button 22 ms after the click was taken for the jewel offer, so the run stopped there.
    tree = FakeTree(fake, press_ms=60)
    Tree(game, RECOMMENDED_ORDER[:2]).buy()

    assert "Tree jewel offer closed" not in event_names()
    assert (758, 582) not in fake.clicks()
    assert [r["node"] for r in events() if r["event"] == "Tree node bought"] == [name(0), name(1)]
    assert tree.bought == {name(0), name(1)}


@pytest.mark.parametrize(("frame", "offer"), [("jewel-offer", True), ("pressed-buy", False)])
def test_the_jewel_offer_on_recorded_frames(game, fake, frame: str, offer: bool) -> None:
    # jewel-offer: 02:11:05 on 2026-10-26 (Portal Traveler, 95 SP of 200); pressed-buy: 20:04:02, 49 ms after
    # Legendary Belt's Buy, a purchase that went through.
    fake.frame[:] = read_png(FIXTURES / f"{frame}.png")

    assert Tree(game, ()).jewel_offer() is offer


def show_tree(fake, name: str) -> None:
    """A tree tab recorded in the "top" layout (client x 0-639): "top" where it was surveyed (Linux, 2026-10-28
    21:51), "top-left-edge" panned against its left edge, "top-windows" right as surveyed and "top-windows-126"
    126 px right of it (Windows, 21:29 and 21:15). "top-after-ua": dragged back from its left edge right after an
    Ultra Ascension, few nodes bought, in a tree grown since it was surveyed (Linux, 2026-11-17)."""
    fake.frame[:, :640] = read_png(FIXTURES / f"{name}.png")


@pytest.mark.parametrize(("frame", "offset"), [("top", (0, 0)), ("top-windows", (0, 0)), ("top-after-ua", (-4, 50))])
def test_the_top_layout_is_found_where_the_tree_shows_it(game, fake, frame: str, offset) -> None:
    # The top layout rests against the tree's top edge, which moved up as the tree grew: 50 px lower on 2026-11-17.
    show_tree(fake, frame)
    assert Tree(game, ()).find_layout("top") == offset


@pytest.mark.parametrize("frame", ["top-windows-126", "top-left-edge"])
def test_a_top_layout_out_of_reach_is_not_found_anywhere_else(game, fake, frame: str) -> None:
    show_tree(fake, frame)
    assert Tree(game, ()).find_layout("top") is None


def test_the_top_layout_is_found_after_panning_against_its_left_edge(game, fake) -> None:
    # Dragged right it rests against its left edge, 371 px right of the surveyed layout; dragged 371 px back,
    # inertia takes it 14 px further (live, 2026-10-28).
    edge, top = (read_png(FIXTURES / f"{name}.png") for name in ("top-left-edge", "top"))
    back = np.zeros_like(top)
    back[:, :-14] = top[:, 14:]
    presses: list[tuple[int, int]] = []

    def pan(action: tuple) -> None:
        if action[0] == "click":
            presses.append(action[1:])
        elif action == ("button", 1, False) and fake.pointer[0] != presses[-1][0]:  # a sideways drag
            fake.frame[:, :640] = edge if fake.pointer[0] > presses[-1][0] else back

    fake.on_action = pan
    tree = Tree(game, ())
    tree.show_layout("top")
    assert tree.offset["top"] == (-14, 0)


def test_nodes_under_the_header_are_read_there_and_never_clicked_there(game, fake, monkeypatch) -> None:
    # Map, Hot Desert and Ancient Quests show under the header's "Buy all" button at minimum zoom (2026-11-19).
    FakeTree(fake, bought={"Hot Desert"}, poor={"Map", "Portal Dominum"})
    monkeypatch.setattr(Tree, "find_layout", lambda self, layout: (0, 0))
    Tree(game, ("Hot Desert", "Map", "Portal Dominum")).buy()

    assert ("button", 4, True) not in fake.actions  # no zoom in: nothing there to buy
    headers = {node.header for node in NODES.values()}
    assert not headers & set(fake.clicks())


def test_nodes_under_the_header_are_hovered_where_the_top_layout_was_found(game, fake, monkeypatch) -> None:
    FakeTree(fake)
    monkeypatch.setattr(Tree, "find_layout", lambda self, layout: (0, 0) if layout == "min" else (-4, 50))
    Tree(game, ("Ancient Quests",)).buy()

    x, y = NODES["Ancient Quests"].point
    moves = [(a[1] + OFFSET[0], a[2] + OFFSET[1]) for a in fake.actions if a[0] == "move"]
    assert (x - 4, y + 50) in moves and (x, y) not in moves


def test_nothing_is_clicked_in_a_top_layout_that_was_not_found(game, fake, monkeypatch, events) -> None:
    FakeTree(fake)
    monkeypatch.setattr(Tree, "find_layout", lambda self, layout: (0, 0) if layout == "min" else None)
    Tree(game, ("Ancient Quests", "Village Key")).buy()

    assert nodes_clicked(fake) == []
    assert [(r["node"], r["reason"]) for r in events() if r["event"] == "Tree stopped"] == [
        ("Ancient Quests", "layout not found")]


def test_nodes_under_the_header_are_bought_from_the_top_layout(game, fake, monkeypatch, events) -> None:
    # At minimum zoom the header covers the top rows; 3 notches in and dragged to the top they show (2026-10-26).
    FakeTree(fake)
    monkeypatch.setattr(Tree, "find_layout", lambda self, layout: (0, 0))
    Tree(game, ("Ancient Quests", "Village Key")).buy()

    actions = fake.actions
    zoom_in = actions.index(("button", 4, True))
    quests = next(i for i, a in enumerate(actions) if a[0] == "click"
                  and (a[1] + OFFSET[0], a[2] + OFFSET[1]) == NODES["Ancient Quests"].point)
    key = next(i for i, a in enumerate(actions) if a[0] == "click"
               and (a[1] + OFFSET[0], a[2] + OFFSET[1]) == NODES["Village Key"].point)
    assert NODES["Ancient Quests"].layout == "top" and NODES["Village Key"].layout == "min"
    assert zoom_in < quests < key
    assert any(a == ("button", 5, True) for a in actions[quests:key])  # back to minimum zoom first
    assert [r["node"] for r in events() if r["event"] == "Tree node bought"] == ["Ancient Quests", "Village Key"]


@pytest.mark.parametrize(("frame", "offset"), [("min-old-layout", (0, 0)), ("min-new-layout", (-15, -7)),
                                               ("min-after-ua-100sp", (-15, -7))])
def test_the_minimum_zoom_layout_is_found_where_the_tree_shows_it(game, fake, frame: str, offset) -> None:
    # The tree centres itself at minimum zoom, so it moves when more of it shows: 15 px left and 7 up after
    # the Ultra Ascension node was bought (frames of 2026-10-26, few nodes bought, and 2026-11-04, all bought).
    fake.frame[:, :640] = read_png(FIXTURES / f"{frame}.png")
    assert Tree(game, ()).find_layout("min") == offset


def test_a_layout_is_taken_once_it_stopped_moving(game, fake) -> None:
    # Zooming out from the "top" layout, the tree still showed 5 px low 300 ms after the wheel (live, 2026-11-17).
    frame = read_png(FIXTURES / "min-new-layout.png")
    fake.frame[5:, :640] = frame[:-5]
    settled_at = fake.t + 1000  # between find_layout's first read (800 ms) and its second
    grab = fake.grab

    def settling(x: int, y: int, w: int, h: int):
        if fake.t >= settled_at:
            fake.frame[:, :640] = frame
        return grab(x, y, w, h)

    fake.grab = settling
    assert Tree(game, ()).find_layout("min") == (-15, -7)


@pytest.mark.parametrize("layout", ["min", "top"])
def test_no_tree_no_layout(game, fake, layout: str) -> None:
    assert Tree(game, ()).find_layout(layout) is None


def test_nodes_are_clicked_where_the_minimum_zoom_layout_was_found(game, fake, monkeypatch) -> None:
    FakeTree(fake, offset=(-15, -7))
    monkeypatch.setattr(Tree, "find_layout", lambda self, layout: (-15, -7))
    Tree(game, ("Village Key",)).buy()

    x, y = NODES["Village Key"].point
    assert (x - 15, y - 7) in fake.clicks() and (x, y) not in fake.clicks()


def test_nothing_is_clicked_in_a_minimum_zoom_layout_that_was_not_found(game, fake, monkeypatch, events) -> None:
    FakeTree(fake)
    monkeypatch.setattr(Tree, "find_layout", lambda self, layout: None)
    Tree(game, ("Village Key", "Idle Earrings I")).buy()

    assert nodes_clicked(fake) == []
    assert [(r["node"], r["reason"]) for r in events() if r["event"] == "Tree stopped"] == [
        ("Village Key", "layout not found")]


def test_every_node_point_is_clear_of_the_header_and_the_tab_bar() -> None:
    # The header holds the "Buy on Click" toggle (95, 90): a click there would make every node click a buy.
    for name, node in NODES.items():
        x, y = node.point
        assert 15 + 8 <= x <= 615 + 8 and 105 + 31 <= y <= 620 + 31, name
        assert (node.header is None) == (node.layout == "min"), name


@pytest.mark.parametrize(("frame", "state"), [("en-bought", "bought"), ("es-bought", "bought"),
                                              ("es-locked", "locked"), ("not-enough", "poor")])
def test_a_red_modal_is_told_by_its_button_text_in_english_and_spanish(game, fake, frame: str, state: str) -> None:
    # The button's white text, 2026-10-28: "Close" 61 px wide and "Cerrar" 79; "Can't buy yet" about 170 (from
    # the font) and "No se puede comprar todavía" 370. "Cerrar" reached into the old check's strip.
    # not-enough: Reinvest with 0 SP (black box 2026-11-19 14:46:52), a wide red "Not enough" and the SP icon.
    fake.frame[:] = read_png(FIXTURES / f"{frame}.png")

    assert Tree(game, ()).modal() == state


def test_a_tooltip_that_reaches_past_the_panel_is_read(game, fake) -> None:
    """Giant Horde (client 489, 301), 2026-10-30 13:36: the tooltip runs out of the panel to client x 783, past its
    edge (x 639). Read only up to that edge, its SP icon was cut off: "cost not read" for Giant Horde, Ramen and Stew
    on every tree visit that day."""
    fake.frame[200:400, 480:800] = read_png(FIXTURES / "giant-horde-tooltip.png")
    assert Tree(game, RECOMMENDED_ORDER).read_tooltip(*NODES["Giant Horde"].point) == "not enough"
