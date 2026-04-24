import os
import glob
from src.config import client, LLM_MODEL  # 替换 DEEPSEEK_MODEL 为 LLM_MODEL

class QueryEngine:
    def __init__(self, wiki_dir="wiki/"):
        self.wiki_dir = wiki_dir
        self.context = self._load_entire_wiki()

    def _load_entire_wiki(self):
        """加载整个wiki目录作为查询上下文"""
        full_context = []
        for md_file in glob.glob(os.path.join(self.wiki_dir, "**/*.md"), recursive=True):
            with open(md_file, 'r', encoding='utf-8') as f:
                full_context.append(f"\n---\nFILE: {md_file}\n---\n{f.read()}")
        return "\n".join(full_context)

    def ask(self, question):
        """
        【核心】基于完整知识库的问答
        """
        system_prompt = f"""你是一个基于个人知识库的AI助手。
你拥有以下知识库的全部内容。请**仅基于这些材料**回答问题。如果知识库中没有相关信息，请明确说明“知识库中暂无相关信息”。

回答时，请引用具体的文件来源。

【知识库内容】
{self.context}
        """
        print(f"🤔 正在思考: {question}")
        try:
            response = client.chat.completions.create(
                model=LLM_MODEL,  # 替换为本地 Ollama 模型
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": question}
                ],
                temperature=0.1,
                max_tokens=2000
            )
            answer = response.choices[0].message.content
            return answer
        except Exception as e:
            return f"❌ 查询时出错: {e}"

# --- 测试代码 ---
if __name__ == "__main__":
    engine = QueryEngine()
    if engine.context:
        while True:
            user_q = input("\n❓ 请输入问题 (输入 'exit' 退出): ")
            if user_q.lower() == 'exit':
                break
            print("\n📚 知识库助手回答:\n")
            print(engine.ask(user_q))
    else:
        print("⚠️ wiki/ 目录为空，请先运行compiler.py构建知识库。")