import sys
sys.path.insert(0, '.')   # 将当前目录加入模块搜索路径
from src.ingest import DataIngestor
from src.compiler import KnowledgeCompiler
from src.query_engine import QueryEngine
from src.linter import KnowledgeLinter

def main():
    print("🧠 欢迎使用Karpathy风格长上下文知识库系统")
    while True:
        print("\n请选择操作：")
        print("1. 数据摄入 (PDF -> Markdown)")
        print("2. 编译知识库 (raw/ -> wiki/)")
        print("3. 知识库问答")
        print("4. 健康检查 (Lint)")
        print("5. 退出")

        choice = input(">>> ")

        if choice == '1':
            pdf_path = input("请输入PDF文件路径: ")
            ingestor = DataIngestor()
            ingestor.process_pdf(pdf_path)
        elif choice == '2':
            compiler = KnowledgeCompiler()
            compiler.compile()
        elif choice == '3':
            engine = QueryEngine()
            if engine.context:
                question = input("❓ 请输入你的问题: ")
                print("\n📚 回答:\n", engine.ask(question))
            else:
                print("⚠️ wiki/ 目录为空，请先编译知识库。")
        elif choice == '4':
            linter = KnowledgeLinter()
            linter.run_checks()
        elif choice == '5':
            print("👋 再见！")
            break
        else:
            print("无效输入，请重新选择。")

if __name__ == "__main__":
    main()