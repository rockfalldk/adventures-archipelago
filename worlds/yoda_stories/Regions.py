from BaseClasses import Entrance, Region


def create_regions(world):
    menu = Region("Menu", world.player, world.multiworld)
    hub = Region("Hub", world.player, world.multiworld)
    regions = {"Menu": menu, "Hub": hub}
    entrances = []
    e = Entrance(world.player, "Menu -> Hub", menu)
    menu.exits.append(e)
    e.connect(hub)
    entrances.append(e)
    r = Region('Tatooine', world.player, world.multiworld)
    regions['Tatooine'] = r
    e = Entrance(world.player, "Hub -> Tatooine", hub)
    hub.exits.append(e)
    e.connect(r)
    e.access_rule = lambda state, p=world.player: state.has('Tatooine Access', p)
    r = Region('Ice Planet', world.player, world.multiworld)
    regions['Ice Planet'] = r
    e = Entrance(world.player, "Hub -> Ice Planet", hub)
    hub.exits.append(e)
    e.connect(r)
    e.access_rule = lambda state, p=world.player: state.has('Ice Planet Access', p)
    r = Region('Endor', world.player, world.multiworld)
    regions['Endor'] = r
    e = Entrance(world.player, "Hub -> Endor", hub)
    hub.exits.append(e)
    e.connect(r)
    e.access_rule = lambda state, p=world.player: state.has('Endor Access', p)
    r = Region("Dagobah", world.player, world.multiworld)
    regions["Dagobah"] = r
    e = Entrance(world.player, "Hub -> Dagobah", hub)
    hub.exits.append(e)
    e.connect(r)
    e.access_rule = lambda state, p=world.player: state.has_all({"Tatooine Access", "Ice Planet Access", "Endor Access"}, p)
    for r in regions.values():
        world.multiworld.regions.append(r)
