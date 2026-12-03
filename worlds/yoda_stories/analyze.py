import json
import os
import sys
from collections import defaultdict

REQ_TRIGGERS = {"HasItem", "DragItem", "DragWrongItem", "CheckEndItem", "CheckStartItem"}
GIVE_COMMANDS = {"AddItemToInv", "SpawnItem"}
INTERESTING_COMMANDS = {"WarpToMap", "SetGlobalVar", "AddGlobalVar"}
INTERESTING_TRIGGERS = {"GameCompleted?", "GameInProgress?", "AllEnemiesDead", "GlobalVarEq", "GlobalVarGt", "GlobalVarLs"}


def load_names(path):
    try:
        with open(path) as f:
            return {int(k): v for k, v in json.load(f).items()}
    except OSError:
        return {}


def main():
    dumpdir = sys.argv[1] if len(sys.argv) > 1 else "/tmp"
    names = load_names(os.path.join(os.path.dirname(__file__), "data", "tile_names.json"))

    req = defaultdict(set)
    give = defaultdict(set)
    warps = defaultdict(set)
    flags = defaultdict(list)
    item_use = defaultdict(int)

    files = sorted(f for f in os.listdir(dumpdir) if f.startswith("yoda_scripts_"))
    for fn in files:
        map_id = int(fn[len("yoda_scripts_"):-len(".json")])
        with open(os.path.join(dumpdir, fn)) as f:
            scripts = json.load(f)
        for iact_idx, iact in enumerate(scripts):
            for trig in iact["triggers"]:
                if trig["name"] in REQ_TRIGGERS and trig["args"]:
                    iid = trig["args"][0]
                    req[map_id].add(iid)
                    item_use[iid] += 1
                if trig["name"] in INTERESTING_TRIGGERS or trig["name"] in REQ_TRIGGERS:
                    flags[map_id].append({"iact": iact_idx, "kind": "trig", "name": trig["name"], "args": trig["args"]})
            for cmd in iact["commands"]:
                if cmd["name"] in GIVE_COMMANDS and cmd["args"]:
                    give[map_id].add(cmd["args"][0])
                    flags[map_id].append({"iact": iact_idx, "kind": "cmd", "name": cmd["name"], "args": cmd["args"]})
                elif cmd["name"] == "WarpToMap" and cmd["args"]:
                    warps[map_id].add(cmd["args"][0])
                    flags[map_id].append({"iact": iact_idx, "kind": "cmd", "name": cmd["name"], "args": cmd["args"]})
                elif cmd["name"] in INTERESTING_COMMANDS:
                    flags[map_id].append({"iact": iact_idx, "kind": "cmd", "name": cmd["name"], "args": cmd["args"]})

    def nm(iid):
        return f"{iid:#x} {names.get(iid, '?')}"

    print("=== ITEMS REQUIRED (HasItem/DragItem/etc) per map ===")
    for m in sorted(req):
        print(f"map {m}: " + ", ".join(nm(i) for i in sorted(req[m])))
    print()
    print("=== ITEMS GIVEN (AddItemToInv/SpawnItem) per map ===")
    for m in sorted(give):
        print(f"map {m}: " + ", ".join(nm(i) for i in sorted(give[m])))
    print()
    print("=== WARPS per map ===")
    for m in sorted(warps):
        print(f"map {m}: -> " + ", ".join(str(w) for w in sorted(warps[m])))
    print()
    print("=== INTERESTING flags (GameCompleted/GlobalVar/Warp cmds) per map ===")
    for m in sorted(flags):
        print(f"map {m}: " + "; ".join(f"{e['name']} {e['args']}" for e in flags[m]))
    world_data = {
        "zones": sorted(int(f[len("yoda_scripts_"):-len(".json")]) for f in files),
        "warps": {str(m): sorted(w) for m, w in warps.items()},
        "give": {str(m): sorted(g) for m, g in give.items()},
        "req": {str(m): sorted(r) for m, r in req.items()},
        "events": {str(m): flags[m] for m in sorted(flags)},
    }
    out = os.path.join(dumpdir, "yoda_world_data.json")
    with open(out, "w") as f:
        json.dump(world_data, f)
    print()
    print("wrote", out)
    print()
    print("=== ITEM REQUIREMENT COUNT (most-gated items) ===")
    for iid, cnt in sorted(item_use.items(), key=lambda kv: -kv[1])[:30]:
        print(f"{nm(iid)}: required in {cnt} scripts")


if __name__ == "__main__":
    main()
