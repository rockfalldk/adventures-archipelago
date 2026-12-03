from .Items import item_table


def set_rules(multiworld, player: int):
    pass


def set_completion_rules(multiworld, player: int):
    multiworld.completion_condition[player] = \
        lambda state: state.has_all(set(item_table.keys()), player)
