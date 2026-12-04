# adventures-archipelago

Work-in-progress Archipelago (archipelago.gg) integration for the LucasArts
**Desktop Adventures** games, starting with **Star Wars: Yoda Stories** (1997).

Yoda Stories does not use the SCUMM engine; it runs on LucasArts' proprietary
Desktop Adventures engine. This project therefore has two parts:

```
worlds/yoda_stories/    Archipelago "world" (APWorld) - drop into an Archipelago checkout
engine-bridge/          Patch that adds a localhost bridge to the open-source
                        DesktopAdventures engine + reference client
```

## How it fits together

```
Archipelago server <--websocket--> AP client (worlds/yoda_stories/Client.py)
                                        |
                              127.0.0.1:38281 (plain text protocol)
                                        |
                        DesktopAdventures engine (patched, engine-bridge/)
                                        |
                                Yoda Stories game data (you provide)
```

The bridge only listens on loopback. It exposes read/write access to the
engine's game state (current map, inventory, script variables, one-shot
flags) so a client can report location checks and inject received items.

## Bridge protocol (127.0.0.1:38281, one command per line)

| Command          | Response                                   |
|------------------|--------------------------------------------|
| `PING`           | `PONG`                                     |
| `GET map`        | `MAP <id>`                                 |
| `GET inventory`  | `INV <count> <item_id> ...`                |
| `GET has <hex>`  | `HAS 0|1`                                  |
| `GET vars`       | `VARS <global> <temp> <rand>`              |
| `GET flag <hex>` | `FLAG 0|1`                                 |
| `GIVE <hex>`     | `OK` (adds item to inventory)              |
| `TAKE <hex>`     | `OK` (removes item from inventory)         |
| `DUMP names`     | `NAME <id_hex> <name>` lines, then `END`  |
| `DUMP zones`     | `ZONE <map_id> iacts=<count>` lines, then `END` |
| `DUMP scripts <map_hex>` | `IACT`/`TRIG`/`CMD`/`STR` lines, then `END` |
| `UNLOCK <start_item_hex>` | `OK` (unlocks a planet: 63c/58b/651)   |
| `GET planets`    | `PLANETS <bitmask>`                            |
| `ADDXP <hex>`    | `OK` (adds experience; Yoda dialogue gates on it) |
| `GET xp`         | `XP <value>`                                   |

Note: the upstream engine never modifies `player_experience` (TODO upstream),
so Yoda's `ExperienceEq` dialogues could never trigger. The client now sends
`ADDXP 1` per location check, so Yoda wakes up at 5/10/15/17 checks.

Planet unlock state lives in the engine: the patched `CheckStartItem` trigger
asks the bridge which planets are unlocked instead of hardcoding Endor, so the
"Tatooine/Ice Planet/Endor Access" items genuinely gate the planets in-game.

`DUMP names` lists the game's object/item name table (ID to name) and is how
the item table for the world is mapped from a local copy of the game. Game
files themselves are never shared - only these small text lists.

## Setup

1. You need your own copy of the game. No game files are included in this
   repository, and none should be uploaded.
2. Build the engine with the bridge (see `engine-bridge/README.md`).
3. Copy `worlds/yoda_stories/` into `worlds/` of an Archipelago checkout
   (https://github.com/ArchipelagoMW/Archipelago).
4. Generate a seed and connect the client.

## Quickstart on Linux (e.g. Linux Mint) - no Windows needed

The DesktopAdventures engine runs natively on Linux; the original Windows
.exe/.dll files are not needed. Only the game's data file is required.

```sh
sudo apt install cmake build-essential libsdl2-dev libsdl2-mixer-dev python3 git

git clone https://github.com/shinyquagsire23/DesktopAdventures
cd DesktopAdventures
git apply /path/to/engine-bridge/0001-add-archipelago-bridge-to-desktopadventures.patch
mkdir build && cd build && cmake .. && make
```

Note: the patch also adds `-fcommon` to `CMAKE_C_FLAGS`. The upstream engine
declares globals in headers without `extern`, which fails to link on GCC >= 10
(`multiple definition` errors). If you already applied an older version of the
patch, run this once instead:

```sh
sed -i 's/-std=c99 -Wall/-std=c99 -Wall -fcommon/' CMakeLists.txt
```

cp /path/to/game/CD/YODESK.DTA ../bin/   # exact case matters on Linux: YODESK.DTA
cd ../bin && ./DesktopAdventures
```

On machines where NVIDIA GLX is broken (X Error: BadValue / X_GLXCreateContext),
force Mesa instead:

```sh
__GLX_VENDOR_LIBRARY_NAME=mesa ./DesktopAdventures
```

In another terminal, dump the game's ID-to-name table (only text is shared,
never game files):

```python
from Client import YodaStoriesBridge
b = YodaStoriesBridge()          # connects to 127.0.0.1:38281
b.connect()
names = b.dump_names()           # {item_id: name}
print(names)
```

## Running a game (client)

Inside an Archipelago checkout with `worlds/yoda_stories/` copied in:

```sh
# terminal 1: the patched engine running Yoda Stories (bridge on 127.0.0.1:38281)
cd DesktopAdventures/bin && __GLX_VENDOR_LIBRARY_NAME=mesa ./DesktopAdventures

# terminal 2: the Archipelago client
cd Archipelago
python -m worlds.yoda_stories.YodaStoriesClient --connect <server:port> --name <slot>
```

The client polls the bridge for the current map and script flags, reports
`LocationChecks` to the server, and forwards received items to the game via
`GIVE` (planet-access and filler items are logic-only and not given in-game).

Verified locally: solo seed hosted on a local MultiServer, client joined as
"Yoda Stories", sent LocationChecks and forwarded items through the bridge.

## Status

Scaffold: the world generates and passes Archipelago's ID test suite, and the
bridge protocol is verified end-to-end against a test harness. Item/location
tables are placeholders - real mapping of Yoda Stories' objects and puzzles is
the next step.
