"""
Discovery Service — UDP 广播局域网设备发现
===========================================
通过 UDP 广播 HELLO 消息发现局域网内其他 sync 节点。
"""

import asyncio
import json
import socket
import struct
import logging
import platform
from typing import Callable

log = logging.getLogger("discovery")

BROADCAST_ADDR = "255.255.255.255"
# Alternative: use multicast (239.255.0.1) for more controlled discovery


def _get_local_ips() -> list[str]:
    """Return all non-loopback IPv4 addresses on this machine."""
    ips = []
    try:
        hostname = socket.gethostname()
        for ip in socket.gethostbyname_ex(hostname)[2]:
            if ip != "127.0.0.1" and not ip.startswith("127."):
                ips.append(ip)
    except Exception:
        pass
    return ips if ips else ["127.0.0.1"]


def _get_broadcast_addrs() -> list[str]:
    """Return broadcast addresses for each active network interface.

    Best-effort: tries to read netmask per interface via OS-specific methods.
    Falls back to 255.255.255.255 (limited broadcast) for any interface we can't resolve.
    """
    broadcast_addrs: list[str] = []
    system = platform.system()

    if system == "Windows":
        try:
            import ctypes
            import ctypes.wintypes

            # GetAdaptersInfo from iphlpapi
            MAX_ADAPTER_NAME_LENGTH = 256
            MAX_ADAPTER_DESCRIPTION_LENGTH = 128
            MAX_ADAPTER_ADDRESS_LENGTH = 8

            class IP_ADDR_STRING(ctypes.Structure):
                pass

            IP_ADDR_STRING._fields_ = [
                ("Next", ctypes.POINTER(IP_ADDR_STRING)),
                ("IpAddress", ctypes.c_char * 16),
                ("IpMask", ctypes.c_char * 16),
                ("Context", ctypes.wintypes.DWORD),
            ]

            class IP_ADAPTER_INFO(ctypes.Structure):
                pass

            IP_ADAPTER_INFO._fields_ = [
                ("Next", ctypes.POINTER(IP_ADAPTER_INFO)),
                ("ComboIndex", ctypes.wintypes.DWORD),
                ("AdapterName", ctypes.c_char * (MAX_ADAPTER_NAME_LENGTH + 4)),
                ("Description", ctypes.c_char * (MAX_ADAPTER_DESCRIPTION_LENGTH + 4)),
                ("AddressLength", ctypes.c_uint),
                ("Address", ctypes.c_ubyte * MAX_ADAPTER_ADDRESS_LENGTH),
                ("Index", ctypes.wintypes.DWORD),
                ("Type", ctypes.c_uint),
                ("DhcpEnabled", ctypes.c_uint),
                ("CurrentIpAddress", ctypes.POINTER(IP_ADDR_STRING)),
                ("IpAddressList", IP_ADDR_STRING),
                ("GatewayList", IP_ADDR_STRING),
                ("DhcpServer", IP_ADDR_STRING),
                ("HaveWins", ctypes.wintypes.BOOL),
                ("PrimaryWinsServer", IP_ADDR_STRING),
                ("SecondaryWinsServer", IP_ADDR_STRING),
                ("LeaseObtained", ctypes.wintypes.DWORD),
                ("LeaseExpires", ctypes.wintypes.DWORD),
            ]

            buf_len = ctypes.wintypes.DWORD(0)
            ctypes.windll.iphlpapi.GetAdaptersInfo(None, ctypes.byref(buf_len))
            buf = ctypes.create_string_buffer(buf_len.value)
            ret = ctypes.windll.iphlpapi.GetAdaptersInfo(buf, ctypes.byref(buf_len))

            if ret == 0:
                adapter = ctypes.cast(buf, ctypes.POINTER(IP_ADAPTER_INFO))
                while adapter:
                    addr_entry = adapter.contents.IpAddressList
                    while True:
                        ip_str = addr_entry.IpAddress.decode("ascii", errors="ignore").strip("\x00")
                        mask_str = addr_entry.IpMask.decode("ascii", errors="ignore").strip("\x00")
                        if ip_str and ip_str != "0.0.0.0" and not ip_str.startswith("127."):
                            try:
                                # Compute broadcast: ip | ~mask
                                ip_parts = [int(x) for x in ip_str.split(".")]
                                mask_parts = [int(x) for x in mask_str.split(".")]
                                bcast_parts = [
                                    (ip_parts[i] & mask_parts[i]) | (255 ^ mask_parts[i])
                                    for i in range(4)
                                ]
                                bcast = ".".join(str(p) for p in bcast_parts)
                                if bcast not in broadcast_addrs:
                                    broadcast_addrs.append(bcast)
                            except Exception:
                                pass
                        if addr_entry.Next:
                            addr_entry = addr_entry.Next.contents
                        else:
                            break
                    adapter = adapter.contents.Next
        except Exception:
            pass

    # Fallback: use 255.255.255.255 for each local IP
    if not broadcast_addrs:
        broadcast_addrs.append(BROADCAST_ADDR)

    return broadcast_addrs


