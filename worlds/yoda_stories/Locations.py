import typing

from BaseClasses import Location


class AdvData(typing.NamedTuple):
    id: int
    region: str


class YodaStoriesLocation(Location):
    game: str = "Yoda Stories"


base_id = 95100

advancement_table = {
    "Tatooine Mission Complete": AdvData(base_id + 0, "Tatooine"),
    "Ice Planet Mission Complete": AdvData(base_id + 1, "Ice Planet"),
    "Endor Mission Complete": AdvData(base_id + 2, "Endor"),
}

lookup_id_to_name: typing.Dict[int, str] = {data.id: name for name, data in advancement_table.items()}
