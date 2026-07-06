"""分析サービス - 既存モジュールをラップしてAPI用に提供"""

import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import BinaryIO

# 親ディレクトリをパスに追加（既存モジュールをインポートするため）
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from analyzer import analyze_with_claude, reevaluate_with_claude, AnalysisError
from pdf_reader import extract_text_from_pdf, extract_text_from_pdf_bytes, read_input
from pdf_generator import generate_pdf, get_output_path
from docx_reader import extract_text_from_docx

from api.schemas import (
    AnalysisResponse,
    ScoreResponse,
    ScoreDetail,
    EvaluationItem,
    CasualQuestionItem,
    FormalQuestionItem,
    InterviewerMemo,
    PriorityConcernItem,
)


class AnalysisServiceError(Exception):
    """分析サービスエラー"""
    pass


def extract_text_from_upload(file: BinaryIO, filename: str) -> str:
    """
    アップロードされたファイルからテキストを抽出する

    Args:
        file: ファイルオブジェクト
        filename: ファイル名

    Returns:
        抽出されたテキスト

    Raises:
        AnalysisServiceError: テキスト抽出に失敗した場合
    """
    filename_lower = filename.lower()

    # PDFの場合はバイトストリームから直接読み込む
    if filename_lower.endswith('.pdf'):
        try:
            data = file.read()
            text = extract_text_from_pdf_bytes(data)
            return text

        except ValueError as e:
            raise AnalysisServiceError(f"PDFの読み込みに失敗しました: {e}")
        except Exception as e:
            raise AnalysisServiceError(f"PDFの処理中にエラーが発生しました: {e}")

    # Word（.docx）の場合は一時ファイルに保存してから読み込む
    elif filename_lower.endswith('.docx'):
        try:
            with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as tmp:
                tmp.write(file.read())
                tmp_path = tmp.name

            try:
                text = extract_text_from_docx(tmp_path)
                return text
            finally:
                # 一時ファイルを削除
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)

        except FileNotFoundError as e:
            raise AnalysisServiceError(f"Wordファイルが見つかりません: {e}")
        except ValueError as e:
            raise AnalysisServiceError(f"Wordファイルの読み込みに失敗しました: {e}")
        except Exception as e:
            raise AnalysisServiceError(f"Wordファイルの処理中にエラーが発生しました: {e}")

    # .doc（古い形式）は非対応
    elif filename_lower.endswith('.doc'):
        raise AnalysisServiceError(".doc形式は非対応です。.docxに変換してからアップロードしてください。")

    # テキストファイルの場合はそのまま読み込む
    elif filename_lower.endswith('.txt'):
        try:
            content = file.read()
            if isinstance(content, bytes):
                text = content.decode('utf-8')
            else:
                text = content
            if not text.strip():
                raise AnalysisServiceError("テキストファイルが空です")
            return text
        except UnicodeDecodeError:
            raise AnalysisServiceError("テキストファイルのエンコーディングが不正です（UTF-8を使用してください）")

    else:
        raise AnalysisServiceError(f"サポートされていないファイル形式です: {filename}（PDF、Word、TXTのみ対応）")


async def run_analysis(
    resume_text: str,
    jd_text: str,
    model: str = "claude-sonnet-5",
    mock: bool = False
) -> dict:
    """
    分析を実行する

    Args:
        resume_text: 履歴書・職務経歴書のテキスト
        jd_text: 求人票のテキスト
        model: 使用するClaudeモデル
        mock: モックモードかどうか

    Returns:
        分析結果の辞書

    Raises:
        AnalysisServiceError: 分析に失敗した場合
    """
    try:
        result = await analyze_with_claude(
            resume_text=resume_text,
            jd_text=jd_text,
            model=model,
            mock=mock
        )
        return result
    except AnalysisError as e:
        raise AnalysisServiceError(f"分析に失敗しました: {e}")
    except Exception as e:
        raise AnalysisServiceError(f"予期せぬエラーが発生しました: {e}")


