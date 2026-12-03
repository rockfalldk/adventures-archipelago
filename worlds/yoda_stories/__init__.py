from BaseClasses import ItemClassification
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
