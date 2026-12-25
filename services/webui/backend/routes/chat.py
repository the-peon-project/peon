from fastapi import APIRouter, Depends, HTTPException, Query, Request
import logging
from typing import Optional

from core.security import get_current_user, get_current_moderator_user
from core.config import CHAT_MESSAGE_RATE_LIMIT
from core.websocket import chat_manager
from core.rate_limit import chat_rate_limited
from services.audit import AuditService
from services.chat import ChatService
from services.features import FeatureService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat")


def _resolve_channel(group_id: Optional[str], current_user: dict) -> Optional[str]:
    """Validate that the user may access the given channel (None = global).

    Returns the canonical group id, or None for the global channel.
    """
    if group_id is None:
        return None
    # Accept a group name as well as an id
    resolved = ChatService.get_group_id_by_name(group_id) or group_id
    if current_user['role'] == 'admin':
        return resolved
    if not ChatService.is_group_member(current_user['id'], resolved):
        raise HTTPException(status_code=403, detail="Not a member of that group")
    return resolved


@router.get("/messages")
async def get_messages(
    limit: int = Query(50, le=200),
    group_id: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """Get chat messages for a channel (HTTP fallback)"""
    if not FeatureService.is_enabled('chat'):
        raise HTTPException(status_code=403, detail="Chat is disabled")

    channel = _resolve_channel(group_id, current_user)
    return ChatService.get_recent_messages(limit, channel)


@router.post("/messages")
async def send_message(
    message: str = Query(..., max_length=1000),
    group_id: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """Send a chat message (HTTP fallback). Channel writes are gated
    server-side: ban re-check + membership + rate limiting."""
    if not FeatureService.is_enabled('chat'):
        raise HTTPException(status_code=403, detail="Chat is disabled")

    if current_user.get('is_chat_banned'):
        raise HTTPException(status_code=403, detail="You are banned from chat")

    channel = _resolve_channel(group_id, current_user)

    if chat_rate_limited(current_user['id'], CHAT_MESSAGE_RATE_LIMIT):
        raise HTTPException(status_code=429, detail="Slow down - message rate limit")

    message = message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    created = ChatService.create_message(current_user['id'], message, channel)
    created['username'] = current_user['username']

    # Broadcast to WebSocket clients of the matching channel
    scope = chat_manager.group_scope(channel) if channel else None
    await chat_manager.broadcast({
        "type": "chat_message",
        "message": created
    }, scope=scope)

    return created


@router.delete("/messages/{message_id}")
async def delete_message(
    message_id: str,
    request: Request,
    current_user: dict = Depends(get_current_moderator_user)
):
    """Delete a chat message (moderator+). Moderators may only delete from
    the global channel or groups they belong to; admins may delete any."""
    msg = ChatService.get_message_by_id(message_id)
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")

    msg_group = msg.get('group_id')
    if current_user['role'] != 'admin':
        if msg_group and not ChatService.is_group_member(current_user['id'], msg_group):
            raise HTTPException(status_code=403, detail="Not a member of that group")

    ChatService.delete_message(message_id)

    # Broadcast deletion to clients
    scope = chat_manager.group_scope(msg_group) if msg_group else None
    await chat_manager.broadcast({
        "type": "message_deleted",
        "message_id": message_id
    }, scope=scope)

    # Log message deletion
    AuditService.log(
        user_id=current_user['id'],
        username=current_user['username'],
        action_type='delete',
        category='chat',
        target_type='message',
        target_id=message_id,
        details='Deleted chat message',
        ip_address=request.client.host if request.client else None
    )

    return {"message": "Message deleted"}


@router.delete("/clear")
async def clear_all_chat(
    request: Request,
    group_id: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """Clear chat messages for a channel (admin only)"""
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")

    channel = _resolve_channel(group_id, current_user)
    count = ChatService.clear_all(channel)

    # Broadcast chat cleared to the matching channel
    scope = chat_manager.group_scope(channel) if channel else None
    await chat_manager.broadcast({
        "type": "chat_cleared"
    }, scope=scope)

    # Log chat clear
    AuditService.log(
        user_id=current_user['id'],
        username=current_user['username'],
        action_type='clear',
        category='chat',
        details=f'Cleared chat messages ({count} messages)' + (f" in group {channel}" if channel else " (global channel)"),
        ip_address=request.client.host if request.client else None
    )

    return {"message": f"Cleared {count} messages"}


@router.get("/online")
async def get_online_users(current_user: dict = Depends(get_current_user)):
    """Get list of online users"""
    if not FeatureService.is_enabled('online_users'):
        return []

    online_ids = chat_manager.get_online_users()

    return ChatService.get_users_by_ids(online_ids)
