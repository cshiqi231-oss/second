#!/usr/bin/env python3
"""
LAN File Sync Server — 局域网文件实时同步服务
==============================================
基于 aiohttp + WebSocket + UDP 发现，实现文件夹近实时同步。
启动后自动：
  1. 监听指定目录的文件变更（watchdog）
  2. 通过 UDP 广播发现局域网内其他节点
  3. 通过 WebSocket 实时同步文件到已连接节点
  4. 提供 Web 管理面板（http://{host}:{port}）
"""

import asyncio
import json
import os
import socket
import struct
import time
import base64
import hashlib
import logging
import argparse
from pathlib import Path
from datetime import datetime

import aiohttp
from aiohttp import web, WSMsgType

from file_watcher import FileWatcher
from discovery import DiscoveryService

# ─── Configuration ────────────────────────────────────────────────
DEFAULT_PORT = 9876
DISCOVERY_PORT = 9999
DISCOVERY_INTERVAL = 5.0  # seconds between broadcasts
SYNC_DIR = Path(__file__).parent.resolve()
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB max per file for inline transfer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("sync")


# ─── Sync Server ──────────────────────────────────────────────────

class SyncServer:
    """Main sync server: WebSocket hub + HTTP API + file watcher integration."""

    def __init__(self, sync_dir: Path, port: int = DEFAULT_PORT):
        self.sync_dir = sync_dir.resolve()
        self.port = port
        self.host = self._get_lan_ip()

        # Connected peers: {peer_id: {"ws": WebSocketResponse, "ip": str, "port": int}}
        self.peers: dict[str, dict] = {}
        self.peer_meta: dict[str, dict] = {}  # extra info from discovery

        # File watcher
        self.watcher = FileWatcher(
            watch_dir=self.sync_dir,
            on_change=self._on_local_file_change,
            ignore_patterns=[".sync_temp", "__pycache__", ".git", "node_modules"],
        )

        # Discovery
        self.discovery = DiscoveryService(
            port=self.port,
            discovery_port=DISCOVERY_PORT,
            on_peer_found=self._on_peer_discovered,
            on_peer_lost=self._on_peer_lost,
            host_ip=self.host,
        )

        # Sync log history for UI
        self.sync_log: list[dict] = []
        self._max_log = 200

        # aiohttp app
        self.app = web.Application()
        self._setup_routes()

        # Running flag
        self._running = False
        self._loop: asyncio.AbstractEventLoop | None = None

    # ── network utils ───────────────────────────────────────────

    @staticmethod
    def _get_lan_ip() -> str:
        """Get the LAN IP address of this machine."""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"

    # ── routing ──────────────────────────────────────────────────

    def _setup_routes(self):
        self.app.router.add_get("/", self._serve_ui)
        self.app.router.add_get("/ws", self._ws_handler)
        self.app.router.add_get("/api/status", self._api_status)
        self.app.router.add_post("/api/connect", self._api_connect)
        self.app.router.add_post("/api/disconnect", self._api_disconnect)
        self.app.router.add_get("/api/peers", self._api_peers)
        self.app.router.add_get("/api/log", self._api_log)
        self.app.router.add_post("/api/watcher/start", self._api_watcher_start)
        self.app.router.add_post("/api/watcher/stop", self._api_watcher_stop)
        # Serve web_ui static files
        ui_dir = self.sync_dir / "web_ui"
        if ui_dir.exists():
            self.app.router.add_static("/static/", path=ui_dir, name="static")

    # ── Web UI ────────────────────────────────────────────────────

    async def _serve_ui(self, request: web.Request) -> web.Response:
        """Serve the main control panel HTML."""
        ui_file = self.sync_dir / "web_ui" / "index.html"
        if ui_file.exists():
            return web.FileResponse(ui_file)
        return web.Response(text="UI not found", status=404)

    # ── WebSocket handler ─────────────────────────────────────────

    async def _ws_handler(self, request: web.Request) -> web.WebSocketResponse:
        """Handle peer WebSocket connections."""
        ws = web.WebSocketResponse(max_msg_size=MAX_FILE_SIZE + 1024, heartbeat=30.0)
        await ws.prepare(request)

        peer_ip = request.remote
        peer_id = f"{peer_ip}:{request.headers.get('X-Sync-Port', '?')}"

        self.peers[peer_id] = {"ws": ws, "ip": peer_ip}
        self._add_log("info", f"Peer connected: {peer_id}")

        try:
            async for msg in ws:
                if msg.type == WSMsgType.TEXT:
                    await self._handle_ws_message(peer_id, msg.data)
                elif msg.type == WSMsgType.BINARY:
                    await self._handle_ws_binary(peer_id, msg.data)
                elif msg.type == WSMsgType.ERROR:
                    log.error(f"WS error from {peer_id}: {ws.exception()}")
        finally:
            self.peers.pop(peer_id, None)
            self._add_log("info", f"Peer disconnected: {peer_id}")

        return ws

    async def _handle_ws_message(self, peer_id: str, data: str):
        """Process incoming WebSocket text messages (commands + small file data)."""
        try:
            msg = json.loads(data)
        except json.JSONDecodeError:
            return

        msg_type = msg.get("type")

        if msg_type == "hello":
            # Peer introducing itself
            self.peer_meta[peer_id] = {
                "hostname": msg.get("hostname", "?"),
                "port": msg.get("port", 0),
            }
            self._add_log("info", f"Peer handshake: {msg.get('hostname', peer_id)}")

        elif msg_type == "file_created":
            await self._receive_file(peer_id, msg)

        elif msg_type == "file_modified":
            await self._receive_file(peer_id, msg)

        elif msg_type == "file_deleted":
            rel_path = msg.get("path", "")
            target = self.sync_dir / rel_path
            if target.exists():
                target.unlink()
                self._add_log("sync", f"Deleted: {rel_path} (from {peer_id})")

        elif msg_type == "dir_created":
            rel_path = msg.get("path", "")
            target = self.sync_dir / rel_path
            target.mkdir(parents=True, exist_ok=True)
            self._add_log("sync", f"Dir created: {rel_path} (from {peer_id})")

        elif msg_type == "dir_deleted":
            rel_path = msg.get("path", "")
            target = self.sync_dir / rel_path
            if target.exists() and target.is_dir():
                try:
                    target.rmdir()  # only removes empty dirs
                except OSError:
                    import shutil
                    shutil.rmtree(target, ignore_errors=True)
                self._add_log("sync", f"Dir deleted: {rel_path} (from {peer_id})")

    async def _handle_ws_binary(self, peer_id: str, data: bytes):
        """Handle large file binary transfer."""
        # Binary messages are prefixed with JSON header + \n
        try:
            header_end = data.index(b"\n")
            header = json.loads(data[:header_end].decode())
            file_data = data[header_end + 1:]
            rel_path = header.get("path", "")
            target = self.sync_dir / rel_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(file_data)
            self._add_log("sync", f"Received (binary): {rel_path} ({len(file_data)} bytes)")
        except Exception as e:
            log.error(f"Binary receive error: {e}")

    async def _receive_file(self, peer_id: str, msg: dict):
        """Receive a file via embedded base64 data."""
        rel_path = msg.get("path", "")
        data_b64 = msg.get("data", "")
        if not rel_path or not data_b64:
            return

        try:
            file_data = base64.b64decode(data_b64)
        except Exception:
            return

        target = self.sync_dir / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(file_data)
        self._add_log("sync", f"Received: {rel_path} ({len(file_data)} bytes) from {peer_id}")

    # ── File change handler (called by FileWatcher) ────────────────

    def _on_local_file_change(self, event_type: str, file_path: str, is_directory: bool = False):
        """Called by watchdog when a local file or directory changes."""
        try:
            rel_path = Path(file_path).relative_to(self.sync_dir).as_posix()
        except ValueError:
            return

        # Skip ignored patterns
        if any(p in rel_path for p in [".sync_temp", "__pycache__", ".git", "node_modules"]):
            return

        # ── Directory events ──────────────────────────────────
        if is_directory:
            if event_type == "deleted":
                self._broadcast_sync({"type": "dir_deleted", "path": rel_path})
                self._add_log("local", f"Dir deleted: {rel_path}")
            elif event_type == "created":
                self._broadcast_sync({"type": "dir_created", "path": rel_path})
                self._add_log("local", f"Dir created: {rel_path}")
            return

        # ── File events ───────────────────────────────────────
        if event_type == "deleted":
            self._broadcast_sync({"type": "file_deleted", "path": rel_path})
            self._add_log("local", f"Deleted: {rel_path}")
            return

        full_path = self.sync_dir / rel_path
        if not full_path.exists():
            return

        try:
            file_data = full_path.read_bytes()
        except (OSError, PermissionError):
            return

        if len(file_data) > MAX_FILE_SIZE:
            log.warning(f"File too large for sync: {rel_path} ({len(file_data)} bytes)")
            return

        sync_type = "file_created" if event_type == "created" else "file_modified"
        payload = {
            "type": sync_type,
            "path": rel_path,
            "size": len(file_data),
            "hash": hashlib.sha256(file_data).hexdigest()[:16],
        }

        if len(file_data) < 256 * 1024:
            # Small file: embed in JSON
            payload["data"] = base64.b64encode(file_data).decode()
            self._broadcast_sync(payload)
        else:
            # Large file: send as binary
            self._broadcast_sync_binary(rel_path, file_data)
            self._add_log("local", f"Modified (binary): {rel_path} ({len(file_data)} bytes)")
            return

        self._add_log("local", f"{'Created' if event_type == 'created' else 'Modified'}: {rel_path} ({len(file_data)} bytes)")

    # ── Broadcast helpers ─────────────────────────────────────────

    def _broadcast_sync(self, payload: dict):
        """Send JSON payload to all connected peers (thread-safe)."""
        if self._loop and self._loop.is_running():
            asyncio.run_coroutine_threadsafe(self._async_broadcast(payload), self._loop)
        else:
            asyncio.ensure_future(self._async_broadcast(payload))

    def _broadcast_sync_binary(self, rel_path: str, file_data: bytes):
        """Send file as binary WebSocket message (thread-safe)."""
        header = json.dumps({"type": "file_data", "path": rel_path}).encode()
        message = header + b"\n" + file_data
        if self._loop and self._loop.is_running():
            asyncio.run_coroutine_threadsafe(self._async_broadcast_binary(message), self._loop)
        else:
            asyncio.ensure_future(self._async_broadcast_binary(message))

    async def _async_broadcast(self, payload: dict):
        text = json.dumps(payload)
        dead = []
        for peer_id, info in self.peers.items():
            ws = info.get("ws")
            if ws and not ws.closed:
                try:
                    await ws.send_str(text)
                except Exception:
                    dead.append(peer_id)
            else:
                dead.append(peer_id)
        for pid in dead:
            self.peers.pop(pid, None)

    async def _async_broadcast_binary(self, data: bytes):
        dead = []
        for peer_id, info in self.peers.items():
            ws = info.get("ws")
            if ws and not ws.closed:
                try:
                    await ws.send_bytes(data)
                except Exception:
                    dead.append(peer_id)
            else:
                dead.append(peer_id)
        for pid in dead:
            self.peers.pop(pid, None)

    # ── Discovery callbacks ────────────────────────────────────────

    def _on_peer_discovered(self, ip: str, port: int, hostname: str):
        """Called when a new peer is discovered via UDP."""
        peer_id = f"{ip}:{port}"
        if peer_id in self.peers:
            return
        self.peer_meta[peer_id] = {"hostname": hostname, "port": port, "ip": ip}
        self._add_log("discovery", f"Found peer: {hostname} ({ip}:{port})")
        # Auto-connect
        asyncio.ensure_future(self._connect_to_peer(ip, port))

    def _on_peer_lost(self, ip: str, port: int):
        """Called when a peer is no longer broadcasting.

        Only removes discovery metadata — does NOT kill the WebSocket
        connection. The WS has its own close detection via the reader task.
        """
        peer_id = f"{ip}:{port}"
        self.peer_meta.pop(peer_id, None)
        # Only remove from peers if the WS is actually already dead
        if peer_id in self.peers:
            ws = self.peers[peer_id].get("ws")
            if ws and ws.closed:
                self.peers.pop(peer_id, None)
        self._add_log("discovery", f"Peer lost (UDP): {ip}:{port}")

    # ── Peer connection management ────────────────────────────────

    async def _connect_to_peer(self, ip: str, port: int):
        """Establish WebSocket connection to a remote peer."""
        peer_id = f"{ip}:{port}"
        if peer_id in self.peers:
            return

        try:
            session = aiohttp.ClientSession()
            ws = await session.ws_connect(
                f"http://{ip}:{port}/ws",
                headers={"X-Sync-Port": str(self.port)},
            )
            self.peers[peer_id] = {"ws": ws, "ip": ip, "port": port, "session": session}
            # Send hello
            await ws.send_str(json.dumps({
                "type": "hello",
                "hostname": socket.gethostname(),
                "port": self.port,
            }))
            self._add_log("info", f"Connected to peer: {ip}:{port}")
            # Start receiving in background
            asyncio.ensure_future(self._peer_reader(peer_id, ws))
        except Exception as e:
            log.debug(f"Could not connect to {ip}:{port}: {e}")

    async def _peer_reader(self, peer_id: str, ws):
        """Read messages from a peer WebSocket. Runs heartbeat in parallel."""
        heartbeat_task = asyncio.ensure_future(self._peer_heartbeat(peer_id, ws))
        try:
            async for msg in ws:
                if msg.type == WSMsgType.TEXT:
                    await self._handle_ws_message(peer_id, msg.data)
                elif msg.type == WSMsgType.BINARY:
                    await self._handle_ws_binary(peer_id, msg.data)
                elif msg.type in (WSMsgType.CLOSED, WSMsgType.ERROR):
                    break
                elif msg.type == WSMsgType.PONG:
                    pass  # heartbeat response
        except Exception:
            pass
        finally:
            heartbeat_task.cancel()
            self.peers.pop(peer_id, None)
            self._add_log("info", f"Peer disconnected: {peer_id}")

    async def _peer_heartbeat(self, peer_id: str, ws):
        """Send ping every 30s to keep the WebSocket alive."""
        try:
            while not ws.closed:
                await asyncio.sleep(30)
                if not ws.closed:
                    await ws.ping()
        except Exception:
            pass

    # ── Logging ────────────────────────────────────────────────────

    def _add_log(self, category: str, message: str):
        entry = {"time": datetime.now().strftime("%H:%M:%S"), "cat": category, "msg": message}
        self.sync_log.append(entry)
        if len(self.sync_log) > self._max_log:
            self.sync_log = self.sync_log[-self._max_log:]
        log.info(f"[{category}] {message}")

    # ── HTTP API handlers ─────────────────────────────────────────

    async def _api_status(self, request: web.Request) -> web.Response:
        return web.json_response({
            "running": self._running,
            "watching": self.watcher.is_running(),
            "host": self.host,
            "port": self.port,
            "sync_dir": str(self.sync_dir),
            "peers_connected": len(self.peers),
            "peers_discovered": len(self.peer_meta),
            "hostname": socket.gethostname(),
        })

    async def _api_connect(self, request: web.Request) -> web.Response:
        try:
            data = await request.json()
            ip = data.get("ip", "").strip()
            port = int(data.get("port", DEFAULT_PORT))
            if not ip:
                return web.json_response({"ok": False, "error": "IP required"}, status=400)
            await self._connect_to_peer(ip, port)
            return web.json_response({"ok": True, "peer": f"{ip}:{port}"})
        except Exception as e:
            return web.json_response({"ok": False, "error": str(e)}, status=400)

    async def _api_disconnect(self, request: web.Request) -> web.Response:
        try:
            data = await request.json()
            peer_id = data.get("peer_id", "")
            info = self.peers.pop(peer_id, None)
            if info:
                ws = info.get("ws")
                if ws and not ws.closed:
                    await ws.close()
                session = info.get("session")
                if session:
                    await session.close()
                self._add_log("info", f"Manually disconnected: {peer_id}")
            return web.json_response({"ok": True})
        except Exception as e:
            return web.json_response({"ok": False, "error": str(e)}, status=400)

    async def _api_peers(self, request: web.Request) -> web.Response:
        peers_list = []
        for pid, info in {**self.peer_meta, **self.peers}.items():
            peers_list.append({
                "id": pid,
                "hostname": info.get("hostname", "?"),
                "ip": info.get("ip", pid.split(":")[0]),
                "port": info.get("port", 0),
                "connected": pid in self.peers,
            })
        return web.json_response({"peers": peers_list})

    async def _api_log(self, request: web.Request) -> web.Response:
        limit = int(request.query.get("limit", 100))
        return web.json_response({"log": self.sync_log[-limit:]})

    async def _api_watcher_start(self, request: web.Request) -> web.Response:
        self.watcher.start()
        self._add_log("info", "File watcher started")
        return web.json_response({"ok": True, "watching": True})

    async def _api_watcher_stop(self, request: web.Request) -> web.Response:
        self.watcher.stop()
        self._add_log("info", "File watcher stopped")
        return web.json_response({"ok": True, "watching": False})

    # ── Lifecycle ──────────────────────────────────────────────────

    async def start(self):
        """Start the sync server, file watcher, and discovery."""
        self._running = True
        self._add_log("info", f"Sync server starting on {self.host}:{self.port}")
        self._add_log("info", f"Watching: {self.sync_dir}")

        # Store event loop for cross-thread callbacks
        self._loop = asyncio.get_running_loop()

        # Start file watcher
        self.watcher.start()

        # Start UDP discovery
        await self.discovery.start()

        # Start aiohttp server
        runner = web.AppRunner(self.app)
        await runner.setup()
        site = web.TCPSite(runner, "0.0.0.0", self.port)
        await site.start()

        self._add_log("info", f"Web UI: http://{self.host}:{self.port}")
        self._add_log("info", f"API:    http://{self.host}:{self.port}/api/status")

        # Keep running
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            pass

    async def stop(self):
        """Graceful shutdown."""
        self._running = False
        self.watcher.stop()
        await self.discovery.stop()
        for info in self.peers.values():
            ws = info.get("ws")
            if ws and not ws.closed:
                await ws.close()
            session = info.get("session")
            if session:
                await session.close()
        self._add_log("info", "Sync server stopped")


# ─── CLI Entry Point ──────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="LAN File Sync Server")
    parser.add_argument("--dir", type=str, default=str(SYNC_DIR),
                        help="Directory to sync (default: current script directory)")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT,
                        help=f"Server port (default: {DEFAULT_PORT})")
    args = parser.parse_args()

    sync_dir = Path(args.dir).resolve()
    if not sync_dir.exists():
        sync_dir.mkdir(parents=True)

    server = SyncServer(sync_dir=sync_dir, port=args.port)

    try:
        asyncio.run(server.start())
    except KeyboardInterrupt:
        asyncio.run(server.stop())


if __name__ == "__main__":
    main()
