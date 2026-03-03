"""結果PDF生成モジュール（ReportLab使用）"""

import os
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import matplotlib
matplotlib.use('Agg')  # GUIバックエンドを使わない
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties

# matplotlibの日本語フォント設定（グローバル）
# macOS: Hiragino Sans / Linux: Noto Sans CJK JP
import warnings
warnings.filterwarnings('ignore', message='findfont: Font family')
matplotlib.rcParams['font.family'] = ['Hiragino Sans', 'Noto Sans CJK JP', 'sans-serif']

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
    Image,
)
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.graphics import renderPDF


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

# matplotlibの日本語フォント設定
def setup_matplotlib_font():
    """matplotlibで日本語フォントを使用できるように設定"""
    font_paths = [
        "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
        "/Library/Fonts/NotoSansCJKjp-Regular.otf",
        "/Library/Fonts/NotoSansJP-Regular.otf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/noto-cjk/NotoSansCJKjp-Regular.otf",
    ]
    for font_path in font_paths:
        if os.path.exists(font_path):
            return FontProperties(fname=font_path)
    return FontProperties()

MATPLOTLIB_FONT = setup_matplotlib_font()


def create_radar_chart(
    must_rate: float,
    want_rate: float,
    potential_rate: float,
    total_rate: float,
    priority: str,
    output_path: str
) -> str:
    """
    レーダーチャートを生成してPNG画像として保存

    Args:
        must_rate: MUST要件充足率（0-100）
        want_rate: WANT要件充足率（0-100）
        potential_rate: ポテンシャル（0-100）
        total_rate: スコア合計（0-100）
        priority: 推薦優先度（A/B/C/D）
        output_path: 出力ファイルパス

    Returns:
        生成された画像のパス
    """
    # 推薦度の数値化
    priority_values = {'A': 100, 'B': 70, 'C': 40, 'D': 10}
    priority_value = priority_values.get(priority, 50)

    # 推薦優先度に応じた色
    priority_colors = {
        'A': '#28A745',
        'B': '#FFC107',
        'C': '#FD7E14',
        'D': '#DC3545',
    }
    fill_color = priority_colors.get(priority, '#888888')

    # データ（軸ラベルは日本語で統一、改行で読みやすく）
    categories = ['MUST\n充足率', 'WANT\n充足率', 'ポテンシャル', 'スコア合計', '推薦度']
    values = [must_rate, want_rate, potential_rate, total_rate, priority_value]

    # 角度の計算
    angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
    values += values[:1]  # 閉じるために最初の値を追加
    angles += angles[:1]

    # プロット
    fig, ax = plt.subplots(figsize=(3, 3), subplot_kw=dict(polar=True))

    # グリッド（20%, 40%, 60%, 80%, 100%）
    ax.set_ylim(0, 100)
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(['20%', '40%', '60%', '80%', '100%'], fontsize=6)

    # データのプロット
    ax.plot(angles, values, 'o-', linewidth=2, color=fill_color)
    ax.fill(angles, values, alpha=0.3, color=fill_color)

    # 軸ラベル
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontproperties=MATPLOTLIB_FONT, fontsize=8)

    # 保存
    plt.tight_layout()
    plt.savefig(output_path, dpi=100, bbox_inches='tight', transparent=True)
    plt.close()

    return output_path


def create_progress_bar_drawing(value: int, max_value: int, width: float = 100, height: float = 10) -> Drawing:
    """
    プログレスバーのDrawingオブジェクトを生成

    Args:
        value: 現在の値
        max_value: 最大値
        width: バーの幅
        height: バーの高さ

    Returns:
        Drawing オブジェクト
    """
    d = Drawing(width, height)

    # パーセンテージを計算
    percentage = (value / max_value * 100) if max_value > 0 else 0
    fill_width = (value / max_value * width) if max_value > 0 else 0

    # 色の決定
    if percentage >= 80:
        bar_color = colors.HexColor('#28A745')  # 緑
    elif percentage >= 50:
        bar_color = colors.HexColor('#FFC107')  # 黄
    else:
        bar_color = colors.HexColor('#DC3545')  # 赤

    # 背景バー（灰色）
    d.add(Rect(0, 0, width, height, fillColor=colors.HexColor('#E0E0E0'), strokeColor=None))

    # プログレスバー
    if fill_width > 0:
        d.add(Rect(0, 0, fill_width, height, fillColor=bar_color, strokeColor=None))

    return d


