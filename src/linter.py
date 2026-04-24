import os
import glob
import re

class KnowledgeLinter:
    def __init__(self, wiki_dir="wiki/"):
        self.wiki_dir = wiki_dir

    def run_checks(self):
        """运行所有健康检查"""
        all_pages = set()
        all_links = set()

        for md_file in glob.glob(os.path.join(self.wiki_dir, "**/*.md"), recursive=True):
            page_name = os.path.basename(md_file).replace('.md', '')
            all_pages.add(page_name)

            with open(md_file, 'r', encoding='utf-8') as f:
                content = f.read()
                # 使用正则表达式提取Obsidian风格的链接 [[...]]
                links = re.findall(r'\[\[(.*?)(?:\|.*?)?\]\]', content)
                all_links.update(links)

        # 1. 检查死链
        dead_links = all_links - all_pages
        if dead_links:
            print(f"💔 发现死链: {', '.join(dead_links)}")
        else:
            print("✅ 没有发现死链。")

        # 2. 检查孤立页面 (忽略 README)
        orphan_pages = all_pages - all_links - {"README"}
        if orphan_pages:
            print(f"🏝️ 发现孤立页面 (未被任何页面链接): {', '.join(orphan_pages)}")
        else:
            print("✅ 没有发现孤立页面。")

# --- 测试代码 ---
if __name__ == "__main__":
    linter = KnowledgeLinter()
    linter.run_checks()