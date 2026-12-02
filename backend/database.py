
import json
import sqlite3
import uuid

from pathlib import Path
from datetime import datetime


DB_PATH = Path(__file__).resolve().parent / "interview.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """初始化数据库，并兼容已有的面试记录表。"""

    with get_connection() as conn:
        # 1. 简历档案表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS resumes (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                file_hash TEXT NOT NULL UNIQUE,
                resume_text TEXT NOT NULL,
                uploaded_at TEXT NOT NULL
            )
        """)

        # 2. 面试记录表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS interviews (
                id TEXT PRIMARY KEY,
                resume_text TEXT NOT NULL,
                history TEXT NOT NULL,
                stage TEXT NOT NULL,
                total_turns INTEGER NOT NULL DEFAULT 0,
                completed INTEGER NOT NULL DEFAULT 0,
                summary TEXT,
                started_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        # 3. 为旧版 interviews 表增加 resume_id
        columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(interviews)"
            ).fetchall()
        }

        if "resume_id" not in columns:
            conn.execute("""
                ALTER TABLE interviews
                ADD COLUMN resume_id TEXT
            """)

        conn.commit()


# =========================================================
# 简历档案
# =========================================================

def save_resume(filename, file_hash, resume_text):
    """
    保存简历。
    根据 file_hash 去重，相同文件只保留一份档案。
    """

    with get_connection() as conn:
        existing = conn.execute("""
            SELECT id, filename, file_hash, resume_text, uploaded_at
            FROM resumes
            WHERE file_hash = ?
        """, (file_hash,)).fetchone()

        if existing:
            return {
                "resume_id": existing["id"],
                "filename": existing["filename"],
                "file_hash": existing["file_hash"],
                "resume_text": existing["resume_text"],
                "uploaded_at": existing["uploaded_at"],
                "is_duplicate": True
            }

        resume_id = str(uuid.uuid4())
        uploaded_at = datetime.now().isoformat()

        conn.execute("""
            INSERT INTO resumes (
                id, filename, file_hash, resume_text, uploaded_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            resume_id,
            filename,
            file_hash,
            resume_text,
            uploaded_at
        ))

        conn.commit()

        return {
            "resume_id": resume_id,
            "filename": filename,
            "file_hash": file_hash,
            "resume_text": resume_text,
            "uploaded_at": uploaded_at,
            "is_duplicate": False
        }


def get_all_resumes():
    """获取简历档案列表，不返回简历全文。"""

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                r.id,
                r.filename,
                r.uploaded_at,
                COUNT(i.id) AS interview_count
            FROM resumes r
            LEFT JOIN interviews i ON i.resume_id = r.id
            GROUP BY r.id
            ORDER BY r.uploaded_at DESC
        """).fetchall()

    return [
        {
            "resume_id": row["id"],
            "filename": row["filename"],
            "uploaded_at": row["uploaded_at"],
            "interview_count": row["interview_count"]
        }
        for row in rows
    ]


def get_resume(resume_id):
    """获取一份简历的完整信息。"""

    with get_connection() as conn:
        row = conn.execute("""
            SELECT id, filename, file_hash, resume_text, uploaded_at
            FROM resumes
            WHERE id = ?
        """, (resume_id,)).fetchone()

    if row is None:
        return None

    return {
        "resume_id": row["id"],
        "filename": row["filename"],
        "file_hash": row["file_hash"],
        "resume_text": row["resume_text"],
        "uploaded_at": row["uploaded_at"]
    }


def delete_resume(resume_id):
    """
    删除简历。
    如果简历已经关联面试记录，则不允许删除。
    """

    with get_connection() as conn:
        row = conn.execute("""
            SELECT id FROM resumes WHERE id = ?
        """, (resume_id,)).fetchone()

        if row is None:
            return "not_found"

        linked = conn.execute("""
            SELECT COUNT(*) AS total
            FROM interviews
            WHERE resume_id = ?
        """, (resume_id,)).fetchone()["total"]

        if linked > 0:
            return "has_interviews"

        conn.execute("""
            DELETE FROM resumes WHERE id = ?
        """, (resume_id,))

        conn.commit()

    return "deleted"


# =========================================================
# 面试记录
# =========================================================

def save_session(session):
    """保存或更新面试会话。"""

    now = datetime.now().isoformat()

    history_json = json.dumps(
        session.get("history", []),
        ensure_ascii=False
    )

    summary = session.get("summary")

    summary_json = (
        json.dumps(summary, ensure_ascii=False)
        if summary is not None else None
    )

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO interviews (
                id,
                resume_id,
                resume_text,
                history,
                stage,
                total_turns,
                completed,
                summary,
                started_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                resume_id = excluded.resume_id,
                resume_text = excluded.resume_text,
                history = excluded.history,
                stage = excluded.stage,
                total_turns = excluded.total_turns,
                completed = excluded.completed,
                summary = excluded.summary,
                updated_at = excluded.updated_at
        """, (
            session["session_id"],
            session.get("resume_id"),
            session["resume_text"],
            history_json,
            session["stage"],
            session["total_turns"],
            int(session["completed"]),
            summary_json,
            session["started_at"],
            now
        ))

        conn.commit()


def get_session_from_db(session_id):
    """从数据库读取完整面试会话。"""

    with get_connection() as conn:
        row = conn.execute("""
            SELECT * FROM interviews WHERE id = ?
        """, (session_id,)).fetchone()

    if row is None:
        return None

    return {
        "session_id": row["id"],
        "resume_id": row["resume_id"],
        "resume_text": row["resume_text"],
        "history": json.loads(row["history"]),
        "stage": row["stage"],
        "total_turns": row["total_turns"],
        "completed": bool(row["completed"]),
        "summary": (
            json.loads(row["summary"])
            if row["summary"] else None
        ),
        "started_at": row["started_at"]
    }


def get_all_sessions():
    """获取面试记录列表。对话内容通过详情接口单独获取。"""

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                id,
                resume_id,
                resume_text,
                stage,
                total_turns,
                completed,
                summary,
                started_at,
                updated_at
            FROM interviews
            ORDER BY started_at DESC
        """).fetchall()

    result = []

    for row in rows:
        summary = (
            json.loads(row["summary"])
            if row["summary"] else None
        )

        candidate_info = (
            summary.get("candidate_info", {})
            if isinstance(summary, dict) else {}
        )

        result.append({
            "session_id": row["id"],
            "resume_id": row["resume_id"],
            "candidate_name": candidate_info.get(
                "name", "待识别"
            ),
            "position": "技术实习生",
            "stage": row["stage"],
            "total_turns": row["total_turns"],
            "completed": bool(row["completed"]),
            "has_summary": summary is not None,
            "started_at": row["started_at"],
            "updated_at": row["updated_at"]
        })

    return result


def delete_session_from_db(session_id):
    """删除一条面试记录。"""

    with get_connection() as conn:
        cursor = conn.execute("""
            DELETE FROM interviews WHERE id = ?
        """, (session_id,))

        conn.commit()

        return cursor.rowcount > 0
