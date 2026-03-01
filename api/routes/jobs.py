"""保存済み求人票エンドポイント"""

from fastapi import APIRouter, HTTPException

from api.schemas import (
    SavedJobCreate,
    SavedJobResponse,
    SavedJobListResponse,
    SavedJobListItem,
    SavedJobDetail,
)
import database

router = APIRouter()


@router.post(
    "/jobs",
    response_model=SavedJobResponse,
    summary="求人票を保存",
    description="求人票を保存します"
)
def create_job(job: SavedJobCreate) -> SavedJobResponse:
    """
    求人票を保存するエンドポイント

    Args:
        job: 求人票データ（title, company, content）

    Returns:
        保存された求人票の情報（id, title, company, created_at）
    """
    result = database.create_job(
        title=job.title,
        content=job.content,
        company=job.company
    )
    return SavedJobResponse(**result)


@router.get(
    "/jobs",
    response_model=SavedJobListResponse,
    summary="保存済み求人票一覧を取得",
    description="保存済み求人票の一覧を取得します（contentは含まない）"
)
def list_jobs() -> SavedJobListResponse:
    """
    保存済み求人票の一覧を取得するエンドポイント

    Returns:
        求人票一覧（id, title, company, created_at）
    """
    jobs = database.get_all_jobs()
    return SavedJobListResponse(
        jobs=[SavedJobListItem(**job) for job in jobs]
    )


@router.get(
    "/jobs/{job_id}",
    response_model=SavedJobDetail,
    summary="特定の求人票を取得",
    description="特定の求人票を取得します（content含む）"
)
def get_job(job_id: str) -> SavedJobDetail:
    """
    特定の求人票を取得するエンドポイント

    Args:
        job_id: 求人票ID

    Returns:
        求人票詳細（id, title, company, content, created_at, updated_at）
    """
    job = database.get_job_by_id(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="求人票が見つかりません")
    return SavedJobDetail(**job)


@router.delete(
    "/jobs/{job_id}",
    summary="求人票を削除",
    description="求人票を削除します"
)
def delete_job(job_id: str) -> dict:
    """
    求人票を削除するエンドポイント

    Args:
        job_id: 求人票ID

    Returns:
        削除結果
    """
    deleted = database.delete_job(job_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="求人票が見つかりません")
    return {"message": "求人票を削除しました", "id": job_id}
