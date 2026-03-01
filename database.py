"""SQLiteデータベース管理モジュール"""

import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

# データベースファイルのパス
DB_DIR = Path(__file__).parent / "data"
DB_PATH = DB_DIR / "recruitment.db"


def get_connection() -> sqlite3.Connection:
    """データベース接続を取得する"""
    # dataディレクトリがなければ作成
    DB_DIR.mkdir(exist_ok=True)

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row  # 辞書形式でアクセス可能にする
    return conn


def init_db() -> None:
    """データベースを初期化する（テーブル作成）"""
    conn = get_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS saved_jobs (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                company TEXT,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
    finally:
        conn.close()


def create_job(title: str, content: str, company: Optional[str] = None) -> dict:
    """求人票を保存する"""
    conn = get_connection()
    try:
        job_id = str(uuid.uuid4())
        now = datetime.now().isoformat()

        conn.execute(
            """
            INSERT INTO saved_jobs (id, title, company, content, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (job_id, title, company, content, now, now)
        )
        conn.commit()

        return {
            "id": job_id,
            "title": title,
            "company": company,
            "created_at": now
        }
    finally:
        conn.close()


def get_all_jobs() -> list[dict]:
    """保存済み求人票の一覧を取得する（contentは含めない）"""
    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            SELECT id, title, company, created_at
            FROM saved_jobs
            ORDER BY created_at DESC
            """
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_job_by_id(job_id: str) -> Optional[dict]:
    """特定の求人票を取得する（content含む）"""
    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            SELECT id, title, company, content, created_at, updated_at
            FROM saved_jobs
            WHERE id = ?
            """,
            (job_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def delete_job(job_id: str) -> bool:
    """求人票を削除する"""
    conn = get_connection()
    try:
        cursor = conn.execute(
            "DELETE FROM saved_jobs WHERE id = ?",
            (job_id,)
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


# モジュール読み込み時にテーブルを初期化
init_db()
