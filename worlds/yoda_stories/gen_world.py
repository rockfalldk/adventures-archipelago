import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

PLANET_HUBS = {"266": "Tatooine", "267": "Ice Planet", "271": "Endor"}
DAGOBAH_HUB = "471"
HUB = "93"
ACCESS_ITEMS = {
    "Tatooine Access": 0x63C,
    "Ice Planet Access": 0x58B,
    "Endor Access": 0x651,
}
FILLER = "Pile of Junk"
FILLER_CODE = 0xAE


def load():
    with open(os.path.join(HERE, "data", "world_data.json")) as f:
        wd = json.load(f)
    with open(os.path.join(HERE, "data", "tile_names.json")) as f:
        names = {int(k): v for k, v in json.load(f).items()}
    return wd, names


def bfs_reachable(warps, start):
    seen = {start}
    stack = [start]
    while stack:
        m = stack.pop()
        for w in warps.get(m, []):
            w = str(w)
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return seen


def item_name(iid, names):
    base = names.get(iid, f"Item {iid:#x}").strip()
    return base


def main():
    wd, names = load()
    warps = wd["warps"]
    give = wd["give"]

    planet_maps = {}
    for hub, planet in PLANET_HUBS.items():
        for m in bfs_reachable(warps, hub):
            planet_maps.setdefault(m, planet)
    dagobah_maps = bfs_reachable(warps, DAGOBAH_HUB)
    for m in dagobah_maps:
        planet_maps[m] = "Dagobah"

    locations = []
    seen_loc = set()
    for m, items in give.items():
        for iid in items:
            if iid == 0xFFFF:
                continue
            key = (m, iid)
            if key in seen_loc:
                continue
            seen_loc.add(key)
            planet = planet_maps.get(m, "Hub")
            locations.append((f"Map {m}: {item_name(iid, names)}", planet, m, iid))

    real_items = {}
    for _, _, _, iid in locations:
        real_items.setdefault(iid, item_name(iid, names))
    for name, code in ACCESS_ITEMS.items():
        real_items[code] = name

    used_names = set()
    item_entries = []
    for iid, base in sorted(real_items.items()):
        name = base
        suffix = 2
        while name in used_names:
            name = f"{base} {suffix}"
            suffix += 1
        used_names.add(name)
        item_entries.append((name, iid))

    n_filler = len(locations) - len(item_entries)
    if n_filler < 0:
        raise SystemExit(f"more items ({len(item_entries)}) than locations ({len(locations)})")

    items_py = ["import typing", "", "from BaseClasses import Item", "",
                "", "class ItemData(typing.NamedTuple):", "    code: int",
                "    progression: bool = True", "",
                "", "class YodaStoriesItem(Item):", '    game: str = "Yoda Stories"', "",
                "", "item_table = {"]
    for name, code in item_entries:
        items_py.append(f"    {name!r}: ItemData({code}),")
    if n_filler:
        items_py.append(f"    {FILLER!r}: ItemData({FILLER_CODE}, progression=False),")
    items_py += ["}", "",
                 "lookup_id_to_name: typing.Dict[int, str] = {data.code: name for name, data in item_table.items()}", ""]
    with open(os.path.join(HERE, "Items.py"), "w") as f:
        f.write("\n".join(items_py))

    locs_py = ["import typing", "", "from BaseClasses import Location", "",
               "", "class AdvData(typing.NamedTuple):", "    id: int", "    region: str", "",
               "", "class YodaStoriesLocation(Location):", '    game: str = "Yoda Stories"', "",
               "", "base_id = 95100", "", "advancement_table = {"]
    for idx, (name, planet, m, iid) in enumerate(locations):
        locs_py.append(f"    {name!r}: AdvData(base_id + {idx}, {planet!r}),")
    locs_py += ["}", "",
                "lookup_id_to_name: typing.Dict[int, str] = {data.id: name for name, data in advancement_table.items()}", ""]
    with open(os.path.join(HERE, "Locations.py"), "w") as f:
        f.write("\n".join(locs_py))

    regions = {}
    for _, planet, _, _ in locations:
        regions.setdefault(planet, []).append(None)
    regions_py = ["from BaseClasses import Entrance, Region", "", "",
                  "def create_regions(world):", '    menu = Region("Menu", world.player, world.multiworld)',
                  '    hub = Region("Hub", world.player, world.multiworld)',
                  '    regions = {"Menu": menu, "Hub": hub}', '    entrances = []',
                  '    e = Entrance(world.player, "Menu -> Hub", menu)',
                  "    menu.exits.append(e)", "    e.connect(hub)", "    entrances.append(e)"]
    for planet in ("Tatooine", "Ice Planet", "Endor"):
        regions_py += [
            f'    r = Region({planet!r}, world.player, world.multiworld)',
            f'    regions[{planet!r}] = r',
        ]
        hub_id = next(h for h, p in PLANET_HUBS.items() if p == planet)
        regions_py += [
            f'    e = Entrance(world.player, "Hub -> {planet}", hub)',
            "    hub.exits.append(e)",
            f"    e.connect(r)",
            f'    e.access_rule = lambda state, p=world.player: state.has({planet + " Access"!r}, p)',
        ]
    regions_py += [
        '    r = Region("Dagobah", world.player, world.multiworld)',
        '    regions["Dagobah"] = r',
        '    e = Entrance(world.player, "Hub -> Dagobah", hub)',
        "    hub.exits.append(e)",
        "    e.connect(r)",
        '    e.access_rule = lambda state, p=world.player: state.has_all({"Tatooine Access", "Ice Planet Access", "Endor Access"}, p)',
        "    for r in regions.values():",
        "        world.multiworld.regions.append(r)",
    ]
    with open(os.path.join(HERE, "Regions.py"), "w") as f:
        f.write("\n".join(regions_py) + "\n")

    rules_py = ["from .Items import item_table", "",
                "def set_rules(multiworld, player: int):", "    pass", "",
                "def set_completion_rules(multiworld, player: int):",
                '    multiworld.completion_condition[player] = lambda state: state.has_all({"Tatooine Access", "Ice Planet Access", "Endor Access"}, player)', ""]
    with open(os.path.join(HERE, "Rules.py"), "w") as f:
        f.write("\n".join(rules_py))

    init_py = '''from BaseClasses import ItemClassification
from Options import PerGameCommonOptions
from worlds.AutoWorld import World

from .Items import YodaStoriesItem, item_table
from .Locations import YodaStoriesLocation, advancement_table
from .Regions import create_regions
from .Rules import set_completion_rules, set_rules


class YodaStoriesWorld(World):
    game = "Yoda Stories"
    options_dataclass = PerGameCommonOptions

    item_name_to_id = {name: data.code for name, data in item_table.items()}
    location_name_to_id = {name: data.id for name, data in advancement_table.items()}

    def create_regions(self):
        create_regions(self)
        for loc_name, loc_data in advancement_table.items():
            region = self.multiworld.get_region(loc_data.region, self.player)
            region.locations.append(YodaStoriesLocation(self.player, loc_name, loc_data.id, region))

    def create_items(self):
        itempool = [self.create_item(name) for name, _ in item_table.items()]
        n_locations = len(advancement_table)
        while len(itempool) < n_locations:
            itempool.append(self.create_item("Pile of Junk"))
        self.multiworld.itempool += itempool

    def create_item(self, name: str) -> YodaStoriesItem:
        item_data = item_table[name]
        classification = ItemClassification.progression if item_data.progression else ItemClassification.filler
        return YodaStoriesItem(name, classification, item_data.code, self.player)

    def get_filler_item_name(self) -> str:
        return "Pile of Junk"

    def set_rules(self):
        set_rules(self.multiworld, self.player)
        set_completion_rules(self.multiworld, self.player)
'''
    with open(os.path.join(HERE, "__init__.py"), "w") as f:
        f.write(init_py)

    print(f"locations: {len(locations)}, real items: {len(item_entries)}, filler: {n_filler}")


if __name__ == "__main__":
    main()
