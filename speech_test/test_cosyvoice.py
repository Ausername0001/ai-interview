
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


# 1. 加载 API Key
env_path = Path(r"F:\ai-interview\backend\.env")
load_dotenv(env_path)

DLP_API_KEY = os.getenv("DLP_API_KEY")

if not DLP_API_KEY:
    raise RuntimeError(
        "未读取到 DLP_API_KEY，请检查 backend/.env"
    )


# 2. 初始化中转站客户端
client = OpenAI(
    api_key=DLP_API_KEY,
    base_url="https://api.aiapbot.com/v1",
    timeout=120
)


# 3. 准备测试文本
test_text = """
在 Python 开发中，我们经常使用 FastAPI 构建后端服务，
使用 PyTorch 进行深度学习模型开发。

在大语言模型推理服务领域，
KV Cache、PagedAttention、Prefill 和 Decode
都是非常重要的技术。
"""

print("========== CosyVoice TTS 测试 ==========")
print("模型：lf/cosyvoice-v3.5-flash")
print(f"测试文本长度：{len(test_text)} 字符")
print("正在生成语音，请稍候...\n")


# 4. 调用语音合成接口
start_time = time.time()

try:
    response = client.audio.speech.create(
        model="lf/cosyvoice-v3.5-flash",
        input=test_text,
        voice="alloy",
        response_format="mp3",
    )

    # 5. 保存音频
    output_path = Path(__file__).parent / "cosyvoice_test.mp3"

    response.write_to_file(str(output_path))

    elapsed = time.time() - start_time

    print("========== 合成成功 ==========")
    print(f"音频保存位置：{output_path}")
    print(f"音频文件大小：{output_path.stat().st_size / 1024:.2f} KB")
    print(f"合成耗时：{elapsed:.2f} 秒")
    print("==============================")

except Exception as e:
    print("\nTTS 调用失败！")
    print(f"错误类型：{type(e).__name__}")
    print(f"错误信息：{e}")
