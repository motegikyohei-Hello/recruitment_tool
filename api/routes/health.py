"""ヘルスチェックエンドポイント"""

from fastapi import APIRouter

from api.schemas import HealthResponse

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="ヘルスチェック",
    description="APIサーバーの稼働状態を確認します"
)
def health_check() -> HealthResponse:
    """
    APIサーバーの稼働状態を確認するエンドポイント

    Returns:
        {"status": "ok"} を返す
    """
    return HealthResponse(status="ok")
