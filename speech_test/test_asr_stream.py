
import os
import time
import base64
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


# 1. 加载中转站 API Key
env_path = Path(r"F:\ai-interview\backend\.env")
load_dotenv(env_path)

DLP_API_KEY = os.getenv("DLP_API_KEY")

if not DLP_API_KEY:
    raise RuntimeError("未读取到 DLP_API_KEY，请检查 backend/.env")


# 2. 初始化客户端
client = OpenAI(
    api_key=DLP_API_KEY,
    base_url="https://api.aiapbot.com/v1",
    timeout=120
)


# 3. 读取音频并转换为 Base64 Data URI
audio_path = Path(__file__).parent / "audio.wav"

if not audio_path.exists():
    raise FileNotFoundError(f"找不到音频文件：{audio_path}")

audio_bytes = audio_path.read_bytes()

audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")

data_uri = f"data:audio/wav;base64,{audio_base64}"


# 4. 发起流式 ASR 请求
print("正在提交音频...")
print("模型：lf/qwen3-asr-flash")
print("流式模式：开启\n")

start_time = time.time()
full_text = ""
chunk_count = 0

try:
    stream = client.chat.completions.create(
        model="lf/qwen3-asr-flash",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_audio",
                        "input_audio": {
                            "data": data_uri
                        }
                    }
                ]
            }
        ],
        stream=True,
        extra_body={
            "asr_options": {
                "language": "zh",
                "enable_itn": False
            }
        }
    )

    print("========== 流式识别结果 ==========\n")

    for chunk in stream:
        if not chunk.choices:
            continue

        delta = chunk.choices[0].delta
        content = delta.content

        if content:
            chunk_count += 1
            full_text += content

            elapsed = time.time() - start_time

            print(
                f"[第 {chunk_count} 次返回 | "
                f"{elapsed:.2f}s] {content}",
                flush=True
            )

    total_time = time.time() - start_time

    print("\n========== 最终识别结果 ==========")
    print(full_text)

    print("\n========== 测试统计 ==========")
    print(f"返回次数：{chunk_count}")
    print(f"总耗时：{total_time:.2f}s")
    print(f"音频大小：{len(audio_bytes) / 1024:.2f} KB")

    output_path = Path(__file__).parent / "asr_stream_result.txt"
    output_path.write_text(full_text, encoding="utf-8")

    print(f"\n识别结果已保存：{output_path}")

except Exception as e:
    print("\n流式 ASR 调用失败！")
    print(f"错误类型：{type(e).__name__}")
    print(f"错误信息：{e}")
