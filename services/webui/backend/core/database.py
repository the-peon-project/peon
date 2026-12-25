import sqlite3
import os
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent


def get_db_path() -> Path:
    """Resolve the SQLite database path (DATABASE_PATH env override)."""
    return Path(os.environ.get('DATABASE_PATH', str(ROOT_DIR / 'peon.db')))


def get_db():
    """Get database connection with row factory.

    Foreign keys are enforced per-connection (SQLite defaults them OFF,
    which silently allowed orphan rows to accumulate).
    """
    # Use DATABASE_PATH environment variable if set (for containers)
    # Otherwise fall back to ROOT_DIR / 'peon.db' for local development
    db_path = get_db_path()

    # Ensure the parent directory exists
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")  # Better concurrency
    conn.execute("PRAGMA foreign_keys=ON")   # Enforce referential integrity
    return conn

def dict_from_row(row):
    """Convert SQLite row to dictionary"""
    return dict(zip(row.keys(), row)) if row else None


# ---------------------------------------------------------------------------
# One-time migrations, safe under multiple concurrent workers.
#
# BEGIN IMMEDIATE takes the database write lock for the whole migration, and
# the completion flag is re-checked *inside* that transaction, so a second
# worker that was waiting on the lock simply sees the flag and no-ops.
# ---------------------------------------------------------------------------

def _run_one_time_migration(conn, flag_key: str, migrate_fn, foreign_keys_off: bool = False):
    """Run migrate_fn exactly once, guarded by system_config flag_key."""
    if foreign_keys_off:
        # Must happen outside any transaction (no-op otherwise).
        conn.execute("PRAGMA foreign_keys=OFF")
    conn.execute("BEGIN IMMEDIATE")
    try:
        row = conn.execute(
            "SELECT value FROM system_config WHERE key = ?", (flag_key,)
        ).fetchone()
        if row is not None:
            conn.rollback()
            return
        migrate_fn(conn)
        conn.execute(
            "INSERT INTO system_config (key, value) VALUES (?, '1')", (flag_key,)
        )
        conn.commit()
    except BaseException:
        try:
            conn.rollback()
        except sqlite3.Error:
            pass
        raise
    finally:
        if foreign_keys_off:
            conn.execute("PRAGMA foreign_keys=ON")


