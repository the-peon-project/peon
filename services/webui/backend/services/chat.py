import uuid
from datetime import datetime, timezone
from typing import List, Optional

from core.database import get_db, dict_from_row


class ChatService:
    """Service for chat messages and online-user lookups.

    Messages are channel-scoped: ``group_id`` NULL means the global channel;
    a non-NULL value means a friend-group channel.
    """

    @staticmethod
    def _recent_messages_query(limit: int, group_id: Optional[str]) -> tuple:
        if group_id is None:
            where = "WHERE m.group_id IS NULL"
            params: list = []
        else:
            where = "WHERE m.group_id = ?"
            params = [group_id]
        query = f'''
            SELECT m.id, m.message, m.created_at, m.group_id, u.id as user_id, u.username
            FROM chat_messages m
            JOIN users u ON m.user_id = u.id
            {where}
            ORDER BY m.created_at DESC
            LIMIT ?
        '''
        params.append(limit)
        return query, params

    @staticmethod
    def get_recent_messages(limit: int, group_id: Optional[str] = None) -> List[dict]:
        """Get the most recent chat messages for a channel, oldest first"""
        conn = get_db()
        cursor = conn.cursor()

        query, params = ChatService._recent_messages_query(limit, group_id)
        cursor.execute(query, params)

        messages = [dict_from_row(row) for row in cursor.fetchall()]
        conn.close()

        return list(reversed(messages))

    @staticmethod
    def create_message(user_id: str, message: str, group_id: Optional[str] = None) -> dict:
        """Create a new chat message in the given channel (None = global)"""
        conn = get_db()
        cursor = conn.cursor()

        msg_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()

        cursor.execute(
            "INSERT INTO chat_messages (id, user_id, message, group_id, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (msg_id, user_id, message, group_id, now)
        )
        conn.commit()
        conn.close()

        return {
            "id": msg_id,
            "message": message,
            "created_at": now,
            "user_id": user_id,
            "group_id": group_id,
        }

    @staticmethod
    def get_message_by_id(message_id: str) -> Optional[dict]:
        """Get a chat message by id"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM chat_messages WHERE id = ?", (message_id,))
        msg = cursor.fetchone()
        conn.close()
        return dict_from_row(msg) if msg else None

    @staticmethod
    def delete_message(message_id: str) -> bool:
        """Delete a chat message by id. Returns False if it did not exist."""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM chat_messages WHERE id = ?", (message_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted

    @staticmethod
    def clear_all(group_id: Optional[str] = None) -> int:
        """Delete chat messages for a channel (None = global). Returns count."""
        conn = get_db()
        cursor = conn.cursor()

        if group_id is None:
            cursor.execute("DELETE FROM chat_messages WHERE group_id IS NULL")
        else:
            cursor.execute("DELETE FROM chat_messages WHERE group_id = ?", (group_id,))

        count = cursor.rowcount
        conn.commit()
        conn.close()

        return count

    @staticmethod
    def is_group_member(user_id: str, group_id: str) -> bool:
        """Check whether a user belongs to a friend group"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT 1 FROM group_members WHERE group_id = ? AND user_id = ?",
            (group_id, user_id)
        )
        member = cursor.fetchone() is not None
        conn.close()
        return member

    @staticmethod
    def get_group_id_by_name(name: str) -> Optional[str]:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM friend_groups WHERE name = ?", (name,))
        row = cursor.fetchone()
        conn.close()
        return row[0] if row else None

    @staticmethod
    def get_users_by_ids(user_ids: List[str]) -> List[dict]:
        """Get username/role details for a list of user ids"""
        if not user_ids:
            return []

        conn = get_db()
        cursor = conn.cursor()

        placeholders = ','.join(['?' for _ in user_ids])
        cursor.execute(f'''
            SELECT id, username, role FROM users WHERE id IN ({placeholders})
        ''', user_ids)

        users = [dict_from_row(row) for row in cursor.fetchall()]
        conn.close()

        return users
