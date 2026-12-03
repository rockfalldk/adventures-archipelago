# engine-bridge

Patch that adds an Archipelago bridge to the open-source Desktop Adventures
engine: https://github.com/shinyquagsire23/DesktopAdventures

## Apply

```sh
git clone https://github.com/shinyquagsire23/DesktopAdventures
cd DesktopAdventures
git apply 0001-add-archipelago-bridge-to-desktopadventures.patch
```

## Build (Linux/macOS, PC target)

```sh
sudo apt install libsdl2-dev libsdl2-mixer-dev cmake build-essential
mkdir build && cd build
cmake ..
make
```

Run the resulting binary with the game's data files installed, as described in
the DesktopAdventures README. The bridge starts automatically and listens on
`127.0.0.1:38281`.

## Files

- `0001-add-archipelago-bridge-to-desktopadventures.patch` - adds
  `src/ap_bridge.c`, `src/include/ap_bridge.h`, hooks in `src/pc/main.c` and
  registers the files in `CMakeLists.txt`
- `bridge_client_reference.py` - reference Python client for the protocol
  (same file as `worlds/yoda_stories/Client.py`), including `dump_names()`
  which retrieves the game's ID-to-name table via `DUMP names`

## Verified

- `gcc -fsyntax-only` clean with the project's flags (`-std=c99 -Wall
  -DPC_BUILD -DLITTLE_ENDIAN`)
- Protocol verified end-to-end: compiled `src/ap_bridge.c` with a stub harness
  and exercised every command from the Python client, including `DUMP names`
