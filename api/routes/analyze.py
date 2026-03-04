"""分析エンドポイント"""

from pathlib import Path
from typing import Optional
from urllib.parse import quote

from fastapi import APIRouter, Body, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

from api.schemas import AnalysisResponse, ErrorResponse
from api.services.analysis_service import (
    AnalysisServiceError,
    convert_response_to_analyzer_format,
    extract_text_from_upload,
    format_analysis_response,
    generate_analysis_pdf,
    run_analysis,
)

router = APIRouter()


def _analysis_error_status_code(error_message: str) -> int:
    """AnalysisServiceErrorのメッセージからHTTPステータスコードを判定する"""
    if "APIキー" in error_message:
        return 401
    elif "レート制限" in error_message or "混雑" in error_message:
        return 503
    elif "接続" in error_message:
        return 502
    else:
        return 500

# ファイルアップロード制限
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
}
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def validate_upload_file(file: UploadFile) -> None:
    """アップロードファイルのバリデーション"""
    # ファイル名の拡張子チェック
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"非対応のファイル形式です: {ext}。PDF, Word, テキストファイルに対応しています。"
        )

    # ファイルサイズチェック（末尾にシークしてサイズ取得後、先頭に巻き戻す）
    file.file.seek(0, 2)  # 末尾にシーク
    size = file.file.tell()
    file.file.seek(0)  # 先頭に戻す
    if size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"ファイルサイズが上限（10MB）を超えています: {size / 1024 / 1024:.1f}MB"
        )


@router.post(
    "/analyze",
    response_model=AnalysisResponse,
    responses={
        400: {"model": ErrorResponse, "description": "入力エラー"},
        500: {"model": ErrorResponse, "description": "サーバーエラー"},
    },
    summary="履歴書・求人票の分析",
    description="履歴書/職務経歴書と求人票を分析し、JSON形式で結果を返します"
)
async def analyze(
    resume_file: Optional[UploadFile] = File(None, description="履歴書・職務経歴書（PDF/Word/TXT）"),
    jd_file: Optional[UploadFile] = File(None, description="求人票（PDF/Word/TXT）"),
    resume_text: Optional[str] = Form(None, description="履歴書・職務経歴書（テキスト直接入力）"),
    jd_text: Optional[str] = Form(None, description="求人票（テキスト直接入力）"),
    mock: bool = Form(False, description="モックモード（テスト用）"),
) -> AnalysisResponse:
    """
    履歴書・職務経歴書と求人票を分析する

    ファイルアップロードまたはテキスト直接入力のどちらかで指定してください。

    Args:
        resume_file: 履歴書・職務経歴書のファイル（PDF/TXT）
        jd_file: 求人票のファイル（PDF/TXT）
        resume_text: 履歴書・職務経歴書のテキスト（直接入力）
        jd_text: 求人票のテキスト（直接入力）
        mock: モックモードで実行するかどうか

    Returns:
        分析結果のJSON

    Raises:
        HTTPException: 入力エラーまたは処理エラー
    """
    # ファイルバリデーション
    if resume_file and resume_file.filename:
        validate_upload_file(resume_file)
    if jd_file and jd_file.filename:
        validate_upload_file(jd_file)

    # 履歴書テキストの取得
    if resume_file and resume_file.filename:
        try:
            resume_content = extract_text_from_upload(resume_file.file, resume_file.filename)
        except AnalysisServiceError as e:
            raise HTTPException(status_code=400, detail=str(e))
    elif resume_text:
        resume_content = resume_text.strip()
        if not resume_content:
            raise HTTPException(status_code=400, detail="履歴書・職務経歴書のテキストが空です")
    else:
        raise HTTPException(
            status_code=400,
            detail="履歴書・職務経歴書はファイル（resume_file）またはテキスト（resume_text）のいずれかを指定してください"
        )

    # 求人票テキストの取得
    if jd_file and jd_file.filename:
        try:
            jd_content = extract_text_from_upload(jd_file.file, jd_file.filename)
        except AnalysisServiceError as e:
            raise HTTPException(status_code=400, detail=str(e))
    elif jd_text:
        jd_content = jd_text.strip()
        if not jd_content:
            raise HTTPException(status_code=400, detail="求人票のテキストが空です")
    else:
        raise HTTPException(
            status_code=400,
            detail="求人票はファイル（jd_file）またはテキスト（jd_text）のいずれかを指定してください"
        )

    # 分析実行
    try:
        result = await run_analysis(
            resume_text=resume_content,
            jd_text=jd_content,
            mock=mock
        )
    except AnalysisServiceError as e:
        error_message = str(e)
        raise HTTPException(
            status_code=_analysis_error_status_code(error_message),
            detail=error_message
        )

    # レスポンス形式に変換（パース済みテキストも含める）
    return format_analysis_response(result, jd_text=jd_content, resume_text=resume_content)


