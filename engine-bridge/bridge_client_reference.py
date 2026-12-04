import socket
from typing import List, Optional, Tuple


class YodaStoriesBridge:
    def __init__(self, host: str = "127.0.0.1", port: int = 38281, timeout: float = 5.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self._sock: Optional[socket.socket] = None

    def connect(self) -> None:
        self._sock = socket.create_connection((self.host, self.port), timeout=self.timeout)
        self._sock.settimeout(self.timeout)

    def close(self) -> None:
        if self._sock is not None:
            self._sock.close()
            self._sock = None

    def _cmd(self, line: str) -> str:
        if self._sock is None:
            raise ConnectionError("bridge not connected")
        self._sock.sendall((line + "\n").encode())
        buf = b""
        while not buf.endswith(b"\n"):
            chunk = self._sock.recv(4096)
            if not chunk:
                break
            buf += chunk
        return buf.decode().strip()

    def ping(self) -> bool:
        return self._cmd("PING") == "PONG"

    def get_map(self) -> int:
        return int(self._cmd("GET map").split()[1])

    def get_inventory(self) -> List[int]:
        parts = self._cmd("GET inventory").split()
        return [int(x) for x in parts[2:]]

    def has_item(self, item_id: int) -> bool:
        return self._cmd(f"GET has {item_id:x}") == "HAS 1"

    def get_vars(self) -> Tuple[int, int, int]:
        parts = self._cmd("GET vars").split()
        return int(parts[1]), int(parts[2]), int(parts[3])

    def get_flag(self, iact_id: int) -> bool:
        return self._cmd(f"GET flag {iact_id:x}") == "FLAG 1"

    def give(self, item_id: int) -> bool:
        return self._cmd(f"GIVE {item_id:x}") == "OK"

    def take(self, item_id: int) -> bool:
        return self._cmd(f"TAKE {item_id:x}") == "OK"

    def unlock_planet(self, start_item: int) -> bool:
        return self._cmd(f"UNLOCK {start_item:x}") == "OK"

    def get_planets(self) -> int:
        return int(self._cmd("GET planets").split()[1])

    def add_xp(self, amount: int) -> bool:
        return self._cmd(f"ADDXP {amount:x}") == "OK"

    def get_xp(self) -> int:
        return int(self._cmd("GET xp").split()[1])

    def _dump(self, request: str) -> list:
        if self._sock is None:
            raise ConnectionError("bridge not connected")
        self._sock.sendall((request + "\n").encode())
        buf = b""
        lines = []
        while True:
            while b"\n" in buf:
                raw, buf = buf.split(b"\n", 1)
                text = raw.decode("utf-8", errors="replace")
                if text == "END":
                    return lines
                if text.startswith("ERR"):
                    raise RuntimeError(f"bridge returned error for {request!r} (old engine build?)")
                lines.append(text)
            chunk = self._sock.recv(65536)
            if not chunk:
                return lines
            buf += chunk

    def dump_zones(self) -> dict:
        zones = {}
        for line in self._dump("DUMP zones"):
            if line.startswith("ZONE "):
                _,zid, rest = line.split(" ", 2)
                zones[int(zid)] = int(rest.split("=")[1])
        return zones

    def dump_scripts(self, map_id: int) -> list:
        scripts = []
        current = None
        for line in self._dump(f"DUMP scripts {map_id:x}"):
            if line.startswith("IACT "):
                current = {"triggers": [], "commands": []}
                scripts.append(current)
            elif line.startswith("TRIG ") and current is not None:
                parts = line.split()
                current["triggers"].append({"name": parts[1], "args": [int(a, 16) for a in parts[2:]]})
            elif line.startswith("CMD ") and current is not None:
                parts = line.split()
                current["commands"].append({"name": parts[1], "args": [int(a, 16) for a in parts[2:]]})
            elif line.startswith("STR ") and current is not None and current["commands"]:
                current["commands"][-1]["text"] = line[5:-1]
        return scripts

    def dump_names(self) -> dict:
        names = {}
        for line in self._dump("DUMP names"):
            if line.startswith("NAME "):
                _, id_hex, name = line.split(" ", 2)
                names[int(id_hex, 16)] = name
        return names
