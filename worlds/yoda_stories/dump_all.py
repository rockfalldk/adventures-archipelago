import json
import os
import sys

from Client import YodaStoriesBridge


def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else "/tmp"
    b = YodaStoriesBridge()
    b.connect()
    zones = b.dump_zones()
    print("zones:", len(zones))
    json.dump(zones, open(os.path.join(outdir, "yoda_zones.json"), "w"))
    total = 0
    for m in sorted(zones):
        if zones[m] > 0:
            scripts = b.dump_scripts(m)
            json.dump(scripts, open(os.path.join(outdir, f"yoda_scripts_{m}.json"), "w"))
            total += len(scripts)
            print("map", m, "->", len(scripts), "scripts")
    print("total scripts:", total)
    b.close()


if __name__ == "__main__":
    main()
