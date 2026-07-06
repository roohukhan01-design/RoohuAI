"""Task Memory - Store and retrieve completed task executions."""

import json
import os
import sqlite3
from typing import Any

from brain.task_engine import TaskExecution
from config.logging_config import logger


class TaskMemory:
    """Persistent storage for task execution history."""

    def __init__(self, db_path: str = "memory/tasks.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Initialize the database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id TEXT PRIMARY KEY,
                    goal TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    started_at TEXT,
                    completed_at TEXT,
                    total_time REAL,
                    tools_used TEXT,
                    final_result TEXT,
                    error TEXT,
                    steps TEXT
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_tasks_created 
                ON tasks(created_at DESC)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_tasks_status 
                ON tasks(status)
            """)

    def save_task(self, task: TaskExecution) -> bool:
        """Save a task execution to memory."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                steps_json = json.dumps([
                    {
                        "step_id": s.step_id,
                        "description": s.description,
                        "agent": s.agent,
                        "tool": s.tool,
                        "status": s.status.value if hasattr(s.status, 'value') else str(s.status),
                        "result": s.result,
                        "error": s.error,
                        "start_time": s.start_time.isoformat() if s.start_time else None,
                        "end_time": s.end_time.isoformat() if s.end_time else None,
                        "retry_count": s.retry_count
                    }
                    for s in task.steps
                ])

                conn.execute("""
                    INSERT OR REPLACE INTO tasks 
                    (task_id, goal, status, created_at, started_at, completed_at, 
                     total_time, tools_used, final_result, error, steps)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    task.task_id,
                    task.goal,
                    task.status,
                    task.created_at.isoformat(),
                    task.started_at.isoformat() if task.started_at else None,
                    task.completed_at.isoformat() if task.completed_at else None,
                    task.total_time,
                    json.dumps(task.tools_used),
                    task.final_result,
                    task.error,
                    steps_json
                ))
            logger.info(f"Saved task to memory: {task.task_id}")
            return True
        except Exception as e:
            logger.exception(f"Failed to save task: {e}")
            return False

    def get_task(self, task_id: str) -> dict[str, Any] | None:
        """Retrieve a specific task by ID."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute(
                    "SELECT * FROM tasks WHERE task_id = ?",
                    (task_id,)
                )
                row = cursor.fetchone()
                if row:
                    return self._row_to_dict(row)
                return None
        except Exception as e:
            logger.exception(f"Failed to get task: {e}")
            return None

    def get_recent_tasks(self, limit: int = 50, status: str | None = None) -> list[dict[str, Any]]:
        """Get recent task executions."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row

                query = "SELECT * FROM tasks"
                params = []

                if status:
                    query += " WHERE status = ?"
                    params.append(status)

                query += " ORDER BY created_at DESC LIMIT ?"
                params.append(limit)

                cursor = conn.execute(query, params)
                rows = cursor.fetchall()

                return [self._row_to_dict(row) for row in rows]
        except Exception as e:
            logger.exception(f"Failed to get recent tasks: {e}")
            return []

    def get_task_stats(self) -> dict[str, Any]:
        """Get statistics about task executions."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    SELECT 
                        COUNT(*) as total,
                        SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed,
                        SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed,
                        SUM(CASE WHEN status = 'running' THEN 1 ELSE 0 END) as running,
                        AVG(total_time) as avg_time,
                        SUM(total_time) as total_time
                    FROM tasks
                """)
                row = cursor.fetchone()

                return {
                    "total": row[0] or 0,
                    "completed": row[1] or 0,
                    "failed": row[2] or 0,
                    "running": row[3] or 0,
                    "avg_time": round(row[4] or 0, 2),
                    "total_time": round(row[5] or 0, 2)
                }
        except Exception as e:
            logger.exception(f"Failed to get task stats: {e}")
            return {}

    def search_tasks(self, query: str, limit: int = 20) -> list[dict[str, Any]]:
        """Search tasks by goal or result content."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute(
                    """SELECT * FROM tasks 
                       WHERE goal LIKE ? OR final_result LIKE ?
                       ORDER BY created_at DESC LIMIT ?""",
                    (f"%{query}%", f"%{query}%", limit)
                )
                rows = cursor.fetchall()
                return [self._row_to_dict(row) for row in rows]
        except Exception as e:
            logger.exception(f"Failed to search tasks: {e}")
            return []

    def delete_task(self, task_id: str) -> bool:
        """Delete a task from memory."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("DELETE FROM tasks WHERE task_id = ?", (task_id,))
            return True
        except Exception as e:
            logger.exception(f"Failed to delete task: {e}")
            return False

    def clear_all(self) -> bool:
        """Clear all task history."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("DELETE FROM tasks")
            return True
        except Exception as e:
            logger.exception(f"Failed to clear tasks: {e}")
            return False

    def _row_to_dict(self, row) -> dict[str, Any]:
        """Convert database row to dictionary with parsed JSON fields."""
        d = dict(row)
        if d.get('tools_used'):
            d['tools_used'] = json.loads(d['tools_used'])
        if d.get('steps'):
            d['steps'] = json.loads(d['steps'])
        return d


# Global task memory instance
task_memory = TaskMemory()


def save_task_execution(task) -> bool:
    """Save a task execution to memory."""
    return task_memory.save_task(task)


def get_task_history(limit: int = 50, status: str | None = None):
    """Get recent task history."""
    return task_memory.get_recent_tasks(limit, status)


def get_task_statistics():
    """Get task execution statistics."""
    return task_memory.get_task_stats()


def search_task_history(query: str, limit: int = 20):
    """Search task history."""
    return task_memory.search_tasks(query, limit)
