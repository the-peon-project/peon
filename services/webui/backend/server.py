"""
PEON Dashboard - Backend Server
A modular FastAPI application for managing game servers.
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query, HTTPException
from fastapi.responses import FileResponse
from starlette.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import aiohttp
import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Optional

# Core imports (absolute)
from core.config import setup_logging, CORS_ORIGINS, SYNC_INTERVAL, CHAT_MESSAGE_RATE_LIMIT
from core.database import init_db, get_db, dict_from_row
from core.security import decode_token
from core.websocket import chat_manager, Scope
from core.orchestrator_url import resolve_orchestrator_url, resolve_orchestrator_url_candidates
from core.rate_limit import chat_rate_limited
from services.test_seed import ensure_test_users
from services.game_logos import resolve_logo_path
from services.features import FeatureService
from services.chat import ChatService

# Routes
from routes import api_router

# Setup logging to stdout
setup_logging()
logger = logging.getLogger(__name__)

# Background sync task
async def sync_orchestrator_servers():
    """Background task to sync server states from all orchestrators.

    Failures are always logged (non-200 responses included) so a dead or
    misconfigured orchestrator is visible instead of silently ignored.
    """
    while True:
        try:
            await asyncio.sleep(SYNC_INTERVAL)

            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM orchestrators WHERE is_active = 1")
            orchestrators = cursor.fetchall()
            conn.close()

            async with aiohttp.ClientSession() as session:
                for orch in orchestrators:
                    # Resolve the display name up front so the error handler
                    # below can never reference an unbound variable.
                    try:
                        orch_dict_row = dict_from_row(orch)
                        orch_name = orch_dict_row['name'] if orch_dict_row else 'unknown'
                    except Exception:
                        orch_name = getattr(orch, 'id', 'unknown')
                    try:
                        orch_dict = dict_from_row(orch) or {}
                        headers = {"X-Api-Key": orch_dict['api_key']}
                        last_error = None
                        synced = False

                        for base_url in resolve_orchestrator_url_candidates(orch_dict['base_url']):
                            url = f"{base_url}/api/v1/servers"

                            try:
                                async with session.get(url, headers=headers, timeout=30) as response:
                                    if response.status != 200:
                                        # Non-200: log it instead of failing silently.
                                        try:
                                            detail = (await response.text())[:200]
                                        except Exception:
                                            detail = ''
                                        logger.warning(
                                            "Sync: orchestrator %s returned HTTP %s from %s: %s",
                                            orch_dict['name'], response.status, base_url, detail
                                        )
                                        last_error = f"HTTP {response.status} from {base_url}"
                                        continue

                                    servers = await response.json()

                                    conn = get_db()
                                    cursor = conn.cursor()

                                    # Clear old cache
                                    cursor.execute("DELETE FROM cached_servers WHERE orchestrator_id = ?",
                                                 (orch_dict['id'],))

                                    # Insert new cache
                                    for server in servers:
                                        server_id = f"{orch_dict['id']}_{server.get('game_uid', '')}_{server.get('servername', '')}"
                                        cursor.execute(
                                            "INSERT INTO cached_servers (id, orchestrator_id, server_data, synced_at) VALUES (?, ?, ?, ?)",
                                            (server_id, orch_dict['id'], json.dumps(server), datetime.now(timezone.utc).isoformat())
                                        )

                                    cursor.execute(
                                        "UPDATE orchestrators SET last_synced = ? WHERE id = ?",
                                        (datetime.now(timezone.utc).isoformat(), orch_dict['id'])
                                    )

                                    conn.commit()
                                    conn.close()

                                    logger.info(f"Synced {len(servers)} servers from {orch_dict['name']}")
                                    synced = True
                                    break
                            except (asyncio.TimeoutError, aiohttp.ClientError) as exc:
                                last_error = exc
                                continue

                        if not synced and last_error is not None:
                            logger.warning(
                                "Sync: could not sync orchestrator %s: %s",
                                orch_dict['name'], last_error
                            )
                    except Exception as e:
                        logger.error(f"Failed to sync orchestrator {orch_name}: {e}")
        except Exception as e:
            logger.error(f"Error in sync task: {e}")

# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    init_db()
    ensure_test_users()
    logger.info("Database initialized")

    # Start background sync task
    task = asyncio.create_task(sync_orchestrator_servers())
    logger.info("Background sync task started")

    yield

    # Shutdown
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    logger.info("Background sync task stopped")

# Create the main app
app = FastAPI(
    title="PEON Dashboard API",
    description="API for managing game servers via PEON orchestrators",
    version="1.0.0",
    lifespan=lifespan
)

# Include API routes
app.include_router(api_router)

_LOGO_MEDIA_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
    ".gif": "image/gif",
}


@app.get("/game-logos/{logo_name:path}", include_in_schema=False)
async def get_game_logo(logo_name: str):
    """Serve game logos with automatic format/source resolution.

    Resolution may hydrate the logo cache with a synchronous network
    download (GitHub raw); it runs in a worker thread so the event loop
    is never blocked.
    """
    if "/" in logo_name or ".." in logo_name:
        raise HTTPException(status_code=400, detail="Invalid logo path")

    if "." in logo_name:
        game_uid, requested_ext = logo_name.rsplit(".", 1)
    else:
        game_uid, requested_ext = logo_name, None

    logo_path = await asyncio.to_thread(resolve_logo_path, game_uid, requested_ext)
    if not logo_path:
        raise HTTPException(status_code=404, detail="Logo not found")

    return FileResponse(
        path=str(logo_path),
        media_type=_LOGO_MEDIA_TYPES.get(logo_path.suffix.lower(), "application/octet-stream"),
    )


# ---------------------------------------------------------------------------
# WebSocket endpoint for real-time chat (global + group channels)
# ---------------------------------------------------------------------------

def _user_group_ids(user_id: str) -> list:
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT group_id FROM group_members WHERE user_id = ?", (user_id,))
    groups = [row[0] for row in cursor.fetchall()]
    conn.close()
    return groups


def _refresh_ban_status(user_id: str) -> Optional[dict]:
    """Re-read the user row so a fresh chat ban takes effect without a reconnect."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    return dict_from_row(user) if user else None


