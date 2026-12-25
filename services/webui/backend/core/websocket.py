import logging
from typing import Dict, Optional, Set, Tuple
from fastapi import WebSocket

logger = logging.getLogger(__name__)

# A chat channel scope: None = global channel, ('group', <group_id>) = group channel.
Scope = Optional[Tuple[str, str]]


class ConnectionManager:
    """Manages WebSocket connections for real-time features.

    A user may hold several simultaneous sockets (multiple tabs/devices).
    Connections are tracked per-user as a *set* of sockets; disconnecting
    one socket only removes that socket, and online/offline state reflects
    the user's full set of live sockets.

    Each connection can be scoped to a chat channel:
      - scope None            -> the global channel
      - scope ('group', gid)  -> a friend-group channel
    Group-scoped broadcasts only reach connections registered for that
    group (plus admin connections, which observe every channel).
    """

    GLOBAL_SCOPE = None
    ADMIN_SCOPE = "__admin__"

    def __init__(self):
        # user_id -> set of live WebSockets
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        # id(websocket) -> set of scope keys this socket is registered for
        # (includes GLOBAL_SCOPE and/or ('group', gid); admins get ADMIN_SCOPE)
        self.connection_scopes: Dict[int, Set] = {}

    # -- scopes -----------------------------------------------------------

    @staticmethod
    def group_scope(group_id: str):
        return ("group", group_id)

    @staticmethod
    def _scope_matches(conn_scopes: Set, scope: Scope) -> bool:
        if ConnectionManager.ADMIN_SCOPE in conn_scopes:
            return True
        return scope in conn_scopes

    # -- connect / disconnect ----------------------------------------------

    async def connect(self, websocket: WebSocket, user_id: str,
                      scopes: Optional[Set] = None, is_admin: bool = False) -> bool:
        """Accept and track a new WebSocket connection.

        Returns True if this was the user's FIRST live socket (so callers
        can broadcast user_online exactly once), False otherwise.
        """
        await websocket.accept()
        scopes = {s for s in (scopes or set()) if s is not None}
        if is_admin:
            scopes.add(self.ADMIN_SCOPE)
        self.connection_scopes[id(websocket)] = scopes
        first = user_id not in self.active_connections
        self.active_connections.setdefault(user_id, set()).add(websocket)
        logger.info("WebSocket connected: user %s (scopes=%s, sockets=%d)",
                    user_id, sorted(repr(s) for s in scopes),
                    len(self.active_connections[user_id]))
        return first

    def disconnect(self, websocket: WebSocket, user_id: str) -> bool:
        """Remove this specific socket (not the user's other sockets).

        Returns True if this was the user's LAST socket (so callers can
        broadcast user_offline exactly once), False otherwise.
        """
        self.connection_scopes.pop(id(websocket), None)
        sockets = self.active_connections.get(user_id)
        if not sockets:
            return False
        sockets.discard(websocket)
        last = not sockets
        if last:
            self.active_connections.pop(user_id, None)
        logger.info("WebSocket disconnected: user %s (remaining=%d)",
                    user_id, len(self.active_connections.get(user_id, ())))
        return last

    def get_online_users(self) -> list:
        """Get list of currently connected user IDs (one or more live sockets)."""
        return [uid for uid, sockets in self.active_connections.items() if sockets]

    # -- fan-out ------------------------------------------------------------

    async def _send(self, websocket: WebSocket, message: dict) -> bool:
        try:
            await websocket.send_json(message)
            return True
        except Exception:
            return False

    def _prune(self, dead: Set[WebSocket]):
        for ws in dead:
            scopes = self.connection_scopes.get(id(ws))
            self.connection_scopes.pop(id(ws), None)
            for uid, sockets in list(self.active_connections.items()):
                if ws in sockets:
                    sockets.discard(ws)
                    if not sockets:
                        self.active_connections.pop(uid, None)

    async def broadcast(self, message: dict, scope: Scope = None):
        """Broadcast a message.

        scope=None -> every connection.
        scope=('group', gid) -> connections registered for that group,
        plus admin connections.
        """
        dead = set()
        for sockets in list(self.active_connections.values()):
            for ws in list(sockets):
                conn_scopes = self.connection_scopes.get(id(ws), set())
                if scope is not None and not self._scope_matches(conn_scopes, scope):
                    continue
                if not await self._send(ws, message):
                    dead.add(ws)
        self._prune(dead)

    async def send_personal(self, user_id: str, message: dict):
        """Send a message to all of a user's live sockets."""
        sockets = self.active_connections.get(user_id)
        if not sockets:
            return
        dead = set()
        for ws in list(sockets):
            if not await self._send(ws, message):
                dead.add(ws)
        self._prune(dead)

    async def broadcast_group(self, group_id: str, message: dict):
        """Group-scoped live push (members + admins)."""
        await self.broadcast(message, scope=self.group_scope(group_id))


# Global chat manager instance
chat_manager = ConnectionManager()
