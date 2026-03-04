"""
オーケストレーション層 - CLI/Web共通の処理フロー

このモジュールは、CLIとWebアプリの両方から呼び出せる
共通の候補者分析処理を提供します。
"""

import os
from pathlib import Path
from typing import Any, Optional
from dataclasses import dataclass

from pdf_reader import extract_text_from_pdf, read_input
from analyzer import analyze_with_claude, AnalysisError
from pdf_generator import generate_pdf, get_output_path


@dataclass
class AnalysisResult:
    """分析結果を格納するデータクラス"""
    success: bool
    analysis_data: Optional[dict] = None
    pdf_path: Optional[str] = None
    error_message: Optional[str] = None

    # 便利なプロパティ
    @property
    def candidate_name(self) -> str:
        if self.analysis_data:
            return self.analysis_data.get('candidate', {}).get('name', '不明')
        return '不明'

    @property
    def total_score(self) -> int:
        if self.analysis_data:
            return self.analysis_data.get('scoring', {}).get('total_score', 0)
        return 0

    @property
    def recommendation_priority(self) -> str:
        if self.analysis_data:
            return self.analysis_data.get('interviewer_memo', {}).get('recommendation_priority', '-')
        return '-'


async def process_candidate(
    resume_text: str,
    jd_text: str,
    use_mock: bool = False,
    generate_pdf_output: bool = True,
    output_dir: Optional[str] = None,
    model: str = "claude-sonnet-4-20250514"
) -> AnalysisResult:
    """
    候補者分析を実行する（テキスト入力版）

    Args:
        resume_text: 履歴書・職務経歴書のテキスト
        jd_text: 求人票のテキスト
        use_mock: モックモードを使用するかどうか
        generate_pdf_output: PDFを生成するかどうか
        output_dir: 出力ディレクトリ（省略時はカレントディレクトリ）
        model: 使用するClaudeモデル

    Returns:
        AnalysisResult: 分析結果
    """
    # 入力検証
    if not resume_text or not resume_text.strip():
        return AnalysisResult(
            success=False,
            error_message="履歴書・職務経歴書のテキストが空です"
        )

    if not jd_text or not jd_text.strip():
        return AnalysisResult(
            success=False,
            error_message="求人票のテキストが空です"
        )

    try:
        # Claude APIで分析
        analysis_data = await analyze_with_claude(
            resume_text=resume_text.strip(),
            jd_text=jd_text.strip(),
            model=model,
            mock=use_mock
        )

        pdf_path = None

        # PDF生成
        if generate_pdf_output:
            candidate_name = analysis_data.get('candidate', {}).get('name', None)
            rank = analysis_data.get('interviewer_memo', {}).get('recommendation_priority', None)

            if output_dir:
                # 出力ディレクトリが指定されている場合
                output_dir_path = Path(output_dir)
                output_dir_path.mkdir(parents=True, exist_ok=True)
                output_path = get_output_path(str(output_dir_path / "dummy.pdf"), candidate_name, rank)
                # get_output_path は入力パスの親ディレクトリを使うので調整
                output_path = str(output_dir_path / Path(output_path).name)
            else:
                output_path = get_output_path(None, candidate_name, rank)

            pdf_path = generate_pdf(analysis_data, output_path, resume_text=resume_text)

        return AnalysisResult(
            success=True,
            analysis_data=analysis_data,
            pdf_path=pdf_path
        )

    except AnalysisError as e:
        return AnalysisResult(
            success=False,
            error_message=f"分析エラー: {str(e)}"
        )
    except Exception as e:
        return AnalysisResult(
            success=False,
            error_message=f"予期しないエラー: {str(e)}"
        )


async def process_candidate_files(
    resume_path: Optional[str] = None,
    resume_text: Optional[str] = None,
    jd_path: Optional[str] = None,
    jd_text: Optional[str] = None,
    use_mock: bool = False,
    generate_pdf_output: bool = True,
    output_dir: Optional[str] = None,
    model: str = "claude-sonnet-4-20250514"
) -> AnalysisResult:
    """
    候補者分析を実行する（ファイル/テキスト混合対応版）

    Args:
        resume_path: 履歴書・職務経歴書のPDFパス（オプション）
        resume_text: 履歴書・職務経歴書のテキスト（オプション）
        jd_path: 求人票のPDFパス（オプション）
        jd_text: 求人票のテキスト（オプション）
        use_mock: モックモードを使用するかどうか
        generate_pdf_output: PDFを生成するかどうか
        output_dir: 出力ディレクトリ（省略時はカレントディレクトリ）
        model: 使用するClaudeモデル

    Returns:
        AnalysisResult: 分析結果
    """
    # 履歴書テキストの取得
    try:
        if resume_text:
            final_resume_text = resume_text.strip()
        elif resume_path:
            final_resume_text = extract_text_from_pdf(resume_path)
        else:
            return AnalysisResult(
                success=False,
                error_message="履歴書・職務経歴書のファイルまたはテキストを指定してください"
            )
    except FileNotFoundError as e:
        return AnalysisResult(
            success=False,
            error_message=f"履歴書ファイルが見つかりません: {e}"
        )
    except ValueError as e:
        return AnalysisResult(
            success=False,
            error_message=f"履歴書の読み込みに失敗しました: {e}"
        )

    # 求人票テキストの取得
    try:
        if jd_text:
            final_jd_text = jd_text.strip()
        elif jd_path:
            final_jd_text = extract_text_from_pdf(jd_path)
        else:
            return AnalysisResult(
                success=False,
                error_message="求人票のファイルまたはテキストを指定してください"
            )
    except FileNotFoundError as e:
        return AnalysisResult(
            success=False,
            error_message=f"求人票ファイルが見つかりません: {e}"
        )
    except ValueError as e:
        return AnalysisResult(
            success=False,
            error_message=f"求人票の読み込みに失敗しました: {e}"
        )

    # 共通処理を呼び出し
    return await process_candidate(
        resume_text=final_resume_text,
        jd_text=final_jd_text,
        use_mock=use_mock,
        generate_pdf_output=generate_pdf_output,
        output_dir=output_dir,
        model=model
    )


if __name__ == "__main__":
    import asyncio

    # テスト実行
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

        result = await process_candidate(
            resume_text=test_resume,
            jd_text=test_jd,
            use_mock=True,
            generate_pdf_output=False
        )

        if result.success:
            print(f"分析成功!")
            print(f"候補者: {result.candidate_name}")
            print(f"スコア: {result.total_score}点")
            print(f"推薦優先度: {result.recommendation_priority}")
        else:
            print(f"エラー: {result.error_message}")

    asyncio.run(_test())
