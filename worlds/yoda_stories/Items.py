import typing

from BaseClasses import Item


class ItemData(typing.NamedTuple):
    code: int
    progression: bool = True


class YodaStoriesItem(Item):
    game: str = "Yoda Stories"


base_id = 95000

item_table = {
    "Tatooine Story": ItemData(base_id + 0),
    "Ice Planet Story": ItemData(base_id + 1),
    "Endor Story": ItemData(base_id + 2),
}

lookup_id_to_name: typing.Dict[int, str] = {data.code: name for name, data in item_table.items()}
