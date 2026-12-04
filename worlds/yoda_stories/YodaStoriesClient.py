from __future__ import annotations

import asyncio
import json
import os

import ModuleUpdate
ModuleUpdate.update()

import Utils

if __name__ == "__main__":
    Utils.init_logging("YodaStoriesClient", exception_logger="Client")

from NetUtils import ClientStatus
from CommonClient import get_base_parser, logger, ClientCommandProcessor, CommonContext, server_loop

try:
    from .Client import YodaStoriesBridge
    from .Items import item_table, lookup_id_to_name as item_id_to_name
    from .Locations import advancement_table
except ImportError:
    from Client import YodaStoriesBridge
    from Items import item_table, lookup_id_to_name as item_id_to_name
    from Locations import advancement_table

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

ACCESS_ITEM_CODES = {0x63C, 0x58B, 0x651}
FILLER_CODE = 0xAE
LOGIC_ONLY_CODES = ACCESS_ITEM_CODES | {FILLER_CODE}
ACCESS_ITEM_NAMES = {"Tatooine Access", "Ice Planet Access", "Endor Access"}


def build_flag_to_location():
    with open(os.path.join(DATA_DIR, "world_data.json")) as f:
        world_data = json.load(f)
    with open(os.path.join(DATA_DIR, "tile_names.json")) as f:
        names = {int(k): v for k, v in json.load(f).items()}
    flag_to_loc = {}
    for m, events in world_data["events"].items():
        m = int(m)
        for e in events:
            if e["kind"] == "cmd" and e["name"] in ("AddItemToInv", "SpawnItem"):
                iid = e["args"][0]
                if iid == 0xFFFF:
                    continue
                loc_name = f"Map {m}: {names.get(iid, f'Item {iid:#x}').strip()}"
                if loc_name in advancement_table:
                    flag_to_loc[(m, e["iact"])] = advancement_table[loc_name].id
    return flag_to_loc


class YodaStoriesContext(CommonContext):
    game = "Yoda Stories"
    items_handling = 0b111
    command_processor = ClientCommandProcessor

    def __init__(self, server_address, password):
        super().__init__(server_address, password)
        self.send_index = 0
        self.flag_to_loc = build_flag_to_location()
        self.bridge = YodaStoriesBridge()
        self.bridge_connected = False

    async def server_auth(self, password_requested: bool = False):
        if password_requested and not self.password:
            await super().server_auth(password_requested)
        await self.get_username()
        await self.send_connect()


async def game_watcher(ctx: YodaStoriesContext):
    while not ctx.exit_event.is_set():
        if not ctx.bridge_connected:
            try:
                ctx.bridge.connect()
                ctx.bridge_connected = ctx.bridge.ping()
                if ctx.bridge_connected:
                    logger.info("Bridge connected to game on 127.0.0.1:38281")
            except OSError:
                ctx.bridge_connected = False
        if ctx.bridge_connected:
            try:
                current_map = ctx.bridge.get_map()
                new_checks = []
                for (m, iact), loc_id in ctx.flag_to_loc.items():
                    if m == current_map and loc_id not in ctx.locations_checked:
                        if ctx.bridge.get_flag(iact):
                            ctx.locations_checked.add(loc_id)
                            new_checks.append(loc_id)
                if new_checks:
                    logger.info(f"Sending LocationChecks: {new_checks}")
                    await ctx.send_msgs([{"cmd": "LocationChecks", "locations": new_checks}])
                    ctx.bridge.add_xp(len(new_checks))
                while ctx.send_index < len(ctx.items_received):
                    code = ctx.items_received[ctx.send_index].item
                    if code in ACCESS_ITEM_CODES:
                        ctx.bridge.unlock_planet(code)
                    elif code != FILLER_CODE:
                        ctx.bridge.give(code)
                    ctx.send_index += 1
                if ctx.send_index:
                    logger.info(f"Forwarded {ctx.send_index} items to game")
                if not ctx.finished_game:
                    received_names = {item_id_to_name[i.item] for i in ctx.items_received}
                    if ACCESS_ITEM_NAMES <= received_names:
                        await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
                        ctx.finished_game = True
            except (OSError, ConnectionError):
                ctx.bridge_connected = False
        await asyncio.sleep(0.5)


if __name__ == "__main__":
    async def main(args):
        ctx = YodaStoriesContext(args.connect, args.password)
        if getattr(args, "name", None):
            ctx.username = args.name
        ctx.server_task = asyncio.create_task(server_loop(ctx), name="server loop")
        ctx.run_cli()
        watcher = asyncio.create_task(game_watcher(ctx), name="YodaStoriesGameWatcher")
        await ctx.exit_event.wait()
        ctx.server_address = None
        await watcher
        await ctx.shutdown()

    import colorama

    parser = get_base_parser(description="Archipelago Yoda Stories Client")
    parser.add_argument("--name", default=None, help="Slot name on the multiworld server.")
    args, _ = parser.parse_known_args()
    colorama.init()
    asyncio.run(main(args))
    colorama.deinit()
