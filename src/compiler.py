# # 修复后compiler.py
# import os
# import glob
# import re
# from datetime import datetime
# from src.config import client, LLM_MODEL  # 替换 DEEPSEEK_MODEL 为 LLM_MODEL

# class KnowledgeCompiler:
#     def __init__(self, raw_dir="raw/", wiki_dir="wiki/"):
#         self.raw_dir = raw_dir
#         self.wiki_dir = wiki_dir
#         self.concepts_dir = os.path.join(wiki_dir, "concepts")
#         self.people_dir = os.path.join(wiki_dir, "people")
#         for d in [wiki_dir, self.concepts_dir, self.people_dir]:
#             os.makedirs(d, exist_ok=True)

#     def _load_all_raw_files(self):
#         all_content = []
#         for md_file in glob.glob(os.path.join(self.raw_dir, "*.md")):
#             with open(md_file, 'r', encoding='utf-8') as f:
#                 all_content.append(f"\n---\nFILE: {md_file}\n---\n{f.read()}")
#         return "\n".join(all_content)

#     # 新增：解析AI返回的文件块
#     def _parse_and_write_files(self, response_text):
#         pattern = r"=== FILE_PATH: (.*?) ===\n(.*?)\n=== END FILE ==="
#         matches = re.findall(pattern, response_text, re.DOTALL)
#         if not matches:
#             print("⚠️ AI未返回有效文件")
#             return
#         for file_path, content in matches:
#             full_path = os.path.join(self.wiki_dir, file_path)
#             os.makedirs(os.path.dirname(full_path), exist_ok=True)
#             with open(full_path, 'w', encoding='utf-8') as f:
#                 f.write(content.strip())
#             print(f"✅ 生成文件：{full_path}")

#     def compile(self):
#         raw_content = self._load_all_raw_files()
#         if not raw_content:
#             print("⚠️ raw/ 目录为空，请先添加资料")
#             return

#         # 补全：当前日期
#         today = datetime.now().strftime("%Y-%m-%d")
#         COMPILATION_PROMPT = f"""
# 你是知识库编辑专家。构建结构化Markdown知识库，当前日期：{today}
# 1. 实体识别：概念→concepts/，人物→people/
# 2. 内部链接：[[概念名]]
# 3. 必须带Frontmatter：
# ---
# title: "标题"
# date: {today}
# tags: []
# sources: []
# ---
# 4. 冲突标注> ⚠️ [争议]
# 5. 生成README.md

# 输出格式：
# === FILE_PATH: path/to/file.md ===
# 内容
# === END FILE ===

# 原始资料：
# {raw_content}
# """
#         # 新增：调用Ollama API（OpenAI兼容）
#         try:
#         #     print("🔄 正在调用AI编译知识库...")
#         #     resp = client.chat.completions.create(
#         #         model=LLM_MODEL,  # 替换为本地 Ollama 模型
#         #         messages=[{"role":"user","content":COMPILATION_PROMPT}],
#         #         temperature=0.1,
#         #         max_tokens=8000
#         #     )
#         #     result = resp.choices[0].message.content
#         #     self._parse_and_write_files(result)
#         # 新增：调用Ollama API（OpenAI兼容）
#             print("🔄 正在调用AI编译知识库...")
#     # --- 新增调试信息开始 ---
#             print(f"[DEBUG] 使用模型: {LLM_MODEL}")
#             print(f"[DEBUG] API 地址: {client.base_url}")
#             print(f"[DEBUG] 提示词长度: {len(COMPILATION_PROMPT)}")
#     # --- 新增调试信息结束 ---
    
#             resp = client.chat.completions.create(
#                 model=LLM_MODEL,
#                 messages=[{"role":"user","content":COMPILATION_PROMPT}],
#                 temperature=0.1,
#                 max_tokens=8000,
#                 timeout=120  # --- 新增：超时设置，防止无限等待 (120秒) ---
#             )
    
#             print("[DEBUG] API 调用成功，正在解析结果...") # --- 新增调试 ---
#             result = resp.choices[0].message.content
#             self._parse_and_write_files(result)
#             print("🎉 知识库编译完成！")
#         except Exception as e:
#              print(f"❌ 编译失败：{str(e)}")
import os
import glob
import re
import json
from datetime import datetime
from src.config import client, LLM_MODEL

