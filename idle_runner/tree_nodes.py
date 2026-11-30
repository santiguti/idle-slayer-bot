"""Every Ascension Tree node the bot knows, as data (the click points were surveyed 2026-10-26).

`point` is the node's centre in its layout (`layout`: the tree's minimum zoom, or Tree.show_top's "top"), in
AutoIt coordinates, where it was surveyed (Tree measures how far each layout is from there); `cost` is in SP as the
game shows it ("150 M" is 150_000_000). The order of `NODES` is the recommended buying order, `RECOMMENDED_ORDER`,
rebuilt from the wiki on 2026-11-19 for a tree reset by an Ultra Ascension: the Ultra Ascension guide's first steps
(Ultra_Ascension_Strategy), then the Ascension Tree Tier List's tiers and sections in their order. Every node's
prerequisites in the wiki's Ascension page come before it.
"""
from typing import NamedTuple


class Node(NamedTuple):
    point: tuple[int, int]
    cost: int
    # "min": the minimum zoom. "top": 3 notches in from there and dragged to the top, where the nodes the
    # header covers at minimum zoom show (Tree.show_top; both are fixed layouts, surveyed 2026-10-26).
    layout: str = "min"
    # "top" nodes: where they show at minimum zoom, under the header (Map, Hot Desert and Ancient Quests under
    # its "Buy all" button): their state is read there, never clicked (measured 2026-11-19).
    header: tuple[int, int] | None = None


