"""
Backup and Restore API
Backup and restore application data and server configurations
"""
from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File
from fastapi.responses import StreamingResponse
from typing import Optional
import os
import json
import shutil
import tempfile
import zipfile
from datetime import datetime, timezone
from pydantic import BaseModel

from core.database import get_db, get_db_path
from core.security import get_current_admin_user
from services.audit import AuditService

router = APIRouter(prefix="/backup")

# Backup storage. Override with PEON_BACKUP_DIR and point it at the
# persistent volume so backups survive container rebuilds (the legacy
# /app/backups path is ephemeral in the webui container).
BACKUP_DIR = os.getenv("PEON_BACKUP_DIR", "/app/backups")

# Cap uploaded backup size (MB) to keep memory/disk bounded.
MAX_UPLOAD_MB = 200


class RestoreOptions(BaseModel):
    restore_users: bool = True
    restore_orchestrators: bool = True
    restore_chat: bool = False
    restore_sessions: bool = False
    restore_settings: bool = True


def ensure_backup_dir():
    """Ensure backup directory exists"""
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR, exist_ok=True)


def _sanitize_filename(filename: str):
    if not filename or '..' in filename or '/' in filename or '\\' in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")
    return filename


def _read_backup_data(filepath: str) -> dict:
    """Open a backup zip and parse its backup_data.json payload."""
    try:
        with zipfile.ZipFile(filepath, 'r') as zipf:
            with zipf.open('backup_data.json') as f:
                return json.load(f)
    except (zipfile.BadZipFile, KeyError, json.JSONDecodeError) as e:
        raise HTTPException(status_code=400, detail=f"Invalid backup file: {e}")


@router.get("/list")
async def list_backups(current_user: dict = Depends(get_current_admin_user)):
    """List all available backups"""
    ensure_backup_dir()
    
    backups = []
    for filename in os.listdir(BACKUP_DIR):
        if filename.endswith('.zip'):
            filepath = os.path.join(BACKUP_DIR, filename)
            stat = os.stat(filepath)
            backups.append({
                "filename": filename,
                "size": stat.st_size,
                "created_at": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
                "size_human": f"{stat.st_size / 1024 / 1024:.2f} MB"
            })
    
    # Sort by creation date, newest first
    backups.sort(key=lambda x: x['created_at'], reverse=True)
    return backups


@router.post("/create")
async def create_backup(
    request: Request,
    current_user: dict = Depends(get_current_admin_user)
):
    """Create a new backup of the application data"""
    ensure_backup_dir()
    
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    backup_filename = f"peon_backup_{timestamp}.zip"
    backup_path = os.path.join(BACKUP_DIR, backup_filename)
    
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        # Collect data to backup
        backup_data = {
            "version": "1.1",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "created_by": current_user['username'],
            "tables": {}
        }
        
        # Backup users. password_hash is included so restores can be
        # complete (the zip lives in the admin-only backup store and is
        # equivalent to the SQLite file itself).
        cursor.execute("SELECT id, username, email, password_hash, role, is_chat_banned, created_at FROM users")
        users = [dict(row) for row in cursor.fetchall()]
        backup_data["tables"]["users"] = users
        
        # Backup orchestrators (including api_key -- restoring an
        # orchestrator without its API key violates the NOT NULL schema
        # and produces an unusable record).
        cursor.execute("SELECT id, name, base_url, api_key, description, version, is_active, created_by, created_at FROM orchestrators")
        orchestrators = [dict(row) for row in cursor.fetchall()]
        backup_data["tables"]["orchestrators"] = orchestrators
        
        # Backup feature flags / settings (includes migration flags)
        cursor.execute("SELECT key, value FROM system_config")
        configs = {row['key']: row['value'] for row in cursor.fetchall()}
        backup_data["tables"]["system_config"] = configs
        
        # Backup gaming sessions
        cursor.execute("SELECT * FROM gaming_sessions")
        sessions = [dict(row) for row in cursor.fetchall()]
        backup_data["tables"]["gaming_sessions"] = sessions
        
        # Backup chat history
        cursor.execute("SELECT id, user_id, message, group_id, created_at FROM chat_messages")
        messages = [dict(row) for row in cursor.fetchall()]
        backup_data["tables"]["chat_messages"] = messages
        
        # Backup user access links
        cursor.execute("SELECT * FROM user_orchestrator_access")
        access_links = [dict(row) for row in cursor.fetchall()]
        backup_data["tables"]["user_orchestrator_access"] = access_links
        
        cursor.execute("SELECT * FROM server_links")
        server_links = [dict(row) for row in cursor.fetchall()]
        backup_data["tables"]["server_links"] = server_links
        
        conn.close()
        
        # Create zip file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(backup_data, f, indent=2)
            temp_json = f.name
        
        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.write(temp_json, 'backup_data.json')
        
        os.unlink(temp_json)
        
        # Log backup creation
        AuditService.log(
            user_id=current_user['id'],
            username=current_user['username'],
            action_type='create',
            category='system',
            target_type='backup',
            target_id=backup_filename,
            details=f"Created backup: {backup_filename}",
            ip_address=request.client.host if request.client else None
        )
        
        file_size = os.path.getsize(backup_path)
        return {
            "success": True,
            "filename": backup_filename,
            "size": file_size,
            "size_human": f"{file_size / 1024 / 1024:.2f} MB",
            "tables_backed_up": list(backup_data["tables"].keys())
        }
        
    except HTTPException:
        raise
    except Exception as e:
        if os.path.exists(backup_path):
            os.unlink(backup_path)
        raise HTTPException(status_code=500, detail=f"Backup failed: {str(e)}")


