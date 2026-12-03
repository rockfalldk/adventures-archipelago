import typing

from BaseClasses import Item


class ItemData(typing.NamedTuple):
    code: int
    progression: bool = True


class YodaStoriesItem(Item):
    game: str = "Yoda Stories"


item_table = {
    'Lightsaber': ItemData(18),
    'Pile of Junk': ItemData(174),
    'Pile of Junk 2': ItemData(175),
    'Pile of Junk 3': ItemData(418),
    'Locator': ItemData(421),
    'Pile of Junk 4': ItemData(425),
    'Collapsible Bridge': ItemData(428),
    'Gas Grenade': ItemData(430),
    'Ice Drill': ItemData(433),
    'Restraining Bolt': ItemData(438),
    'Pile of Credits': ItemData(442),
    'Lantern of Sacred Light': ItemData(448),
    'Data Card': ItemData(449),
    'Adegan Crystal': ItemData(459),
    'Sensor Pack': ItemData(460),
    'Bacta Fluid': ItemData(480),
    'Chakroot': ItemData(482),
    'Nav Card': ItemData(484),
    'Holocomm': ItemData(500),
    "C-3PO's Head": ItemData(502),
    'Rebel First Aid Kit': ItemData(505),
    'Imperial First Aid Kit': ItemData(506),
    'Q-Rations': ItemData(507),
    'Lightsaber 2': ItemData(510),
    'THE FORCE': ItemData(511),
    'Blaster': ItemData(512),
    'Blaster Rifle': ItemData(513),
    'Thermal Detonator': ItemData(514),
    'IM Mine': ItemData(515),
    'Stasis Mine': ItemData(523),
    'Igniter': ItemData(525),
    'Yubnut': ItemData(528),
    'Transport Generator': ItemData(532),
    'Ore Drill': ItemData(609),
    'Sith Amulet': ItemData(610),
    'Yoda': ItemData(780),
    'R2-D2': ItemData(794),
    'Han Solo': ItemData(809),
    'Ice Mushroom': ItemData(1196),
    'Mushroom': ItemData(1197),
    'Scrubroot': ItemData(1198),
    'General Marutz': ItemData(1212),
    'DataCube': ItemData(1215),
    'Star Sapphire': ItemData(1216),
    'Key Card': ItemData(1231),
    'Key Card 2': ItemData(1233),
    'Key Card 3': ItemData(1234),
    'Key Card 4': ItemData(1235),
    'Stormtrooper ID': ItemData(1236),
    'ID Card': ItemData(1237),
    'Sonic Hammer': ItemData(1239),
    'Imperial Key': ItemData(1240),
    'Key Card 5': ItemData(1241),
    'Rebel ID Card': ItemData(1245),
    'Ladder': ItemData(1246),
    'Beacon (L)': ItemData(1268),
    'IP-8 Droid': ItemData(1280),
    'Fuse': ItemData(1284),
    'Security Pass': ItemData(1287),
    'Grappling Hook': ItemData(1292),
    'Jawa': ItemData(1350),
    'C-3PO': ItemData(1353),
    'Droid Body': ItemData(1357),
    'Bug': ItemData(1366),
    'Ice Planet Access': ItemData(1419),
    'Spirit Heart': ItemData(1432),
    'Tatooine Access': ItemData(1596),
    'Princess Leia': ItemData(1607),
    'Endor Access': ItemData(1617),
    'Jungle Ray': ItemData(1742),
    'Tool Droid': ItemData(1768),
    'Ancient Key': ItemData(1796),
    'Cloaking Device': ItemData(1940),
    'Chewbacca': ItemData(2114),
    'Pile of Junk': ItemData(174, progression=False),
}

lookup_id_to_name: typing.Dict[int, str] = {data.code: name for name, data in item_table.items()}
