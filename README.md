# RecruitAnalyzer - AI採用分析ツール

職務経歴書と求人票を入力すると、AI（Claude API）が候補者の適合度を分析し、
面談準備に必要なレポートをワンクリックで生成するWebアプリケーションです。

---

## デモ画面

### 分析結果画面
- 適合度スコア（100点満点）とスコア解釈ガイド
- 推薦優先度バッジ（A〜D）と説明テキスト
- レーダーチャートによる総合評価の可視化
- MUST/WANT要件の個別評価
- カジュアル面談・正式面接用の質問自動生成
- 面接官メモ（懸念点・推定転職動機・重点評価ポイント）
- PDFレポートのダウンロード

---

## 技術スタック

| レイヤー | 技術 |
|---------|------|
| フロントエンド | Next.js 16 + React 19 + Tailwind CSS 4 |
| バックエンド | FastAPI（Python） |
| AI | Claude API（Anthropic） |
| DB | SQLite |
| UIライブラリ | lucide-react, recharts |

---

## クイックスタート

### 1. 環境変数の設定
```bash
cd recruitment_tool
cp .env.example .env
# .env ファイルを編集して ANTHROPIC_API_KEY を設定
```

### 2. バックエンド起動
```bash
# 依存パッケージをインストール（初回のみ）
pip install -r requirements.txt

# バックエンドを起動
python3 -m uvicorn api.app:app --reload --port 8000
```

### 3. フロントエンド起動（別ターミナル）
```bash
cd recruitment_tool/frontend

# 依存パッケージをインストール（初回のみ）
npm install

# フロントエンドを起動
npm run dev
```

### 4. ブラウザで開く

`http://localhost:3000` にアクセスしてください。

### モックモード（CLIのみ・API不要）

CLIからモックモードでテスト実行できます。APIキーなしでサンプルデータによる動作確認が可能です。

```bash
# 全パターンをモック実行
python3 run_test.py --mock

# 単一パターンをモック実行
python3 run_test.py --pattern A --mock
```

※ フロントエンド（Web UI）にはモックモード切り替えはありません。Web UI の利用には API キーが必要です。

---

## 機能一覧

### コア機能
- 求人票の構造化（MUST/WANT要件の自動抽出）
- 候補者経歴の分析（スキル・懸念点の自動検出）
- 適合度スコアリング（100点満点）
- カジュアル面談・正式面接用の質問自動生成
- 面接官メモ（推薦優先度 A/B/C/D）
- A4サイズのPDFレポート出力（日本語対応）

### UI機能
- **スコア解釈ガイド**: 4段階の適合度表示と凡例アコーディオン
- **推薦バッジ説明**: A〜Dの推薦優先度に一言説明を付与
- **レーダーチャート**: 5軸で候補者を俯瞰（MUST/WANT充足率・ポテンシャル・総合スコア・推薦度）
- **求人票管理**: 求人票の保存・一覧・再利用・最後に使った求人票の自動選択
- **分析履歴**: 分析結果の自動保存・一覧・検索・PDF再生成・CSVエクスポート
- **面談後の再評価**: カジュアル面談のコメントを記録し、AIが書類評価と合わせて再評価。書類評価は上書きせず、面談前後の評価を並べて表示

### 面談後の再評価（候補者レベル判定）

カジュアル面談後に担当者のコメントを入力して再評価を実行すると、以下が生成されます。

- 面談後スコアと推薦優先度（書類評価と並べて表示。書類評価は保持）
- 候補者レベル判定: 「即戦力」「早期戦力化が可能」「育成前提で検討可」「見送り推奨」の4段階と判定根拠
- 誰が読んでも判断できる総合判定（次のステップに進めるべきかの結論と根拠）
- 面談で判明したプラス材料・マイナス材料
- 書類時点の懸念点の確認状況（解消 / 悪化・裏付け / 未確認）

### スコア解釈ガイド

| スコア | 解釈 | 色 |
|--------|------|-----|
| 85〜100 | 非常に高い適合度 | 緑 |
| 70〜84 | 十分な適合度 | 青 |
| 50〜69 | 条件付きで検討可能 | 黄 |
| 〜49 | ミスマッチの可能性あり | 赤 |

### 推薦優先度

| ランク | ラベル | 説明 |
|--------|--------|------|
| A | 即面談推奨 | 書類選考通過を強く推薦します |
| B | 条件次第 | 条件面の擦り合わせ次第で推薦可能です |
| C | 保留 | 面接で懸念点の確認が必要です |
| D | 不推薦 | 要件とのミスマッチが大きいです |

---

## 生成されるPDFの構成

