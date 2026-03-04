#!/usr/bin/env python3
"""
採用支援ツール - エントリーポイント

履歴書・職務経歴書と求人票を入力すると、
採用担当者向けの面談準備PDFを自動生成します。
"""

import argparse
import asyncio
import sys
from pathlib import Path

from pdf_reader import read_input
from analyzer import analyze_with_claude, AnalysisError, format_analysis_for_display
from pdf_generator import generate_pdf, get_output_path


def parse_args() -> argparse.Namespace:
    """コマンドライン引数をパースする"""
    parser = argparse.ArgumentParser(
        description='採用支援ツール - 面談準備PDF自動生成',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用例:
  # PDFファイルから入力
  python main.py --resume 田中太郎_職務経歴書.pdf --jd DXコンサルタント求人票.pdf

  # テキストから入力
  python main.py --resume_text "氏名：田中太郎..." --jd_text "求人：DXコンサルタント..."

  # 混合入力（履歴書はPDF、求人票はテキスト）
  python main.py --resume 田中太郎_職務経歴書.pdf --jd_text "求人：DXコンサルタント..."
        '''
    )

    # 履歴書・職務経歴書の入力
    resume_group = parser.add_mutually_exclusive_group(required=True)
    resume_group.add_argument(
        '--resume',
        type=str,
        help='履歴書・職務経歴書のPDFファイルパス'
    )
    resume_group.add_argument(
        '--resume_text',
        type=str,
        help='履歴書・職務経歴書のテキスト（直接入力）'
    )

    # 求人票の入力
    jd_group = parser.add_mutually_exclusive_group(required=True)
    jd_group.add_argument(
        '--jd',
        type=str,
        help='求人票のPDFファイルパス'
    )
    jd_group.add_argument(
        '--jd_text',
        type=str,
        help='求人票のテキスト（直接入力）'
    )

    # オプション
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='出力PDFのファイルパス（省略時は入力ファイルと同じディレクトリに自動生成）'
    )
    parser.add_argument(
        '--model',
        type=str,
        default='claude-sonnet-4-20250514',
        help='使用するClaudeモデル（デフォルト: claude-sonnet-4-20250514）'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='詳細な出力を表示'
    )
    parser.add_argument(
        '--mock',
        action='store_true',
        help='モックモード（API未使用でテスト用データを返す）'
    )

    return parser.parse_args()


async def main() -> int:
    """メイン処理"""
    args = parse_args()

    print("=" * 60)
    print("採用支援ツール - 面談準備PDF自動生成")
    print("=" * 60)
    print()

    # 1. 入力の読み込み
    print("[1/4] 入力データの読み込み中...")

    try:
        resume_text = read_input(
            pdf_path=args.resume,
            text=args.resume_text
        )
        if args.verbose:
            print(f"  履歴書・職務経歴書: {len(resume_text)}文字")
    except FileNotFoundError as e:
        print(f"エラー: 履歴書・職務経歴書のファイルが見つかりません")
        print(f"  {e}")
        print()
        print("テキスト入力モードを使用する場合は --resume_text オプションを使用してください。")
        return 1
    except ValueError as e:
        print(f"エラー: 履歴書・職務経歴書の読み込みに失敗しました")
        print(f"  {e}")
        return 1

    try:
        jd_text = read_input(
            pdf_path=args.jd,
            text=args.jd_text
        )
        if args.verbose:
            print(f"  求人票: {len(jd_text)}文字")
    except FileNotFoundError as e:
        print(f"エラー: 求人票のファイルが見つかりません")
        print(f"  {e}")
        print()
        print("テキスト入力モードを使用する場合は --jd_text オプションを使用してください。")
        return 1
    except ValueError as e:
        print(f"エラー: 求人票の読み込みに失敗しました")
        print(f"  {e}")
        return 1

    print("  ✓ 入力データの読み込み完了")
    print()

    # 2. Claude APIで分析
    if args.mock:
        print("[2/4] 分析中（モックモード）...")
    else:
        print("[2/4] Claude APIで分析中...")
        print(f"  使用モデル: {args.model}")

    try:
        analysis_result = await analyze_with_claude(
            resume_text=resume_text,
            jd_text=jd_text,
            model=args.model,
            mock=args.mock
        )
        print("  ✓ 分析完了")
    except AnalysisError as e:
        print(f"エラー: 分析に失敗しました")
        print(f"  {e}")
        return 1

    print()

    # 3. 分析結果の表示（verbose モードの場合）
    if args.verbose:
        print("[分析結果サマリー]")
        print(format_analysis_for_display(analysis_result))
        print()

    # 4. PDF生成
    print("[3/4] PDFを生成中...")

    # 候補者名と推薦優先度の取得
    candidate_name = analysis_result.get('candidate', {}).get('name', None)
    rank = analysis_result.get('interviewer_memo', {}).get('recommendation_priority', None)

    # 出力パスの決定
    if args.output:
        output_path = args.output
    else:
        input_path = args.resume or args.jd or None
        output_path = get_output_path(input_path, candidate_name, rank)

    try:
        generated_path = generate_pdf(analysis_result, output_path, resume_text=resume_text)
        print(f"  ✓ PDF生成完了")
    except Exception as e:
        print(f"エラー: PDF生成に失敗しました")
        print(f"  {e}")
        return 1

    print()

    # 5. 完了
    print("[4/4] 処理完了")
    print()
    print("=" * 60)
    print("出力ファイル:")
    print(f"  {generated_path}")
    print()

    # スコアサマリーの表示
    scoring = analysis_result.get('scoring', {})
    memo = analysis_result.get('interviewer_memo', {})
    candidate = analysis_result.get('candidate', {})

    print(f"候補者: {candidate.get('name', '不明')}")
    print(f"適合度スコア: {scoring.get('total_score', 0)}点 / 100点")
    print(f"推薦優先度: {memo.get('recommendation_priority', '-')}")
    print("=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
