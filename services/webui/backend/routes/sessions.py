from fastapi import APIRouter, Depends, HTTPException
from typing import Optional
from pydantic import BaseModel
from services.session import SessionService
from core.security import get_current_user, get_current_moderator_user

router = APIRouter()


class CreateSessionRequest(BaseModel):
    title: str
    description: Optional[str] = None
    scheduled_time: str
    duration_minutes: int = 120
    orchestrator_id: str
    server_uid: Optional[str] = None


class UpdateSessionRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    server_uid: Optional[str] = None
    scheduled_time: Optional[str] = None
    duration_minutes: Optional[int] = None
    status: Optional[str] = None


class RSVPRequest(BaseModel):
    status: str  # 'attending' or 'declining'


def _require_session_access(session: dict, current_user: dict) -> None:
    if not SessionService.can_access_session(current_user['id'], current_user['role'], session['id']):
        raise HTTPException(status_code=404, detail="Session not found")


@router.post("/sessions")
async def create_session(
    data: CreateSessionRequest,
    current_user: dict = Depends(get_current_user)
):
    """Create a new gaming session.

    Requires access to the target orchestrator (or a server link on it),
    so users cannot schedule sessions on orchestrators they cannot see.
    """
    from core.database import get_db

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM user_orchestrator_access WHERE user_id = ? AND orchestrator_id = ?",
                   (current_user['id'], data.orchestrator_id))
    has_orch_access = cursor.fetchone() is not None

    has_server_link = False
    if data.server_uid:
        cursor.execute(
            "SELECT 1 FROM server_links WHERE user_id = ? AND orchestrator_id = ? AND server_uid = ?",
            (current_user['id'], data.orchestrator_id, data.server_uid)
        )
        has_server_link = cursor.fetchone() is not None
    conn.close()

    if current_user['role'] not in ('admin', 'moderator') and not (has_orch_access or has_server_link):
        raise HTTPException(status_code=403, detail="No access to the selected orchestrator")

    # A server session must reference a real server link (or be created by an admin).
    if data.server_uid and not has_server_link and current_user['role'] != 'admin':
        raise HTTPException(status_code=400, detail="Server is not linked to this orchestrator")

    session = SessionService.create_session(
        title=data.title,
        description=data.description,
        orchestrator_id=data.orchestrator_id,
        server_uid=data.server_uid,
        scheduled_time=data.scheduled_time,
        duration_minutes=data.duration_minutes,
        created_by=current_user['id']
    )
    return session

@router.get("/sessions")
async def get_sessions(
    status: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Get gaming sessions visible to the current user.

    Regular users only see sessions on orchestrators they have access to or
    servers they are linked to; admins/moderators see all.
    """
    sessions = SessionService.get_sessions_for_user(current_user['id'], current_user['role'], status)
    return sessions

@router.get("/sessions/{session_id}")
async def get_session(session_id: str, current_user: dict = Depends(get_current_user)):
    """Get a specific session (must have access to it)"""
    session = SessionService.get_session_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    _require_session_access(session, current_user)
    return session

@router.put("/sessions/{session_id}")
async def update_session(
    session_id: str,
    data: UpdateSessionRequest,
    current_user: dict = Depends(get_current_user)
):
    """Update a session (creator, moderator or admin only).

    Field-level whitelist enforced by SessionService.ALLOWED_UPDATE_FIELDS.
    """
    session = SessionService.get_session_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session['created_by'] != current_user['id'] and current_user['role'] not in ('admin', 'moderator'):
        raise HTTPException(status_code=403, detail="You can only update your own sessions")

    updates = {k: v for k, v in data.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No updates provided")
    if 'status' in updates and updates['status'] not in ('scheduled', 'active', 'completed', 'cancelled'):
        raise HTTPException(status_code=400, detail="Invalid status")

    result = SessionService.update_session(session_id, updates)
    if not result:
        raise HTTPException(status_code=404, detail="Session not found")
    return result

@router.put("/sessions/{session_id}/rsvp")
async def rsvp_session(
    session_id: str,
    data: RSVPRequest,
    current_user: dict = Depends(get_current_user)
):
    """RSVP to a session (upsert)"""
    if data.status not in ['attending', 'declining']:
        raise HTTPException(status_code=400, detail="Status must be 'attending' or 'declining'")

    session = SessionService.get_session_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    _require_session_access(session, current_user)

    rsvp_id = SessionService.upsert_rsvp(session_id, current_user['id'], data.status)
    return {"message": "RSVP recorded", "rsvp_id": rsvp_id}

@router.delete("/sessions/{session_id}/rsvp")
async def cancel_rsvp(session_id: str, current_user: dict = Depends(get_current_user)):
    """Cancel RSVP"""
    session = SessionService.get_session_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    _require_session_access(session, current_user)

    result = SessionService.cancel_rsvp(session_id, current_user['id'])
    return {"message": "RSVP cancelled" if result else "No RSVP found"}

@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str, current_user: dict = Depends(get_current_user)):
    """Delete session (creator, moderator or admin only)"""
    session = SessionService.get_session_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session['created_by'] != current_user['id'] and current_user['role'] not in ('admin', 'moderator'):
        raise HTTPException(status_code=403, detail="You can only delete your own sessions")

    deleted = SessionService.delete_session(session_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"message": "Session deleted"}

@router.put("/sessions/{session_id}/cancel")
async def cancel_session(session_id: str, current_user: dict = Depends(get_current_user)):
    """Cancel session (creator, moderator or admin only)"""
    session = SessionService.get_session_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session['created_by'] != current_user['id'] and current_user['role'] not in ('admin', 'moderator'):
        raise HTTPException(status_code=403, detail="You can only cancel your own sessions")

    result = SessionService.update_session(session_id, {"status": "cancelled"})
    if not result:
        raise HTTPException(status_code=404, detail="Session not found")
    return result

@router.put("/sessions/{session_id}/complete")
async def complete_session(session_id: str, current_user: dict = Depends(get_current_user)):
    """Mark session as complete (creator, moderator or admin only)"""
    session = SessionService.get_session_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session['created_by'] != current_user['id'] and current_user['role'] not in ('admin', 'moderator'):
        raise HTTPException(status_code=403, detail="You can only complete your own sessions")

    result = SessionService.update_session(session_id, {"status": "completed"})
    if not result:
        raise HTTPException(status_code=404, detail="Session not found")
    return result
