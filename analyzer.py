"""Claude APIで分析・スコアリングを行うモジュール"""

import asyncio
import json
import os
import re
from typing import Any

import anthropic

from prompts import (
    SYSTEM_PROMPT,
    USER_PROMPT,
    REEVALUATION_SYSTEM_PROMPT,
    REEVALUATION_USER_PROMPT,
)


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


def validate_and_fix_scoring(result: dict) -> dict:
    """
    スコアリング結果のバリデーションと自動修正を行う。

    チェック項目:
    1. 各スコアの範囲: must_score(0-60), want_score(0-30), potential_score(0-10)
    2. total_score = must_score + want_score + potential_score
    3. recommendation_priority と total_score の整合性:
       - A: 80点以上
       - B: 50〜79点
       - C: 20〜49点
       - D: 19点以下

    修正が発生した場合は WARNING を出力する。
    正常なレスポンスには影響を与えない。
    """
    scoring = result.get("scoring", {})
    memo = result.get("interviewer_memo", {})

    # --- 1. 各スコアの範囲チェック＆クランプ ---
    score_limits = {
        "must_score": 60,
        "want_score": 30,
        "potential_score": 10,
    }

    for key, upper in score_limits.items():
        original = scoring.get(key, 0)
        if not isinstance(original, (int, float)):
            original = 0
        # 小数で返る場合があるため四捨五入して整数化（needs_confirmation を0.5個分として計算するルールのため）
        clamped = int(round(max(0, min(upper, original))))
        if clamped != original:
            print(f"WARNING: {key} を {original} → {clamped} に修正しました（範囲: 0〜{upper}・整数化）")
        scoring[key] = clamped

    # --- 2. total_score を再計算 ---
    must = scoring.get("must_score", 0)
    want = scoring.get("want_score", 0)
    potential = scoring.get("potential_score", 0)
    calculated_total = must + want + potential

    original_total = scoring.get("total_score", 0)
    if not isinstance(original_total, (int, float)):
        original_total = 0

    if calculated_total != original_total:
        print(f"WARNING: total_score を {original_total} → {calculated_total} に修正しました"
              f"（{must} + {want} + {potential} = {calculated_total}）")
        scoring["total_score"] = calculated_total

    total = scoring["total_score"]

    # --- 3. recommendation_priority の整合性チェック ---
    original_priority = memo.get("recommendation_priority", "C")

    if total <= 19:
        expected = "D"
    elif total >= 80:
        expected = "A"
    elif total >= 50:
        expected = "B"
    else:
        expected = "C"

    if original_priority != expected:
        print(f"WARNING: recommendation_priority を '{original_priority}' → '{expected}' に修正しました"
              f"（total_score: {total}点）")
        memo["recommendation_priority"] = expected

    result["scoring"] = scoring
    result["interviewer_memo"] = memo
    return result


