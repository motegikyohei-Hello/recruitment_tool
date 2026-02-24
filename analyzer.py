"""Claude APIで分析・スコアリングを行うモジュール"""

import json
import os
import re
import time
from typing import Any

import anthropic

from prompts import FULL_ANALYSIS_PROMPT


class AnalysisError(Exception):
    """分析エラー"""
    pass


def extract_json_from_response(text: str) -> dict:
    """
    Claude APIのレスポンスからJSONを抽出する

    Args:
        text: APIレスポンステキスト

    Returns:
        パースされたJSON辞書

    Raises:
        ValueError: JSONのパースに失敗した場合
    """
    # まず全体をJSONとしてパースを試みる
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # コードブロック内のJSONを探す
    json_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass

    # { から始まる最初のJSONオブジェクトを探す
    brace_start = text.find('{')
    if brace_start != -1:
        # 対応する閉じ括弧を探す
        depth = 0
        for i, char in enumerate(text[brace_start:], brace_start):
            if char == '{':
                depth += 1
            elif char == '}':
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[brace_start:i+1])
                    except json.JSONDecodeError:
                        break

    raise ValueError("レスポンスからJSONを抽出できませんでした")


def analyze_with_claude(
    resume_text: str,
    jd_text: str,
    max_retries: int = 3,
    model: str = "claude-sonnet-4-20250514",
    mock: bool = False,
    mock_pattern: str = None
) -> dict[str, Any]:
    """
    Claude APIを使用して履歴書と求人票を分析する

    Args:
        resume_text: 履歴書・職務経歴書のテキスト
        jd_text: 求人票のテキスト
        max_retries: 最大リトライ回数
        model: 使用するモデル名
        mock: Trueの場合、API呼び出しをせずモックデータを返す
        mock_pattern: モックパターン（A/B/C/D）

    Returns:
        分析結果の辞書

    Raises:
        AnalysisError: 分析に失敗した場合
    """
    # モックモードの場合
    if mock:
        from mock_data import get_mock_result
        # 候補者名をテキストから抽出してパターン推定
        candidate_name = None
        for name in ['山田太郎', '佐藤花子', '鈴木次郎', '田中三郎']:
            if name in resume_text:
                candidate_name = name
                break
        return get_mock_result(pattern=mock_pattern, candidate_name=candidate_name)

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise AnalysisError(
            "ANTHROPIC_API_KEY環境変数が設定されていません。\n"
            "export ANTHROPIC_API_KEY='your-api-key' を実行してください。"
        )

    client = anthropic.Anthropic(api_key=api_key)

    prompt = FULL_ANALYSIS_PROMPT.format(
        resume_text=resume_text,
        jd_text=jd_text
    )

    last_error = None
    for attempt in range(max_retries):
        try:
            message = client.messages.create(
                model=model,
                max_tokens=8192,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            response_text = message.content[0].text
            result = extract_json_from_response(response_text)

            # 必須フィールドの存在確認
            required_keys = ["job_description", "candidate", "scoring", "questions", "interviewer_memo"]
            missing_keys = [key for key in required_keys if key not in result]
            if missing_keys:
                raise ValueError(f"必須フィールドが不足しています: {missing_keys}")

            return result

        except anthropic.APIError as e:
            last_error = e
            print(f"API呼び出しエラー（試行 {attempt + 1}/{max_retries}）: {e}")
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # 指数バックオフ
                print(f"{wait_time}秒後にリトライします...")
                time.sleep(wait_time)

        except (json.JSONDecodeError, ValueError) as e:
            last_error = e
            print(f"レスポンス解析エラー（試行 {attempt + 1}/{max_retries}）: {e}")
            if attempt < max_retries - 1:
                print("リトライします...")
                time.sleep(1)

    raise AnalysisError(f"分析に失敗しました（{max_retries}回リトライ後）: {last_error}")


def format_analysis_for_display(result: dict) -> str:
    """
    分析結果を表示用にフォーマットする

    Args:
        result: 分析結果の辞書

    Returns:
        フォーマットされた文字列
    """
    lines = []

    # ヘッダー
    jd = result.get("job_description", {})
    candidate = result.get("candidate", {})
    scoring = result.get("scoring", {})

    lines.append("=" * 60)
    lines.append(f"候補者: {candidate.get('name', '不明')}")
    lines.append(f"対象求人: {jd.get('company_name', '不明')} - {jd.get('position', '不明')}")
    lines.append("=" * 60)
    lines.append("")

    # スコア
    lines.append(f"【適合度スコア】 {scoring.get('total_score', 0)}点 / 100点")
    lines.append(f"  - MUST要件: {scoring.get('must_score', 0)}点/60点")
    lines.append(f"  - WANT要件: {scoring.get('want_score', 0)}点/30点")
    lines.append(f"  - ポテンシャル: {scoring.get('potential_score', 0)}点/10点")
    lines.append("")
    lines.append(f"総評: {scoring.get('score_summary', '')}")
    lines.append("")

    # 推薦優先度
    memo = result.get("interviewer_memo", {})
    priority = memo.get("recommendation_priority", "C")
    priority_map = {"A": "即面談推奨", "B": "条件次第", "C": "保留"}
    lines.append(f"【推薦優先度】 {priority}: {priority_map.get(priority, '')}")
    lines.append(f"理由: {memo.get('recommendation_reason', '')}")

    return "\n".join(lines)


if __name__ == "__main__":
    # テスト用
    test_resume = """
    氏名：山田太郎 / 年齢：38歳
    現職：大手SIer DXコンサルタント / 年収880万
    職歴：
      - 製造業クライアントのDX推進PM（ERP導入・業務改革）4年
      - 業務プロセス設計・BPR推進リード 3年
    資格：PMP / AWS認定ソリューションアーキテクト
    希望年収：950万
    """

    test_jd = """
    会社：株式会社A社
    ポジション：シニアDXコンサルタント
    MUST：IT業界での実務経験3年以上、PM経験
    WANT：大規模プロジェクト経験、クラウド資格
    年収：800〜1,100万円
    """

    try:
        result = analyze_with_claude(test_resume, test_jd)
        print(format_analysis_for_display(result))
        print("\n分析成功！")
    except AnalysisError as e:
        print(f"エラー: {e}")
