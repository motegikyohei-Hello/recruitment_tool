"""結果PDF生成モジュール（ReportLab使用）"""

import os
from datetime import datetime
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)


# 日本語フォントの設定
def setup_japanese_fonts() -> str:
    """
    日本語フォントを設定し、使用可能なフォント名を返す

    Returns:
        使用可能な日本語フォント名
    """
    # macOS/Linux/Windowsで使用可能なフォントパスを探す
    font_paths = [
        # macOS
        "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/Library/Fonts/NotoSansCJKjp-Regular.otf",
        "/Library/Fonts/NotoSansJP-Regular.otf",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        # Linux
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/noto-cjk/NotoSansCJKjp-Regular.otf",
        "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf",
        "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",
        # Windows
        "C:/Windows/Fonts/msgothic.ttc",
        "C:/Windows/Fonts/YuGothM.ttc",
    ]

    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                pdfmetrics.registerFont(TTFont('JapaneseFont', font_path))
                return 'JapaneseFont'
            except Exception:
                continue

    # フォールバック: CID フォント（標準で利用可能）
    try:
        pdfmetrics.registerFont(UnicodeCIDFont('HeiseiKakuGo-W5'))
        return 'HeiseiKakuGo-W5'
    except Exception:
        pass

    # 最終フォールバック: 標準フォント（日本語が文字化けする可能性あり）
    return 'Helvetica'


# フォント設定
JAPANESE_FONT = setup_japanese_fonts()


def create_styles() -> dict:
    """
    PDF用のスタイルを作成する

    Returns:
        スタイル辞書
    """
    styles = getSampleStyleSheet()

    custom_styles = {
        'Title': ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontName=JAPANESE_FONT,
            fontSize=16,
            leading=20,
            spaceAfter=10,
        ),
        'Heading1': ParagraphStyle(
            'CustomHeading1',
            parent=styles['Heading1'],
            fontName=JAPANESE_FONT,
            fontSize=14,
            leading=18,
            spaceBefore=15,
            spaceAfter=8,
            textColor=colors.HexColor('#1a365d'),
        ),
        'Heading2': ParagraphStyle(
            'CustomHeading2',
            parent=styles['Heading2'],
            fontName=JAPANESE_FONT,
            fontSize=12,
            leading=15,
            spaceBefore=10,
            spaceAfter=5,
            textColor=colors.HexColor('#2c5282'),
        ),
        'Normal': ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontName=JAPANESE_FONT,
            fontSize=10,
            leading=14,
        ),
        'Small': ParagraphStyle(
            'CustomSmall',
            parent=styles['Normal'],
            fontName=JAPANESE_FONT,
            fontSize=9,
            leading=12,
            textColor=colors.HexColor('#4a5568'),
        ),
        'Score': ParagraphStyle(
            'ScoreStyle',
            parent=styles['Normal'],
            fontName=JAPANESE_FONT,
            fontSize=24,
            leading=28,
            alignment=1,  # Center
        ),
        'Question': ParagraphStyle(
            'QuestionStyle',
            parent=styles['Normal'],
            fontName=JAPANESE_FONT,
            fontSize=10,
            leading=14,
            leftIndent=10,
            spaceBefore=5,
        ),
        'Intent': ParagraphStyle(
            'IntentStyle',
            parent=styles['Normal'],
            fontName=JAPANESE_FONT,
            fontSize=9,
            leading=12,
            leftIndent=20,
            textColor=colors.HexColor('#718096'),
        ),
    }

    return custom_styles


def get_status_display(status: str) -> tuple[str, colors.Color]:
    """
    ステータスの表示文字と色を取得する

    Args:
        status: ステータス文字列

    Returns:
        (表示文字, 色)のタプル
    """
    status_map = {
        'clear': ('✅ クリア', colors.HexColor('#38a169')),
        'not_met': ('❌ 未充足', colors.HexColor('#e53e3e')),
        'needs_confirmation': ('△ 要確認', colors.HexColor('#d69e2e')),
    }
    return status_map.get(status, ('？ 不明', colors.gray))


