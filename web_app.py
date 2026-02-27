"""
採用支援ツール - Webアプリケーション

FastAPIを使用したローカルWebアプリケーション。
履歴書・職務経歴書と求人票をアップロードまたはテキスト入力し、
候補者分析と面談準備PDF生成を行います。
"""

import os
import uuid
import shutil
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Request, Form, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from orchestrator import process_candidate_files, AnalysisResult

# アプリケーション設定
BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"

# ディレクトリ作成
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# FastAPIアプリケーション
app = FastAPI(
    title="採用支援ツール",
    description="履歴書・職務経歴書と求人票から面談準備PDFを自動生成",
    version="1.0.0"
)

# 静的ファイルとテンプレート
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

# セッションデータ（簡易実装：本番では Redis 等を使用）
# キー: セッションID、値: AnalysisResult
session_results: dict[str, dict] = {}


def save_uploaded_file(upload_file: UploadFile, session_id: str) -> Path:
    """
    アップロードされたファイルを保存する

    Args:
        upload_file: アップロードされたファイル
        session_id: セッションID

    Returns:
        保存されたファイルのパス
    """
    session_dir = UPLOAD_DIR / session_id
    session_dir.mkdir(exist_ok=True)

    # 安全なファイル名を生成
    original_name = Path(upload_file.filename).name
    file_path = session_dir / original_name

    with open(file_path, "wb") as f:
        shutil.copyfileobj(upload_file.file, f)

    return file_path


def cleanup_session(session_id: str):
    """
    セッションのファイルをクリーンアップする

    Args:
        session_id: セッションID
    """
    session_upload_dir = UPLOAD_DIR / session_id
    if session_upload_dir.exists():
        shutil.rmtree(session_upload_dir)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """トップページ（入力フォーム）"""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "title": "採用支援ツール"
    })


@app.post("/analyze", response_class=HTMLResponse)
async def analyze(
    request: Request,
    resume_file: Optional[UploadFile] = File(None),
    resume_text: Optional[str] = Form(None),
    jd_file: Optional[UploadFile] = File(None),
    jd_text: Optional[str] = Form(None),
    use_mock: bool = Form(False)
):
    """
    分析を実行する

    履歴書・職務経歴書と求人票を受け取り、分析を実行して結果画面を表示する。
    """
    session_id = str(uuid.uuid4())

    # 入力検証
    has_resume = (resume_file and resume_file.filename) or (resume_text and resume_text.strip())
    has_jd = (jd_file and jd_file.filename) or (jd_text and jd_text.strip())

    if not has_resume:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "title": "採用支援ツール",
            "error": "履歴書・職務経歴書のファイルまたはテキストを入力してください"
        })

    if not has_jd:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "title": "採用支援ツール",
            "error": "求人票のファイルまたはテキストを入力してください"
        })

    try:
        # ファイルの保存
        resume_path = None
        jd_path = None

        if resume_file and resume_file.filename:
            resume_path = str(save_uploaded_file(resume_file, session_id))

        if jd_file and jd_file.filename:
            jd_path = str(save_uploaded_file(jd_file, session_id))

        # 分析実行
        result = process_candidate_files(
            resume_path=resume_path,
            resume_text=resume_text if resume_text and resume_text.strip() else None,
            jd_path=jd_path,
            jd_text=jd_text if jd_text and jd_text.strip() else None,
            use_mock=use_mock,
            generate_pdf_output=True,
            output_dir=str(OUTPUT_DIR)
        )

        if not result.success:
            return templates.TemplateResponse("index.html", {
                "request": request,
                "title": "採用支援ツール",
                "error": result.error_message
            })

        # セッションに結果を保存
        session_results[session_id] = {
            "result": result,
            "analysis_data": result.analysis_data,
            "pdf_path": result.pdf_path
        }

        # 結果画面へリダイレクト
        return RedirectResponse(url=f"/result/{session_id}", status_code=303)

    except Exception as e:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "title": "採用支援ツール",
            "error": f"予期しないエラーが発生しました: {str(e)}"
        })


@app.get("/result/{session_id}", response_class=HTMLResponse)
async def result(request: Request, session_id: str):
    """結果画面"""
    if session_id not in session_results:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "title": "採用支援ツール",
            "error": "セッションが見つかりません。もう一度分析を実行してください。"
        })

    session_data = session_results[session_id]
    analysis_data = session_data["analysis_data"]

    # 分析データの展開
    candidate = analysis_data.get("candidate", {})
    scoring = analysis_data.get("scoring", {})
    questions = analysis_data.get("questions", {})
    interviewer_memo = analysis_data.get("interviewer_memo", {})
    job_description = analysis_data.get("job_description", {})

    # 推薦優先度の説明
    priority_labels = {
        "A": "即面談推奨",
        "B": "条件次第",
        "C": "保留",
        "D": "不推薦"
    }
    priority = interviewer_memo.get("recommendation_priority", "-")
    priority_label = priority_labels.get(priority, "不明")

    return templates.TemplateResponse("result.html", {
        "request": request,
        "title": "分析結果",
        "session_id": session_id,
        "candidate": candidate,
        "scoring": scoring,
        "questions": questions,
        "interviewer_memo": interviewer_memo,
        "job_description": job_description,
        "priority": priority,
        "priority_label": priority_label,
        "has_pdf": session_data.get("pdf_path") is not None
    })


@app.get("/download/{session_id}")
async def download_pdf(session_id: str):
    """生成されたPDFをダウンロード"""
    if session_id not in session_results:
        raise HTTPException(status_code=404, detail="セッションが見つかりません")

    pdf_path = session_results[session_id].get("pdf_path")
    if not pdf_path or not Path(pdf_path).exists():
        raise HTTPException(status_code=404, detail="PDFファイルが見つかりません")

    return FileResponse(
        path=pdf_path,
        filename=Path(pdf_path).name,
        media_type="application/pdf"
    )


@app.get("/health")
async def health_check():
    """ヘルスチェック"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
