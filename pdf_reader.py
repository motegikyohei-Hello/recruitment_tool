"""PDF読み込みモジュール（PyMuPDF使用）"""

import fitz  # PyMuPDF
from pathlib import Path


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    PDFファイルからテキストを抽出する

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
        text_parts = []

        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            if text.strip():
                text_parts.append(text)

        doc.close()

        full_text = "\n".join(text_parts)

        if not full_text.strip():
            raise ValueError(f"PDFからテキストを抽出できませんでした: {pdf_path}")

        return full_text

    except fitz.FileDataError as e:
        raise ValueError(f"PDFファイルの読み込みに失敗しました: {pdf_path} - {e}")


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
