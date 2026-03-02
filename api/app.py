"""FastAPI アプリケーション本体"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# .envファイルから環境変数を読み込む
load_dotenv()

# 親ディレクトリをパスに追加（既存モジュールをインポートするため）
sys.path.insert(0, str(Path(__file__).parent.parent))

from api.routes import analyze, health, jobs, history

# FastAPIアプリケーションの作成
app = FastAPI(
    title="採用支援ツール API",
    description="履歴書・職務経歴書と求人票を分析し、採用面談の準備資料を生成するAPIです。",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS設定
# 許可するオリジンのリスト（本番URLは環境変数から追加可能）
allowed_origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

# 環境変数から追加のオリジンを取得
additional_origins = os.environ.get("CORS_ORIGINS", "")
if additional_origins:
    allowed_origins.extend([origin.strip() for origin in additional_origins.split(",") if origin.strip()])

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],  # ブラウザでContent-Dispositionを読み取れるようにする
)

# ルーターの登録
app.include_router(health.router, prefix="/api", tags=["ヘルスチェック"])
app.include_router(analyze.router, prefix="/api", tags=["分析"])
app.include_router(jobs.router, prefix="/api", tags=["求人票管理"])
app.include_router(history.router, prefix="/api", tags=["分析履歴"])


@app.get("/", include_in_schema=False)
def root():
    """ルートエンドポイント"""
    return {
        "message": "採用支援ツール API",
        "docs": "/docs",
        "health": "/api/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
