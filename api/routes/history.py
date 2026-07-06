"""分析履歴エンドポイント"""

import csv
import io

from urllib.parse import quote

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response

from api.schemas import (
    HistorySaveRequest,
    HistorySaveResponse,
    HistoryListItem,
    HistoryListResponse,
    HistoryDetailResponse,
    InterviewCommentRequest,
    ReevaluationResult,
    ReevaluateResponse,
)
import database
from api.services.analysis_service import (
    generate_analysis_pdf,
    convert_response_to_analyzer_format,
    run_reevaluation,
    AnalysisServiceError,
)

router = APIRouter()


@router.post(
    "/history",
    response_model=HistorySaveResponse,
    summary="分析結果を履歴に保存",
)
def save_history(req: HistorySaveRequest) -> HistorySaveResponse:
    result = database.save_analysis_history(
        candidate_name=req.candidate_name,
        job_title=req.job_title,
        total_score=req.total_score,
        recommendation_priority=req.recommendation_priority,
        result_json=req.result_json,
        resume_text=req.resume_text,
        job_id=req.job_id,
    )
    return HistorySaveResponse(id=result["id"])


@router.get(
    "/history",
    response_model=HistoryListResponse,
    summary="履歴一覧を取得",
)
def list_history(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> HistoryListResponse:
    items = database.get_analysis_history_list(limit=limit, offset=offset)
    total = database.get_analysis_history_count()
    return HistoryListResponse(
        history=[HistoryListItem(**item) for item in items],
        total=total,
    )


@router.get(
    "/history/search",
    response_model=HistoryListResponse,
    summary="候補者名で履歴を検索",
)
def search_history(q: str = Query("")) -> HistoryListResponse:
    if not q.strip():
        return HistoryListResponse(history=[], total=0)
    items = database.search_analysis_history(q.strip())
    return HistoryListResponse(
        history=[HistoryListItem(**item) for item in items],
        total=len(items),
    )


@router.get(
    "/history/export/csv",
    summary="分析履歴をCSVでエクスポート",
    responses={200: {"content": {"text/csv": {}}}},
)
def export_history_csv() -> Response:
    """全履歴をCSV形式でダウンロード"""
    items = database.get_analysis_history_list_full(limit=1000, offset=0)

    output = io.StringIO()
    writer = csv.writer(output)

    # ヘッダー行
    writer.writerow([
        "分析日時",
        "候補者名",
        "求人ポジション",
        "総合スコア",
        "MUST スコア",
        "WANT スコア",
        "ポテンシャル",
        "推薦優先度",
    ])

    for item in items:
        # result_json は get_analysis_history_list_full で dict に変換済み
        result = item.get("result_json", {})
        try:
            score = result.get("score", {})
            must_score = score.get("must", {}).get("score", "")
            want_score = score.get("want", {}).get("score", "")
            potential_score = score.get("potential", {}).get("score", "")
        except AttributeError:
            must_score = ""
            want_score = ""
            potential_score = ""

        writer.writerow([
            item.get("created_at", ""),
            item.get("candidate_name", ""),
            item.get("job_title", ""),
            item.get("total_score", ""),
            must_score,
            want_score,
            potential_score,
            item.get("recommendation_priority", ""),
        ])

    csv_content = output.getvalue()
    output.close()

    # BOM付きUTF-8（Excel で文字化けしない）
    bom = "\ufeff"

    return Response(
        content=bom + csv_content,
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{quote('分析履歴.csv')}"
        }
    )


@router.get(
    "/history/{history_id}",
    response_model=HistoryDetailResponse,
    summary="特定の履歴詳細を取得",
)
def get_history(history_id: str) -> HistoryDetailResponse:
    detail = database.get_analysis_history_by_id(history_id)
    if not detail:
        raise HTTPException(status_code=404, detail="履歴が見つかりません")
    return HistoryDetailResponse(**detail)


@router.get(
    "/history/{history_id}/pdf",
    summary="履歴からPDFを再生成してダウンロード",
    responses={200: {"content": {"application/pdf": {}}}},
)
def download_history_pdf(history_id: str) -> Response:
    """
    result_json からanalyzerの元データ構造を復元し、
    既存の generate_analysis_pdf() でPDFを再生成する。
    """
    detail = database.get_analysis_history_by_id(history_id)
    if not detail:
        raise HTTPException(status_code=404, detail="履歴が見つかりません")

    result_json = detail["result_json"]  # dict（json.loads済み）
    resume_text = detail.get("resume_text", "")

    # result_json は AnalysisResponse形式なので、
    # pdf_generator が要求する analyzer 形式に戻す変換が必要。
    analyzer_data = convert_response_to_analyzer_format(result_json)

    try:
        filename, pdf_data = generate_analysis_pdf(analyzer_data, resume_text or "")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF生成エラー: {e}")

    encoded_filename = quote(filename, safe="")
    return Response(
        content=pdf_data,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"
        },
    )


@router.put(
    "/history/{history_id}/interview-comment",
    summary="カジュアル面談後のコメントを保存",
)
def save_interview_comment(history_id: str, req: InterviewCommentRequest) -> dict:
    saved = database.save_interview_comment(history_id, req.comment)
    if not saved:
        raise HTTPException(status_code=404, detail="履歴が見つかりません")
    return {"message": "面談コメントを保存しました", "id": history_id}


@router.post(
    "/history/{history_id}/reevaluate",
    response_model=ReevaluateResponse,
    summary="面談コメントを踏まえて再評価を実行",
)
async def reevaluate_history(history_id: str, req: InterviewCommentRequest) -> ReevaluateResponse:
    """
    書類ベースの分析結果（result_json）と面談コメントをClaudeに渡して再評価し、
    結果を履歴に保存する。書類時点の評価は上書きせず、再評価として別に保持する。
    """
    if not req.comment.strip():
        raise HTTPException(status_code=400, detail="面談コメントを入力してください")

    detail = database.get_analysis_history_by_id(history_id)
    if not detail:
        raise HTTPException(status_code=404, detail="履歴が見つかりません")

    # コメントも合わせて保存する（再評価の根拠として残す）
    database.save_interview_comment(history_id, req.comment)

    try:
        reevaluation = await run_reevaluation(
            result_json=detail["result_json"],
            interview_comment=req.comment,
        )
    except AnalysisServiceError as e:
        raise HTTPException(status_code=500, detail=str(e))

    reevaluated_at = database.save_reevaluation(history_id, reevaluation)
    if not reevaluated_at:
        raise HTTPException(status_code=404, detail="履歴が見つかりません")

    return ReevaluateResponse(
        id=history_id,
        reevaluation=ReevaluationResult(**reevaluation),
        reevaluated_at=reevaluated_at,
    )


@router.delete(
    "/history/{history_id}",
    summary="履歴を削除",
)
def delete_history(history_id: str) -> dict:
    deleted = database.delete_analysis_history(history_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="履歴が見つかりません")
    return {"message": "削除しました", "id": history_id}
