"""Word（.docx）ファイルからテキストを抽出するモジュール"""

from docx import Document


def extract_text_from_docx(file_path: str) -> str:
    """
    .docxファイルからテキストを抽出する

    Args:
        file_path: .docxファイルのパス

    Returns:
        抽出されたテキスト

    Raises:
        FileNotFoundError: ファイルが見つからない場合
        ValueError: ファイルの読み込みに失敗した場合
    """
    try:
        doc = Document(file_path)
        texts = []

        # 段落テキストを取得
        for para in doc.paragraphs:
            if para.text.strip():
                texts.append(para.text.strip())

        # テーブル内テキストを取得（職歴をテーブル形式で書く人が多い）
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(
                    cell.text.strip() for cell in row.cells if cell.text.strip()
                )
                if row_text:
                    texts.append(row_text)

        result = "\n".join(texts)

        if not result.strip():
            raise ValueError("Wordファイルからテキストを抽出できませんでした（空のファイル）")

        return result

    except FileNotFoundError:
        raise FileNotFoundError(f"ファイルが見つかりません: {file_path}")
    except Exception as e:
        if "ValueError" in str(type(e)):
            raise
        raise ValueError(f"Wordファイルの読み込みに失敗しました: {e}")
