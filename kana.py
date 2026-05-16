import os
from pykakasi import kakasi
from ebooklib import epub

# --- Configuration ---
EN_FILE = "english_subtitle.txt"
JA_FILE = "japanese_subtitle.txt"
HTML_OUTPUT = "studybook.html"
EPUB_OUTPUT = "studybook.epub"

# Initialize pykakasi
kks = kakasi()

def add_furigana(text):
    """Parses Japanese text and wraps kanji in ruby/rt tags for furigana."""
    result = kks.convert(text)
    html_output = ""
    for item in result:
        orig = item['orig']
        hira = item['hira']

        # If the original word has kanji (it's different from its hiragana reading)
        if orig != hira and any('\u4e00' <= char <= '\u9fff' for char in orig):
            html_output += f"<ruby>{orig}<rt>{hira}</rt></ruby>"
        else:
            html_output += orig
    return html_output

def create_bilingual_documents():
    with open(EN_FILE, 'r', encoding='utf-8') as f_en, \
            open(JA_FILE, 'r', encoding='utf-8') as f_ja:

        en_lines = [line.strip() for line in f_en.readlines() if line.strip()]
        ja_lines = [line.strip() for line in f_ja.readlines() if line.strip()]

    # Ensure both files have the same number of lines
    min_len = min(len(en_lines), len(ja_lines))

    # 1. GENERATE HTML (For PDF creation)
    html_content = """
    <!DOCTYPE html>
    <html lang="ja">
    <head>
        <meta charset="UTF-8">
        <title>Early Spring (1956) - Bilingual Study</title>
        <style>
            body { font-family: "Noto Sans JP", sans-serif; line-height: 1.6; max-width: 800px; margin: auto; padding: 20px; }
            .sentence-block { margin-bottom: 20px; border-bottom: 1px solid #eee; padding-bottom: 10px; }
            .japanese { font-size: 1.4em; margin-bottom: 5px; }
            .english { font-size: 1.1em; color: #555; }
            ruby { ruby-align: center; }
            rt { font-size: 0.6em; color: #888; }
        </style>
    </head>
    <body>
        <h1>Early Spring (1956) - Bilingual Study Guide</h1>
    """

    for i in range(min_len):
        ja_furi = add_furigana(ja_lines[i])
        en_text = en_lines[i]

        html_content += f"""
        <div class="sentence-block">
            <div class="japanese">{ja_furi}</div>
            <div class="english">{en_text}</div>
        </div>
        """

    html_content += "</body></html>"

    with open(HTML_OUTPUT, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"Created {HTML_OUTPUT}. Open this in Chrome and click 'Print -> Save as PDF' for a perfect PDF.")

    # 2. GENERATE EPUB
    book = epub.EpubBook()
    book.set_identifier("id123456")
    book.set_title("Early Spring (1956) - Bilingual Study Guide")
    book.set_language("ja")

    c1 = epub.EpubHtml(title="Content", file_name="content.xhtml", lang="ja")
    c1.content = html_content
    book.add_item(c1)

    book.toc = (epub.Link('content.xhtml', 'Content', 'content'),)
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    style = 'BODY { color: white; }'
    nav_css = epub.EpubItem(uid="style_nav", file_name="style/nav.css", media_type="text/css", content=style)
    book.add_item(nav_css)

    book.spine = ['nav', c1]
    epub.write_epub(EPUB_OUTPUT, book, {})
    print(f"Created {EPUB_OUTPUT}.")

if __name__ == "__main__":
    create_bilingual_documents()