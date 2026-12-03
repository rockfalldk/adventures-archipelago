from .Items import item_table

def set_rules(multiworld, player: int):
    pass

def set_completion_rules(multiworld, player: int):
    multiworld.completion_condition[player] = lambda state: state.has_all({"Tatooine Access", "Ice Planet Access", "Endor Access"}, player)
