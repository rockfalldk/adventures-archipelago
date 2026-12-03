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

    def dump_names(self) -> dict:
        if self._sock is None:
            raise ConnectionError("bridge not connected")
        self._sock.sendall(b"DUMP names\n")
        buf = b""
        while not buf.endswith(b"END\n"):
            chunk = self._sock.recv(4096)
            if not chunk:
                break
            buf += chunk
        names = {}
        for line in buf.decode().strip().split("\n"):
            if line.startswith("NAME "):
                _, id_hex, name = line.split(" ", 2)
                names[int(id_hex, 16)] = name
        return names