def generate_pdf(
    analysis_result: dict[str, Any],
    output_path: str,
) -> str:
    """
    分析結果からPDFを生成する

    Args:
        analysis_result: 分析結果の辞書
        output_path: 出力ファイルパス

    Returns:
        生成されたPDFのパス
    """
    styles = create_styles()

    # PDFドキュメントの作成
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=15*mm,
        leftMargin=15*mm,
        topMargin=15*mm,
        bottomMargin=15*mm,
    )

    elements = []

    # データの取得
    jd = analysis_result.get('job_description', {})
    candidate = analysis_result.get('candidate', {})
    scoring = analysis_result.get('scoring', {})
    questions = analysis_result.get('questions', {})
    memo = analysis_result.get('interviewer_memo', {})

    # ========== ヘッダー ==========
    header_data = [
        ['候補者名', candidate.get('name', '不明')],
        ['対象求人', f"{jd.get('company_name', '')} - {jd.get('position', '')}"],
        ['生成日時', datetime.now().strftime('%Y年%m月%d日 %H:%M')],
    ]
    header_table = Table(header_data, colWidths=[80, 400])
    header_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), JAPANESE_FONT),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#edf2f7')),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#2d3748')),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e0')),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 15))

    # ========== 1. 候補者分析レポート ==========
    elements.append(Paragraph('1. 候補者分析レポート', styles['Heading1']))

    # 適合度スコア（大きく表示）
    total_score = scoring.get('total_score', 0)
    score_color = (
        colors.HexColor('#38a169') if total_score >= 70 else
        colors.HexColor('#d69e2e') if total_score >= 50 else
        colors.HexColor('#e53e3e')
    )

    score_data = [[
        Paragraph(f'<font color="{score_color.hexval()}" size="28"><b>{total_score}</b></font>', styles['Score']),
        Paragraph('点', styles['Normal']),
    ]]
    score_table = Table(score_data, colWidths=[80, 30])
    score_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    # スコア内訳
    breakdown_data = [
        ['', 'スコア', '配点'],
        ['MUST要件', f"{scoring.get('must_score', 0)}点", '60点'],
        ['WANT要件', f"{scoring.get('want_score', 0)}点", '30点'],
        ['ポテンシャル', f"{scoring.get('potential_score', 0)}点", '10点'],
        ['合計', f"{total_score}点", '100点'],
    ]
    breakdown_table = Table(breakdown_data, colWidths=[120, 80, 80])
    breakdown_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), JAPANESE_FONT),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5282')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#edf2f7')),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e0')),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))

    # スコアと内訳を横に並べる
    score_layout = Table([[score_table, breakdown_table]], colWidths=[120, 300])
    elements.append(score_layout)
    elements.append(Spacer(1, 10))

    # スコア総評
    elements.append(Paragraph(f"<b>総評:</b> {scoring.get('score_summary', '')}", styles['Normal']))
    elements.append(Spacer(1, 10))

    # MUST要件評価
    elements.append(Paragraph('MUST要件の評価', styles['Heading2']))
    must_data = [['要件', '判定', '理由']]
    for eval_item in scoring.get('must_evaluation', []):
        status_text, status_color = get_status_display(eval_item.get('status', ''))
        must_data.append([
            Paragraph(eval_item.get('requirement', ''), styles['Small']),
            Paragraph(f'<font color="{status_color.hexval()}">{status_text}</font>', styles['Small']),
            Paragraph(eval_item.get('reason', ''), styles['Small']),
        ])

    if len(must_data) > 1:
        must_table = Table(must_data, colWidths=[180, 80, 200])
        must_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), JAPANESE_FONT),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4a5568')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e0')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('PADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(must_table)
    elements.append(Spacer(1, 10))

    # WANT要件評価
    elements.append(Paragraph('WANT要件の評価', styles['Heading2']))
    want_data = [['要件', '判定', '理由']]
    for eval_item in scoring.get('want_evaluation', []):
        status_text, status_color = get_status_display(eval_item.get('status', ''))
        want_data.append([
            Paragraph(eval_item.get('requirement', ''), styles['Small']),
            Paragraph(f'<font color="{status_color.hexval()}">{status_text}</font>', styles['Small']),
            Paragraph(eval_item.get('reason', ''), styles['Small']),
        ])

    if len(want_data) > 1:
        want_table = Table(want_data, colWidths=[180, 80, 200])
        want_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), JAPANESE_FONT),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4a5568')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e0')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('PADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(want_table)
    elements.append(Spacer(1, 15))

    # ========== 2. カジュアル面談用質問 ==========
    elements.append(Paragraph('2. カジュアル面談用質問', styles['Heading1']))

    casual_questions = questions.get('casual_interview_questions', [])
    for i, q in enumerate(casual_questions, 1):
        elements.append(Paragraph(f"Q{i}. {q.get('question', '')}", styles['Question']))
        elements.append(Paragraph(f"→ 意図: {q.get('intent', '')}", styles['Intent']))
    elements.append(Spacer(1, 15))

    # ========== 3. 正式面接用質問 ==========
    elements.append(Paragraph('3. 正式面接用質問', styles['Heading1']))

    formal_questions = questions.get('formal_interview_questions', [])
    category_map = {
        'skill_confirmation': '【スキル確認】',
        'concern_check': '【懸念点確認】',
        'culture_fit': '【カルチャーフィット】',
    }

    for i, q in enumerate(formal_questions, 1):
        category = category_map.get(q.get('category', ''), '')
        elements.append(Paragraph(f"Q{i}. {category} {q.get('question', '')}", styles['Question']))
        elements.append(Paragraph(f"→ 確認ポイント: {q.get('check_point', '')}", styles['Intent']))
    elements.append(Spacer(1, 15))

    # ========== 4. 面接官メモ ==========
    elements.append(Paragraph('4. 面接官メモ', styles['Heading1']))

    # 推薦優先度
    priority = memo.get('recommendation_priority', 'C')
    priority_colors = {
        'A': colors.HexColor('#38a169'),
        'B': colors.HexColor('#d69e2e'),
        'C': colors.HexColor('#e53e3e'),
    }
    priority_labels = {
        'A': '即面談推奨',
        'B': '条件次第',
        'C': '保留',
    }
    priority_color = priority_colors.get(priority, colors.gray)

    elements.append(Paragraph(
        f'<b>推薦優先度:</b> <font color="{priority_color.hexval()}" size="14"><b>{priority}: {priority_labels.get(priority, "")}</b></font>',
        styles['Normal']
    ))
    elements.append(Paragraph(f"理由: {memo.get('recommendation_reason', '')}", styles['Small']))
    elements.append(Spacer(1, 10))

    # 懸念点（優先度順）
    elements.append(Paragraph('<b>確認すべき懸念点（優先度順）:</b>', styles['Normal']))
    concern_data = [['優先度', '懸念点', '確認方法']]
    for concern in memo.get('priority_concerns', []):
        concern_data.append([
            str(concern.get('priority', '')),
            Paragraph(concern.get('concern', ''), styles['Small']),
            Paragraph(concern.get('verification_method', ''), styles['Small']),
        ])

    if len(concern_data) > 1:
        concern_table = Table(concern_data, colWidths=[50, 200, 210])
        concern_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), JAPANESE_FONT),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#c53030')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (0, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e0')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('PADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(concern_table)
    elements.append(Spacer(1, 10))

    # 推定転職動機
    elements.append(Paragraph('<b>推定転職動機:</b>', styles['Normal']))
    elements.append(Paragraph(memo.get('estimated_transfer_motivation', ''), styles['Small']))
    elements.append(Spacer(1, 10))

    # 重点評価ポイント
    elements.append(Paragraph('<b>面接で重点的に見るべきポイント:</b>', styles['Normal']))
    for point in memo.get('key_evaluation_points', []):
        elements.append(Paragraph(f"• {point}", styles['Small']))

    # PDFの生成
    doc.build(elements)

    return output_path


