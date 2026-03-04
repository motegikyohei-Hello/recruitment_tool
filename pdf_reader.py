"""PDF読み込みモジュール（PyMuPDF使用）"""

import re
import fitz  # PyMuPDF
from pathlib import Path


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    PDFファイルからテキストを抽出する（blocks方式でレイアウト保持）

    Args:
        pdf_path: PDFファイルのパス

    Returns:
        抽出されたテキスト

    Raises:
        FileNotFoundError: ファイルが存在しない場合
        ValueError: PDFの読み込みに失敗した場合
    """
    path = Path(pdf_path)

    if not path.exists():
        raise FileNotFoundError(f"ファイルが見つかりません: {pdf_path}")

    if not path.suffix.lower() == '.pdf':
        raise ValueError(f"PDFファイルではありません: {pdf_path}")

    try:
        doc = fitz.open(pdf_path)
        full_text = _extract_text_from_doc(doc)
        doc.close()
        return full_text

    except fitz.FileDataError as e:
        raise ValueError(f"PDFファイルの読み込みに失敗しました: {pdf_path} - {e}")


def extract_text_from_pdf_bytes(data: bytes) -> str:
    """
    PDFバイトデータからテキストを抽出する（ストリーム対応）

    Args:
        data: PDFのバイトデータ

    Returns:
        抽出されたテキスト

    Raises:
        ValueError: PDFの読み込みに失敗した場合
    """
    try:
        doc = fitz.open(stream=data, filetype="pdf")
        full_text = _extract_text_from_doc(doc)
        doc.close()
        return full_text

    except fitz.FileDataError as e:
        raise ValueError(f"PDFデータの読み込みに失敗しました: {e}")


def _extract_text_from_doc(doc) -> str:
    """
    fitz.Documentからテキストを抽出する共通処理

    Args:
        doc: fitz.Documentオブジェクト

    Returns:
        抽出されたテキスト

    Raises:
        ValueError: テキストが抽出できなかった場合
    """
    text_parts = []

    for page in doc:
        # "blocks" で構造的にテキストを取得
        blocks = page.get_text("blocks")
        # y座標でソート（上から下へ）
        blocks.sort(key=lambda b: (b[1], b[0]))

        page_text = []
        for block in blocks:
            if block[6] == 0:  # テキストブロックのみ（画像は除外）
                text = block[4].strip()
                if text:
                    page_text.append(text)

        if page_text:
            text_parts.append("\n".join(page_text))

    full_text = "\n\n".join(text_parts)

    # 空白の正規化
    full_text = re.sub(r'\n{3,}', '\n\n', full_text)  # 3連続以上の改行を2つに
    full_text = re.sub(r'[ \t]+', ' ', full_text)  # 連続スペース/タブを1つに
    full_text = full_text.strip()

    if not full_text:
        raise ValueError(
            "PDFからテキストを抽出できませんでした。"
            "スキャンPDFの可能性があります。テキスト入力をお試しください。"
        )

    if len(full_text) < 50:
        raise ValueError(
            "PDFからテキストを抽出できませんでした。"
            "スキャンPDFの可能性があります。テキスト入力をお試しください。"
        )

    return full_text


def read_input(pdf_path: str = None, text: str = None) -> str:
    """
    PDFまたはテキストから入力を読み込む

    PDFの読み込みに失敗した場合、エラーを返す
    テキストが直接指定された場合はそれを使用する

    Args:
        pdf_path: PDFファイルのパス（オプション）
        text: 直接テキスト入力（オプション）

    Returns:
        読み込まれたテキスト

    Raises:
        ValueError: 入力が空または両方未指定の場合
    """
    if text:
        if not text.strip():
            raise ValueError("入力テキストが空です")
        return text.strip()

    if pdf_path:
        return extract_text_from_pdf(pdf_path)

    raise ValueError("PDFパスまたはテキストのいずれかを指定してください")


if __name__ == "__main__":
    # テスト用
    import sys

    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
        try:
            text = extract_text_from_pdf(pdf_path)
            print(f"抽出成功: {len(text)}文字")
            print("-" * 50)
            print(text[:500] + "..." if len(text) > 500 else text)
        except Exception as e:
            print(f"エラー: {e}")
    else:
        print("使用方法: python pdf_reader.py <PDFファイルパス>")
