"""分析エンドポイント"""

from typing import Optional
from urllib.parse import quote

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

from api.schemas import AnalysisResponse, ErrorResponse
from api.services.analysis_service import (
    AnalysisServiceError,
    extract_text_from_upload,
    format_analysis_response,
    generate_analysis_pdf,
    run_analysis,
)

router = APIRouter()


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
def analyze(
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
        result = run_analysis(
            resume_text=resume_content,
            jd_text=jd_content,
            mock=mock
        )
    except AnalysisServiceError as e:
        raise HTTPException(status_code=500, detail=str(e))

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
def analyze_pdf(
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
        result = run_analysis(
            resume_text=resume_content,
            jd_text=jd_content,
            mock=mock
        )
    except AnalysisServiceError as e:
        raise HTTPException(status_code=500, detail=str(e))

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
