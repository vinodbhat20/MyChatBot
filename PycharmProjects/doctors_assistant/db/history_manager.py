"""
history_manager – thin DB layer for conversation sessions and messages.
"""

from db.connection import execute_query


def create_session() -> int:
    """Insert a new conversation session and return its id."""
    rows = execute_query(
        "INSERT INTO conversation_sessions DEFAULT VALUES RETURNING id",
        fetch=True,
    )
    return rows[0]["id"]


def close_session(session_id: int) -> None:
    """Mark a session as ended."""
    execute_query(
        "UPDATE conversation_sessions SET ended_at = NOW() WHERE id = %s",
        (session_id,),
        fetch=False,
    )


def save_message(session_id: int, role: str, content: str, token_count: int = 0) -> None:
    """Persist a single user or assistant message."""
    execute_query(
        """
        INSERT INTO conversation_messages (session_id, role, content, token_count)
        VALUES (%s, %s, %s, %s)
        """,
        (session_id, role, content, token_count),
        fetch=False,
    )


def update_session_summary(session_id: int, summary: str) -> None:
    """Store (or overwrite) the rolling summary for a session."""
    execute_query(
        "UPDATE conversation_sessions SET summary = %s WHERE id = %s",
        (summary, session_id),
        fetch=False,
    )


def get_session_messages(session_id: int) -> list[dict]:
    """Return all messages for a session in chronological order."""
    rows = execute_query(
        """
        SELECT role, content, token_count, created_at
        FROM conversation_messages
        WHERE session_id = %s
        ORDER BY created_at
        """,
        (session_id,),
        fetch=True,
    )
    return [dict(r) for r in rows]