class DiscoveryService:
    """UDP-based LAN peer discovery."""

    def __init__(
        self,
        port: int,
        discovery_port: int = 9999,
        on_peer_found: Callable[[str, int, str], None] | None = None,
        on_peer_lost: Callable[[str, int], None] | None = None,
        host_ip: str | None = None,
    ):
        self.port = port
        self.discovery_port = discovery_port
        self.on_peer_found = on_peer_found
        self.on_peer_lost = on_peer_lost
        self.host_ip = host_ip or _get_local_ips()[0]

        self._known_peers: dict[str, float] = {}  # ip:port -> last_seen
        self._running = False
        self._transport: asyncio.DatagramTransport | None = None
        self._broadcast_addrs: list[str] = []

    async def start(self):
        """Start broadcasting and listening for peers."""
        self._running = True

        loop = asyncio.get_event_loop()

        # Resolve broadcast addresses for each active interface
        self._broadcast_addrs = _get_broadcast_addrs()
        log.info(f"Broadcast targets: {self._broadcast_addrs}")

        # Create UDP listener (0.0.0.0 = all interfaces, for receiving)
        self._transport, _ = await loop.create_datagram_endpoint(
            lambda: _DiscoveryProtocol(self),
            local_addr=("0.0.0.0", self.discovery_port),
            allow_broadcast=True,
        )

        # Start broadcast task
        asyncio.ensure_future(self._broadcast_loop())

        # Start cleanup task (remove stale peers)
        asyncio.ensure_future(self._cleanup_loop())

        log.info(f"Discovery listening on UDP:{self.discovery_port}")

    async def stop(self):
        """Stop discovery."""
        self._running = False
        if self._transport:
            self._transport.close()

    async def _broadcast_loop(self):
        """Periodically broadcast HELLO on every active network interface.

        Each interface gets its own raw socket bound to its local IP with
        SO_BROADCAST set, ensuring the packet leaves via the correct NIC.
        The asyncio transport (0.0.0.0) handles receiving only.
        """
        hostname = socket.gethostname()
        local_ips = _get_local_ips()
        loop = asyncio.get_event_loop()

        while self._running:
            msg = json.dumps({
                "type": "hello",
                "hostname": hostname,
                "port": self.port,
            }).encode()

            # Broadcast on each interface explicitly
            for local_ip in local_ips:
                for bcast_addr in self._broadcast_addrs:
                    # Skip 255.255.255.255 if we have a more specific subnet broadcast,
                    # but only if the IP is not 255.255.255.255
                    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
                    # Allow address reuse so multiple sockets can coexist
                    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                    try:
                        sock.bind((local_ip, 0))  # bind to local IP, OS picks port
                        await loop.sock_sendto(sock, msg, (bcast_addr, self.discovery_port))
                    except (OSError, socket.error):
                        pass
                    finally:
                        sock.close()

            # Also send via the asyncio transport as a fallback
            try:
                self._transport.sendto(msg, (BROADCAST_ADDR, self.discovery_port))
            except Exception:
                pass

            await asyncio.sleep(5.0)

    async def _cleanup_loop(self):
        """Remove peers not seen for 15 seconds."""
        while self._running:
            await asyncio.sleep(5.0)
            now = asyncio.get_event_loop().time()
            dead = []
            for key, last_seen in self._known_peers.items():
                if now - last_seen > 15.0:
                    dead.append(key)
            for key in dead:
                self._known_peers.pop(key, None)
                ip, port = key.rsplit(":", 1)
                if self.on_peer_lost:
                    self.on_peer_lost(ip, int(port))

    def handle_message(self, data: bytes, addr: tuple):
        """Process an incoming discovery message."""
        try:
            msg = json.loads(data.decode())
        except (json.JSONDecodeError, UnicodeDecodeError):
            return

        if msg.get("type") != "hello":
            return

        ip = addr[0]
        port = msg.get("port", 0)
        hostname = msg.get("hostname", "?")

        # Skip self
        if port == self.port:
            # Check if it's from our own IP
            try:
                local_ips = socket.gethostbyname_ex(socket.gethostname())[2]
                if ip in local_ips or ip == "127.0.0.1":
                    return
            except Exception:
                pass

        key = f"{ip}:{port}"
        is_new = key not in self._known_peers
        self._known_peers[key] = asyncio.get_event_loop().time()

        if is_new and self.on_peer_found:
            self.on_peer_found(ip, port, hostname)


class _DiscoveryProtocol(asyncio.DatagramProtocol):
    """Internal protocol handler for UDP discovery."""

    def __init__(self, service: DiscoveryService):
        self.service = service

    def datagram_received(self, data: bytes, addr: tuple):
        self.service.handle_message(data, addr)

    def connection_lost(self, exc):
        pass