@app.websocket("/api/ws/chat")
async def websocket_chat(
    websocket: WebSocket,
    token: str = Query(...),
    group: Optional[str] = Query(None),
):
    """WebSocket endpoint for real-time chat.

    Channel scoping:
      - no `group` param      -> global channel
      - `group` param (id or name) -> that friend group's channel
    Global channel writes are gated server-side: the ban flag is
    re-checked from the database on every message, writes are rate
    limited, and group writes require verified membership.
    """
    # Validate token
    try:
        payload = decode_token(token)
        user_id = payload.get("sub")
        if not user_id:
            await websocket.close(code=4001, reason="Invalid token")
            return

        # Get user info
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user_row = cursor.fetchone()
        conn.close()

        if not user_row:
            await websocket.close(code=4001, reason="User not found")
            return

        user = dict_from_row(user_row)
        if not user:
            await websocket.close(code=4001, reason="User not found")
            return

        if user.get('is_chat_banned'):
            await websocket.close(code=4003, reason="Banned from chat")
            return
    except HTTPException as e:
        await websocket.close(code=4001, reason=str(e.detail))
        return
    except Exception as e:
        logger.error(f"WebSocket auth error: {e}")
        await websocket.close(code=4001, reason="Invalid token")
        return

    is_admin = user['role'] == 'admin'

    # Resolve the requested channel (history channel). The param may be a
    # group id or a group name; non-members are rejected server-side.
    history_group_id = None
    if group:
        history_group_id = ChatService.get_group_id_by_name(group) or group
        if not is_admin and not ChatService.is_group_member(user_id, history_group_id):
            await websocket.close(code=4003, reason="Not a member of that group")
            return

    if not FeatureService.is_enabled('chat'):
        await websocket.close(code=4003, reason="Chat is disabled")
        return

    # Register this socket for the global channel plus every group the
    # user belongs to (admins observe all channels).
    scopes = set()
    for gid in _user_group_ids(user_id):
        scopes.add(chat_manager.group_scope(gid))
    first_socket = await chat_manager.connect(websocket, user_id, scopes=scopes, is_admin=is_admin)

    # Broadcast user online (only when this is the user's first live socket)
    if first_socket:
        await chat_manager.broadcast({
            "type": "user_online",
            "user": {"id": user_id, "username": user['username']}
        })

    try:
        # Send chat history for the requested channel on connect
        messages = ChatService.get_recent_messages(50, history_group_id)
        await websocket.send_json({
            "type": "chat_history",
            "channel": {"group_id": history_group_id},
            "messages": messages
        })

        # Listen for incoming messages
        while True:
            data = await websocket.receive_json()

            if data.get("type") != "chat_message":
                continue

            message = str(data.get("message", "")).strip()
            if not message or len(message) > 1000:
                continue

            # Re-check the ban on every message (a fresh ban applies
            # immediately without waiting for a reconnect).
            current = _refresh_ban_status(user_id)
            if current is None:
                await websocket.close(code=4001, reason="User deleted")
                return
            if current.get('is_chat_banned'):
                await websocket.send_json({"type": "error", "message": "You are banned from chat"})
                await websocket.close(code=4003, reason="Banned from chat")
                return

            # Gate channel writes server-side
            target_group_id = data.get("group_id") or None
            if target_group_id:
                if not is_admin and not ChatService.is_group_member(user_id, target_group_id):
                    await websocket.send_json({"type": "error", "message": "Not a member of that group"})
                    continue
            else:
                target_group_id = None  # explicit global write

            # Rate limiting
            if chat_rate_limited(user_id, CHAT_MESSAGE_RATE_LIMIT):
                await websocket.send_json({"type": "error", "message": "Slow down - message rate limit"})
                continue

            # Save to database
            created = ChatService.create_message(user_id, message, target_group_id)
            created['username'] = user['username']

            # Broadcast to the matching channel (admins see all)
            scope = chat_manager.group_scope(target_group_id) if target_group_id else None
            await chat_manager.broadcast({
                "type": "chat_message",
                "message": created
            }, scope=scope)

    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        was_last = chat_manager.disconnect(websocket, user_id)
        # Broadcast user offline only when the last socket of the user closed
        if was_last:
            try:
                await chat_manager.broadcast({
                    "type": "user_offline",
                    "user_id": user_id
                })
            except Exception:
                pass

# CORS middleware: explicit origins only (see core.config), credentials allowed
# for the same-origin / listed deployments.
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