def get_priority_badge_style(priority: str) -> tuple:
    """
    推薦優先度に応じたバッジスタイルを取得

    Args:
        priority: 推薦優先度（A/B/C/D）

    Returns:
        (背景色, 文字色, ラベル)のタプル
    """
    styles = {
        'A': (colors.HexColor('#28A745'), colors.white, 'A: 即面談推奨'),
        'B': (colors.HexColor('#FFC107'), colors.black, 'B: 条件次第'),
        'C': (colors.HexColor('#FD7E14'), colors.white, 'C: 保留'),
        'D': (colors.HexColor('#DC3545'), colors.white, 'D: 不推薦'),
    }
    return styles.get(priority, (colors.gray, colors.white, f'{priority}: 不明'))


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
        'Profile': ParagraphStyle(
            'ProfileStyle',
            parent=styles['Normal'],
            fontName=JAPANESE_FONT,
            fontSize=10,
            leading=15,  # 行間1.5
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
    resume_text: str = None,
) -> str:
    """
    分析結果からPDFを生成する

    Args:
        analysis_result: 分析結果の辞書
        output_path: 出力ファイルパス
        resume_text: 履歴書・職務経歴書の原文テキスト（3ページ目に表示）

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
    radar_path = None  # レーダーチャートの一時ファイルパス

    # データの取得
    jd = analysis_result.get('job_description', {})
    candidate = analysis_result.get('candidate', {})
    scoring = analysis_result.get('scoring', {})
    questions = analysis_result.get('questions', {})
    memo = analysis_result.get('interviewer_memo', {})

    # ========== ヘッダー ==========
    # 推薦優先度バッジ
    priority = memo.get('recommendation_priority', 'C')
    badge_bg, badge_text_color, badge_label = get_priority_badge_style(priority)

    # バッジ用スタイル
    badge_style = ParagraphStyle(
        'BadgeStyle',
        fontName=JAPANESE_FONT,
        fontSize=12,
        leading=14,
        alignment=1,  # Center
        textColor=badge_text_color,
    )

    # バッジテーブル（角丸風に背景色付きセル）
    badge_content = Paragraph(f'<b>{badge_label}</b>', badge_style)
    badge_table = Table([[badge_content]], colWidths=[120], rowHeights=[30])
    badge_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), badge_bg),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('ROUNDEDCORNERS', [5, 5, 5, 5]),
    ]))

    # ヘッダーセル用スタイル（長いテキストをセル内で折り返す）
    header_cell_style = ParagraphStyle(
        'HeaderCell',
        fontName=JAPANESE_FONT,
        fontSize=10,
        leading=13,
        wordWrap='CJK',
    )

    header_data = [
        ['候補者名', Paragraph(candidate.get('name', '不明'), header_cell_style)],
        ['対象求人', Paragraph(f"{jd.get('company_name', '')} - {jd.get('position', '')}", header_cell_style)],
        ['生成日時', Paragraph(datetime.now().strftime('%Y年%m月%d日 %H:%M'), header_cell_style)],
    ]
    header_table = Table(header_data, colWidths=[80, 280])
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

    # ヘッダーとバッジを横に並べる
    header_with_badge = Table([[header_table, badge_table]], colWidths=[370, 130])
    header_with_badge.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
    ]))
    elements.append(header_with_badge)
    elements.append(Spacer(1, 15))

    # ========== 1. 候補者分析レポート ==========
    elements.append(Paragraph('1. 候補者分析レポート', styles['Heading1']))

    # 適合度スコア（大きく表示）
    total_score = scoring.get('total_score', 0)
    must_score = scoring.get('must_score', 0)
    want_score = scoring.get('want_score', 0)
    potential_score = scoring.get('potential_score', 0)

    score_color = (
        colors.HexColor('#38a169') if total_score >= 70 else
        colors.HexColor('#d69e2e') if total_score >= 50 else
        colors.HexColor('#e53e3e')
    )

    # スコアと「点」を同一セルで表示（1桁/2桁/3桁でも折り返しを防ぐ）
    score_data = [[
        Paragraph(f'<font color="{score_color.hexval()}" size="28"><b>{total_score}</b></font><font size="14">点</font>', styles['Score']),
    ]]
    score_table = Table(score_data, colWidths=[110])
    score_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    # スコア内訳（プログレスバー付き）
    must_max = 60
    want_max = 30
    potential_max = 10
    total_max = 100

    must_pct = int(must_score / must_max * 100) if must_max > 0 else 0
    want_pct = int(want_score / want_max * 100) if want_max > 0 else 0
    potential_pct = int(potential_score / potential_max * 100) if potential_max > 0 else 0
    total_pct = int(total_score / total_max * 100) if total_max > 0 else 0

    # プログレスバーの幅と高さ
    bar_width = 100
    bar_height = 12

    breakdown_data = [
        ['項目', 'スコア', '配点', 'プログレス', '%'],
        ['MUST要件', f"{must_score}点", f'{must_max}点', create_progress_bar_drawing(must_score, must_max, bar_width, bar_height), f'{must_pct}%'],
        ['WANT要件', f"{want_score}点", f'{want_max}点', create_progress_bar_drawing(want_score, want_max, bar_width, bar_height), f'{want_pct}%'],
        ['ポテンシャル', f"{potential_score}点", f'{potential_max}点', create_progress_bar_drawing(potential_score, potential_max, bar_width, bar_height), f'{potential_pct}%'],
        ['合計', f"{total_score}点", f'{total_max}点', create_progress_bar_drawing(total_score, total_max, bar_width, bar_height), f'{total_pct}%'],
    ]
    # 幅: 項目60 + スコア45 + 配点45 + プログレス110 + %40 = 300
    breakdown_table = Table(breakdown_data, colWidths=[60, 45, 45, bar_width + 10, 40])
    breakdown_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), JAPANESE_FONT),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5282')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#edf2f7')),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e0')),
        ('PADDING', (0, 0), (-1, -1), 4),
    ]))

    # レーダーチャートの生成
    must_rate = (must_score / must_max * 100) if must_max > 0 else 0
    want_rate = (want_score / want_max * 100) if want_max > 0 else 0
    potential_rate = (potential_score / potential_max * 100) if potential_max > 0 else 0
    total_rate = (total_score / total_max * 100) if total_max > 0 else 0

    # 一時ファイルにレーダーチャートを生成
    radar_temp_file = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
    radar_path = radar_temp_file.name
    radar_temp_file.close()

    try:
        create_radar_chart(
            must_rate=must_rate,
            want_rate=want_rate,
            potential_rate=potential_rate,
            total_rate=total_rate,
            priority=priority,
            output_path=radar_path
        )
        radar_image = Image(radar_path, width=180, height=180)
    except Exception as e:
        # レーダーチャート生成に失敗した場合は空のスペースを入れる
        radar_image = Spacer(180, 180)

    # スコア表（大きなスコア）とスコア内訳テーブルを縦に並べる
    score_section = Table([
        [score_table],
        [breakdown_table]
    ], colWidths=[320])
    score_section.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))

    # スコアセクション（左60%）とレーダーチャート（右40%）を横に並べる
    # A4幅からマージン引いて約500pt、左300pt右200ptで配分
    score_layout = Table([[score_section, radar_image]], colWidths=[300, 200])
    score_layout.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 0), (0, 0), 'LEFT'),
        ('ALIGN', (1, 0), (1, 0), 'CENTER'),
        ('LEFTPADDING', (1, 0), (1, 0), 10),  # レーダーチャートの左に余白
    ]))
    elements.append(score_layout)
    elements.append(Spacer(1, 15))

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
        'D': colors.HexColor('#742a2a'),
    }
    priority_labels = {
        'A': '即面談推奨',
        'B': '条件次第',
        'C': '保留',
        'D': '不推薦',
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

    # ========== 5. 候補者プロフィール（3枚目〜） ==========
    if resume_text:
        elements.append(PageBreak())

        # ヘッダー（1枚目と同じフォーマット）
        # ヘッダーセル用スタイル（長いテキストをセル内で折り返す）
        profile_header_cell_style = ParagraphStyle(
            'ProfileHeaderCell',
            fontName=JAPANESE_FONT,
            fontSize=10,
            leading=13,
            wordWrap='CJK',
        )

        profile_header_data = [
            ['候補者名', Paragraph(candidate.get('name', '不明'), profile_header_cell_style)],
            ['対象求人', Paragraph(f"{jd.get('company_name', '')} - {jd.get('position', '')}", profile_header_cell_style)],
            ['生成日時', Paragraph(datetime.now().strftime('%Y年%m月%d日 %H:%M'), profile_header_cell_style)],
        ]
        profile_header_table = Table(profile_header_data, colWidths=[80, 400])
        profile_header_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), JAPANESE_FONT),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#edf2f7')),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#2d3748')),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e0')),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(profile_header_table)
        elements.append(Spacer(1, 15))

        # セクションタイトル
        elements.append(Paragraph('参考. 候補者プロフィール原文', styles['Heading1']))
        elements.append(Spacer(1, 10))

        # 履歴書・職務経歴書の原文を表示
        # 改行を保持してParagraphに変換
        for line in resume_text.split('\n'):
            if line.strip():
                # XMLエスケープ処理（特殊文字対応）
                escaped_line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                elements.append(Paragraph(escaped_line, styles['Profile']))
            else:
                elements.append(Spacer(1, 8))

    # PDFの生成
    doc.build(elements)

    # 一時ファイルの削除（レーダーチャート）
    try:
        if radar_path and os.path.exists(radar_path):
            os.unlink(radar_path)
    except Exception:
        pass

    return output_path


def get_output_path(input_path: str, candidate_name: str = None, rank: str = None) -> str:
    """
    出力ファイルパスを生成する

    Args:
        input_path: 入力ファイルのパス
        candidate_name: 候補者名（オプション）
        rank: 推薦優先度（A/B/C/D）（オプション）

    Returns:
        出力ファイルパス
        形式: 面談準備資料_評価{ランク}_{候補者名}_{YYYYMMDD_HHMMSS}.pdf
    """
    if input_path:
        input_dir = Path(input_path).parent
    else:
        input_dir = Path.cwd()

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    # ファイル名構築
    parts = ['面談準備資料']

    if rank:
        parts.append(f'評価{rank}')

    if candidate_name:
        # ファイル名に使えない文字を除去
        safe_name = "".join(c for c in candidate_name if c.isalnum() or c in ('_', '-', ' '))
        parts.append(safe_name)

    parts.append(timestamp)

    filename = '_'.join(parts) + '.pdf'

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
