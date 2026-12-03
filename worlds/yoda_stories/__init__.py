from BaseClasses import Entrance, ItemClassification, Region
from Options import PerGameCommonOptions
from worlds.AutoWorld import World

from .Items import YodaStoriesItem, item_table
from .Locations import YodaStoriesLocation, advancement_table
from .Rules import set_completion_rules, set_rules


class YodaStoriesWorld(World):
    game = "Yoda Stories"
    options_dataclass = PerGameCommonOptions

    item_name_to_id = {name: data.code for name, data in item_table.items()}
    location_name_to_id = {name: data.id for name, data in advancement_table.items()}

    def create_regions(self):
        menu = Region("Menu", self.player, self.multiworld)
        field = Region("Field", self.player, self.multiworld)
        field.locations += [
            YodaStoriesLocation(self.player, loc_name, loc_data.id, field)
            for loc_name, loc_data in advancement_table.items()
        ]
        entrance = Entrance(self.player, "Menu -> Field", menu)
        menu.exits.append(entrance)
        entrance.connect(field)
        self.multiworld.regions += [menu, field]

    def create_items(self):
        itempool = [self.create_item(name) for name in item_table]
        self.multiworld.itempool += itempool

    def create_item(self, name: str) -> YodaStoriesItem:
        item_data = item_table[name]
        return YodaStoriesItem(name, ItemClassification.progression, item_data.code, self.player)

    def set_rules(self):
        set_rules(self.multiworld, self.player)
        set_completion_rules(self.multiworld, self.player)