@router.post(
    "/analyze/pdf",
    responses={
        200: {
            "content": {"application/pdf": {}},
            "description": "生成されたPDFファイル",
        },
        400: {"model": ErrorResponse, "description": "入力エラー"},
        500: {"model": ErrorResponse, "description": "サーバーエラー"},
    },
    summary="履歴書・求人票の分析（PDF出力）",
    description="履歴書/職務経歴書と求人票を分析し、PDF形式で結果を返します"
)
async def analyze_pdf(
    resume_file: Optional[UploadFile] = File(None, description="履歴書・職務経歴書（PDF/Word/TXT）"),
    jd_file: Optional[UploadFile] = File(None, description="求人票（PDF/Word/TXT）"),
    resume_text: Optional[str] = Form(None, description="履歴書・職務経歴書（テキスト直接入力）"),
    jd_text: Optional[str] = Form(None, description="求人票（テキスト直接入力）"),
    mock: bool = Form(False, description="モックモード（テスト用）"),
) -> Response:
    """
    履歴書・職務経歴書と求人票を分析し、PDF形式で結果を返す

    ファイルアップロードまたはテキスト直接入力のどちらかで指定してください。

    Args:
        resume_file: 履歴書・職務経歴書のファイル（PDF/TXT）
        jd_file: 求人票のファイル（PDF/TXT）
        resume_text: 履歴書・職務経歴書のテキスト（直接入力）
        jd_text: 求人票のテキスト（直接入力）
        mock: モックモードで実行するかどうか

    Returns:
        生成されたPDFファイル

    Raises:
        HTTPException: 入力エラーまたは処理エラー
    """
    # ファイルバリデーション
    if resume_file and resume_file.filename:
        validate_upload_file(resume_file)
    if jd_file and jd_file.filename:
        validate_upload_file(jd_file)

    # 履歴書テキストの取得
    if resume_file and resume_file.filename:
        try:
            resume_content = extract_text_from_upload(resume_file.file, resume_file.filename)
        except AnalysisServiceError as e:
            raise HTTPException(status_code=400, detail=str(e))
    elif resume_text:
        resume_content = resume_text.strip()
        if not resume_content:
            raise HTTPException(status_code=400, detail="履歴書・職務経歴書のテキストが空です")
    else:
        raise HTTPException(
            status_code=400,
            detail="履歴書・職務経歴書はファイル（resume_file）またはテキスト（resume_text）のいずれかを指定してください"
        )

    # 求人票テキストの取得
    if jd_file and jd_file.filename:
        try:
            jd_content = extract_text_from_upload(jd_file.file, jd_file.filename)
        except AnalysisServiceError as e:
            raise HTTPException(status_code=400, detail=str(e))
    elif jd_text:
        jd_content = jd_text.strip()
        if not jd_content:
            raise HTTPException(status_code=400, detail="求人票のテキストが空です")
    else:
        raise HTTPException(
            status_code=400,
            detail="求人票はファイル（jd_file）またはテキスト（jd_text）のいずれかを指定してください"
        )

    # 分析実行
    try:
        result = await run_analysis(
            resume_text=resume_content,
            jd_text=jd_content,
            mock=mock
        )
    except AnalysisServiceError as e:
        error_message = str(e)
        raise HTTPException(
            status_code=_analysis_error_status_code(error_message),
            detail=error_message
        )

    # PDF生成
    try:
        filename, pdf_data = generate_analysis_pdf(result, resume_content)
    except AnalysisServiceError as e:
        raise HTTPException(status_code=500, detail=str(e))

    # PDFレスポンスを返す
    # 日本語ファイル名をRFC 5987形式でエンコード
    encoded_filename = quote(filename, safe='')
    return Response(
        content=pdf_data,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"
        }
    )


@router.post(
    "/analyze/pdf-from-result",
    responses={
        200: {
            "content": {"application/pdf": {}},
            "description": "生成されたPDFファイル",
        },
        400: {"model": ErrorResponse, "description": "入力エラー"},
        500: {"model": ErrorResponse, "description": "サーバーエラー"},
    },
    summary="分析結果からPDF生成（再分析なし）",
    description="既に完了した分析結果からPDFを生成します。分析の再実行は行いません。"
)
def analyze_pdf_from_result(
    result_json: dict = Body(..., description="AnalysisResponse形式の分析結果"),
    resume_text: str = Body("", description="履歴書・職務経歴書のテキスト（原文表示用）"),
) -> Response:
    """
    既に完了した分析結果からPDFを生成する（再分析しない）。

    Args:
        result_json: AnalysisResponse形式の分析結果dict
        resume_text: 履歴書・職務経歴書のテキスト（PDF内の原文表示用）

    Returns:
        生成されたPDFファイル

    Raises:
        HTTPException: 入力エラーまたは処理エラー
    """
    try:
        # AnalysisResponse形式をanalyzer形式に逆変換
        analyzer_data = convert_response_to_analyzer_format(result_json)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"分析結果の変換に失敗しました: {e}")

    # PDF生成
    try:
        filename, pdf_data = generate_analysis_pdf(analyzer_data, resume_text)
    except AnalysisServiceError as e:
        raise HTTPException(status_code=500, detail=str(e))

    # PDFレスポンスを返す
    encoded_filename = quote(filename, safe='')
    return Response(
        content=pdf_data,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"
        }
    )
