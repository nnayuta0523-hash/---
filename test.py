import os
from openai import OpenAI

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError("请先设置环境变量 OPENAI_API_KEY 再运行此脚本")

client = OpenAI(api_key=api_key)

resp = client.responses.create(
    model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    input="write a haiku about ai",
)

print(resp.output_text)