| ページ | 内容 |
|--------|------|
| 1枚目 | 分析レポート: スコア・プログレスバー・レーダーチャート・MUST/WANT要件評価 |
| 2枚目 | 質問・メモ: カジュアル面談用質問・正式面接用質問・面接官メモ |
| 3枚目〜 | 参考資料: 候補者プロフィール原文 |

---

## ファイル構成

```
recruitment_tool/
├── api/
│   ├── app.py                  # FastAPI本体（CORS・ルーター登録）
│   ├── schemas.py              # Pydanticモデル定義
│   ├── routes/
│   │   ├── analyze.py          # POST /api/analyze, /api/analyze/pdf
│   │   ├── jobs.py             # /api/jobs CRUD
│   │   ├── health.py           # /api/health
│   │   └── history.py          # /api/history CRUD（履歴機能）
│   └── services/
│       └── analysis_service.py # 分析ロジック・PDF生成・フォーマット変換
├── database.py                 # SQLite管理（saved_jobs, analysis_history）
├── analyzer.py                 # Claude APIで分析・スコアリング
├── orchestrator.py             # CLI/Web共通のオーケストレーション層
├── pdf_generator.py            # 結果PDF生成（ReportLab + matplotlib）
├── pdf_reader.py               # PDF→テキスト抽出（PyMuPDF）
├── docx_reader.py              # DOCX→テキスト抽出
├── prompts.py                  # Claude APIに渡すプロンプト集
├── mock_data.py                # モックモード用サンプルデータ（A〜D 4パターン）
├── test_data.py                # テスト用候補者データ（A〜D 4パターン）
├── run_test.py                 # CLIテスト実行スクリプト
├── main.py                     # CLIエントリーポイント
├── requirements.txt            # Python依存パッケージ
├── .env.example                # 環境変数テンプレート
├── frontend/
│   ├── app/
│   │   ├── layout.tsx          # ルートレイアウト（ナビゲーション）
│   │   ├── page.tsx            # メインページ（分析実行・結果表示）
│   │   ├── types.ts            # TypeScript型定義
│   │   ├── history/
│   │   │   └── page.tsx        # 分析履歴一覧ページ
│   │   └── components/
│   │       ├── AnalysisResult.tsx  # 分析結果表示
│   │       ├── UploadForm.tsx     # ファイルアップロード・入力フォーム
│   │       ├── ScoreCard.tsx      # スコア詳細（解釈ガイド付き）
│   │       ├── ScoreBar.tsx       # プログレスバー
│   │       ├── RadarChart.tsx     # レーダーチャート
│   │       ├── RecommendBadge.tsx # 推薦優先度バッジ
│   │       ├── QuestionList.tsx   # 面接質問リスト
│   │       ├── InterviewerNotes.tsx # 面接官メモ
│   │       └── LoadingState.tsx   # ローディング表示
│   ├── package.json
│   └── ...
└── outputs/                    # 生成PDF出力先
```

---

## テスト用サンプルデータ

CLIモックモードで使用される4パターンの候補者データ：

| パターン | 候補者名 | スコア | 推薦 | スコア解釈 |
|---------|----------|--------|------|-----------|
| A | 山田太郎 | 88点 | A（即面談推奨） | 非常に高い適合度 |
| B | 佐藤花子 | 75点 | B（条件次第） | 十分な適合度 |
| C | 高橋健太 | 55点 | C（保留） | 条件付きで検討可能 |
| D | 田中三郎 | 8点 | D（不推薦） | ミスマッチの可能性あり |

---

## APIエンドポイント

| メソッド | パス | 説明 |
|---------|------|------|
| GET | /api/health | ヘルスチェック |
| POST | /api/analyze | 分析実行（JSON返却） |
| POST | /api/analyze/pdf | 分析実行（PDF返却） |
| POST | /api/analyze/pdf-from-result | 既存の分析結果からPDF生成 |
| GET | /api/jobs | 保存済み求人票一覧 |
| POST | /api/jobs | 求人票を保存 |
| GET | /api/jobs/{id} | 求人票詳細 |
| DELETE | /api/jobs/{id} | 求人票削除 |
| GET | /api/history | 分析履歴一覧 |
| POST | /api/history | 分析結果を履歴に保存 |
| GET | /api/history/{id} | 履歴詳細 |
| DELETE | /api/history/{id} | 履歴削除 |
| GET | /api/history/{id}/pdf | 履歴からPDF再生成 |
| GET | /api/history/search | 候補者名で履歴検索 |
| GET | /api/history/export/csv | 分析履歴をCSVでエクスポート |
| PUT | /api/history/{id}/interview-comment | カジュアル面談コメントを保存 |
| POST | /api/history/{id}/reevaluate | 面談コメントを踏まえてAI再評価を実行 |

APIドキュメント（Swagger UI）: `http://localhost:8000/docs`