NODES: dict[str, Node] = {
    # 1. The wiki's Ultra Ascension guide, "Starting Out": the soul upgrades first (Permanent Slayer is the
    #    bundle's prerequisite).
    "Permanent Slayer": Node((147, 182), 2),
    "Soul Gatherer Bundle": Node((177, 184), 4),
    "Stones of Time": Node((117, 184), 5),
    "Soul Reaper": Node((147, 208), 5),
    # 2. The rest of the tier list's first tier, "The Adventure Begins", in its order.
    "Permanent Quests": Node((207, 206), 3),
    "True Idle Slayer": Node((177, 224), 5),
    "Boost Kill": Node((177, 272), 10),
    "Souls Bonus": Node((209, 242), 5),
    "Ancient Slayer": Node((207, 272), 25),
    "Random Box Magnet": Node((243, 274), 15),
    "Reinvest": Node((149, 152), 8),
    "Sword Edge": Node((145, 244), 15),
    "Monolith": Node((117, 272), 15),
    "Mining Jewels": Node((307, 184), 10),
    "Special Random Box Magnet": Node((347, 152), 25),
    # 3. The guide's "Early Unlocks", as the tier list's "First Ultra Ascension" section opens: Hot Desert and
    #    Ancient Quests, Village Key, then down to Blessing of Cronus (through Idle Earrings I and II) and the
    #    cheap blue nodes.
    "Hot Desert": Node((177, 173), 5, "top", (268, 124)),
    "Ancient Quests": Node((253, 173), 5, "top", (297, 124)),
    "Village Key": Node((118, 213), 3),
    "Idle Earrings I": Node((148, 273), 20),
    "Idle Earrings II": Node((148, 303), 25),
    "Blessing of Cronus": Node((118, 303), 50),
    "Orange Ore": Node((267, 227), 5),
    "Yellow Ore": Node((348, 227), 5),
    "Dangerous While Alone": Node((118, 242), 35),
    # 4. Tier 2, what step 1 didn't buy.
    "Red Ore": Node((277, 208), 30),
    "Boost Coin": Node((243, 208), 25),
    "Cheap Cooldown": Node((243, 242), 25),
    "Augmented Soul Gatherer": Node((207, 304), 50),
    "Slowmo Bonus": Node((277, 288), 40),
    "Portals": Node((248, 153), 20),
    "Blue Ore": Node((337, 208), 20),
    "Green Ore": Node((308, 248), 35),
    "Pink Ore": Node((338, 248), 50),
    "Soul Gem": Node((368, 248), 25),
    "Doesn't Matter to Me": Node((307, 303), 150),
    # 5. The guide's way to the bow: Legendary Belt, Sacred Book of Projectiles, Portal Traveler (for the
    #    jellies), then Stability and Triple Shot.
    "Legendary Belt": Node((248, 333), 350),
    "Sacred Book of Projectiles": Node((308, 333), 1_000),
    "Portal Traveler": Node((278, 152), 200),
    "Stability": Node((337, 333), 3_000),
    "Triple Shot": Node((337, 362), 4_000),
    # 6. Tiers 3 to 9 in the tier list's order, without what the steps above bought.
    "Soul Slash": Node((247, 363), 450),
    "Axe Edge": Node((247, 393), 600),
    "Minions": Node((250, 423), 1_200),
    "Money Laundering": Node((178, 152), 25),
    "Purple Ore": Node((278, 249), 40),
    "Cheap Darkness": Node((308, 217), 30),
    "Dagger Edge": Node((178, 303), 75),
    "Stocks Buyer": Node((207, 151), 50),
    "Every Day Counts": Node((308, 274), 50),
    "Bullet Time": Node((243, 304), 250),
    "Idle Earrings III": Node((147, 332), 100),
    "Idle Earrings IV": Node((178, 333), 250),
    "Idle Earrings of Death": Node((207, 333), 250),
    "Bring Hell": Node((338, 303), 600),
    "Mystic Valley": Node((277, 363), 1_200),
    "Enchanted Arrows": Node((308, 363), 600),
    "Dark Wand": Node((248, 452), 2_000),
    "Dark Wizard": Node((276, 454), 2_500),
    "Map": Node((77, 172), 150, "top", (228, 124)),
    "Ethereal Wand": Node((219, 452), 500),
    "Dual Randomness": Node((218, 393), 300),
    "Coins In The Box": Node((217, 422), 350),
    "Royalties": Node((217, 362), 400),
    "Lunar Idle Earrings": Node((189, 366), 950),
    "Solar Idle Earrings": Node((187, 392), 1_000),
    "Book of Efficiency I": Node((119, 441), 500),
    "Silver Money Amulet": Node((278, 393), 1_600),
    "Golden Money Amulet": Node((308, 393), 2_000),
    "Soul Reaper II": Node((307, 421), 1_000),
    "Soul Amulet": Node((338, 393), 3_000),
    "Rock And Stone": Node((248, 523), 10_000),
    "Embrace The Fear": Node((337, 421), 6_500),
    "Skeleton": Node((338, 453), 8_000),
    "Safety First": Node((148, 363), 8_000),
    "Chest Hunt Saver": Node((118, 333), 5_000),
    "Sword Edge II": Node((147, 393), 1_850),
    "Shinies": Node((118, 393), 500),
    "Golden Invasion": Node((88, 392), 650),
    "Saved": Node((368, 322), 2_500),
    "Book of Efficiency II": Node((120, 473), 5_000),
    "Bonus Stage 2": Node((367, 485), 5_000),
    "Doomed": Node((368, 283), 2_500),
    "Permanent Supply Boxes": Node((188, 422), 4_000),
    "King of The Sea": Node((367, 207), 6_500),
    "ASHPD": Node((307, 152), 5_000),
    "Wall Breaker": Node((276, 421), 3_500),
    "Tornado of Souls": Node((398, 207), 20_000),
    "Gemstone Rush": Node((398, 303), 10_000),
    "Bag": Node((430, 333), 10_000),
    "Terra Idle Earrings": Node((148, 443), 7_500),
    "Roll The Dice": Node((398, 173), 16_500),
    "Premium Time": Node((368, 173), 25_000),
    "Knight Services": Node((247, 481), 7_500),
    "High Alchemy": Node((306, 452), 12_000),
    "Blue Sparkle": Node((398, 248), 6_000),
    "Factory": Node((367, 392), 140_000),
    "Human After All": Node((368, 423), 60_000),
    "Protect": Node((398, 513), 15_000),
    "Oblivion Idle Earrings": Node((168, 463), 23_000),
    "Boost Blood": Node((447, 207), 50_000),
    "Augmented Boost Kill": Node((447, 234), 100_000),
    "Super Chest Souls": Node((477, 208), 35_000),
    "Soul Silver": Node((392, 146), 35_000),
    "Muscle Memory": Node((367, 362), 35_000),
    "Book of Efficiency III": Node((118, 503), 50_000),
    "Idle Earrings of Unity": Node((148, 483), 45_000),
    "Mega Horde": Node((437, 303), 175_000),
    "Blessing of Kratos": Node((397, 352), 95_000),
    "Divinities": Node((398, 393), 200_000),
    "Critical Culling": Node((207, 526), 150_000),
    "Bonus Rewards+": Node((427, 172), 1_250_000),
    "Mega Chest Souls": Node((428, 143), 1_500_000),
    "Book of Efficiency IV": Node((119, 529), 500_000),
    # 7. The rest of the tier list's "First Ultra Ascension" section, in its order (The Chosen One, which no
    #    list places, right before Perfect Prestige: its prerequisite).
    "Inner Power": Node((276, 524), 5_000),
    "3 Rows": Node((457, 173), 350_000),
    "Critical Training": Node((178, 493), 350_000),
    "Critical Practice": Node((178, 553), 350_000),
    "Critical Study": Node((178, 523), 350_000),
    "Portal Dominum": Node((377, 173), 5_000_000, "top", (346, 124)),
    "The Chosen One": Node((427, 420), 650_000),
    "Perfect Prestige": Node((466, 422), 2_500_000),
    "Rage Mode": Node((210, 564), 30_000_000),
    "Already Enraged": Node((238, 563), 100),
    "Outrage": Node((268, 563), 200),
    "Fury": Node((237, 592), 10),
    "Gala's Bone": Node((338, 491), 600_000),
    "Climbing Boots": Node((368, 513), 75_000),
    "Book of Efficiency V": Node((148, 533), 5_000_000),
    "Giant Horde": Node((497, 332), 50_000_000),
    "Careful Slayer": Node((457, 333), 12_500_000),
    "Master Chest Souls": Node((118, 363), 150_000_000),
    "Advanced Cooking": Node((448, 272), 2_000_000),
    "Ramen": Node((477, 242), 3_500_000),
    "Stew": Node((477, 302), 4_000_000),
    "Bonus Sphere Control": Node((367, 542), 5_000_000),
    "Astral Slayer": Node((507, 271), 500_000_000),
    # 8. The nodes located so far from the second, third, fourth and sixth Ultra Ascension sections, in order.
    "Gold Hammer": Node((427, 362), 180_000_000),
    "Bonus Stage 3": Node((397, 544), 500_000_000),
    "Cleric's Staff": Node((367, 574), 600_000_000),
    "Board The Platforms": Node((427, 544), 1_500_000_000),
    "Souls Surge I": Node((477, 394), 3_000_000_000),
    "Souls Surge II": Node((507, 392), 5_000_000_000),
    "Reincarnation": Node((507, 424), 2_500_000_000),
    "Rare Soul Vase": Node((397, 424), 700_000_000),
    "Golden Tooth": Node((337, 522), 150_000_000),
    "Uncontrolled Anger": Node((307, 592), 10_000_000_000),
    "Endless Aggression": Node((307, 534), 15_000_000_000),
    "Triple Silvers": Node((537, 394), 20_000_000_000),
    "Magic Beetle Box": Node((537, 364), 30_000_000_000),
    "Chemical X": Node((367, 452), 9_000_000_000),
    "Bad-Tempered": Node((337, 564), 50_000_000_000),
    "Unique Soul Vase": Node((397, 452), 65_000_000_000),
    "The Eye of Providence": Node((567, 394), 3_000_000_000_000),
    "Wander's Path": Node((507, 452), 1_000_000_000_000),
    "Generations": Node((537, 454), 10_000_000_000_000),
    "Mirror Force": Node((537, 482), 40_000_000_000_000),
    "Cyan Ore": Node((567, 454), 40_000_000_000_000),
    "Silver Spirit": Node((397, 572), 50_000_000_000_000),
    "Book of Efficiency VI": Node((147, 562), 100_000_000_000_000),
    "Shadow Essence": Node((367, 602), 50_000_000_000_000_000),
    # 9. Ultra Ascension (tier 10) last: it brings back the Ultra Ascend button, which the bot never clicks.
    "Ultra Ascension": Node((450, 392), 2_000_000),
}
RECOMMENDED_ORDER: tuple[str, ...] = tuple(NODES)
# The recommended order of v2.0.0-v2.7.0 (v1.5.0's lacked "Map"). Those windows wrote it into config.toml whenever
# they saved, so config.load_settings reads either one as "not set" and RECOMMENDED_ORDER applies (2026-11-29).
V2_RECOMMENDED_ORDER: tuple[str, ...] = (
    "Village Key", "Idle Earrings I", "Idle Earrings II", "Blessing of Cronus", "Portals", "Green Ore", "Pink Ore",
    "Soul Gem", "Ancient Quests", "Hot Desert", "Portal Traveler", "Legendary Belt", "Sacred Book of Projectiles",
    "Stability", "Triple Shot", "Orange Ore", "Yellow Ore", "Dangerous While Alone", "Bullet Time",
    "Doesn't Matter to Me", "Soul Slash", "Axe Edge", "Minions", "Money Laundering", "Purple Ore", "Cheap Darkness",
    "Dagger Edge", "Stocks Buyer", "Every Day Counts", "Idle Earrings III", "Idle Earrings IV",
    "Idle Earrings of Death", "Bring Hell", "Mystic Valley", "Enchanted Arrows", "Dark Wand", "Dark Wizard", "Map",
    "Ethereal Wand", "Dual Randomness", "Coins In The Box", "Royalties", "Lunar Idle Earrings",
    "Solar Idle Earrings", "Book of Efficiency I", "Silver Money Amulet", "Golden Money Amulet", "Soul Reaper II",
    "Soul Amulet", "Rock And Stone", "Embrace The Fear", "Skeleton", "Safety First", "Chest Hunt Saver",
    "Sword Edge II", "Shinies", "Golden Invasion", "Saved", "Book of Efficiency II", "Bonus Stage 2", "Doomed",
    "Permanent Supply Boxes", "King of The Sea", "ASHPD", "Wall Breaker", "Tornado of Souls", "Gemstone Rush",
    "Bag", "Terra Idle Earrings", "Roll The Dice", "Premium Time", "Knight Services", "High Alchemy",
    "Blue Sparkle", "Factory", "Human After All", "Protect", "Oblivion Idle Earrings", "Boost Blood",
    "Augmented Boost Kill", "Super Chest Souls", "Soul Silver", "Muscle Memory", "Book of Efficiency III",
    "Idle Earrings of Unity", "Mega Horde", "Blessing of Kratos", "Divinities", "Critical Culling",
    "Bonus Rewards+", "Mega Chest Souls", "Book of Efficiency IV", "Inner Power", "3 Rows", "Critical Training",
    "Critical Practice", "Critical Study", "Perfect Prestige", "Rage Mode", "Already Enraged", "Outrage", "Fury",
    "Gala's Bone", "Climbing Boots", "Book of Efficiency V", "Giant Horde", "Careful Slayer", "Master Chest Souls",
    "Advanced Cooking", "Ramen", "Stew", "Bonus Sphere Control", "Astral Slayer", "Ultra Ascension",
)
PREVIOUS_ORDERS: tuple[tuple[str, ...], ...] = (
    V2_RECOMMENDED_ORDER, tuple(name for name in V2_RECOMMENDED_ORDER if name != "Map"))
# Not located yet: Land Lord, Astral Sword, Astral Blessing and Daily Silver Bonus, Astral upgrades that only show
# once Astral Slayer (500 M SP) is bought (wiki, Ultra Ascension page), and the later sections' other nodes.