def get_output_path(input_path: str, candidate_name: str = None) -> str:
    """
    出力ファイルパスを生成する

    Args:
        input_path: 入力ファイルのパス
        candidate_name: 候補者名（オプション）

    Returns:
        出力ファイルパス
    """
    if input_path:
        input_dir = Path(input_path).parent
    else:
        input_dir = Path.cwd()

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    if candidate_name:
        # ファイル名に使えない文字を除去
        safe_name = "".join(c for c in candidate_name if c.isalnum() or c in ('_', '-', ' '))
        filename = f"面談準備資料_{safe_name}_{timestamp}.pdf"
    else:
        filename = f"面談準備資料_{timestamp}.pdf"

    return str(input_dir / filename)


if __name__ == "__main__":
    # テスト用サンプルデータ
    sample_result = {
        "job_description": {
            "company_name": "株式会社A社",
            "position": "シニアDXコンサルタント",
            "must_requirements": [
                {"id": 1, "description": "IT業界での実務経験3年以上"},
                {"id": 2, "description": "PM/PL経験"},
            ],
            "want_requirements": [
                {"id": 1, "description": "大規模プロジェクト経験"},
                {"id": 2, "description": "クラウド資格"},
            ],
            "salary_range": "800〜1,100万円",
        },
        "candidate": {
            "name": "山田太郎",
            "age": 38,
            "current_company": "大手SIer",
            "current_position": "DXコンサルタント",
        },
        "scoring": {
            "must_evaluation": [
                {"requirement_id": 1, "requirement": "IT業界での実務経験3年以上", "status": "clear", "reason": "7年以上の経験あり"},
                {"requirement_id": 2, "requirement": "PM/PL経験", "status": "clear", "reason": "PM経験4年"},
            ],
            "want_evaluation": [
                {"requirement_id": 1, "requirement": "大規模プロジェクト経験", "status": "clear", "reason": "50名規模のPMO経験"},
                {"requirement_id": 2, "requirement": "クラウド資格", "status": "clear", "reason": "AWS認定保持"},
            ],
            "must_score": 60,
            "want_score": 30,
            "potential_score": 8,
            "total_score": 98,
            "score_summary": "MUST/WANT要件をほぼ全て満たしており、即戦力として期待できる候補者です。",
        },
        "questions": {
            "casual_interview_questions": [
                {"question": "現職でのDX推進で最も手応えを感じたプロジェクトは？", "intent": "成功体験と価値観を探る"},
                {"question": "今後のキャリアで実現したいことは？", "intent": "キャリアビジョンの確認"},
            ],
            "formal_interview_questions": [
                {"question": "製造業クライアントでのERP導入プロジェクトの具体的な課題と解決策は？", "category": "skill_confirmation", "check_point": "課題解決力の深さ"},
                {"question": "希望年収950万の根拠は？", "category": "concern_check", "check_point": "年収期待の妥当性"},
            ],
        },
        "interviewer_memo": {
            "priority_concerns": [
                {"priority": 1, "concern": "希望年収が上限に近い", "verification_method": "市場価値の根拠を確認"},
            ],
            "estimated_transfer_motivation": "上流から定着まで一貫して関われる環境への志向",
            "key_evaluation_points": ["大規模プロジェクトでのリーダーシップ", "業務改革の推進力"],
            "recommendation_priority": "A",
            "recommendation_reason": "要件を高いレベルで満たしており、即面談を推奨します。",
        },
    }

    output_path = get_output_path(None, "山田太郎")
    generate_pdf(sample_result, output_path)
    print(f"PDF生成完了: {output_path}")
