"""SQLiteデータベース管理モジュール"""

import json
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
        # 求人票テーブル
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
        # 分析履歴テーブル
        conn.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id TEXT PRIMARY KEY,
                candidate_name TEXT NOT NULL,
                job_title TEXT,
                job_id TEXT,
                total_score INTEGER,
                recommendation_priority TEXT,
                result_json TEXT NOT NULL,
                resume_text TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (job_id) REFERENCES saved_jobs(id) ON DELETE SET NULL
            )
        """)
        # 既存DBへのカラム追加（カジュアル面談コメント・面談後再評価）
        cursor = conn.execute("PRAGMA table_info(analysis_history)")
        existing_columns = {row["name"] for row in cursor.fetchall()}
        for column, column_type in [
            ("interview_comment", "TEXT"),
            ("reevaluation_json", "TEXT"),
            ("reevaluated_at", "TIMESTAMP"),
        ]:
            if column not in existing_columns:
                conn.execute(f"ALTER TABLE analysis_history ADD COLUMN {column} {column_type}")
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


# =============================================
# 分析履歴関連
# =============================================

def save_analysis_history(
    candidate_name: str,
    job_title: str,
    total_score: int,
    recommendation_priority: str,
    result_json: dict,
    resume_text: str = None,
    job_id: str = None
) -> dict:
    """
    分析結果を履歴として保存する。

    Args:
        candidate_name: 候補者名
        job_title: 求人ポジション名
        total_score: 合計スコア
        recommendation_priority: 推薦優先度（A/B/C/D）
        result_json: AnalysisResponseをdict化したもの
        resume_text: 履歴書原文（PDF再生成用）
        job_id: 紐付ける求人票ID（任意）

    Returns:
        {"id": "生成されたUUID"}
    """
    conn = get_connection()
    try:
        history_id = str(uuid.uuid4())
        now = datetime.now().isoformat()
        result_json_str = json.dumps(result_json, ensure_ascii=False)

        conn.execute(
            """
            INSERT INTO analysis_history
            (id, candidate_name, job_title, job_id, total_score, recommendation_priority, result_json, resume_text, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (history_id, candidate_name, job_title, job_id, total_score, recommendation_priority, result_json_str, resume_text, now)
        )
        conn.commit()
        return {"id": history_id}
    finally:
        conn.close()


def get_analysis_history_list(limit: int = 20, offset: int = 0) -> list[dict]:
    """
    履歴一覧を取得（result_json, resume_text は除外してサマリーのみ返す）。
    created_atの降順（新しい順）。

    Returns:
        [{"id", "candidate_name", "job_title", "total_score",
          "recommendation_priority", "created_at"}, ...]
    """
    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            SELECT id, candidate_name, job_title, total_score, recommendation_priority, created_at
            FROM analysis_history
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset)
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_analysis_history_by_id(history_id: str) -> Optional[dict]:
    """
    特定の履歴を詳細取得（result_json, resume_text 含む）。
    result_json は json.loads して dict に戻して返す。
    見つからなければ None。
    """
    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            SELECT id, candidate_name, job_title, total_score, recommendation_priority, result_json, resume_text,
                   interview_comment, reevaluation_json, reevaluated_at, created_at
            FROM analysis_history
            WHERE id = ?
            """,
            (history_id,)
        )
        row = cursor.fetchone()
        if not row:
            return None

        result = dict(row)
        result["result_json"] = json.loads(result["result_json"])
        if result.get("reevaluation_json"):
            try:
                result["reevaluation_json"] = json.loads(result["reevaluation_json"])
            except (json.JSONDecodeError, TypeError):
                result["reevaluation_json"] = None
        return result
    finally:
        conn.close()


def save_interview_comment(history_id: str, comment: str) -> bool:
    """カジュアル面談後のコメントを保存する。成功 True / 履歴なし False。"""
    conn = get_connection()
    try:
        cursor = conn.execute(
            "UPDATE analysis_history SET interview_comment = ? WHERE id = ?",
            (comment, history_id)
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def save_reevaluation(history_id: str, reevaluation_json: dict) -> Optional[str]:
    """
    面談後の再評価結果を保存する。

    Returns:
        保存時刻のISO文字列（履歴が見つからない場合は None）
    """
    conn = get_connection()
    try:
        now = datetime.now().isoformat()
        reevaluation_str = json.dumps(reevaluation_json, ensure_ascii=False)
        cursor = conn.execute(
            "UPDATE analysis_history SET reevaluation_json = ?, reevaluated_at = ? WHERE id = ?",
            (reevaluation_str, now, history_id)
        )
        conn.commit()
        return now if cursor.rowcount > 0 else None
    finally:
        conn.close()


def delete_analysis_history(history_id: str) -> bool:
    """履歴を削除。成功 True / 見つからない False。"""
    conn = get_connection()
    try:
        cursor = conn.execute(
            "DELETE FROM analysis_history WHERE id = ?",
            (history_id,)
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def search_analysis_history(query: str) -> list[dict]:
    """
    candidate_name で LIKE 検索。
    result_json, resume_text は除外。
    戻り値は get_analysis_history_list と同じ形式。
    """
    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            SELECT id, candidate_name, job_title, total_score, recommendation_priority, created_at
            FROM analysis_history
            WHERE candidate_name LIKE ?
            ORDER BY created_at DESC
            """,
            (f"%{query}%",)
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_analysis_history_count() -> int:
    """履歴の総件数を返す。"""
    conn = get_connection()
    try:
        cursor = conn.execute("SELECT COUNT(*) as count FROM analysis_history")
        row = cursor.fetchone()
        return row["count"] if row else 0
    finally:
        conn.close()


def get_analysis_history_list_full(limit: int = 1000, offset: int = 0) -> list[dict]:
    """
    履歴一覧を取得（result_json 含む。CSVエクスポート等で使用）。
    result_json は json.loads して dict に戻して返す。
    created_atの降順（新しい順）。
    """
    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            SELECT id, candidate_name, job_title, total_score, recommendation_priority, result_json, created_at
            FROM analysis_history
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset)
        )
        rows = cursor.fetchall()
        results = []
        for row in rows:
            item = dict(row)
            if item.get("result_json"):
                try:
                    item["result_json"] = json.loads(item["result_json"])
                except (json.JSONDecodeError, TypeError):
                    item["result_json"] = {}
            else:
                item["result_json"] = {}
            results.append(item)
        return results
    finally:
        conn.close()


# モジュール読み込み時にテーブルを初期化
init_db()
