
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

# ==========================================
# 1. 加载 API Key
# ==========================================

env_path = Path(r"F:\ai-interview\backend\.env")
load_dotenv(env_path)

DLP_API_KEY = os.getenv("DLP_API_KEY")

if not DLP_API_KEY:
    raise RuntimeError(
        "未读取到 DLP_API_KEY，请检查 backend/.env"
    )

# ==========================================
# 2. 初始化中转站客户端
# ==========================================

client = OpenAI(
    api_key=DLP_API_KEY,
    base_url="https://api.aiapbot.com/v1",
    timeout=120
)

# ==========================================
# 3. 检查音频文件
# ==========================================

audio_path = Path(__file__).parent / "audio.wav"

if not audio_path.exists():
    raise FileNotFoundError(
        f"找不到音频文件：{audio_path}"
    )

# ==========================================
# 4. 调用 Qwen3-ASR
# ==========================================

print("正在上传音频...")
print("正在调用 lf/qwen3-asr-flash...")

try:
    with open(audio_path, "rb") as audio_file:

        transcript = client.audio.transcriptions.create(
            model="lf/qwen3-asr-flash",
            file=audio_file,
            language="zh"
        )

    # ======================================
    # 5. 输出识别结果
    # ======================================

    print("\n========== ASR 识别结果 ==========")
    print(transcript.text)
    print("==================================")

    # 保存识别结果
    output_path = Path(__file__).parent / "asr_result.txt"
    output_path.write_text(
        transcript.text,
        encoding="utf-8"
    )

    print(f"\n识别结果已保存：{output_path}")

except Exception as e:
    print("\nASR 调用失败！")
    print(f"错误类型：{type(e).__name__}")
    print(f"错误信息：{e}")
