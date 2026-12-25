"""
Server Console Streaming API
Real-time console log streaming for game servers.

Authorization:
  - Accessing a server's console requires an *effective per-server
    permission* (owner/manage/read) -- not just orchestrator-level access.
  - Client input (commands typed into the console) is only forwarded to
    the orchestrator when the user's effective permission is 'manage' or
    'owner'; read-only connections never forward input.
"""
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
import asyncio
import aiohttp
import logging
from typing import Optional

from core.security import get_current_user, decode_token
from core.orchestrator_url import resolve_orchestrator_url_candidates
from services.orchestrator import OrchestratorService
from services.user import UserService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/console")

# Cap how many log lines a single fetch may request (bounded streaming).
MAX_LOG_LINES = 1000
# Effective permissions that may send input to the server console.
CONSOLE_INPUT_PERMISSIONS = {'manage', 'owner'}


@router.get("/{orch_id}/{server_uid}/logs")
async def get_server_logs(
    orch_id: str,
    server_uid: str,
    lines: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Get server console logs (non-streaming)"""
    if not OrchestratorService.check_user_access(current_user['id'], orch_id, current_user['role']):
        raise HTTPException(status_code=403, detail="Access denied")

    # Per-server permission check: orchestrator-level access alone is not
    # enough to pull another user's private server logs.
    if OrchestratorService.effective_server_permission(
        current_user['id'], orch_id, server_uid, current_user['role']
    ) is None:
        raise HTTPException(status_code=403, detail="No access to this server")

    lines = max(1, min(int(lines), MAX_LOG_LINES))

    orch = OrchestratorService.get_by_id(orch_id)
    if not orch:
        raise HTTPException(status_code=404, detail="Orchestrator not found")

    try:
        timeout = aiohttp.ClientTimeout(total=30, connect=10, sock_read=20)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            headers = {"X-Api-Key": orch['api_key']}
            last_error = None
            for base_url in resolve_orchestrator_url_candidates(orch['base_url']):
                url = f"{base_url}/api/v1/server/logs/{server_uid}?lines={lines}&session_only=true"
                try:
                    async with session.get(url, headers=headers) as response:
                        if response.status == 200:
                            data = await response.json()
                            return {
                                "logs": data.get('logs', []),
                                "container_state": data.get('container_state'),
                                "session_only": data.get('session_only', True),
                                "server_uid": server_uid,
                                "lines": lines
                            }

                        detail = await response.text()
                        # Do not echo resolved/internal URLs (e.g. Docker
                        # hostnames) back to the client; log them server-side.
                        logger.warning(
                            "Console log fetch from %s returned HTTP %s for %s/%s",
                            base_url, response.status, orch_id, server_uid
                        )
                        last_error = HTTPException(
                            status_code=response.status,
                            detail=f"Orchestrator returned HTTP {response.status} while fetching logs"
                        )
                except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
                    last_error = exc
                    continue

            if isinstance(last_error, HTTPException):
                raise last_error
            if isinstance(last_error, asyncio.TimeoutError):
                raise HTTPException(status_code=504, detail="Request timeout")
            if last_error:
                raise HTTPException(status_code=500, detail=f"Error fetching logs: {str(last_error)}")
            raise HTTPException(status_code=500, detail="Error fetching logs: no orchestrator URL candidates available")
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="Request timeout")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching logs: {str(e)}")


@router.websocket("/ws/{orch_id}/{server_uid}")
async def websocket_console(
    websocket: WebSocket,
    orch_id: str,
    server_uid: str
):
    """WebSocket endpoint for real-time console streaming"""
    await websocket.accept()

    # Authenticate via query param
    token = websocket.query_params.get('token')
    if not token:
        await websocket.send_json({"error": "Authentication required"})
        await websocket.close()
        return

    try:
        payload = decode_token(token)
        user_id = payload.get('sub')

        user = UserService.get_user_by_id(user_id)

        if not user:
            await websocket.send_json({"error": "Invalid user"})
            await websocket.close()
            return

        # Per-server authorization: require an effective permission
        # (owner/manage/read) on THIS server, not just orchestrator access.
        permission = OrchestratorService.effective_server_permission(
            user['id'], orch_id, server_uid, user['role']
        )
        if permission is None:
            await websocket.send_json({"error": "Access denied"})
            await websocket.close()
            return
    except Exception as e:
        await websocket.send_json({"error": f"Authentication failed: {str(e)}"})
        await websocket.close()
        return

    allow_input = permission in CONSOLE_INPUT_PERMISSIONS

    orch = OrchestratorService.get_by_id(orch_id)
    if not orch:
        await websocket.send_json({"error": "Orchestrator not found"})
        await websocket.close()
        return

    # Send initial connection message
    await websocket.send_json({
        "type": "connected",
        "server_uid": server_uid,
        "message": "Console stream connected",
        "permission": permission,
        "input_enabled": allow_input
    })

    try:
        # Attempt to connect to orchestrator's WebSocket for logs
        candidate_urls = resolve_orchestrator_url_candidates(orch['base_url'])
        base_url = candidate_urls[0] if candidate_urls else orch['base_url']
        orch_ws_urls = [f"{candidate.replace('http', 'ws')}/api/v1/ws/console/{server_uid}" for candidate in candidate_urls]
        if not orch_ws_urls:
            orch_ws_urls = [f"{base_url.replace('http', 'ws')}/api/v1/ws/console/{server_uid}"]

        async with aiohttp.ClientSession() as session:
            try:
                orch_ws = None
                for ws_url in orch_ws_urls:
                    try:
                        orch_ws = await session.ws_connect(
                            ws_url,
                            headers={"X-Api-Key": orch['api_key']},
                            timeout=10
                        )
                        break
                    except Exception:
                        continue

                if orch_ws is None:
                    raise RuntimeError("No websocket candidate URL available")

                async with orch_ws:
                    # Relay messages from orchestrator to client
                    async def relay_from_orch():
                        async for msg in orch_ws:
                            if msg.type == aiohttp.WSMsgType.TEXT:
                                await websocket.send_text(msg.data)
                            elif msg.type == aiohttp.WSMsgType.ERROR:
                                break

                    # Handle client messages. Input is ONLY forwarded when
                    # the user's effective server permission allows it.
                    async def handle_client():
                        while True:
                            try:
                                data = await websocket.receive_text()
                                if allow_input:
                                    await orch_ws.send_str(data)
                                else:
                                    await websocket.send_json({
                                        "type": "info",
                                        "message": "Console input requires manage permission on this server"
                                    })
                            except WebSocketDisconnect:
                                break

                    await asyncio.gather(relay_from_orch(), handle_client())

            except Exception:
                # Orchestrator doesn't support WebSocket logs, use polling fallback
                await websocket.send_json({
                    "type": "info",
                    "message": "Real-time streaming not available, using polling mode"
                })

                # Poll for logs every 5 seconds.
                #
                # We only ever see a *tail* of the container log, so naive
                # length tracking breaks on log rotation (tail shrinks) and
                # on output faster than the poll interval (tail slides past
                # our offset). Track the content of the last line delivered
                # instead:
                #   - tail starts with our last line -> deliver only the new
                #     suffix (no duplicates, no gaps);
                #   - otherwise (rotation or burst) -> resync with the whole
                #     current tail. Duplicates are acceptable, gaps are not.
                # lines=200 matches the orchestrator default and shrinks the
                # window in which fast output can exceed the tail.
                last_line: Optional[str] = None
                while True:
                    try:
                        # Check if client is still connected
                        try:
                            await asyncio.wait_for(
                                websocket.receive_text(),
                                timeout=0.1
                            )
                        except asyncio.TimeoutError:
                            pass
                        except WebSocketDisconnect:
                            break

                        # Fetch logs
                        headers = {"X-Api-Key": orch['api_key']}
                        logs = []
                        for candidate in candidate_urls:
                            url = f"{candidate}/api/v1/server/logs/{server_uid}?lines=200&session_only=true"
                            try:
                                async with session.get(url, headers=headers, timeout=10) as response:
                                    if response.status == 200:
                                        data = await response.json()
                                        logs = data.get('logs', [])
                                        break
                            except Exception:
                                continue

                        if not logs:
                            continue

                        if last_line is None or logs[0] != last_line:
                            new_logs = logs
                        else:
                            # Deliver the suffix after our last delivered
                            # line (search from the end so repeated identical
                            # lines can only cause extra duplicates, never
                            # missed lines).
                            start = len(logs)
                            for i in range(len(logs) - 1, -1, -1):
                                if logs[i] == last_line:
                                    start = i + 1
                                    break
                            new_logs = logs[start:]

                        for log in new_logs:
                            await websocket.send_json({
                                "type": "log",
                                "data": log
                            })
                        last_line = logs[-1]

                        await asyncio.sleep(5)

                    except WebSocketDisconnect:
                        break
                    except Exception as e:
                        await websocket.send_json({
                            "type": "error",
                            "message": f"Log fetch error: {str(e)}"
                        })
                        await asyncio.sleep(10)

    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_json({"error": str(e)})
        except Exception:
            pass
    finally:
        try:
            await websocket.close()
        except Exception:
            pass