class KnowledgeCompiler:
    def __init__(self, raw_dir="raw/", wiki_dir="wiki/"):
        self.raw_dir = raw_dir
        self.wiki_dir = wiki_dir
        self.concepts_dir = os.path.join(wiki_dir, "concepts")
        self.people_dir = os.path.join(wiki_dir, "people")
        self.state_file = os.path.join(wiki_dir, ".compile_state.json") # 断点续传状态文件
        
        for d in [wiki_dir, self.concepts_dir, self.people_dir]:
            os.makedirs(d, exist_ok=True)

    def _load_and_split_files(self, chunk_size=20000):
        """
        加载所有文件并智能分块
        chunk_size: 单块字符数（约1.5万token，适配128K上下文模型）
        """
        all_chunks = []
        files = glob.glob(os.path.join(self.raw_dir, "*.md"))
        
        if not files:
            return all_chunks

        print(f"📚 发现 {len(files)} 个文件，开始分块...")
        
        for file_path in files:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                file_name = os.path.basename(file_path)
                
                # 单文件分块
                for i in range(0, len(content), chunk_size):
                    chunk = content[i:i+chunk_size]
                    all_chunks.append({
                        "file": file_name,
                        "chunk_id": f"{file_name}_part_{i//chunk_size}",
                        "content": chunk
                    })
        
        print(f"✅ 内容已拆分为 {len(all_chunks)} 个块")
        return all_chunks

    def _load_state(self):
        """加载断点续传状态"""
        if os.path.exists(self.state_file):
            with open(self.state_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"completed_chunks": []}

    def _save_state(self, state):
        """保存断点续传状态"""
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f)

    def _parse_and_write_files(self, response_text):
        pattern = r"=== FILE_PATH: (.*?) ===\n(.*?)\n=== END FILE ==="
        matches = re.findall(pattern, response_text, re.DOTALL)
        if not matches:
            print("⚠️ AI未返回有效文件块")
            return
        
        for file_path, content in matches:
            full_path = os.path.join(self.wiki_dir, file_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            
            # 智能合并：如果文件已存在，追加内容而不是覆盖
            if os.path.exists(full_path):
                with open(full_path, 'a', encoding='utf-8') as f:
                    f.write("\n\n---\n\n" + content.strip())
                print(f"📝 追加更新：{full_path}")
            else:
                with open(full_path, 'w', encoding='utf-8') as f:
                    f.write(content.strip())
                print(f"✅ 新建文件：{full_path}")

    def compile(self):
        state = self._load_state()
        chunks = self._load_and_split_files()
        
        if not chunks:
            print("⚠️ raw/ 目录为空，请先添加资料")
            return

        today = datetime.now().strftime("%Y-%m-%d")
        completed_count = len(state["completed_chunks"])
        
        print(f"🚀 开始编译（已完成 {completed_count}/{len(chunks)} 块）...")

        for idx, chunk in enumerate(chunks):
            chunk_id = chunk["chunk_id"]
            
            # 断点续传：跳过已完成的块
            if chunk_id in state["completed_chunks"]:
                print(f"⏭️  跳过已完成块：{chunk_id} ({idx+1}/{len(chunks)})")
                continue

            print(f"\n🔄 正在处理：{chunk_id} ({idx+1}/{len(chunks)})")
            print(f"[DEBUG] 块长度：{len(chunk['content'])} 字符")

            COMPILATION_PROMPT = f"""
你是专业的知识库编辑。基于以下资料构建结构化Markdown知识库。

【要求】
1. 实体分类：概念放入 concepts/，人物放入 people/
2. 内部链接：使用 [[概念名]] 格式
3. 必须带 Frontmatter：
---
title: "标题"
date: {today}
tags: []
sources: ["{chunk['file']}"]
---
4. 只输出结构化内容，不要解释。

【输出格式】
=== FILE_PATH: concepts/xxx.md ===
内容
=== END FILE ===

【原始资料】
{chunk['content']}
"""

            try:
                resp = client.chat.completions.create(
                    model=LLM_MODEL,
                    messages=[{"role": "user", "content": COMPILATION_PROMPT}],
                    temperature=0.1,
                    max_tokens=4096,
                    timeout=600  # 单块超时10分钟
                )
                
                result = resp.choices[0].message.content
                self._parse_and_write_files(result)
                
                # 保存状态
                state["completed_chunks"].append(chunk_id)
                self._save_state(state)
                
                print(f"✅ {chunk_id} 处理完成！")
                
            except Exception as e:
                print(f"❌ {chunk_id} 处理失败：{str(e)}")
                print("💡 提示：你可以随时重新运行，程序会自动跳过已完成的块")
                continue

        print(f"\n🎉 编译任务结束！共完成 {len(state['completed_chunks'])}/{len(chunks)} 个块")
        print(f"📂 生成的知识库在：{os.path.abspath(self.wiki_dir)}")