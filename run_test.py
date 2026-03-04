#!/usr/bin/env python3
"""
テスト実行スクリプト

4パターンのサンプルデータでツールをテストします。
"""

import asyncio
import sys
import os

# .envファイルから環境変数を読み込み
from dotenv import load_dotenv
load_dotenv()

# モジュールのインポートパスを設定
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_data import CANDIDATES, JOB_DESCRIPTION
from analyzer import analyze_with_claude, AnalysisError, format_analysis_for_display
from pdf_generator import generate_pdf, get_output_path


async def run_single_test(pattern: str, verbose: bool = True, mock: bool = False) -> bool:
    """
    単一パターンのテストを実行

    Args:
        pattern: 候補者パターン（A/B/C/D）
        verbose: 詳細出力
        mock: モックモード

    Returns:
        成功したかどうか
    """
    candidate = CANDIDATES[pattern]
    print("=" * 70)
    print(f"テスト: パターン{pattern} - {candidate['name']}")
    print(f"期待スコア: {candidate['expected_score']}")
    if mock:
        print("モード: MOCK（API未使用）")
    print("=" * 70)
    print()

    try:
        # 分析実行
        print("分析中...")
        result = await analyze_with_claude(
            resume_text=candidate['data'],
            jd_text=JOB_DESCRIPTION,
            mock=mock,
            mock_pattern=pattern
        )

        # 結果表示
        if verbose:
            print()
            print(format_analysis_for_display(result))
            print()

        # PDF生成（履歴書原文を3枚目に追加）
        output_path = get_output_path(None, candidate['name'])
        generate_pdf(result, output_path, resume_text=candidate['data'])
        print(f"PDF出力: {output_path}")

        # スコア確認
        total_score = result.get('scoring', {}).get('total_score', 0)
        priority = result.get('interviewer_memo', {}).get('recommendation_priority', '-')
        print()
        print(f"結果: スコア {total_score}点 / 推薦優先度 {priority}")
        print()

        return True

    except AnalysisError as e:
        print(f"エラー: {e}")
        return False
    except Exception as e:
        print(f"予期せぬエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


async def run_all_tests(verbose: bool = False, mock: bool = False) -> dict:
    """
    全パターンのテストを実行

    Args:
        verbose: 詳細出力
        mock: モックモード

    Returns:
        テスト結果の辞書
    """
    results = {}

    for pattern in ['A', 'B', 'C', 'D']:
        success = await run_single_test(pattern, verbose, mock)
        results[pattern] = success
        print()

    # サマリー
    print("=" * 70)
    print("テストサマリー")
    print("=" * 70)
    for pattern, success in results.items():
        status = "✓ 成功" if success else "✗ 失敗"
        print(f"  パターン{pattern}: {status}")
    print()

    passed = sum(1 for s in results.values() if s)
    total = len(results)
    print(f"結果: {passed}/{total} テスト成功")

    return results


async def async_main():
    """メイン処理（async）"""
    import argparse

    parser = argparse.ArgumentParser(description='採用支援ツールのテスト実行')
    parser.add_argument(
        '--pattern', '-p',
        choices=['A', 'B', 'C', 'D', 'all'],
        default='A',
        help='テストパターン（A/B/C/D/all）'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='詳細出力'
    )
    parser.add_argument(
        '--mock',
        action='store_true',
        help='モックモード（API未使用でテスト用データを返す）'
    )

    args = parser.parse_args()

    if args.pattern == 'all':
        results = await run_all_tests(args.verbose, args.mock)
        return 0 if all(results.values()) else 1
    else:
        success = await run_single_test(args.pattern.upper(), args.verbose, args.mock)
        return 0 if success else 1


def main():
    return asyncio.run(async_main())


if __name__ == "__main__":
    sys.exit(main())
