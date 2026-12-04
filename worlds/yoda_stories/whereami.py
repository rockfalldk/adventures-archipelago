import json
import os
import sys

from Client import YodaStoriesBridge

HERE = os.path.dirname(os.path.abspath(__file__))
PLANET_HUBS = {266: "Tatooine", 267: "Ice Planet", 271: "Endor", 471: "Dagobah"}


def reach(warps, start):
    seen, stack = {start}, [start]
    while stack:
        m = stack.pop()
        for w in warps.get(m, []):
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return seen


def main():
    with open(os.path.join(HERE, "data", "world_data.json")) as f:
        wd = json.load(f)
    with open(os.path.join(HERE, "data", "tile_names.json")) as f:
        names = {int(k): v for k, v in json.load(f).items()}
    warps = {int(k): v for k, v in wd["warps"].items()}
    give = {int(k): v for k, v in wd["give"].items()}
    req = {int(k): v for k, v in wd["req"].items()}

    planet_of = {}
    for hub, p in PLANET_HUBS.items():
        for m in reach(warps, hub):
            planet_of.setdefault(m, p)

    give_where = {}
    for m, items in give.items():
        for i in items:
            if i != 0xFFFF:
                give_where.setdefault(i, []).append(m)

    b = YodaStoriesBridge()
    b.connect()
    m = b.get_map()
    inv = b.get_inventory()
    b.close()

    print(f"current map: {m}  planet: {planet_of.get(m, '?')}")
    print(f"inventory: {[hex(i) + ' ' + names.get(i, '?') for i in inv]}")
    maps = reach(warps, m) | {m}
    need = set()
    for mm in maps:
        need.update(req.get(mm, []))
    need.discard(0xFFFF)
    real = {i for i in need if i in names and not names[i].startswith("END") and not names[i].startswith("End")}
    missing = sorted(i for i in real if i not in inv)
    print(f"items required on THIS map area but not in inventory:")
    for i in missing:
        locs = [(gm, planet_of.get(gm, "?")) for gm in give_where.get(i, [])]
        print(f"  {i:#x} {names.get(i, '?')}  given on maps: {locs}")
    print("warps from here:", warps.get(m, []))


if __name__ == "__main__":
    main()
