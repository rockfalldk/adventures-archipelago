def set_rules(multiworld, player: int):
    pass


def set_completion_rules(multiworld, player: int):
    multiworld.completion_condition[player] = \
        lambda state: state.has_all({"Tatooine Story", "Ice Planet Story", "Endor Story"}, player)
