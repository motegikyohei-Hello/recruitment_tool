# Recruitment Tool - 採用支援ツール

履歴書・職務経歴書と求人票を入力すると、採用担当者向けの面談準備PDFを自動生成するツールです。

## 機能

- 求人票の構造化（MUST/WANT要件の抽出）
- 候補者経歴の分析（スキル、懸念点の自動検出）
- 適合度スコアリング（100点満点）
- カジュアル面談・正式面接用の質問自動生成
- 面接官メモ（推薦優先度A/B/C）
- A4サイズのPDF出力（日本語対応）

## 必要環境

- Python 3.9以上
- Claude API キー（本番実行時のみ）

## セットアップ

```bash
cd recruitment_tool
python3 -m pip install -r requirements.txt

# 環境変数ファイルを作成（本番実行時のみ）
cp .env.example .env
# .env を編集して実際のAPIキーを設定
```

> **注意**: `.env` ファイルには実際のAPIキーを記載しますが、絶対にGitにコミットしないでください。`.gitignore` で除外済みです。

## 実行方法

### モックモードで実行（API不要）

開発・テスト用にAPIを使用せずサンプルデータで動作確認できます。

```bash
# 全パターン（A〜D）をテスト
python3 run_test.py --pattern all --mock

# 個別パターンをテスト（詳細表示付き）
python3 run_test.py --pattern A --mock --verbose

# main.py からモックモードで実行
python3 main.py \
  --resume_text "氏名：山田太郎 / 年齢：38歳..." \
  --jd_text "会社：株式会社A社..." \
  --mock
```

### 本番実行（Claude API使用）

```bash
# APIキーを環境変数に設定
export ANTHROPIC_API_KEY='your-api-key'

# PDFファイルから入力
python3 main.py \
  --resume 田中太郎_職務経歴書.pdf \
  --jd DXコンサルタント求人票.pdf

# テキストから入力
python3 main.py \
  --resume_text "氏名：田中太郎..." \
  --jd_text "求人：DXコンサルタント..."

# 全テストパターンを実API で実行
python3 run_test.py --pattern all --verbose
```

## ファイル構成

```
recruitment_tool/
├── main.py            # エントリーポイント・引数処理
├── pdf_reader.py      # PDF→テキスト抽出（PyMuPDF）
├── analyzer.py        # Claude APIで分析・スコアリング
├── pdf_generator.py   # 結果PDF生成（ReportLab）
├── prompts.py         # Claude APIに渡すプロンプト集
├── mock_data.py       # モックモード用サンプルデータ
├── test_data.py       # テスト用候補者データ（4パターン）
├── run_test.py        # テスト実行スクリプト
├── requirements.txt   # 依存パッケージ
├── .env.example       # 環境変数テンプレート
├── .gitignore         # Git除外設定
└── README.md          # このファイル
```

## テスト用サンプルデータ

| パターン | 候補者名 | 期待スコア | 推薦優先度 |
|---------|----------|-----------|----------|
| A | 山田太郎 | 85〜95点 | A（即面談推奨） |
| B | 佐藤花子 | 55〜70点 | B（条件次第） |
| C | 鈴木次郎 | 25〜40点 | C（保留） |
| D | 田中三郎 | 5〜15点 | C（保留） |

## 注意事項

### APIキーの取り扱い
- `ANTHROPIC_API_KEY` は環境変数で設定してください
- `.env` ファイルや設定ファイルにAPIキーを直接記載しないでください
- APIキーをGitにコミットしないでください

### 個人情報の取り扱い
- 本ツールは履歴書・職務経歴書などの個人情報を処理します
- 生成されたPDFには候補者の個人情報が含まれます
- 適切なアクセス制御とデータ管理を行ってください

### 生成ファイル
- 生成されたPDFファイル（`*.pdf`）は `.gitignore` で除外されています
- 本番データを含むPDFをGitにコミットしないでください

## リリースタグ

| タグ | 説明 |
|------|------|
| `v0.1.0-poc` | PoC完成版（モックモード＋PDF出力検証済み） |

PoC固定版を取得する場合：
```bash
git checkout v0.1.0-poc
```

## 開発ワークフロー

### 推奨運用

- `main` ブランチへの直接コミットは避けてください
- 新機能・修正は `feature/xxx` ブランチで作業し、プルリクエスト経由でマージしてください

```bash
# 新機能開発の開始
git checkout main
git pull origin main
git checkout -b feature/your-feature-name

# 作業後
git add .
git commit -m "feat: add your feature"
git push origin feature/your-feature-name
# → GitHub でプルリクエストを作成
```

### コミットメッセージ規約

- `feat:` - 新機能
- `fix:` - バグ修正
- `chore:` - 設定・ドキュメント等
- `refactor:` - リファクタリング

## ライセンス

Private / Internal Use Only
