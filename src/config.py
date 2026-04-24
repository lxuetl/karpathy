import os
from dotenv import load_dotenv
from openai import OpenAI

# 强制加载根目录的.env文件，确保优先使用本地Ollama配置
load_dotenv(dotenv_path="./.env", override=True)

# 适配Ollama本地部署，加默认值避免None
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1")
)

# 核心修复：强制字符串类型+默认值，解决类型警告+运行时风险
LLM_MODEL: str = os.getenv("LLM_MODEL", "qwen2:7b")

# 前置校验，提前发现配置错误
if not client.base_url.host == "localhost":
    raise ValueError(f"❌ 配置错误！API地址不是本地Ollama，当前地址：{client.base_url}")