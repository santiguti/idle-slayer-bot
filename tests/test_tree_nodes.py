from idle_runner.tree_nodes import NODES, RECOMMENDED_ORDER


def test_recommended_order_names_every_node_once() -> None:
    assert sorted(RECOMMENDED_ORDER) == sorted(NODES)


def test_the_order_starts_as_the_wikis_ultra_ascension_guide() -> None:
    # Ultra_Ascension_Strategy, "Starting Out": "Buy the Soul Gatherer Bundle, Permanent Slayer, Stones of Time, and
    # [...] Soul Reaper" (Permanent Slayer is the bundle's prerequisite); then the tier list's first tier.
    assert RECOMMENDED_ORDER[:5] == (
        "Permanent Slayer", "Soul Gatherer Bundle", "Stones of Time", "Soul Reaper", "Permanent Quests")
    assert RECOMMENDED_ORDER[-1] == "Ultra Ascension"  # the node the bot never uses comes last


def test_prerequisites_come_first() -> None:
    # Some from the wiki's Ascension page: the bot skips a node whose prerequisite comes later until it is bought.
    # On 2026-11-19 True Idle Slayer wasn't in the order, so Idle Earrings I and everything after it stayed locked.
    for before, after in [("True Idle Slayer", "Idle Earrings I"), ("Soul Gatherer Bundle", "Portals"),
                          ("Portals", "Portal Traveler"), ("Doesn't Matter to Me", "Legendary Belt"),
                          ("Legendary Belt", "Sacred Book of Projectiles"), ("Sacred Book of Projectiles", "Stability"),
                          ("Portals", "Map"), ("Stocks Buyer", "Map"), ("The Chosen One", "Perfect Prestige")]:
        assert RECOMMENDED_ORDER.index(before) < RECOMMENDED_ORDER.index(after), (before, after)


def test_node_points_and_costs() -> None:
    assert NODES["Village Key"].point == (118, 213) and NODES["Village Key"].cost == 3
    assert NODES["Master Chest Souls"].cost == 150_000_000  # "150 M"
    assert NODES["Bonus Stage 2"].cost == 5_000
    # Map: the green ring at client (69, 141) in the bot's "top" layout (black box 2026-10-28 00:45:11), the
    # icon of Santi's screenshot; under the header at minimum zoom (2026-11-19). The wiki's tier list puts it
    # between Dark Wizard and Ethereal Wand.
    assert NODES["Map"] == ((77, 172), 150, "top", (228, 124))
    assert RECOMMENDED_ORDER.index("Map") == RECOMMENDED_ORDER.index("Dark Wizard") + 1
    assert len({node.point for node in NODES.values()}) == len(NODES)  # two nodes never share a click point