async def analyze_with_claude(
    resume_text: str,
    jd_text: str,
    max_retries: int = 3,
    model: str = "claude-sonnet-5",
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

    client = anthropic.AsyncAnthropic(api_key=api_key)

    user_prompt = USER_PROMPT.format(
        resume_text=resume_text,
        jd_text=jd_text
    )

    last_error = None
    for attempt in range(max_retries):
        try:
            message = await client.messages.create(
                model=model,
                max_tokens=8192,
                thinking={"type": "disabled"},
                system=SYSTEM_PROMPT,
                messages=[
                    {
                        "role": "user",
                        "content": user_prompt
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

            result = validate_and_fix_scoring(result)
            return result

        except anthropic.AuthenticationError:
            raise AnalysisError(
                "APIキーが無効です。ANTHROPIC_API_KEY を確認してください。"
            )

        except anthropic.RateLimitError:
            raise AnalysisError(
                "APIのレート制限に達しました。1分ほど待ってから再試行してください。"
            )

        except anthropic.APIConnectionError:
            raise AnalysisError(
                "Claude API に接続できません。インターネット接続を確認してください。"
            )

        except anthropic.APIStatusError as e:
            if e.status_code == 529:
                raise AnalysisError(
                    "Claude API が一時的に混雑しています。しばらく待ってから再試行してください。"
                )
            last_error = e
            print(f"API呼び出しエラー（試行 {attempt + 1}/{max_retries}）: {e}")
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # 指数バックオフ
                print(f"{wait_time}秒後にリトライします...")
                await asyncio.sleep(wait_time)

        except (json.JSONDecodeError, ValueError) as e:
            last_error = e
            print(f"レスポンス解析エラー（試行 {attempt + 1}/{max_retries}）: {e}")
            if attempt < max_retries - 1:
                print("リトライします...")
                await asyncio.sleep(1)

    raise AnalysisError(f"API エラーが発生しました（ステータス: {getattr(last_error, 'status_code', '不明')}）。再試行してください。")


def validate_and_fix_reevaluation(result: dict) -> dict:
    """
    再評価結果のバリデーションと自動修正を行う。

    チェック項目:
    1. updated_total_score の範囲（0〜100）
    2. updated_recommendation_priority と updated_total_score の整合性
       （analyze時と同じ判定基準: D≦19 / C:20〜49 / B:50〜79 / A≧80）
    3. リスト系フィールドの型
    """
    score = result.get("updated_total_score", 0)
    if not isinstance(score, (int, float)):
        score = 0
    clamped = max(0, min(100, int(score)))
    if clamped != score:
        print(f"WARNING: updated_total_score を {score} → {clamped} に修正しました（範囲: 0〜100）")
    result["updated_total_score"] = clamped

    if clamped <= 19:
        expected = "D"
    elif clamped >= 80:
        expected = "A"
    elif clamped >= 50:
        expected = "B"
    else:
        expected = "C"

    original_priority = result.get("updated_recommendation_priority", "C")
    if original_priority != expected:
        print(f"WARNING: updated_recommendation_priority を '{original_priority}' → '{expected}' に修正しました"
              f"（updated_total_score: {clamped}点）")
        result["updated_recommendation_priority"] = expected

    for key in ("positive_findings", "negative_findings", "concern_updates"):
        if not isinstance(result.get(key), list):
            result[key] = []

    return result


async def reevaluate_with_claude(
    analysis_result: dict,
    interview_comment: str,
    max_retries: int = 3,
    model: str = "claude-sonnet-5"
) -> dict[str, Any]:
    """
    書類ベースの分析結果とカジュアル面談コメントをもとに再評価を行う

    Args:
        analysis_result: 保存済みの分析結果（AnalysisResponse形式のdict）
        interview_comment: カジュアル面談後の担当者コメント
        max_retries: 最大リトライ回数
        model: 使用するモデル名

    Returns:
        再評価結果の辞書

    Raises:
        AnalysisError: 再評価に失敗した場合
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise AnalysisError(
            "ANTHROPIC_API_KEY環境変数が設定されていません。\n"
            "export ANTHROPIC_API_KEY='your-api-key' を実行してください。"
        )

    client = anthropic.AsyncAnthropic(api_key=api_key)

    user_prompt = REEVALUATION_USER_PROMPT.format(
        analysis_json=json.dumps(analysis_result, ensure_ascii=False),
        interview_comment=interview_comment
    )

    last_error = None
    for attempt in range(max_retries):
        try:
            message = await client.messages.create(
                model=model,
                max_tokens=4096,
                thinking={"type": "disabled"},
                system=REEVALUATION_SYSTEM_PROMPT,
                messages=[
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ]
            )

            response_text = message.content[0].text
            result = extract_json_from_response(response_text)

            # 必須フィールドの存在確認
            required_keys = ["updated_total_score", "updated_recommendation_priority", "level_label", "summary"]
            missing_keys = [key for key in required_keys if key not in result]
            if missing_keys:
                raise ValueError(f"必須フィールドが不足しています: {missing_keys}")

            result = validate_and_fix_reevaluation(result)
            return result

        except anthropic.AuthenticationError:
            raise AnalysisError(
                "APIキーが無効です。ANTHROPIC_API_KEY を確認してください。"
            )

        except anthropic.RateLimitError:
            raise AnalysisError(
                "APIのレート制限に達しました。1分ほど待ってから再試行してください。"
            )

        except anthropic.APIConnectionError:
            raise AnalysisError(
                "Claude API に接続できません。インターネット接続を確認してください。"
            )

        except anthropic.APIStatusError as e:
            if e.status_code == 529:
                raise AnalysisError(
                    "Claude API が一時的に混雑しています。しばらく待ってから再試行してください。"
                )
            last_error = e
            print(f"API呼び出しエラー（試行 {attempt + 1}/{max_retries}）: {e}")
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # 指数バックオフ
                print(f"{wait_time}秒後にリトライします...")
                await asyncio.sleep(wait_time)

        except (json.JSONDecodeError, ValueError) as e:
            last_error = e
            print(f"レスポンス解析エラー（試行 {attempt + 1}/{max_retries}）: {e}")
            if attempt < max_retries - 1:
                print("リトライします...")
                await asyncio.sleep(1)

    raise AnalysisError(f"API エラーが発生しました（ステータス: {getattr(last_error, 'status_code', '不明')}）。再試行してください。")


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
    async def _test():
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
            result = await analyze_with_claude(test_resume, test_jd)
            print(format_analysis_for_display(result))
            print("\n分析成功！")
        except AnalysisError as e:
            print(f"エラー: {e}")

    asyncio.run(_test())