@router.get("/download/{filename}")
async def download_backup(
    filename: str,
    current_user: dict = Depends(get_current_admin_user)
):
    """Download a backup file"""
    ensure_backup_dir()
    filename = _sanitize_filename(filename)
    
    filepath = os.path.join(BACKUP_DIR, filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Backup not found")
    
    def iterfile():
        with open(filepath, 'rb') as f:
            while chunk := f.read(8192):
                yield chunk
    
    return StreamingResponse(
        iterfile(),
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.delete("/{filename}")
async def delete_backup(
    filename: str,
    request: Request,
    current_user: dict = Depends(get_current_admin_user)
):
    """Delete a backup file"""
    ensure_backup_dir()
    filename = _sanitize_filename(filename)
    
    filepath = os.path.join(BACKUP_DIR, filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Backup not found")
    
    os.unlink(filepath)
    
    # Log backup deletion
    AuditService.log(
        user_id=current_user['id'],
        username=current_user['username'],
        action_type='delete',
        category='system',
        target_type='backup',
        target_id=filename,
        details=f"Deleted backup: {filename}",
        ip_address=request.client.host if request.client else None
    )
    
    return {"success": True, "message": f"Backup {filename} deleted"}


@router.post("/restore/{filename}")
async def restore_backup(
    filename: str,
    options: RestoreOptions,
    request: Request,
    current_user: dict = Depends(get_current_admin_user)
):
    """Restore from a backup file.

    Safety behaviors:
      - a snapshot of the live database is written to BACKUP_DIR before
        any modification (pre_restore_*.sqlite);
      - everything runs in a single transaction;
      - settings are merged (INSERT OR IGNORE) so current values and
        migration flags are never clobbered;
      - orchestrators from older backups that lack api_key are skipped
        and reported instead of producing broken rows.
    """
    ensure_backup_dir()
    filename = _sanitize_filename(filename)
    
    filepath = os.path.join(BACKUP_DIR, filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Backup not found")
    
    backup_data = _read_backup_data(filepath)
    tables = backup_data.get("tables", {})
    
    try:
        # Safety snapshot of the current live database before restoring
        db_path = get_db_path()
        if os.path.exists(db_path):
            pre_restore = os.path.join(
                BACKUP_DIR,
                f"pre_restore_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{os.path.basename(db_path)}"
            )
            shutil.copy2(db_path, pre_restore)
        
        conn = None
        conn = get_db()
        cursor = conn.cursor()
        
        restored_items = []
        skipped_items = []
        
        cursor.execute("BEGIN IMMEDIATE")
        
        # Restore orchestrators
        if options.restore_orchestrators and 'orchestrators' in tables:
            for orch in tables['orchestrators']:
                if not orch.get('api_key'):
                    skipped_items.append(f"orchestrator:{orch.get('name', orch.get('id'))} (no api_key in backup)")
                    continue
                cursor.execute("SELECT id FROM orchestrators WHERE id = ?", (orch['id'],))
                if not cursor.fetchone():
                    cursor.execute('''
                        INSERT INTO orchestrators (id, name, base_url, api_key, description, version, is_active, created_by, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        orch['id'], orch['name'], orch['base_url'], orch['api_key'],
                        orch.get('description', ''), orch.get('version'),
                        orch.get('is_active', 1), orch.get('created_by', 'system'),
                        orch.get('created_at', datetime.now(timezone.utc).isoformat())
                    ))
                    restored_items.append(f"orchestrator:{orch['name']}")
        
        # Restore users (skipped when the backup predates password_hash
        # capture rather than resetting everyone to a shared password)
        if options.restore_users and 'users' in tables:
            for user in tables['users']:
                if not user.get('password_hash'):
                    skipped_items.append(f"user:{user.get('username', user.get('id'))} (no password_hash in backup)")
                    continue
                cursor.execute("SELECT id FROM users WHERE id = ?", (user['id'],))
                if not cursor.fetchone():
                    cursor.execute('''
                        INSERT INTO users (id, username, email, password_hash, role, is_chat_banned, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        user['id'], user['username'], user.get('email', ''),
                        user['password_hash'], user.get('role', 'user'),
                        user.get('is_chat_banned', 0),
                        user.get('created_at', datetime.now(timezone.utc).isoformat())
                    ))
                    restored_items.append(f"user:{user['username']}")
        
        # Restore access links (after users + orchestrators exist)
        if options.restore_users and 'user_orchestrator_access' in tables:
            for link in tables['user_orchestrator_access']:
                cursor.execute('''
                    INSERT OR IGNORE INTO user_orchestrator_access (id, user_id, orchestrator_id, created_at)
                    VALUES (?, ?, ?, ?)
                ''', (link['id'], link['user_id'], link['orchestrator_id'],
                      link.get('created_at', datetime.now(timezone.utc).isoformat())))
            restored_items.append("user_orchestrator_access")
        
        if options.restore_users and 'server_links' in tables:
            for link in tables['server_links']:
                cursor.execute('''
                    INSERT OR IGNORE INTO server_links (id, user_id, orchestrator_id, server_uid, permissions, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (link['id'], link['user_id'], link['orchestrator_id'], link['server_uid'],
                      link.get('permissions', 'read'),
                      link.get('created_at', datetime.now(timezone.utc).isoformat())))
            restored_items.append("server_links")
        
        # Restore settings: merge only, so current values and migration
        # flags are preserved.
        if options.restore_settings and 'system_config' in tables:
            added = 0
            for key, value in tables['system_config'].items():
                cursor.execute('''
                    INSERT OR IGNORE INTO system_config (key, value)
                    VALUES (?, ?)
                ''', (key, value))
                added += cursor.rowcount
            restored_items.append(f"system_config ({added} added, existing values kept)")
        
        # Restore gaming sessions
        if options.restore_sessions and 'gaming_sessions' in tables:
            for session in tables['gaming_sessions']:
                cursor.execute('''
                    INSERT OR IGNORE INTO gaming_sessions (id, title, description, orchestrator_id,
                        server_uid, scheduled_time, duration_minutes, created_by, created_at, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (session['id'], session['title'], session.get('description', ''),
                      session.get('orchestrator_id'), session.get('server_uid'),
                      session['scheduled_time'], session.get('duration_minutes', 120),
                      session['created_by'], session.get('created_at', datetime.now(timezone.utc).isoformat()),
                      session.get('status', 'scheduled')))
            restored_items.append("gaming_sessions")
        
        # Restore chat history (merge; never deletes current messages)
        if options.restore_chat and 'chat_messages' in tables:
            added = 0
            for msg in tables['chat_messages']:
                cursor.execute('''
                    INSERT OR IGNORE INTO chat_messages (id, user_id, message, group_id, created_at)
                    VALUES (?, ?, ?, ?, ?)
                ''', (msg['id'], msg['user_id'], msg['message'], msg.get('group_id'),
                      msg.get('created_at', datetime.now(timezone.utc).isoformat())))
                added += cursor.rowcount
            restored_items.append(f"chat_messages ({added} added)")
        
        conn.commit()
        conn.close()
        
    except Exception as e:
        try:
            if conn is not None:
                conn.rollback()
        except Exception:
            pass
        try:
            if conn is not None:
                conn.close()
        except Exception:
            pass
        raise HTTPException(status_code=500, detail=f"Restore failed: {str(e)}")
    
    # Log restore
    AuditService.log(
        user_id=current_user['id'],
        username=current_user['username'],
        action_type='restore',
        category='system',
        target_type='backup',
        target_id=filename,
        details=f"Restored from backup: {filename}, items: {len(restored_items)}, skipped: {len(skipped_items)}",
        ip_address=request.client.host if request.client else None
    )
    
    result = {
        "success": True,
        "message": f"Restored {len(restored_items)} items from backup",
        "restored_items": restored_items
    }
    if skipped_items:
        result["skipped_items"] = skipped_items
        result["message"] += f" ({len(skipped_items)} skipped, see skipped_items)"
    return result


@router.post("/upload")
async def upload_backup(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_admin_user)
):
    """Upload a backup file (size-capped, streamed to disk)."""
    ensure_backup_dir()
    
    if not file.filename or not file.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail="Only .zip files are allowed")
    
    # Sanitize filename
    safe_filename = file.filename.replace('..', '').replace('/', '_').replace('\\', '_')
    if safe_filename.startswith('.'):
        safe_filename = '_' + safe_filename
    filepath = os.path.join(BACKUP_DIR, safe_filename)
    
    max_bytes = MAX_UPLOAD_MB * 1024 * 1024
    written = 0
    
    try:
        # Save uploaded file in chunks with a hard size cap
        with open(filepath, 'wb') as f:
            while chunk := await file.read(1024 * 1024):
                written += len(chunk)
                if written > max_bytes:
                    f.close()
                    os.unlink(filepath)
                    raise HTTPException(status_code=400, detail=f"Backup exceeds {MAX_UPLOAD_MB} MB limit")
                f.write(chunk)
        
        # Validate it's a valid backup
        data = _read_backup_data(filepath)
        if 'version' not in data or 'tables' not in data:
            os.unlink(filepath)
            raise HTTPException(status_code=400, detail="Invalid backup format")
        
        file_size = os.path.getsize(filepath)
        return {
            "success": True,
            "filename": safe_filename,
            "size": file_size,
            "size_human": f"{file_size / 1024 / 1024:.2f} MB"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        if os.path.exists(filepath):
            os.unlink(filepath)
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