def _migrate_v3(conn):
    """Friend-group schema migration (chat wipe, moderator -> user role flip)."""
    cur = conn.cursor()

    chat_exists = cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='chat_messages'"
    ).fetchone() is not None

    if chat_exists:
        old_cols = [r[1] for r in cur.execute("PRAGMA table_info(chat_messages)").fetchall()]
        if 'group_id' in old_cols:
            # Table exists with correct schema - just delete all messages
            cur.execute('DELETE FROM chat_messages')
        else:
            # Table exists without group_id - recreate with new schema and copy data
            cur.execute('''
                CREATE TABLE chat_messages_new (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    message TEXT NOT NULL,
                    group_id TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')
            cur.execute(
                'INSERT INTO chat_messages_new (id, user_id, message, created_at) '
                'SELECT id, user_id, message, created_at FROM chat_messages'
            )
            cur.execute('DROP TABLE chat_messages')
            cur.execute('ALTER TABLE chat_messages_new RENAME TO chat_messages')
    else:
        cur.execute('''
            CREATE TABLE chat_messages (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                message TEXT NOT NULL,
                group_id TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')

    # Chat messages are wiped as part of the v3 spec
    cur.execute('DELETE FROM chat_messages')
    # Migrate moderators to users
    cur.execute("UPDATE users SET role = 'user' WHERE role = 'moderator'")


# Tables rebuilt by the v4 migration so that existing databases gain
# ON DELETE CASCADE behavior (fresh installs get it from init_db directly).
#
# audit_log and orchestrators are deliberately rebuilt *without* the
# user/orchestrator-creator foreign keys so historical audit rows and
# orchestrator records survive user deletion (explicit cleanup of the
# relevant child rows is still done in the service layer).
_V4_REBUILDS = {
    "user_orchestrator_access": '''
        CREATE TABLE {tmp} (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            orchestrator_id TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (orchestrator_id) REFERENCES orchestrators(id) ON DELETE CASCADE,
            UNIQUE(user_id, orchestrator_id)
        )
    ''',
    "server_links": '''
        CREATE TABLE {tmp} (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            orchestrator_id TEXT NOT NULL,
            server_uid TEXT NOT NULL,
            permissions TEXT DEFAULT 'read',
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (orchestrator_id) REFERENCES orchestrators(id) ON DELETE CASCADE,
            UNIQUE(user_id, orchestrator_id, server_uid)
        )
    ''',
    "cached_servers": '''
        CREATE TABLE {tmp} (
            id TEXT PRIMARY KEY,
            orchestrator_id TEXT NOT NULL,
            server_data TEXT NOT NULL,
            synced_at TEXT NOT NULL,
            FOREIGN KEY (orchestrator_id) REFERENCES orchestrators(id) ON DELETE CASCADE
        )
    ''',
    "gaming_sessions": '''
        CREATE TABLE {tmp} (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT,
            orchestrator_id TEXT NOT NULL,
            server_uid TEXT,
            scheduled_time TEXT NOT NULL,
            duration_minutes INTEGER DEFAULT 120,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            status TEXT DEFAULT 'scheduled',
            FOREIGN KEY (orchestrator_id) REFERENCES orchestrators(id) ON DELETE CASCADE,
            FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE CASCADE
        )
    ''',
    "session_rsvps": '''
        CREATE TABLE {tmp} (
            id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            status TEXT DEFAULT 'attending',
            created_at TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES gaming_sessions(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE(session_id, user_id)
        )
    ''',
    "chat_messages": '''
        CREATE TABLE {tmp} (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            message TEXT NOT NULL,
            group_id TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''',
    "audit_log": '''
        CREATE TABLE {tmp} (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            username TEXT NOT NULL,
            action_type TEXT NOT NULL,
            category TEXT NOT NULL,
            target_type TEXT,
            target_id TEXT,
            details TEXT,
            ip_address TEXT,
            created_at TEXT NOT NULL
        )
    ''',
    "online_users": '''
        CREATE TABLE {tmp} (
            user_id TEXT PRIMARY KEY,
            username TEXT NOT NULL,
            last_seen TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''',
    "friend_groups": '''
        CREATE TABLE {tmp} (
            id TEXT PRIMARY KEY,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE CASCADE
        )
    ''',
    "group_members": '''
        CREATE TABLE {tmp} (
            id TEXT PRIMARY KEY,
            group_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'member',
            joined_at TEXT NOT NULL,
            UNIQUE(group_id, user_id),
            FOREIGN KEY (group_id) REFERENCES friend_groups(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''',
    "group_servers": '''
        CREATE TABLE {tmp} (
            id TEXT PRIMARY KEY,
            group_id TEXT NOT NULL,
            orchestrator_id TEXT NOT NULL,
            server_uid TEXT NOT NULL,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(orchestrator_id, server_uid),
            FOREIGN KEY (group_id) REFERENCES friend_groups(id) ON DELETE CASCADE,
            FOREIGN KEY (orchestrator_id) REFERENCES orchestrators(id) ON DELETE CASCADE,
            FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE CASCADE
        )
    ''',
    "group_announcements": '''
        CREATE TABLE {tmp} (
            id TEXT PRIMARY KEY,
            group_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (group_id) REFERENCES friend_groups(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''',
    "orchestrators": '''
        CREATE TABLE {tmp} (
            id TEXT PRIMARY KEY,
            name TEXT UNIQUE NOT NULL,
            base_url TEXT NOT NULL,
            api_key TEXT NOT NULL,
            description TEXT,
            version TEXT,
            is_active INTEGER DEFAULT 1,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            last_synced TEXT
        )
    ''',
}


def _rebuild_table(conn, table: str, new_ddl_template: str):
    """Copy an existing table into a rebuilt version with the new DDL."""
    cur = conn.cursor()
    cols = cur.execute(f"PRAGMA table_info({table})").fetchall()
    if not cols:
        return
    col_names = ", ".join(c[1] for c in cols)
    tmp = f"{table}_peon_v4"
    cur.execute(f"DROP TABLE IF EXISTS {tmp}")
    cur.execute(new_ddl_template.format(tmp=tmp))
    cur.execute(
        f"INSERT INTO {tmp} ({col_names}) SELECT {col_names} FROM {table}"
    )
    cur.execute(f"DROP TABLE {table}")
    cur.execute(f"ALTER TABLE {tmp} RENAME TO {table}")


def _migrate_v4(conn):
    """Rebuild child tables so existing databases enforce ON DELETE CASCADE."""
    for table, ddl in _V4_REBUILDS.items():
        exists = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,)
        ).fetchone()
        if exists:
            _rebuild_table(conn, table, ddl)


