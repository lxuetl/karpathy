# 修复后ingest.py
import os
import pymupdf4llm

class DataIngestor:
    def __init__(self, raw_dir="raw/"):
        self.raw_dir = raw_dir
        os.makedirs(raw_dir, exist_ok=True)

    def process_pdf(self, pdf_path, output_name=None):
        if not os.path.exists(pdf_path):
            print(f"❌ 文件不存在：{pdf_path}")
            return None
        try:
            if not output_name:
                output_name = os.path.basename(pdf_path).replace('.pdf', '.md')
            output_path = os.path.join(self.raw_dir, output_name)
            md_text = pymupdf4llm.to_markdown(pdf_path)
            with open(output_path, "w", encoding='utf-8') as f:
                f.write(str(md_text))
            print(f"✅ PDF转Markdown成功：{output_path}")
            return output_path
        except Exception as e:
            print(f"❌ PDF处理失败：{str(e)}")
            return None

    def save_web_clip(self, content, title):
        try:
            safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-')).rstrip()
            output_path = os.path.join(self.raw_dir, f"{safe_title}.md")
            with open(output_path, "w", encoding='utf-8') as f:
                f.write(content)
            print(f"✅ 网页内容已保存：{output_path}")
            return output_path
        except Exception as e:
            print(f"❌ 保存失败：{str(e)}")
            return None