async def run_reevaluation(
    result_json: dict,
    interview_comment: str,
    model: str = "claude-sonnet-5"
) -> dict:
    """
    面談コメントを踏まえた再評価を実行する

    Args:
        result_json: 保存済みの分析結果（AnalysisResponse形式のdict）
        interview_comment: カジュアル面談後の担当者コメント
        model: 使用するClaudeモデル

    Returns:
        再評価結果の辞書

    Raises:
        AnalysisServiceError: 再評価に失敗した場合
    """
    try:
        result = await reevaluate_with_claude(
            analysis_result=result_json,
            interview_comment=interview_comment,
            model=model
        )
        return result
    except AnalysisError as e:
        raise AnalysisServiceError(f"再評価に失敗しました: {e}")
    except Exception as e:
        raise AnalysisServiceError(f"予期せぬエラーが発生しました: {e}")


def format_analysis_response(result: dict, jd_text: str = None, resume_text: str = None) -> AnalysisResponse:
    """
    分析結果をAPIレスポンス形式に変換する

    Args:
        result: analyzer.pyからの分析結果
        jd_text: パース済み求人票テキスト（保存用）
        resume_text: パース済み履歴書テキスト（原文表示用）

    Returns:
        AnalysisResponse形式のレスポンス
    """
    # データの取得
    jd = result.get('job_description', {})
    candidate = result.get('candidate', {})
    scoring = result.get('scoring', {})
    questions = result.get('questions', {})
    memo = result.get('interviewer_memo', {})

    # MUST評価をEvaluationItemに変換
    must_details = [
        EvaluationItem(
            requirement_id=item.get('requirement_id', 0),
            requirement=item.get('requirement', ''),
            status=item.get('status', ''),
            reason=item.get('reason', '')
        )
        for item in scoring.get('must_evaluation', [])
    ]

    # WANT評価をEvaluationItemに変換
    want_details = [
        EvaluationItem(
            requirement_id=item.get('requirement_id', 0),
            requirement=item.get('requirement', ''),
            status=item.get('status', ''),
            reason=item.get('reason', '')
        )
        for item in scoring.get('want_evaluation', [])
    ]

    # スコアレスポンスの構築
    score = ScoreResponse(
        total=scoring.get('total_score', 0),
        must=ScoreDetail(
            score=scoring.get('must_score', 0),
            max=60,
            details=must_details
        ),
        want=ScoreDetail(
            score=scoring.get('want_score', 0),
            max=30,
            details=want_details
        ),
        potential=ScoreDetail(
            score=scoring.get('potential_score', 0),
            max=10,
            details=[]
        )
    )

    # カジュアル面談質問
    casual_questions = [
        CasualQuestionItem(
            question=q.get('question', ''),
            intent=q.get('intent', '')
        )
        for q in questions.get('casual_interview_questions', [])
    ]

    # 正式面接質問
    formal_questions = [
        FormalQuestionItem(
            question=q.get('question', ''),
            category=q.get('category', ''),
            check_point=q.get('check_point', '')
        )
        for q in questions.get('formal_interview_questions', [])
    ]

    # 優先懸念点
    priority_concerns = [
        PriorityConcernItem(
            priority=c.get('priority', 0),
            concern=c.get('concern', ''),
            verification_method=c.get('verification_method', '')
        )
        for c in memo.get('priority_concerns', [])
    ]

    # 面接官メモ
    interviewer_notes = InterviewerMemo(
        priority_concerns=priority_concerns,
        estimated_transfer_motivation=memo.get('estimated_transfer_motivation', ''),
        key_evaluation_points=memo.get('key_evaluation_points', []),
        recommendation_priority=memo.get('recommendation_priority', ''),
        recommendation_reason=memo.get('recommendation_reason', '')
    )

    return AnalysisResponse(
        candidate_name=candidate.get('name', '不明'),
        job_title=jd.get('position', '不明'),
        score=score,
        recommendation=memo.get('recommendation_priority', 'C'),
        casual_questions=casual_questions,
        formal_questions=formal_questions,
        interviewer_notes=interviewer_notes,
        generated_at=datetime.now(),
        job_description_text=jd_text,
        resume_text=resume_text
    )