def init_db():
    """Initialize database with all required tables"""
    conn = get_db()
    cursor = conn.cursor()

    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            is_chat_banned INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
    ''')

    # Orchestrator instances table
    # No FK on created_by: orchestrator records outlive the user that
    # created them (matches the v4 migration for existing databases).
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orchestrators (
            id TEXT PRIMARY KEY,
            name TEXT UNIQUE NOT NULL,
            base_url TEXT NOT NULL,
            api_key TEXT NOT NULL,
            description TEXT,
            version TEXT,
            is_active INTEGER DEFAULT 1,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            last_synced TEXT
        )
    ''')

    # User-Orchestrator access table (multitenancy)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_orchestrator_access (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            orchestrator_id TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (orchestrator_id) REFERENCES orchestrators(id) ON DELETE CASCADE,
            UNIQUE(user_id, orchestrator_id)
        )
    ''')

    # Server links table (user access to specific servers)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS server_links (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            orchestrator_id TEXT NOT NULL,
            server_uid TEXT NOT NULL,
            permissions TEXT DEFAULT 'read',
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (orchestrator_id) REFERENCES orchestrators(id) ON DELETE CASCADE,
            UNIQUE(user_id, orchestrator_id, server_uid)
        )
    ''')

    # Cached servers table (synced every 5 minutes)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cached_servers (
            id TEXT PRIMARY KEY,
            orchestrator_id TEXT NOT NULL,
            server_data TEXT NOT NULL,
            synced_at TEXT NOT NULL,
            FOREIGN KEY (orchestrator_id) REFERENCES orchestrators(id) ON DELETE CASCADE
        )
    ''')

    # System config table (for admin wizard and feature flags)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS system_config (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    ''')

    # Gaming sessions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS gaming_sessions (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT,
            orchestrator_id TEXT NOT NULL,
            server_uid TEXT,
            scheduled_time TEXT NOT NULL,
            duration_minutes INTEGER DEFAULT 120,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            status TEXT DEFAULT 'scheduled',
            FOREIGN KEY (orchestrator_id) REFERENCES orchestrators(id) ON DELETE CASCADE,
            FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')

    # Session RSVPs table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS session_rsvps (
            id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            status TEXT DEFAULT 'attending',
            created_at TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES gaming_sessions(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE(session_id, user_id)
        )
    ''')

    # Chat messages table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_messages (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            message TEXT NOT NULL,
            group_id TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')

    # Audit log table
    # No FK on user_id: audit history is retained after a user is deleted.
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS audit_log (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            username TEXT NOT NULL,
            action_type TEXT NOT NULL,
            category TEXT NOT NULL,
            target_type TEXT,
            target_id TEXT,
            details TEXT,
            ip_address TEXT,
            created_at TEXT NOT NULL
        )
    ''')

    # Online users tracking table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS online_users (
            user_id TEXT PRIMARY KEY,
            username TEXT NOT NULL,
            last_seen TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')

    # Friend-group multi-tenancy tables (idempotent CREATE)
    # friend_groups: Named groups for organizing servers
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS friend_groups (
            id TEXT PRIMARY KEY,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')

    # group_members: Membership in friend groups
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS group_members (
            id TEXT PRIMARY KEY,
            group_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'member',
            joined_at TEXT NOT NULL,
            UNIQUE(group_id, user_id),
            FOREIGN KEY (group_id) REFERENCES friend_groups(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')

    # group_servers: Servers associated with groups
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS group_servers (
            id TEXT PRIMARY KEY,
            group_id TEXT NOT NULL,
            orchestrator_id TEXT NOT NULL,
            server_uid TEXT NOT NULL,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(orchestrator_id, server_uid),
            FOREIGN KEY (group_id) REFERENCES friend_groups(id) ON DELETE CASCADE,
            FOREIGN KEY (orchestrator_id) REFERENCES orchestrators(id) ON DELETE CASCADE,
            FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')

    # group_announcements: Messages for group members
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS group_announcements (
            id TEXT PRIMARY KEY,
            group_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (group_id) REFERENCES friend_groups(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')

    # admin_alerts: System alerts for admins
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin_alerts (
            id TEXT PRIMARY KEY,
            kind TEXT NOT NULL,
            message TEXT NOT NULL,
            detail TEXT,
            created_at TEXT NOT NULL,
            acknowledged_at TEXT
        )
    ''')

    # Add group_id column to chat_messages if it doesn't exist
    try:
        cursor.execute("ALTER TABLE chat_messages ADD COLUMN group_id TEXT")
    except sqlite3.OperationalError:
        pass  # Column already exists

    # Add new columns to existing tables if they don't exist
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN is_chat_banned INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass  # Column already exists

    conn.commit()

    # One-time migrations (multi-worker safe: write lock + flag re-check).
    _run_one_time_migration(conn, 'migration_v3_done', _migrate_v3)
    _run_one_time_migration(
        conn, 'migration_v4_done', _migrate_v4, foreign_keys_off=True
    )

    conn.close()