def generate_analysis_pdf(
    result: dict,
    resume_text: str,
    output_dir: str = None
) -> tuple[str, bytes]:
    """
    分析結果からPDFを生成する

    Args:
        result: 分析結果の辞書
        resume_text: 履歴書・職務経歴書のテキスト
        output_dir: 出力ディレクトリ（指定しない場合は一時ディレクトリ）

    Returns:
        (ファイル名, PDFバイナリデータ) のタプル

    Raises:
        AnalysisServiceError: PDF生成に失敗した場合
    """
    try:
        # 候補者名、求人ポジション名、推薦優先度の取得
        candidate_name = result.get('candidate', {}).get('name', '不明')
        job_title = result.get('job_description', {}).get('position', '不明')
        recommendation = result.get('interviewer_memo', {}).get('recommendation_priority', 'C')

        # ファイル名に使えない文字を置換
        def sanitize_filename(name: str) -> str:
            invalid_chars = r'/\:*?"<>|'
            for char in invalid_chars:
                name = name.replace(char, '_')
            return name.strip()

        safe_candidate_name = sanitize_filename(candidate_name)
        safe_job_title = sanitize_filename(job_title)

        # 出力パスの決定
        if output_dir:
            base_path = Path(output_dir)
        else:
            base_path = Path(tempfile.gettempdir())

        # ファイル名を「評価{推薦優先度}_{候補者名}_{求人ポジション名}_分析レポート_{日付}.pdf」形式で生成
        timestamp = datetime.now().strftime('%Y%m%d')
        filename = f"評価{recommendation}_{safe_candidate_name}_{safe_job_title}_分析レポート_{timestamp}.pdf"
        output_path = str(base_path / filename)

        # PDF生成
        generated_path = generate_pdf(result, output_path, resume_text=resume_text)

        # PDFデータを読み込み
        with open(generated_path, 'rb') as f:
            pdf_data = f.read()

        # 一時ファイルを削除
        if not output_dir:
            try:
                os.unlink(generated_path)
            except Exception:
                pass

        return filename, pdf_data

    except Exception as e:
        raise AnalysisServiceError(f"PDF生成に失敗しました: {e}")


def convert_response_to_analyzer_format(response_dict: dict) -> dict:
    """
    AnalysisResponse形式のdictを、analyzer.pyが返す元の形式に逆変換する。
    pdf_generator.generate_pdf() が要求する形式に合わせる。

    AnalysisResponse のキー:
        candidate_name, job_title, score{total, must, want, potential},
        recommendation, casual_questions, formal_questions,
        interviewer_notes, ...

    analyzer dict のキー:
        job_description, candidate, scoring, questions, interviewer_memo
    """
    score = response_dict.get("score", {})
    notes = response_dict.get("interviewer_notes", {})

    return {
        "job_description": {
            "company_name": "",
            "position": response_dict.get("job_title", "不明"),
            "must_requirements": [
                {"id": d["requirement_id"], "description": d["requirement"]}
                for d in score.get("must", {}).get("details", [])
            ],
            "want_requirements": [
                {"id": d["requirement_id"], "description": d["requirement"]}
                for d in score.get("want", {}).get("details", [])
            ],
        },
        "candidate": {
            "name": response_dict.get("candidate_name", "不明"),
        },
        "scoring": {
            "must_evaluation": score.get("must", {}).get("details", []),
            "want_evaluation": score.get("want", {}).get("details", []),
            "must_score": score.get("must", {}).get("score", 0),
            "want_score": score.get("want", {}).get("score", 0),
            "potential_score": score.get("potential", {}).get("score", 0),
            "total_score": score.get("total", 0),
            "score_summary": "",
        },
        "questions": {
            "casual_interview_questions": [
                {"question": q["question"], "intent": q["intent"]}
                for q in response_dict.get("casual_questions", [])
            ],
            "formal_interview_questions": [
                {"question": q["question"], "category": q["category"], "check_point": q["check_point"]}
                for q in response_dict.get("formal_questions", [])
            ],
        },
        "interviewer_memo": {
            "priority_concerns": notes.get("priority_concerns", []),
            "estimated_transfer_motivation": notes.get("estimated_transfer_motivation", ""),
            "key_evaluation_points": notes.get("key_evaluation_points", []),
            "recommendation_priority": notes.get("recommendation_priority", ""),
            "recommendation_reason": notes.get("recommendation_reason", ""),
        },
    }
